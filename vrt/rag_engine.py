# ==============================================================================
# PROGRAM:       vrt/rag_engine.py - Safe FTS5 Search & Citation Verifier
# PROGRAMMER:    Magi 4 (antigravity)
# LAST MODIFIED: 2026-12-31
# PURPOSE:       Implements fast, offline-capable SQLite FTS5 lexical search
#                with layperson synonym expansion, safe query quoting (so dotted
#                refs like "4.71a" and hyphenated refs like "M21-1" never crash
#                FTS5), exact Diagnostic Code boosting via chunk_dcs, and
#                strict anti-hallucination citation verification.
# ==============================================================================
"""Offline FTS5 Hybrid Search & Anti-Hallucination Citation Gate."""

from __future__ import annotations

from dataclasses import dataclass
import re
import sqlite3
from typing import Dict, List, Optional

# Layperson symptom -> official VA Diagnostic Code / CFR term expansion
_LAYPERSON_SYNONYMS: Dict[str, str] = {
    "ringing": "tinnitus 6260",
    "ears": "tinnitus hearing 6260 6100",
    "knee": "knee 5260 5261",
    "back": "spine lumbar 5237 5242",
    "neck": "cervical spine 5237",
    "ptsd": "9411 mental 4.130",
    "stress": "ptsd anxiety 9411 4.130",
    "nightmares": "ptsd 9411 4.130",
    "diabetes": "diabetes 7913 3.309",
    "numbness": "neuropathy radiculopathy 8520",
    "tingling": "neuropathy radiculopathy 8520",
    "headache": "migraines 8100",
    "migraine": "migraines 8100",
    "sleep": "sleep apnea 6847",
    "snoring": "sleep apnea 6847",
    "heart": "ischemic heart 7005",
    "blood pressure": "hypertension 7101",
    "active duty": "BDD 3.303 3.304",
    "bdd": "separation 3.303",
    "reserve": "3.6 line of duty",
    "guard": "3.6 line of duty",
}

_TOKEN_RE = re.compile(r"[A-Za-z0-9.-]+")
_DC_RE = re.compile(r"\b(\d{4})\b")


@dataclass(frozen=True)
class SearchHit:
    """Single retrieved corpus chunk with ranking metadata."""

    chunk_id: str
    doc_type: str
    cfr_ref: str
    title: str
    content: str
    source_url: str
    score: float


def sanitize_fts5_query(raw_query: str) -> str:
    """Quotes every token for FTS5 MATCH so '.', '-', and '-' negation never crash.

    Args:
        raw_query: User search text (e.g., "38 CFR 4.71a M21-1 5260-5261").

    Returns:
        Safe FTS5 OR-joined quoted query string, or "" if no tokens exist.
    """
    tokens = []
    seen = set()
    for match in _TOKEN_RE.findall(raw_query):
        tok = match.strip(".-")
        if tok and tok.lower() not in seen:
            seen.add(tok.lower())
            # Double-quote each token so FTS5 treats '.' and '-' literally
            safe = tok.replace('"', '""')
            tokens.append(f'"{safe}"')
    return " OR ".join(tokens)


def expand_layperson_query(raw_query: str) -> str:
    """Appends official VA diagnostic terms for common plain-English symptoms.

    Args:
        raw_query: Plain-English user query.

    Returns:
        Expanded query string preserving original words plus VA keywords.
    """
    lowered = raw_query.lower()
    extras: List[str] = []
    for key, expansion in _LAYPERSON_SYNONYMS.items():
        if key in lowered:
            extras.append(expansion)
    if not extras:
        return raw_query
    return raw_query + " " + " ".join(extras)


