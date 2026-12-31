#!/usr/bin/env python3
"""
PROGRAM:       vrt/rag.py - SQLite FTS5 + Layperson Synonym Corpus Search Engine.
PROGRAMMER:    Magi 3 (antigravity)
LAST MODIFIED: 2026-12-31
PURPOSE:       Implements the deterministic FTS5-first local RAG store for VA Rating Tool:
                 - Creates `corpus_meta`, `chunks` (with `pdf_path` and `page_index`),
                   `chunk_dcs` (1-to-many Diagnostic Code mapping), and external-content
                   FTS5 `chunks_fts` with `porter unicode61 tokenchars '.-'`.
                 - Expands plain-English senior veteran phrases ("ringing in my ears",
                   "knees buckle", "high blood pressure") into exact VA terms & DCs.
                 - Sanitizes user input so punctuation or boolean words never crash FTS5.
"""

from __future__ import annotations

from dataclasses import dataclass
import re
import sqlite3
from typing import Dict, List, Optional, Tuple


# Plain-English layperson phrases mapped to VA medical terms and Diagnostic Codes.
LAYPERSON_SYNONYMS: Tuple[Tuple[str, str], ...] = (
    ("ringing in ears", "tinnitus 6260"),
    ("ringing in my ears", "tinnitus 6260"),
    ("buzzing in ears", "tinnitus 6260"),
    ("hissing in ears", "tinnitus 6260"),
    ("hard of hearing", "hearing impairment 6100"),
    ("knees buckle", "recurrent subluxation instability knee 5257"),
    ("knee gives way", "recurrent subluxation instability knee 5257"),
    ("knee pain", "knee flexion extension 5260 5261 5257"),
    ("high blood pressure", "hypertension 7101"),
    ("blood pressure", "hypertension 7101"),
    ("sugar", "diabetes mellitus 7913"),
    ("diabetes", "diabetes mellitus 7913"),
    ("numb feet", "peripheral neuropathy 8520"),
    ("tingling feet", "peripheral neuropathy 8520"),
    ("nightmares", "ptsd mental disorders 9411"),
    ("bad dreams", "ptsd mental disorders 9411"),
    ("agent orange", "herbicide vietnam 3.309 1116"),
    ("burn pit", "particulate matter respiratory asthma 3.320 1120"),
    ("cant work", "individual unemployability tdiu 4.16"),
    ("cannot work", "individual unemployability tdiu 4.16"),
    ("erectile dysfunction", "creative organ smc-k 7522"),
)

# Common English stopwords stripped from OR-expanded FTS5 queries to reduce noise.
STOPWORDS = frozenset({
    "a", "an", "and", "are", "as", "at", "be", "but", "by", "for", "from",
    "has", "have", "i", "in", "is", "it", "me", "my", "of", "on", "or",
    "that", "the", "this", "to", "was", "what", "when", "where", "with", "you",
})


@dataclass(frozen=True)
class CorpusChunk:
    """Represents one verified regulatory, DBQ, or M21-1 chunk in `vrt_knowledge.db`."""

    chunk_id: str
    doc_type: str
    cfr_ref: str
    title: str
    content: str
    pdf_path: Optional[str]
    page_index: Optional[int]
    effective_date: str
    source_url: str
    sha256: str


