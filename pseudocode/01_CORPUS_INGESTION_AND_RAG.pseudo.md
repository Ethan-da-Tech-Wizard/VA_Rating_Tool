# Pseudocode 01 — Corpus Ingestion & FTS5-First Hybrid RAG

```text
MODULE vrt.ingest & vrt.rag

// ============================================================================
// SCHEMA (SQLite 3.41+ — FTS5-first; zero macOS extension-load risk)
// ============================================================================
SQL_SCHEMA:
    CREATE TABLE corpus_meta (
        key TEXT PRIMARY KEY, value TEXT NOT NULL
    );  // Tracks ecfr_issue_date, sha256, built_at

    CREATE TABLE chunks (
        rowid INTEGER PRIMARY KEY AUTOINCREMENT,
        chunk_id TEXT UNIQUE NOT NULL,        // Deterministic: "{doc_type}:{section}:{anchor}"
        doc_type TEXT NOT NULL,               // "vasrd" | "part3" | "pact_act" | "dbq" | "m21_1" | "bva"
        cfr_ref TEXT NOT NULL,
        title TEXT NOT NULL,
        content TEXT NOT NULL,
        pdf_path TEXT,                        // Relative path under resources/va_pdfs/ (for DBQ PNG viewer)
        page_index INTEGER,                   // 0-based page index in PDF (for pypdfium2 highlight)
        effective_date TEXT NOT NULL,
        source_url TEXT NOT NULL,
        sha256 TEXT NOT NULL
    );

    // 1-to-many Diagnostic Code mapping (handles shared tables like 4.130 & DBQs)
    CREATE TABLE chunk_dcs (
        chunk_id TEXT NOT NULL,
        diagnostic_code TEXT NOT NULL,
        PRIMARY KEY (chunk_id, diagnostic_code)
    );

    // External-content FTS5 with tokenchars '.-' so "4.71a" and "M21-1" do not crash
    CREATE VIRTUAL TABLE chunks_fts USING fts5(
        chunk_id UNINDEXED, cfr_ref, title, content,
        content='chunks', content_rowid='rowid',
        tokenize="porter unicode61 tokenchars '.-'"
    );
    // Triggers keep chunks_fts synced on INSERT / UPDATE / DELETE (no duplicate rows)

// ============================================================================
// eCFR INGESTION (Explicit issue date — /full/current/ returns HTTP 404)
// ============================================================================
FUNCTION ingest_ecfr_part(part_num: int, db: SQLiteConn):
    // Use httpx/requests with certifi (macOS urllib fails SSL on va.gov/ecfr)
    titles = http_get_json("https://www.ecfr.gov/api/versioner/v1/titles.json")
    issue_date = find_title(titles, 38)["latest_issue_date"]
    url = f"https://www.ecfr.gov/api/versioner/v1/full/{issue_date}/title-38.xml?part={part_num}"
    xml_bytes = http_get(url, headers={"Accept-Encoding": "gzip, deflate"}, timeout=60)
    root = xml_parse(xml_bytes)

    FOR div8 IN root.findall(".//DIV8[@TYPE='SECTION']"):
        sec_num = div8.attrib["N"]              // e.g. "4.71a", "4.101-4.103"
        // Parse <DIV class="gpotbl_div"><TABLE class="gpo_table"> and <FP-2> DC lists
        // Preserve <TFOOT> footnotes (e.g. DC 7522 <sup>1</sup> SMC-K triggers) and skip 4.25 numeric grid noise
        // Link all extracted DCs (e.g. 9201..9440 for 4.130) into chunk_dcs
        upsert_chunk_with_dcs(db, chunk, dc_list)

FUNCTION ingest_static_snapshots(db: SQLiteConn):
    // 1. resources/pact_act_presumptives.json (38 U.S.C. § 1116 / va.gov: Hypertension, MGUS, Thailand, etc.)
    //    CRITICAL: Live ecfr.gov § 3.309(e) XML does not yet reflect all PACT Act expansions!
    // 2. resources/section_4_85_hearing_tables.json (ecfr.gov § 4.85 Tables VI/VIa/VII are blocked GIFs)
    // 3. resources/m21_1_excerpts.json (KnowVA M21-1 is an AngularJS SPA, not static HTML)

// ============================================================================
// PUBLIC VA DBQs & CURATED M21-1 / RESTRICTED FALLBACKS
// ============================================================================
FUNCTION ingest_public_dbqs(db: SQLiteConn):
    // Canonical working URL (NOT dbq_public_forms.asp which returns 404)
    index_url = "https://www.benefits.va.gov/compensation/dbq_publicdbqs.asp"
    // Extract AcroForm text + widget labels via pypdfium2 + pdfplumber
    // Explicit fallback for restricted DBQs not on dbq_publicdbqs.asp:
    //   - Initial PTSD (21-0960P-3) -> map to PTSD_Review.pdf + 38 CFR § 4.130 / § 3.304(f)
    //   - Hearing Loss & Tinnitus (21-0960N-1) -> map to 38 CFR §§ 4.85-4.87 (DC 6100, 6260)
    //   - General Medical -> map to 38 CFR Part 4 body-system sections
    //   - KnowVA M21-1 (eGain JS SPA) -> load from curated local snapshot JSON, not HTML scraper

// ============================================================================
// FTS5 + SYNONYM + DC SEARCH (Zero unquoted syntax errors)
// ============================================================================
FUNCTION sanitize_fts5_query(raw: str) -> str:
    tokens = [t.strip() for t in regex_findall(r"[A-Za-z0-9.-]+", raw) if t.strip()]
    RETURN " OR ".join(f'"{t}"' for t in tokens)

FUNCTION search_corpus(query: str, db: SQLiteConn, filter_dc: Optional[str] = None, top_k: int = 6) -> List[CorpusChunk]:
    expanded = expand_layperson_synonyms(query)   // "ringing in ears" -> + "tinnitus 6260"
    exact_dcs = regex_findall(r"\b\d{4}\b", expanded)
    fts_q = sanitize_fts5_query(expanded)
    // Weight cfr_ref (5.0), title (3.0), content (1.0) via bm25(chunks_fts, 0.0, 5.0, 3.0, 1.0)
    // Boost exact chunk_dcs matches to top; return [] cleanly if no matches
```
