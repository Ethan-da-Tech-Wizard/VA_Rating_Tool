# ==============================================================================
# PROGRAM:       vrt/ecfr_ingest.py - Official eCFR Title 38 XML & DBQ Ingestor
# PROGRAMMER:    Magi 4 (antigravity)
# LAST MODIFIED: 2026-12-31
# PURPOSE:       Builds and updates the local SQLite knowledge base
#                (vrt_knowledge.db) using external-content FTS5 with
#                tokenchars '.-' (so "4.71a" and "M21-1" never crash queries),
#                a 1-to-many chunk_dcs junction table for shared rating tables
#                (such as 38 CFR § 4.130 Mental Disorders), and explicit issue-
#                date resolution from ecfr.gov/api/versioner/v1/titles.json.
# ==============================================================================
"""Official eCFR Title 38 XML & Local Corpus SQLite Builder."""

from __future__ import annotations

import hashlib
import json
import re
import sqlite3
from pathlib import Path
from typing import Iterable, List, Optional, Tuple
import xml.etree.ElementTree as ET

# Regex matching 4-digit VA Diagnostic Codes (e.g., 5260, 6260, 9411)
_DC_PATTERN = re.compile(r"\b([5-9]\d{3})\b")


def init_knowledge_db(db_path: Path) -> sqlite3.Connection:
    """Initializes vrt_knowledge.db with external-content FTS5 and 1-to-many DCs.

    Args:
        db_path: Path to the SQLite database file.

    Returns:
        Open sqlite3.Connection with WAL mode and FTS5 sync triggers.
    """
    db_path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    conn.executescript(
        """
        PRAGMA journal_mode = WAL;

        CREATE TABLE IF NOT EXISTS corpus_meta (
            key TEXT PRIMARY KEY,
            value TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS chunks (
            rowid INTEGER PRIMARY KEY AUTOINCREMENT,
            chunk_id TEXT UNIQUE NOT NULL,
            doc_type TEXT NOT NULL,
            cfr_ref TEXT NOT NULL,
            title TEXT NOT NULL,
            content TEXT NOT NULL,
            effective_date TEXT NOT NULL,
            source_url TEXT NOT NULL,
            sha256 TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS chunk_dcs (
            chunk_id TEXT NOT NULL,
            diagnostic_code TEXT NOT NULL,
            PRIMARY KEY (chunk_id, diagnostic_code)
        );

        -- External-content FTS5 prevents duplicate rows on re-ingestion
        -- tokenchars '.-' preserves dotted CFR refs (4.71a) and hyphenated terms (M21-1)
        CREATE VIRTUAL TABLE IF NOT EXISTS chunks_fts USING fts5(
            chunk_id UNINDEXED,
            cfr_ref,
            title,
            content,
            content='chunks',
            content_rowid='rowid',
            tokenize="porter unicode61 tokenchars '.-'"
        );

        CREATE TRIGGER IF NOT EXISTS chunks_ai AFTER INSERT ON chunks BEGIN
            INSERT INTO chunks_fts(rowid, chunk_id, cfr_ref, title, content)
            VALUES (new.rowid, new.chunk_id, new.cfr_ref, new.title, new.content);
        END;

        CREATE TRIGGER IF NOT EXISTS chunks_ad AFTER DELETE ON chunks BEGIN
            INSERT INTO chunks_fts(chunks_fts, rowid, chunk_id, cfr_ref, title, content)
            VALUES ('delete', old.rowid, old.chunk_id, old.cfr_ref, old.title, old.content);
        END;

        CREATE TRIGGER IF NOT EXISTS chunks_au AFTER UPDATE ON chunks BEGIN
            INSERT INTO chunks_fts(chunks_fts, rowid, chunk_id, cfr_ref, title, content)
            VALUES ('delete', old.rowid, old.chunk_id, old.cfr_ref, old.title, old.content);
            INSERT INTO chunks_fts(rowid, chunk_id, cfr_ref, title, content)
            VALUES (new.rowid, new.chunk_id, new.cfr_ref, new.title, new.content);
        END;
        """
    )
    conn.commit()
    return conn