def search_corpus(
    query: str,
    conn: sqlite3.Connection,
    *,
    filter_dc: Optional[str] = None,
    top_k: int = 6,
) -> List[SearchHit]:
    """Searches vrt_knowledge.db using exact DC lookup + weighted FTS5 BM25.

    Args:
        query: Plain-English or legal/DC query string.
        conn: Open SQLite connection to vrt_knowledge.db.
        filter_dc: Optional 4-digit Diagnostic Code filter.
        top_k: Maximum results to return.

    Returns:
        Ranked list of SearchHit objects (empty list if no matches).
    """
    expanded = expand_layperson_query(query)
    exact_dcs = set(_DC_RE.findall(expanded))
    if filter_dc:
        exact_dcs.add(filter_dc.strip())

    scores: Dict[str, float] = {}
    rows_by_id: Dict[str, sqlite3.Row] = {}

    # Step 1: Exact Diagnostic Code boost via 1-to-many chunk_dcs table
    if exact_dcs:
        placeholders = ",".join("?" for _ in exact_dcs)
        dc_rows = conn.execute(
            f"""
            SELECT c.chunk_id, c.doc_type, c.cfr_ref, c.title, c.content, c.source_url
            FROM chunks c
            JOIN chunk_dcs d ON c.chunk_id = d.chunk_id
            WHERE d.diagnostic_code IN ({placeholders})
            """,
            tuple(sorted(exact_dcs)),
        ).fetchall()
        for row in dc_rows:
            cid = row["chunk_id"]
            rows_by_id[cid] = row
            scores[cid] = scores.get(cid, 0.0) + 10.0

    # Step 2: Weighted FTS5 BM25 (cfr_ref=5.0, title=3.0, content=1.0)
    fts_q = sanitize_fts5_query(expanded)
    if fts_q:
        sql = """
            SELECT c.chunk_id, c.doc_type, c.cfr_ref, c.title, c.content, c.source_url,
                   bm25(chunks_fts, 0.0, 5.0, 3.0, 1.0) AS rank_score
            FROM chunks_fts
            JOIN chunks c ON chunks_fts.rowid = c.rowid
            WHERE chunks_fts MATCH ?
        """
        params: List[object] = [fts_q]
        if filter_dc:
            sql += " AND EXISTS (SELECT 1 FROM chunk_dcs d WHERE d.chunk_id = c.chunk_id AND d.diagnostic_code = ?)"
            params.append(filter_dc.strip())
        sql += " ORDER BY rank_score LIMIT ?"
        params.append(max(top_k * 3, 15))

        for idx, row in enumerate(conn.execute(sql, params).fetchall()):
            cid = row["chunk_id"]
            rows_by_id[cid] = row
            # RRF-style rank contribution combined with exact DC boost
            scores[cid] = scores.get(cid, 0.0) + (1.0 / (60.0 + idx + 1.0))

    ranked_ids = sorted(scores.keys(), key=lambda cid: scores[cid], reverse=True)[:top_k]
    return [
        SearchHit(
            chunk_id=rows_by_id[cid]["chunk_id"],
            doc_type=rows_by_id[cid]["doc_type"],
            cfr_ref=rows_by_id[cid]["cfr_ref"],
            title=rows_by_id[cid]["title"],
            content=rows_by_id[cid]["content"],
            source_url=rows_by_id[cid]["source_url"],
            score=round(scores[cid], 4),
        )
        for cid in ranked_ids
    ]


def verify_citations(
    cited_chunk_ids: List[str],
    paired_quotes: List[tuple[str, str]],
    retrieved_hits: List[SearchHit],
) -> bool:
    """Anti-hallucination gate: verifies non-empty IDs and >=20-char verbatim quotes.

    Args:
        cited_chunk_ids: Chunk IDs claimed by an LLM response.
        paired_quotes: List of (chunk_id, verbatim_quote) pairs.
        retrieved_hits: Actual SearchHit chunks returned by search_corpus().

    Returns:
        True only if every cited ID and quote (>=20 chars) matches retrieved chunks.
    """
    if not cited_chunk_ids or not paired_quotes:
        return False
    norm_map = {h.chunk_id: re.sub(r"\s+", " ", h.content).lower() for h in retrieved_hits}
    if any(cid not in norm_map for cid in cited_chunk_ids):
        return False
    for cid, quote in paired_quotes:
        clean_q = re.sub(r"\s+", " ", quote).strip().lower()
        if cid not in norm_map or len(clean_q) < 20 or clean_q not in norm_map[cid]:
            return False
    return True
