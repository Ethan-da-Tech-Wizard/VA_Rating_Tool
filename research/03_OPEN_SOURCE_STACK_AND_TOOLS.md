# Verified Open-Source Stack & Existing VA Repositories

> Researched & verified for `VA_Rating_Tool` (VRT) on 2026-12-31.

## 1. Existing VA & Veterans-Claims Open-Source Repositories
- **Official VA:**
  - `department-of-veterans-affairs/vets-api` & `vets-website` (U.S. Gov Public Domain 17 U.S.C. § 105 + MIT/Apache-2.0 deps) — reference for VA.gov form schemas & claim structures.
  - `GSA-TTS/va-claims-mcp-server-DEMO` — Python (`fastmcp`, `httpx`) reference for VA Lighthouse Benefits Claims API.
- **Community VA Tools & Datasets:**
  - `spirittechie/va_vault_audit` (MIT) — Python toolkit for VA medical dump OCR, `pdf_splitter.py`, `notes_parser.py`, timeline generation.
  - `LLTLab/VetClaims` & `LLTLab/VetClaims-JSON` (Hofstra LLT Lab) — BVA decision datasets in JSON with sentence-level rhetorical role labels.
  - `TJ-Neary/VA-Assistant` (no explicit license — reference only) — local hybrid vector search + 38 CFR Part 4 validation pattern.
  - `LLM-Frameworks/VA-Claim-Scout` — VSO/rater/attorney perspective prompts for evidence gap & secondary/presumptive mapping.
  - `csimser/va-claim-prep-kit` (no explicit license — reference only) — local PII redaction + C&P prep utilities.

## 2. Recommended Lightweight Local RAG + GUI Stack (All Permissive / GPL-3.0 Compatible)
| Layer | Chosen Open-Source Tool | License | Why |
|---|---|---|---|
| **Desktop GUI** | `NiceGUI` + `pywebview` (`ui.run(native=True)`) | MIT + BSD-3-Clause | Pure Python, native OS window (no browser-tab confusion, no Electron bloat), easy WCAG AAA high-contrast wizard, bundles to 1-click `.app`/`.exe`. |
| **Hybrid Vector + Lexical DB** | `lancedb` (or `sqlite-vec` + SQLite FTS5 + `bm25s`) | Apache-2.0 / MIT | Zero-server embedded on-disk hybrid search (semantic + exact 38 CFR diagnostic code BM25). |
| **PDF / DBQ Parsing** | `pdfplumber` + `pypdfium2` | MIT + Apache-2.0/BSD-3 | `pdfplumber` extracts DBQ tables/checkboxes; `pypdfium2` handles fast bulk text extraction without 6 GB PyTorch bloat. |
| **Cloud LLM (Optional)** | `google-genai` (`googleapis/python-genai`) | Apache-2.0 | Unified official Gemini SDK. **Must** pair with local PII redaction on free tier (free tier allows Google review/training; no context caching on free tier). |
| **Offline LLM Fallback** | `ollama` + `ollama-python` | MIT | 100% on-device inference (`localhost:11434`) with zero cloud calls for sensitive medical discussions. |