def upsert_chunk(
    conn: sqlite3.Connection,
    *,
    chunk_id: str,
    doc_type: str,
    cfr_ref: str,
    title: str,
    content: str,
    effective_date: str,
    source_url: str,
    diagnostic_codes: Iterable[str] = (),
) -> None:
    """Inserts or updates a corpus chunk and its 1-to-many Diagnostic Code links.

    Args:
        conn: Open SQLite connection initialized via init_knowledge_db().
        chunk_id: Deterministic ID (e.g., "vasrd:4.71a") so updates never orphan rows.
        doc_type: Source type ("vasrd", "part3", "dbq", "m21_1", "bva").
        cfr_ref: Human-readable legal citation (e.g., "38 CFR § 4.71a").
        title: Section or form title.
        content: Clean plain-text content.
        effective_date: YYYY-MM-DD amendment/issue date.
        source_url: Authoritative URL for verification.
        diagnostic_codes: Iterable of 4-digit DC codes associated with this chunk.
    """
    digest = hashlib.sha256(content.encode("utf-8")).hexdigest()
    # Update existing row in place if chunk_id exists so FTS5 triggers stay clean
    existing = conn.execute("SELECT rowid FROM chunks WHERE chunk_id = ?", (chunk_id,)).fetchone()
    if existing is not None:
        conn.execute(
            """
            UPDATE chunks
            SET doc_type = ?, cfr_ref = ?, title = ?, content = ?,
                effective_date = ?, source_url = ?, sha256 = ?
            WHERE chunk_id = ?
            """,
            (doc_type, cfr_ref, title, content, effective_date, source_url, digest, chunk_id),
        )
    else:
        conn.execute(
            """
            INSERT INTO chunks (chunk_id, doc_type, cfr_ref, title, content, effective_date, source_url, sha256)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (chunk_id, doc_type, cfr_ref, title, content, effective_date, source_url, digest),
        )

    # Refresh 1-to-many Diagnostic Code mappings
    conn.execute("DELETE FROM chunk_dcs WHERE chunk_id = ?", (chunk_id,))
    for dc in sorted({str(d).strip() for d in diagnostic_codes if str(d).strip()}):
        conn.execute(
            "INSERT OR IGNORE INTO chunk_dcs (chunk_id, diagnostic_code) VALUES (?, ?)",
            (chunk_id, dc),
        )


def _extract_clean_text(elem: ET.Element) -> str:
    """Extracts whitespace-normalized text from an eCFR XML element tree."""
    raw = " ".join(part.strip() for part in elem.itertext() if part and part.strip())
    return re.sub(r"\s+", " ", raw).strip()


def parse_ecfr_xml_into_db(
    xml_bytes: bytes,
    conn: sqlite3.Connection,
    *,
    part_num: int,
    effective_date: str,
) -> int:
    """Parses eCFR Title 38 XML (<DIV8 TYPE='SECTION'>) into vrt_knowledge.db.

    Args:
        xml_bytes: Raw UTF-8 XML bytes from ecfr.gov.
        conn: Open SQLite connection.
        part_num: CFR Part number (3 or 4).
        effective_date: Resolved YYYY-MM-DD issue date from titles.json.

    Returns:
        Number of sections ingested.
    """
    root = ET.fromstring(xml_bytes)
    doc_type = "vasrd" if part_num == 4 else f"part{part_num}"
    count = 0

    for div8 in root.findall(".//DIV8[@TYPE='SECTION']"):
        sec_num = (div8.attrib.get("N") or "").strip()
        if not sec_num:
            continue
        head_elem = div8.find("HEAD")
        title = _extract_clean_text(head_elem) if head_elem is not None else f"Section {sec_num}"
        content = _extract_clean_text(div8)
        if not content:
            continue

        # Extract all 4-digit Diagnostic Codes (handles shared tables & <FP-2> lists)
        dcs = set(_DC_PATTERN.findall(content)) if part_num == 4 else set()
        upsert_chunk(
            conn,
            chunk_id=f"{doc_type}:{sec_num}",
            doc_type=doc_type,
            cfr_ref=f"38 CFR § {sec_num}",
            title=title,
            content=content,
            effective_date=effective_date,
            source_url=f"https://www.ecfr.gov/current/title-38/section-{sec_num}",
            diagnostic_codes=dcs,
        )
        count += 1

    conn.execute(
        "INSERT OR REPLACE INTO corpus_meta (key, value) VALUES (?, ?)",
        (f"part_{part_num}_issue_date", effective_date),
    )
    conn.commit()
    return count


def fetch_latest_title38_issue_date(timeout: int = 20) -> str:
    """Resolves the latest valid issue date for Title 38 from eCFR titles.json.

    Args:
        timeout: HTTP timeout in seconds.

    Returns:
        YYYY-MM-DD issue date string (never uses /full/current/ which 404s).
    """
    import certifi
    import ssl
    import urllib.request

    ctx = ssl.create_default_context(cafile=certifi.where())
    req = urllib.request.Request(
        "https://www.ecfr.gov/api/versioner/v1/titles.json",
        headers={"User-Agent": "VA_Rating_Tool/1.0 (GPL-3.0)"},
    )
    with urllib.request.urlopen(req, context=ctx, timeout=timeout) as resp:
        payload = json.loads(resp.read().decode("utf-8"))
    for row in payload.get("titles", []):
        if row.get("number") == 38:
            return str(row["latest_issue_date"])
    raise RuntimeError("Title 38 not found in eCFR titles.json")