# SQLite DDL creating relational tables, FTS5 virtual index, and sync triggers.
SCHEMA_SQL = """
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
    pdf_path TEXT,
    page_index INTEGER,
    effective_date TEXT NOT NULL,
    source_url TEXT NOT NULL,
    sha256 TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS chunk_dcs (
    chunk_id TEXT NOT NULL,
    diagnostic_code TEXT NOT NULL,
    PRIMARY KEY (chunk_id, diagnostic_code)
);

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


def init_corpus_db(db_conn: sqlite3.Connection) -> None:
    """Initialize the SQLite FTS5 corpus schema idempotently.

    Args:
        db_conn: Open SQLite connection to `vrt_knowledge.db`.
    """
    # Execute DDL statements and commit schema state.
    db_conn.executescript(SCHEMA_SQL)
    db_conn.commit()


def expand_layperson_synonyms(query: str) -> str:
    """Expand plain-English veteran phrases with exact VA terms and DCs.

    Args:
        query: Raw user search string.

    Returns:
        Query string appended with deterministic VA terms/DCs when matched.
    """
    lowered = query.lower()
    additions: List[str] = []
    for phrase, expansion in LAYPERSON_SYNONYMS:
        if phrase in lowered:
            additions.append(expansion)
    if not additions:
        return query
    return f"{query} {' '.join(additions)}"


def sanitize_fts5_query(raw: str) -> str:
    """Convert raw user text into a safe, quoted OR-joined FTS5 query.

    Args:
        raw: Expanded query string potentially containing punctuation or operators.

    Returns:
        Safe FTS5 MATCH expression (or empty string if no valid tokens exist).
    """
    # Extract alphanumeric tokens preserving '.' and '-' for CFR/M21-1 citations.
    raw_tokens = re.findall(r"[A-Za-z0-9.\-]+", raw)
    cleaned: List[str] = []
    seen = set()
    for tok in raw_tokens:
        t = tok.strip(".-")
        if not t:
            continue
        low = t.lower()
        if low in STOPWORDS or low in seen:
            continue
        seen.add(low)
        # Double-quote every token so FTS5 never treats AND/OR/NOT or '.' as syntax.
        cleaned.append(f'"{t}"')
    return " OR ".join(cleaned)


def upsert_chunk_with_dcs(
    db_conn: sqlite3.Connection,
    chunk: CorpusChunk,
    diagnostic_codes: List[str],
) -> None:
    """Insert or update a corpus chunk and its 1-to-many Diagnostic Code links.

    Args:
        db_conn: Open SQLite connection.
        chunk: Populated CorpusChunk dataclass.
        diagnostic_codes: List of 4-digit DC strings associated with this chunk.
    """
    # Delete prior row if chunk_id exists so FTS5 triggers stay synchronized cleanly.
    db_conn.execute("DELETE FROM chunk_dcs WHERE chunk_id = ?", (chunk.chunk_id,))
    db_conn.execute("DELETE FROM chunks WHERE chunk_id = ?", (chunk.chunk_id,))
    db_conn.execute(
        """
        INSERT INTO chunks (
            chunk_id, doc_type, cfr_ref, title, content,
            pdf_path, page_index, effective_date, source_url, sha256
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            chunk.chunk_id,
            chunk.doc_type,
            chunk.cfr_ref,
            chunk.title,
            chunk.content,
            chunk.pdf_path,
            chunk.page_index,
            chunk.effective_date,
            chunk.source_url,
            chunk.sha256,
        ),
    )
    for dc in sorted({d.strip() for d in diagnostic_codes if d.strip()}):
        db_conn.execute(
            "INSERT OR IGNORE INTO chunk_dcs (chunk_id, diagnostic_code) VALUES (?, ?)",
            (chunk.chunk_id, dc),
        )


def search_corpus(
    query: str,
    db_conn: sqlite3.Connection,
    filter_dc: Optional[str] = None,
    top_k: int = 6,
) -> List[CorpusChunk]:
    """Search the local VA corpus using layperson expansion, DC boost, and BM25 FTS5.

    Args:
        query: Plain-English question, condition name, or Diagnostic Code.
        db_conn: Open SQLite connection to `vrt_knowledge.db`.
        filter_dc: Optional explicit 4-digit Diagnostic Code filter.
        top_k: Maximum number of chunks to return (default: 6).

    Returns:
        Ordered list of matching CorpusChunk records (empty list if none match).
    """
    expanded = expand_layperson_synonyms(query)
    exact_dcs = re.findall(r"\b\d{4}\b", expanded)
    if filter_dc and filter_dc not in exact_dcs:
        exact_dcs.insert(0, filter_dc)

    scores: Dict[str, float] = {}
    rows_by_id: Dict[str, CorpusChunk] = {}

    # Step 1: Deterministic exact Diagnostic Code match boost via `chunk_dcs`.
    if exact_dcs:
        placeholders = ",".join("?" for _ in exact_dcs)
        cur = db_conn.execute(
            f"""
            SELECT c.chunk_id, c.doc_type, c.cfr_ref, c.title, c.content,
                   c.pdf_path, c.page_index, c.effective_date, c.source_url, c.sha256
            FROM chunks c
            JOIN chunk_dcs d ON c.chunk_id = d.chunk_id
            WHERE d.diagnostic_code IN ({placeholders})
            """,
            tuple(exact_dcs),
        )
        for row in cur.fetchall():
            rec = CorpusChunk(*row)
            rows_by_id[rec.chunk_id] = rec
            scores[rec.chunk_id] = scores.get(rec.chunk_id, 0.0) + 100.0

    # Step 2: Weighted FTS5 BM25 lexical search (cfr_ref=5.0, title=3.0, content=1.0).
    fts_expr = sanitize_fts5_query(expanded)
    if fts_expr:
        cur = db_conn.execute(
            """
            SELECT c.chunk_id, c.doc_type, c.cfr_ref, c.title, c.content,
                   c.pdf_path, c.page_index, c.effective_date, c.source_url, c.sha256,
                   bm25(chunks_fts, 0.0, 5.0, 3.0, 1.0) AS bm25_score
            FROM chunks_fts
            JOIN chunks c ON chunks_fts.rowid = c.rowid
            WHERE chunks_fts MATCH ?
            ORDER BY bm25_score
            LIMIT 25
            """,
            (fts_expr,),
        )
        for rank_idx, row in enumerate(cur.fetchall()):
            rec = CorpusChunk(*row[:10])
            rows_by_id[rec.chunk_id] = rec
            # Combine exact DC boost with Reciprocal Rank Fusion over BM25 rank.
            scores[rec.chunk_id] = scores.get(rec.chunk_id, 0.0) + (1.0 / (60 + rank_idx + 1))

    # Sort descending by fused score and return top_k chunks.
    ranked_ids = sorted(scores.keys(), key=lambda cid: scores[cid], reverse=True)[:top_k]
    return [rows_by_id[cid] for cid in ranked_ids]
