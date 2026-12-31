# 06. Data & Hybrid RAG Architecture — VA Rating Tool (`VRT`)

**Document ID:** `VRT-RAG-006`  
**Status:** Draft for Review (Pre-Implementation)

---

## 1. Corpus Sources & Ingestion Pipeline

| Source | Endpoint / Format | Update Cadence | Chunking Strategy |
|---|---|---|---|
| **38 CFR Part 4 (VASRD)** | `https://www.ecfr.gov/api/versioner/v1/full/{date}/title-38.xml` + `structure/{date}/title-38.json` | Bundled snapshot + optional 1-click refresh | 1 chunk per **Diagnostic Code (`DC XXXX`)** + 1 chunk per Subpart A policy section (`§§ 4.1–4.31`). Never split a rating percentage table across chunks. |
| **38 CFR Part 3 (Presumptives)** | `ecfr.gov` Title 38 XML (`§§ 3.307, 3.309, 3.310`) | Bundled + refreshable | 1 chunk per regulatory paragraph/condition list (e.g., `§ 3.309(e)` herbicide presumptives). |
| **Public VA DBQs** | `https://www.benefits.va.gov/compensation/dbq_publicdbqs.asp` (PDFs) | Bundled top-25 + expandable | Parsed via `pypdfium2` + `pdfplumber` into **Section-level chunks** (e.g., *Diagnosis*, *Flare-Ups*, *ROM*, *Functional Impact*). |
| **M21-1 Adjudication Manual** | `https://www.knowva.ebenefits.va.gov/` (curated excerpts) | Curated verified excerpts | 1 chunk per M21-1 topic block (e.g., `V.ii.3.C` *DeLuca* / painful motion, private DBQ sufficiency). |
| **BVA Decisions (Examples)** | `https://search.usa.gov/search?affiliate=bvadecisions` | Optional educational examples | PII-redacted public rulings tagged by `DC` and legal principle (*DeLuca*, *Sharp*, secondary nexus). |

---

## 2. SQLite Hybrid Schema (`vrt_knowledge.db`)

Single portable SQLite 3.41+ database containing:
1. **`chunks` (Relational Metadata Table):**
   - `chunk_id` (TEXT PK, deterministic SHA-256 prefix)
   - `doc_type` (`vasrd` | `cfr_part3` | `dbq` | `m21_1` | `bva`)
   - `cfr_ref` (e.g. `38 CFR § 4.71a DC 5260`)
   - `diagnostic_code` (e.g. `5260`, nullable)
   - `body_system` (e.g. `musculoskeletal`, `mental_disorders`)
   - `title` (plain-English + official title)
   - `plain_alias` (e.g. `"knee pain, arthritis, limited bending"` for non-jargon search!)
   - `content` (exact authoritative text)
   - `source_url`, `effective_date`, `sha256`
2. **`chunks_fts` (SQLite FTS5 Virtual Table):**
   - Indexed on `title`, `plain_alias`, `diagnostic_code`, `cfr_ref`, `content` with `porter unicode61` tokenizer for fast BM25 keyword & synonym matching.
3. **`chunks_vec` (`sqlite-vec` `vec0` Virtual Table):**
   - `embedding FLOAT[384]` generated offline via `fastembed` (`BAAI/bge-small-en-v1.5`, MIT, quantized ONNX).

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
