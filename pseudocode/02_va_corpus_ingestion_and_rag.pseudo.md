# Pseudocode 02 — VA Corpus Ingestion & Hybrid RAG (`sqlite-vec` + `FTS5` + RRF)

```text
MODULE vrt.ingest & vrt.rag

DATA STRUCTURES:
    CorpusChunk:
        chunk_id: str             // e.g. "38cfr-4.71a-DC5260"
        source_type: enum("38cfr_part4", "38cfr_part3", "pact_act", "m21_1", "dbq", "bva")
        citation_label: str       // e.g. "38 CFR § 4.71a, DC 5260"
        diagnostic_code: Optional[str]
        effective_date: str       // YYYY-MM-DD
        source_url: str
        text: str
        sha256: str

// ============================================================================
// PART A: OFFLINE / BUILD-TIME CORPUS INGESTION
// ============================================================================
FUNCTION ingest_ecfr_part(part_num: int, db: SQLiteConn):
    url = f"https://www.ecfr.gov/api/versioner/v1/full/current/title-38.xml?part={part_num}"
    xml_bytes = http_get(url, headers={"Accept-Encoding": "gzip, deflate"}, timeout=60)
    root = xml_parse(xml_bytes)

    // Structure-aware chunking: keep each Diagnostic Code & rating table intact
    FOR section IN root.findall(".//DIV8[@TYPE='SECTION']"):
        sec_num = section.attrib["N"]          // e.g. "4.71a"
        sec_title = extract_heading(section)
        blocks = split_by_diagnostic_code_or_subsection(section)
        FOR block IN blocks:
            chunk = CorpusChunk(
                chunk_id=f"38cfr-{sec_num}-{block.dc or block.idx}",
                source_type=f"38cfr_part{part_num}",
                citation_label=format_cfr_citation(sec_num, block.dc),
                diagnostic_code=block.dc,
                effective_date=today_iso(),
                source_url=f"https://www.ecfr.gov/current/title-38/section-{sec_num}",
                text=clean_xml_text(block),
                sha256=sha256_hex(block.text)
            )
            upsert_chunk_with_embedding(db, chunk)

FUNCTION ingest_public_dbq_pdf(pdf_path: Path, db: SQLiteConn):
    // Use pdfplumber for structured tables/checkboxes + pypdfium2 fallback
    tables_and_text = pdfplumber_extract_sections(pdf_path)
    IF empty(tables_and_text):
        tables_and_text = pypdfium2_extract_text(pdf_path)
    FOR section IN chunk_dbq_by_exam_section(tables_and_text):
        upsert_chunk_with_embedding(db, section)

// ============================================================================
// PART B: HYBRID RETRIEVAL + RECIPROCAL RANK FUSION (RRF)
// ============================================================================
FUNCTION hybrid_search(query: str, db: SQLiteConn, top_k: int = 6) -> list[CorpusChunk]:
    // 1. Lexical Search (SQLite FTS5) — excels at exact DCs ("6260") & CFR refs
    fts_query = sanitize_fts5_query(query)
    lexical_hits = db.execute(
        "SELECT chunk_id, bm25(chunks_fts) AS rank "
        "FROM chunks_fts WHERE chunks_fts MATCH ? ORDER BY rank LIMIT 20",
        [fts_query]
    )

    // 2. Semantic Vector Search (sqlite-vec) — excels at layperson descriptions
    query_vec = local_embedder.embed(query)    // BAAI/bge-small-en-v1.5 (CPU)
    vector_hits = db.execute(
        "SELECT chunk_id, distance FROM chunks_vec "
        "WHERE embedding MATCH ? AND k = 20 ORDER BY distance",
        [query_vec]
    )

    // 3. Reciprocal Rank Fusion (RRF, k=60)
    rrf_scores = defaultdict(float)
    FOR rank_idx, row IN enumerate(lexical_hits, start=1):
        rrf_scores[row.chunk_id] += 1.0 / (60 + rank_idx)
    FOR rank_idx, row IN enumerate(vector_hits, start=1):
        rrf_scores[row.chunk_id] += 1.0 / (60 + rank_idx)

    top_ids = sorted(rrf_scores.keys(), key=lambda cid: rrf_scores[cid], reverse=True)[:top_k]
    RETURN db.fetch_chunks_by_ids(top_ids)
```
