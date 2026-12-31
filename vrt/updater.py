#!/usr/bin/env python3
"""
PROGRAM:       vrt/updater.py - Perpetual Auto-Chunking RAG & VA Corpus Updater.
PROGRAMMER:    Magi 3 (antigravity)
LAST MODIFIED: 2026-12-31
PURPOSE:       Keeps `resources/vrt_knowledge.db` permanently up to date without legacy
               bloat or manual re-indexing:
                 1. Auto-chunks any new `.json`, `.md`, `.txt`, or `.pdf` files dropped into
                    `resources/updates/` into clean FTS5-indexed chunks (paragraph-aware,
                    SHA-256 deduplicated so unchanged chunks are never re-inserted).
                 2. Checks `ecfr.gov/api/versioner/v1/titles.json` (with `Accept-Encoding: gzip`
                    and `certifi` SSL) for new Title 38 `latest_issue_date` and updates
                    Part 3 & Part 4 incrementally.
                 3. Optionally indexes vector embeddings via `fastembed` + `sqlite-vec`
                    when installed, while always keeping FTS5 + exact DC search fast and live.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import re
import sqlite3
from typing import Callable, Dict, List, Optional

from vrt.ingest import ingest_ecfr_xml_bytes, ingest_static_snapshots
from vrt.rag import CorpusChunk, init_corpus_db, upsert_chunk_with_dcs


# Regex to extract 4-digit VASRD Diagnostic Codes from update files.
DC_RE = re.compile(r"\b([5-9]\d{3})\b")

# Default paragraph chunk size target for auto-chunking arbitrary VA updates.
DEFAULT_MAX_CHUNK_CHARS = 1400
DEFAULT_OVERLAP_CHARS = 150


@dataclass(frozen=True)
class UpdateReport:
    """Structured result returned by `run_perpetual_update`."""

    ecfr_updated: bool
    ecfr_issue_date: str
    static_chunks: int
    auto_chunks_added: int
    total_chunks: int
    vector_indexed: int
    message: str


def auto_chunk_text(
    text: str,
    max_chars: int = DEFAULT_MAX_CHUNK_CHARS,
    overlap_chars: int = DEFAULT_OVERLAP_CHARS,
) -> List[str]:
    """Split long regulatory or policy text into clean, paragraph-aware chunks.

    Args:
        text: Raw document text.
        max_chars: Maximum character budget per chunk (default: 1400).
        overlap_chars: Trailing character overlap between consecutive chunks.

    Returns:
        List of non-empty text chunks preserving paragraph boundaries where possible.
    """
    # Normalize line endings and return immediately if text fits within one chunk.
    cleaned = re.sub(r"\r\n?", "\n", text or "").strip()
    if not cleaned:
        return []
    if len(cleaned) <= max_chars:
        return [cleaned]

    # Split on blank lines so regulatory paragraphs stay intact whenever possible.
    paragraphs = [p.strip() for p in re.split(r"\n{2,}", cleaned) if p.strip()]
    chunks: List[str] = []
    current = ""

    # Accumulate paragraphs up to max_chars, carrying trailing overlap across boundaries.
    for para in paragraphs:
        # Flush current chunk before adding paragraph if it would exceed max_chars.
        if current and len(current) + 2 + len(para) > max_chars:
            chunks.append(current)
            tail = current[-overlap_chars:].strip() if overlap_chars > 0 else ""
            current = f"{tail}\n\n{para}".strip() if tail else para
        else:
            current = f"{current}\n\n{para}".strip() if current else para

        # Hard-split oversized single paragraphs safely.
        while len(current) > max_chars:
            chunks.append(current[:max_chars].strip())
            step = max(1, max_chars - overlap_chars)
            current = current[step:].strip()

    # Append final non-empty chunk.
    if current:
        chunks.append(current)
    return chunks


def _extract_pdf_text(pdf_path: Path) -> str:
    """Extract text from a PDF update file via `pypdfium2` or `pdfplumber`."""
    # Prefer pypdfium2 (BSD/Apache) for fast text extraction, falling back to pdfplumber (MIT).
    try:
        import pypdfium2 as pdfium  # type: ignore[import-not-found]

        doc = pdfium.PdfDocument(str(pdf_path))
        pages = [page.get_textpage().get_text_range() for page in doc]
        return "\n\n".join(p for p in pages if p and p.strip())
    except ImportError:
        pass
    try:
        import pdfplumber  # type: ignore[import-not-found]

        with pdfplumber.open(str(pdf_path)) as pdf:
            return "\n\n".join((p.extract_text() or "") for p in pdf.pages)
    except ImportError:
        return ""


def ingest_updates_folder(
    updates_dir: Path,
    db_conn: sqlite3.Connection,
) -> int:
    """Auto-chunk and upsert all `.md`, `.txt`, `.json`, and `.pdf` files in `updates_dir`.

    Args:
        updates_dir: Path to `resources/updates/`.
        db_conn: Open SQLite connection to `vrt_knowledge.db`.

    Returns:
        Number of chunks upserted from the updates folder.
    """
    # Initialize relational + FTS5 schema and return early if updates folder is absent.
    init_corpus_db(db_conn)
    if not updates_dir.is_dir():
        return 0

    # Load existing SHA-256 hashes so unchanged chunks are skipped.
    existing_hashes = {
        row[0]: row[1]
        for row in db_conn.execute("SELECT chunk_id, sha256 FROM chunks").fetchall()
    }
    added = 0
    today = datetime.now(timezone.utc).strftime("%Y-%m-%d")

    # Walk sorted update files and extract text by file extension.
    for path in sorted(updates_dir.iterdir()):
        if not path.is_file() or path.name.startswith("."):
            continue
        ext = path.suffix.lower()
        if ext in (".md", ".txt"):
            raw_text = path.read_text(encoding="utf-8", errors="replace")
        elif ext == ".json":
            raw_text = json.dumps(json.loads(path.read_text(encoding="utf-8")), indent=2)
        elif ext == ".pdf":
            raw_text = _extract_pdf_text(path)
        else:
            continue

        # Auto-chunk extracted text and upsert any new or modified chunks.
        # Compute SHA-256 per chunk so unchanged text never triggers duplicate writes.
        for idx, piece in enumerate(auto_chunk_text(raw_text)):
            sha = hashlib.sha256(piece.encode("utf-8")).hexdigest()
            cid = f"update:{path.stem}:{idx}"
            # Skip unchanged chunks so incremental updates stay fast.
            if existing_hashes.get(cid) == sha:
                continue
            # Extract 4-digit DCs from the update chunk for exact metadata boosting.
            dcs = sorted(set(DC_RE.findall(piece)))
            chunk = CorpusChunk(
                chunk_id=cid,
                doc_type="pact_act",
                cfr_ref=f"VA Update ({path.stem})",
                title=f"{path.stem.replace('_', ' ').title()} (Part {idx + 1})",
                content=piece,
                pdf_path=f"updates/{path.name}" if ext == ".pdf" else None,
                page_index=0 if ext == ".pdf" else None,
                effective_date=today,
                source_url="https://www.va.gov/resources/the-pact-act-and-your-va-benefits",
                sha256=sha,
            )
            upsert_chunk_with_dcs(db_conn, chunk, dcs)
            added += 1

    db_conn.commit()
    return added


def _default_ecfr_fetcher(url: str) -> bytes:
    """Fetch `ecfr.gov` endpoints with gzip compression and verified SSL."""
    # Use httpx so Accept-Encoding: gzip and certifi/truststore SSL work on all OSes.
    import httpx  # type: ignore[import-not-found]

    # Request gzipped XML/JSON with a bounded 45-second timeout.
    resp = httpx.get(url, headers={"Accept-Encoding": "gzip, deflate"}, timeout=45.0)
    resp.raise_for_status()
    return resp.content


def sync_optional_vectors(db_conn: sqlite3.Connection) -> int:
    """Populate `chunks_vec` embeddings when `sqlite-vec` and `fastembed` are installed.

    Args:
        db_conn: Open SQLite connection.

    Returns:
        Number of vectors indexed (0 if optional vector packages are absent).
    """
    # Gracefully skip vector indexing when optional sqlite-vec/fastembed are not installed.
    try:
        import sqlite_vec  # type: ignore[import-not-found]
        from fastembed import TextEmbedding  # type: ignore[import-not-found]
    except ImportError:
        return 0

    # Load sqlite-vec extension and ensure vec0 virtual table exists.
    db_conn.enable_load_extension(True)
    sqlite_vec.load(db_conn)
    db_conn.execute(
        "CREATE VIRTUAL TABLE IF NOT EXISTS chunks_vec USING vec0(chunk_id TEXT PRIMARY KEY, embedding FLOAT[384])"
    )
    rows = db_conn.execute("SELECT chunk_id, title, content FROM chunks").fetchall()
    if not rows:
        return 0

    # Embed all chunks with quantized bge-small-en-v1.5 and store float32 bytes.
    model = TextEmbedding(model_name="BAAI/bge-small-en-v1.5")
    texts = [f"{r[1]}\n{r[2]}" for r in rows]
    vectors = list(model.embed(texts))
    for (cid, _, _), vec in zip(rows, vectors):
        db_conn.execute(
            "INSERT OR REPLACE INTO chunks_vec (chunk_id, embedding) VALUES (?, ?)",
            (cid, vec.astype("float32").tobytes()),
        )
    db_conn.commit()
    return len(rows)


def run_perpetual_update(
    resources_dir: Path,
    db_path: Path,
    fetch_ecfr: bool = False,
    fetcher: Optional[Callable[[str], bytes]] = None,
) -> UpdateReport:
    """Run incremental static, updates-folder, optional eCFR, and optional vector sync.

    Args:
        resources_dir: Path to `VA_Rating_Tool/resources/`.
        db_path: Path to `vrt_knowledge.db`.
        fetch_ecfr: When True, checks `ecfr.gov` for newer Title 38 XML.
        fetcher: Optional injectable HTTP getter for deterministic unit testing.

    Returns:
        UpdateReport summarizing everything updated.
    """
    # Run static snapshot ingestion and auto-chunk any files in resources/updates/.
    conn = sqlite3.connect(str(db_path))
    init_corpus_db(conn)

    static_n = ingest_static_snapshots(resources_dir, conn)
    auto_n = ingest_updates_folder(resources_dir / "updates", conn)

    ecfr_updated = False
    issue_row = conn.execute(
        "SELECT value FROM corpus_meta WHERE key = 'ecfr_issue_date'"
    ).fetchone()
    # Empty string when no eCFR XML has been fetched yet so first refresh always runs.
    current_issue = issue_row[0] if issue_row else ""

    # Optionally check ecfr.gov for a newer Title 38 issue date and ingest Part 3 & 4.
    if fetch_ecfr:
        # Use injectable fetcher in tests or live httpx getter in production.
        get_bytes = fetcher or _default_ecfr_fetcher
        titles = json.loads(
            get_bytes("https://www.ecfr.gov/api/versioner/v1/titles.json").decode("utf-8")
        )
        # Locate Title 38 (Pensions, Bonuses, and Veterans' Relief) metadata.
        t38 = next(
            (t for t in titles.get("titles", []) if t.get("number") == 38),
            None,
        )
        latest_date = (t38 or {}).get("latest_issue_date")
        # Fetch Part 3 and Part 4 XML only when eCFR issue date has advanced.
        if latest_date and latest_date != current_issue:
            for part_num in (3, 4):
                xml_url = (
                    f"https://www.ecfr.gov/api/versioner/v1/full/"
                    f"{latest_date}/title-38.xml?part={part_num}"
                )
                ingest_ecfr_xml_bytes(get_bytes(xml_url), part_num, latest_date, conn)
            current_issue = latest_date
            ecfr_updated = True

    # Sync optional vector embeddings if fastembed + sqlite-vec are installed.
    vec_n = sync_optional_vectors(conn)
    total_n = conn.execute("SELECT COUNT(*) FROM chunks").fetchone()[0]
    conn.close()

    # Return structured summary for UI status bar and CLI callers.
    return UpdateReport(
        ecfr_updated=ecfr_updated,
        ecfr_issue_date=current_issue,
        static_chunks=static_n,
        auto_chunks_added=auto_n,
        total_chunks=total_n,
        vector_indexed=vec_n,
        message=f"Corpus ready ({total_n} chunks, eCFR date {current_issue}).",
    )
