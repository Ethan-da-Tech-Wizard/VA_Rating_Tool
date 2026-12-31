# 06. Data & Hybrid RAG Architecture — VA Rating Tool (`VRT`)

**Document ID:** `VRT-RAG-006`  
**Status:** Draft for Review (Pre-Implementation)

---

## 1. Corpus Sources & Ingestion Pipeline

| Source | Endpoint / Format | Update Cadence | Chunking Strategy |
|---|---|---|---|
| **38 CFR Part 4 (VASRD)** | `https://www.ecfr.gov/api/versioner/v1/full/{date}/title-38.xml?part=4` (requires `Accept-Encoding: gzip` + `certifi` SSL) | Bundled snapshot + optional 1-click refresh | Parse `<DIV8>`/`<TABLE>`/`<TFOOT>`; **attach parent section's General Rating Formula** (e.g., `§ 4.130` Mental Disorders `9201`–`9440`, `§ 4.71a` Spine `5235`–`5243`) and `<TFOOT>` **SMC-K** footnotes (`DC 7522`) to every DC chunk. Exclude `§ 4.25` numeric grid noise. |
| **38 CFR Part 3 & PACT Act (`38 U.S.C. § 1116`)** | `ecfr.gov` `?part=3` + **curated static `pact_act_presumptives.json`** (from `va.gov` / `38 U.S.C. § 1116`) | Bundled + refreshable | **CRITICAL:** Live `ecfr.gov` `§ 3.309(e)` XML still omits PACT Act Hypertension, MGUS, and Thailand/Laos/Cambodia/Guam/Blue Water expansions. Bundling `pact_act_presumptives.json` ensures accurate presumptive citations. |
| **§ 4.85 Hearing Tables** | Curated static `section_4_85_hearing_tables.json` | Bundled | Live `ecfr.gov` XML renders `§ 4.85` Tables VI/VIa/VII as blocked `<img src="/graphics/*.gif">` behind reCAPTCHA; static JSON preserves exact text. |
| **Public VA DBQs** | `https://www.benefits.va.gov/compensation/dbq_publicdbqs.asp` (68 condition PDFs; 3 non-DBQ docs excluded) | Bundled top-25 + expandable | Parsed via `pypdfium2` + `pdfplumber` into **Section-level chunks** storing relative `pdf_path` and `page_index`. *(Note: Tinnitus/Hearing, Initial PTSD, TBI, and Medical Opinion DBQs are VA-internal only and not published publicly.)* |
| **M21-1 Adjudication Manual** | Curated static `m21_1_excerpts.json` (from `knowva.ebenefits.va.gov`) | Curated verified excerpts | KnowVA is an AngularJS SPA (`ng-view`) behind WAF cookies and cannot be scraped via `urllib`; verified excerpts (`IV.i.3.A/C`, `V.ii.1`) are bundled statically. |
| **BVA Decisions (Examples)** | `https://search.usa.gov/search?affiliate=bvadecisions` | Optional educational examples | PII-redacted public rulings tagged by `DC` and legal principle (*DeLuca*, *Sharp*, secondary nexus). |

---

## 2. SQLite Hybrid Schema (`vrt_knowledge.db`)

Single portable SQLite 3.41+ database containing:
1. **`chunks` (Relational Metadata Table):**
   - `chunk_id` (TEXT PK, deterministic SHA-256 prefix)
   - `doc_type` (`vasrd` | `cfr_part3` | `pact_act` | `dbq` | `m21_1` | `bva`)
   - `cfr_ref` (e.g. `38 CFR § 4.71a DC 5260`)
   - `diagnostic_code` (e.g. `5260`, nullable)
   - `body_system` (e.g. `musculoskeletal`, `mental_disorders`)
   - `title` (plain-English + official title)
   - `plain_alias` (mandatory lay-language synonym string, e.g. `"ringing buzzing ears tinnitus"` -> `DC 6260`, `"knees buckle give way"` -> `DC 5257`, `"high blood pressure"` -> `DC 7101`)
   - `pdf_path` (relative path under `resources/va_pdfs/`, nullable)
   - `page_index` (0-based integer page number in PDF, nullable)
   - `content` (exact authoritative text + parent rating table + `<TFOOT>` footnotes)
   - `source_url`, `effective_date`, `sha256`
2. **`chunks_fts` (SQLite FTS5 Virtual Table):**
   - Indexed on `title`, `plain_alias`, `diagnostic_code`, `cfr_ref`, `content` with `porter unicode61` tokenizer.
   - **Mandatory Query Expansion:** Strip stopwords and expand lay terms (`"ringing"`, `"buckle"`, `"high blood pressure"`, `"agent orange"`) using a deterministic synonym map + `OR` matching, because those lay terms appear **0 times** in raw 38 CFR Part 4 XML.
3. **`chunks_vec` (`sqlite-vec` `vec0` Virtual Table — Optional Reranker):**
   - `embedding FLOAT[384]` generated via `fastembed` (`BAAI/bge-small-en-v1.5`, MIT) when enabled; gracefully falls back to `FTS5 + exact DC + plain_alias` when omitted in minimal installs.

---

## 3. Hybrid Retrieval & Reciprocal Rank Fusion (RRF)

1. **Direct Exact Match Fast-Path:** If the query contains a 4-digit DC (e.g., `5260`, `9411`, `6260`) or CFR section (`4.26`), boost exact metadata matches to the top.
2. **Dual Retrieval:**
   - Top-20 lexical candidates from `chunks_fts` (BM25).
   - Top-20 semantic candidates from `chunks_vec` (cosine distance).
3. **RRF Merge (`k = 60`):**
   - `rrf_score(doc) = 1/(60 + rank_bm25) + 1/(60 + rank_vec) + exact_dc_bonus`
4. **Return Top-6 Chunks** with full `chunk_id`, `cfr_ref`, and verbatim text to either:
   - The **Offline Deterministic Viewer**, or
   - The **Citation-Locked Gemini Coach** (which must cite only from these 6 `chunk_id`s).
