#!/usr/bin/env python3
"""
PROGRAM:       vrt/doc_viewer.py - Side-by-Side Official Document Renderer.
PROGRAMMER:    Magi 3 (antigravity)
LAST MODIFIED: 2026-12-31
PURPOSE:       Renders cited official VA rules and DBQ pages for the side-by-side
               "Show Me the Document" viewer:
                 - 38 CFR / M21-1 / PACT Act chunks -> XSS-escaped large-print HTML
                   with <mark> highlights around cited phrases.
                 - DBQ PDF pages (when `pypdfium2` + PDF file exist) -> crisp PNG
                   encoded as base64 with percentage-based yellow highlight boxes.
"""

from __future__ import annotations

import base64
from dataclasses import dataclass
import html
import io
from pathlib import Path
import re
from typing import Any, Dict, List, Optional

from vrt.rag import CorpusChunk


@dataclass(frozen=True)
class DocCard:
    """Renderable document card returned to the accessible side-by-side UI."""

    kind: str  # "html_text" or "pdf_page"
    chunk_id: str
    title: str
    cfr_ref: str
    html_body: str
    source_url: str
    png_base64: Optional[str] = None
    highlight_boxes: Optional[List[Dict[str, float]]] = None
    page_num: Optional[int] = None
    total_pages: Optional[int] = None


def highlight_verbatim_html(content: str, phrases: Optional[List[str]] = None) -> str:
    """Escape text safely for HTML and wrap matching phrases in <mark> tags.

    Args:
        content: Raw regulatory text from `vrt_knowledge.db`.
        phrases: Optional list of verbatim phrases to highlight.

    Returns:
        XSS-safe HTML string with `<mark class="vrt-cite">` highlights.
    """
    # Escape all HTML special characters first to neutralize XSS payloads.
    escaped = html.escape(content)
    if not phrases:
        return f"<p>{escaped}</p>"

    # Highlight longest phrases first so nested sub-phrases do not break <mark> tags.
    for phrase in sorted({p.strip() for p in phrases if len(p.strip()) >= 4}, key=len, reverse=True):
        esc_phrase = html.escape(phrase)
        escaped = re.sub(
            re.escape(esc_phrase),
            lambda m: f'<mark class="vrt-cite">{m.group(0)}</mark>',
            escaped,
            flags=re.IGNORECASE,
        )
    return f"<p>{escaped}</p>"


def render_dbq_page_png(
    pdf_path: Path,
    page_index: int = 0,
    search_phrases: Optional[List[str]] = None,
    scale: float = 2.0,
) -> Optional[Dict[str, Any]]:
    """Render a DBQ PDF page to PNG with highlight bounding boxes via pypdfium2.

    Args:
        pdf_path: Path to the local VA DBQ PDF file.
        page_index: 0-based page index to render.
        search_phrases: Optional verbatim phrases to highlight on the page.
        scale: Render scale factor (default: 2.0 for sharp senior readability).

    Returns:
        Dict with `png_base64`, `highlight_boxes`, `page_num`, `total_pages`, or
        None if `pypdfium2` is not installed or the PDF file does not exist.
    """
    # Fail gracefully if PDF file is absent or optional pypdfium2 is not installed.
    if not pdf_path.is_file():
        return None
    try:
        import pypdfium2 as pdfium  # type: ignore[import-not-found]
    except ImportError:
        return None

    # Open PDF document and validate requested 0-based page bounds.
    pdf = pdfium.PdfDocument(str(pdf_path))
    total_pages = len(pdf)
    if page_index < 0 or page_index >= total_pages:
        return None

    # Render page to crisp high-DPI PNG bytes encoded as base64.
    page = pdf[page_index]
    page_w, page_h = page.get_size()
    pil_img = page.render(scale=scale).to_pil()

    buf = io.BytesIO()
    pil_img.save(buf, format="PNG")
    png_b64 = base64.b64encode(buf.getvalue()).decode("ascii")

    # Compute percentage highlight rectangles from PDF bottom-left coordinates.
    boxes: List[Dict[str, float]] = []
    if search_phrases:
        textpage = page.get_textpage()
        for phrase in search_phrases:
            if not phrase or len(phrase.strip()) < 3:
                continue
            searcher = textpage.search(phrase.strip())
            match = searcher.get_next()
            if match:
                idx, count = match
                for r_idx in range(textpage.count_rects(idx, count)):
                    left, bottom, right, top = textpage.get_rect(r_idx)
                    boxes.append({
                        "left_pct": round((left / page_w) * 100.0, 2),
                        "top_pct": round(((page_h - top) / page_h) * 100.0, 2),
                        "width_pct": round(((right - left) / page_w) * 100.0, 2),
                        "height_pct": round(((top - bottom) / page_h) * 100.0, 2),
                    })

    return {
        "png_base64": png_b64,
        "highlight_boxes": boxes,
        "page_num": page_index + 1,
        "total_pages": total_pages,
    }


def build_doc_card(
    chunk: CorpusChunk,
    resources_dir: Optional[Path] = None,
    highlight_phrases: Optional[List[str]] = None,
) -> DocCard:
    """Build a renderable DocCard for either a DBQ PDF page or 38 CFR/M21-1 text.

    Args:
        chunk: Retrieved CorpusChunk from `vrt_knowledge.db`.
        resources_dir: Base resources directory used to resolve relative `pdf_path`.
        highlight_phrases: Optional phrases to highlight in the viewer.

    Returns:
        DocCard ready for JSON serialization to the browser UI.
    """
    # Render PDF page image with highlight boxes when DBQ PDF exists on disk.
    if chunk.doc_type == "dbq" and chunk.pdf_path and resources_dir is not None:
        resolved_pdf = (resources_dir / chunk.pdf_path).resolve()
        rendered = render_dbq_page_png(
            resolved_pdf,
            page_index=chunk.page_index or 0,
            search_phrases=highlight_phrases,
        )
        if rendered is not None:
            return DocCard(
                kind="pdf_page",
                chunk_id=chunk.chunk_id,
                title=chunk.title,
                cfr_ref=chunk.cfr_ref,
                html_body=highlight_verbatim_html(chunk.content, highlight_phrases),
                source_url=chunk.source_url,
                png_base64=rendered["png_base64"],
                highlight_boxes=rendered["highlight_boxes"],
                page_num=rendered["page_num"],
                total_pages=rendered["total_pages"],
            )

    # Default fallback: large-print HTML card with <mark> citation highlights.
    return DocCard(
        kind="html_text",
        chunk_id=chunk.chunk_id,
        title=chunk.title,
        cfr_ref=chunk.cfr_ref,
        html_body=highlight_verbatim_html(chunk.content, highlight_phrases),
        source_url=chunk.source_url,
    )
