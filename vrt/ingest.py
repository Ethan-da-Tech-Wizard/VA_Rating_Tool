#!/usr/bin/env python3
"""
PROGRAM:       vrt/ingest.py - eCFR Title 38 XML & Static VA Snapshot Ingestion.
PROGRAMMER:    Magi 3 (antigravity)
LAST MODIFIED: 2026-12-31
PURPOSE:       Ingests official 38 CFR Part 3 & Part 4 XML (preserving <TFOOT> SMC-K
               footnotes and linking all Diagnostic Codes in shared tables like § 4.130)
               plus curated static snapshots for PACT Act (38 U.S.C. § 1116/1120),
               M21-1 exam adequacy excerpts, and § 4.85 hearing tables into SQLite.
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
import re
import sqlite3
from typing import Dict, List, Optional
import xml.etree.ElementTree as ET

from vrt.rag import CorpusChunk, init_corpus_db, upsert_chunk_with_dcs


# Regex matching 4-digit VASRD Diagnostic Codes inside eCFR tables and <FP-2> lines.
DC_CODE_RE = re.compile(r"\b([5-9]\d{3})\b")


def _sha256_text(text: str) -> str:
    """Return hex SHA-256 digest for deterministic chunk integrity verification.

    Args:
        text: Source text content.

    Returns:
        64-character lowercase hex digest.
    """
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def _extract_element_text(elem: ET.Element) -> str:
    """Flatten XML element text while preserving readable spacing across tags.

    Args:
        elem: Parsed XML Element node.

    Returns:
        Whitespace-normalized plain-text string.
    """
    parts = [t.strip() for t in elem.itertext() if t and t.strip()]
    return re.sub(r"\s+", " ", " ".join(parts)).strip()


def ingest_ecfr_xml_bytes(
    xml_bytes: bytes,
    part_num: int,
    issue_date: str,
    db_conn: sqlite3.Connection,
) -> int:
    """Parse eCFR Title 38 XML bytes for a Part and upsert sections into SQLite.

    Args:
        xml_bytes: Raw UTF-8 XML bytes from `ecfr.gov` (or local cached XML).
        part_num: CFR Part number (e.g. 3 or 4).
        issue_date: Explicit YYYY-MM-DD issue date from `ecfr.gov` titles metadata.
        db_conn: Open SQLite connection.

    Returns:
        Number of section chunks ingested.
    """
    # Initialize schema idempotently and parse XML root node.
    init_corpus_db(db_conn)
    root = ET.fromstring(xml_bytes)
    ingested = 0

    # Iterate over every <DIV8 TYPE="SECTION"> regulatory section in the Part.
    for div8 in root.findall(".//DIV8[@TYPE='SECTION']"):
        sec_num = (div8.attrib.get("N") or "").strip()
        if not sec_num:
            continue

        # Extract section heading and flattened regulatory body text.
        head_el = div8.find("HEAD")
        title = _extract_element_text(head_el) if head_el is not None else f"38 CFR § {sec_num}"
        full_text = _extract_element_text(div8)

        # Preserve <TFOOT> footnotes explicitly (carries critical SMC-K triggers like DC 7522).
        tfoot_notes = [_extract_element_text(tf) for tf in div8.findall(".//TFOOT")]
        if tfoot_notes:
            full_text = f"{full_text}\nFootnotes: {' | '.join(tfoot_notes)}"

        # Skip raw § 4.25 77-row numeric grid noise; keep deterministic math in vrt/engine.py.
        if sec_num == "4.25" and len(full_text) > 4000:
            full_text = full_text[:2500] + " [Combined Rating Table I omitted; computed deterministically in VRT.]"

        # Link all 4-digit DCs appearing in this section (handles § 4.130 & § 4.71a shared tables).
        dcs = sorted(set(DC_CODE_RE.findall(full_text))) if part_num == 4 else []
        # Build deterministic CorpusChunk record and upsert with DC mappings.
        chunk = CorpusChunk(
            chunk_id=f"cfr_pt{part_num}:{sec_num}",
            doc_type="vasrd" if part_num == 4 else "part3",
            cfr_ref=f"38 CFR § {sec_num}",
            title=title,
            content=full_text,
            pdf_path=None,
            page_index=None,
            effective_date=issue_date,
            source_url=f"https://www.ecfr.gov/current/title-38/section-{sec_num}",
            sha256=_sha256_text(full_text),
        )
        upsert_chunk_with_dcs(db_conn, chunk, dcs)
        ingested += 1

    # Record explicit eCFR issue date in corpus_meta for UI status reporting.
    db_conn.execute(
        "INSERT OR REPLACE INTO corpus_meta (key, value) VALUES ('ecfr_issue_date', ?)",
        (issue_date,),
    )
    db_conn.commit()
    return ingested


def ingest_static_snapshots(
    resources_dir: Path,
    db_conn: sqlite3.Connection,
) -> int:
    """Ingest curated static JSON snapshots (PACT Act, M21-1, § 4.85 Hearing).

    Args:
        resources_dir: Path to `VA_Rating_Tool/resources/`.
        db_conn: Open SQLite connection.

    Returns:
        Total number of static chunks ingested.
    """
    # Initialize relational + FTS5 schema before loading static JSON snapshots.
    init_corpus_db(db_conn)
    count = 0

    # 1. PACT Act & All-Era Presumptives (38 U.S.C. §§ 1116/1117/1120, BDD, MST).
    # Covers statutory presumptives missing from live ecfr.gov XML.
    pact_file = resources_dir / "pact_act_presumptives.json"
    if pact_file.is_file():
        data = json.loads(pact_file.read_text(encoding="utf-8"))
        eff_date = data.get("last_verified", "2026-12-31")
        for prog in data.get("programs", []):
            cond_line = "; ".join(prog.get("conditions", []))
            body = f"{prog['plain_summary']} Conditions: {cond_line}".strip()
            chunk = CorpusChunk(
                chunk_id=f"pact:{prog['id']}",
                doc_type="pact_act",
                cfr_ref=prog["citation"],
                title=prog["title"],
                content=body,
                pdf_path=None,
                page_index=None,
                effective_date=eff_date,
                source_url="https://www.va.gov/resources/the-pact-act-and-your-va-benefits",
                sha256=_sha256_text(body),
            )
            upsert_chunk_with_dcs(db_conn, chunk, prog.get("diagnostic_codes", []))
            count += 1

    # 2. Curated M21-1 Adjudication & CAVC Precedent Excerpts.
    m21_file = resources_dir / "m21_1_excerpts.json"
    if m21_file.is_file():
        data = json.loads(m21_file.read_text(encoding="utf-8"))
        eff_date = data.get("last_verified", "2026-12-31")
        for ex in data.get("excerpts", []):
            chunk = CorpusChunk(
                chunk_id=f"m21:{ex['id']}",
                doc_type="m21_1",
                cfr_ref=ex["cfr_ref"],
                title=ex["title"],
                content=ex["content"],
                pdf_path=None,
                page_index=None,
                effective_date=eff_date,
                source_url="https://www.knowva.ebenefits.va.gov/",
                sha256=_sha256_text(ex["content"]),
            )
            upsert_chunk_with_dcs(db_conn, chunk, ex.get("diagnostic_codes", []))
            count += 1

    # 3. § 4.85–4.87 Hearing & Tinnitus Static Text Snapshot.
    # ecfr.gov renders § 4.85 Tables VI/VIa/VII as blocked GIFs, so static text is bundled.
    hear_file = resources_dir / "section_4_85_hearing_tables.json"
    if hear_file.is_file():
        data = json.loads(hear_file.read_text(encoding="utf-8"))
        eff_date = data.get("last_verified", "2026-12-31")
        for sec in data.get("sections", []):
            chunk = CorpusChunk(
                chunk_id=f"vasrd:{sec['id']}",
                doc_type="vasrd",
                cfr_ref=sec["cfr_ref"],
                title=sec["title"],
                content=sec["content"],
                pdf_path=None,
                page_index=None,
                effective_date=eff_date,
                source_url="https://www.ecfr.gov/current/title-38/chapter-I/part-4",
                sha256=_sha256_text(sec["content"]),
            )
            upsert_chunk_with_dcs(db_conn, chunk, sec.get("diagnostic_codes", []))
            count += 1

    db_conn.commit()
    return count
