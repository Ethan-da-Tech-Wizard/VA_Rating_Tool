# Pseudocode 01: Corpus Ingestion & Local Hybrid RAG Engine

```text
PROGRAM: VRT_Corpus_And_Hybrid_RAG
PURPOSE: Ingest 38 CFR Part 4 (eCFR XML), Part 3 presumptives, and Public VA DBQ PDFs
         into a single-file SQLite FTS5 + sqlite-vec hybrid retrieval database.

CONSTANTS:
    ECFR_TITLES_URL = "https://www.ecfr.gov/api/versioner/v1/titles.json"
    ECFR_XML_URL    = "https://www.ecfr.gov/api/versioner/v1/full/{date}/title-38.xml"
    EMBED_MODEL     = "BAAI/bge-small-en-v1.5"   # MIT, 384-dim ONNX via fastembed
    RRF_K           = 60

FUNCTION ingest_ecfr_title38(db_conn, offline_xml_path=None):
    1. IF offline_xml_path is provided:
           xml_bytes = read_bytes(offline_xml_path)
       ELSE:
           titles = http_get_json(ECFR_TITLES_URL)
           latest_date = extract_title38_latest_issue_date(titles)
           xml_bytes = http_get_gzip(ECFR_XML_URL.format(date=latest_date))
    2. Parse XML safely (defusedxml / stdlib ElementTree without external entity expansion).
    3. Extract:
       - Part 3 sections: § 3.307, § 3.309(e), § 3.310
       - Part 4 Subpart A policies: §§ 4.1 through 4.31
       - Part 4 Subpart B Diagnostic Codes: every DC block (4-digit code + rating schedule table)
    4. FOR each extracted regulatory unit:
       - Build plain_alias string from curated layman synonym map
         (e.g., DC 6260 -> "tinnitus ringing buzzing ears"; DC 5260 -> "knee pain bend flexion").
       - Compute deterministic chunk_id = sha256(cfr_ref + "::" + content)[:16].
       - INSERT OR REPLACE into `chunks` and `chunks_fts`.
    5. Batch-compute 384-dim embeddings via fastembed(EMBED_MODEL) for all new/changed chunks:
       - INSERT into `chunks_vec` (`vec0` virtual table).
    6. COMMIT transaction.
END FUNCTION

FUNCTION ingest_dbq_pdf(db_conn, pdf_path, dc_list, dbq_title):
    1. Open pdf_path with pypdfium2 + pdfplumber (MIT/BSD; zero AGPL).
    2. Extract text and structured checkbox tables page by page.
    3. Split into logical DBQ sections ("Diagnosis", "History", "Flare-ups", "ROM", "Functional Impact").
    4. FOR each section:
       - Compute deterministic chunk_id, store in `chunks`, `chunks_fts`, `chunks_vec`.
END FUNCTION

FUNCTION hybrid_search(db_conn, user_query, top_k=6, filter_dc=None):
    1. Normalize user_query; detect any 4-digit Diagnostic Code regex `\b\d{4}\b` or CFR ref.
    2. Exact DC Fast-Path:
       - IF dc detected or filter_dc set:
           exact_rows = SELECT * FROM chunks WHERE diagnostic_code = dc LIMIT 5
    3. Lexical Search (BM25):
       - fts_rows = SELECT chunk_id, bm25(chunks_fts) AS rank FROM chunks_fts
                    WHERE chunks_fts MATCH escape_fts(user_query) ORDER BY rank LIMIT 20
    4. Semantic Search (Vector KNN):
       - q_vec = fastembed_embed(user_query)
       - vec_rows = SELECT chunk_id, distance FROM chunks_vec
                    WHERE embedding MATCH q_vec AND k = 20 ORDER BY distance
                    # (Fallback for SQLite < 3.41: ORDER BY vec_distance_cosine(embedding, q_vec) LIMIT 20)
    5. Reciprocal Rank Fusion (RRF):
       - scores = defaultdict(float)
       - FOR rank, row IN enumerate(fts_rows): scores[row.chunk_id] += 1.0 / (RRF_K + rank + 1)
       - FOR rank, row IN enumerate(vec_rows): scores[row.chunk_id] += 1.0 / (RRF_K + rank + 1)
       - FOR row IN exact_rows:               scores[row.chunk_id] += 0.50  # Deterministic exact boost
    6. Sort chunk_ids by descending score; fetch full rows for top_k.
    7. RETURN list of ChunkRecord(chunk_id, doc_type, cfr_ref, diagnostic_code, title, content, source_url).
END FUNCTION
```
