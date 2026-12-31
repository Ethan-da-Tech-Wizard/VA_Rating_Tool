# 07 — Open-Source Stack & Reusable Tools: VA_Rating_Tool (VRT)

**Project:** `VA_Rating_Tool` (`VRT`)  
**Last Updated:** 2026-12-31  

---

## 1. Philosophy: Reuse Proven Open-Source First
We do **not** build a PDF parser, vector engine, or browser shell from scratch. Every dependency below is verified, actively maintained, and license-compatible with **GPL-3.0-or-later**.

## 2. Selected Stack & Licenses

| Component | Package / Project | License | Role in VRT |
|---|---|---|---|
| **Desktop GUI** | `nicegui` + `pywebview` (`ui.run(native=True)`) | MIT + BSD-3-Clause | Native OS desktop window in pure Python; zero browser-tab confusion, zero Electron bloat, simple PyInstaller bundling. |
| **Vector + Lexical Hybrid DB** | `sqlite-vec` + SQLite `FTS5` (+ optional `bm25s`) | MIT / Apache-2.0 | Single-file portable `vrt_corpus.db` with exact Diagnostic Code lexical search + semantic vector search merged via RRF. |
| **Local Embeddings** | `fastembed` (or `sentence-transformers` ONNX) | Apache-2.0 | Fast, CPU-only local embeddings (`BAAI/bge-small-en-v1.5`, ~67 MB) — no PyTorch GPU required. |
| **PDF / DBQ Parser** | `pdfplumber` + `pypdfium2` | MIT + Apache-2.0/BSD-3 | `pdfplumber` extracts structured VA DBQ tables/checkboxes; `pypdfium2` handles fast bulk text extraction. |
| **Cloud LLM (Optional)** | `google-genai` (`googleapis/python-genai`) | Apache-2.0 | Official Gemini API SDK (used **only** after local PII redaction). |
| **Offline LLM (Optional)** | `ollama` + `ollama-python` | MIT | 100% on-device local LLM inference (`localhost:11434`) for maximum privacy. |
| **PII Redaction** | Deterministic regex + `presidio-analyzer` (optional) | MIT | Zero-dependency core regex/checksum scrubber for SSN, C-File #, EDIPI, DOB, names, MRNs. |
| **Packaging** | `pyinstaller` | GPL-2.0+ (bootloader exception) | Bundles VRT into a 1-click `.app` (macOS), `.exe` (Windows), or AppImage (Linux). |

## 3. Existing VA Open-Source Projects Studied (Reference & Inspiration)
- `department-of-veterans-affairs/vets-api` & `vets-website` (Public Domain 17 U.S.C. § 105) — Official VA.gov claim & form schemas.
- `spirittechie/va_vault_audit` (MIT) — Python patterns for splitting/auditing VA medical PDFs and building timelines.
- `LLTLab/VetClaims-JSON` — Open BVA decision dataset with rhetorical role annotations (great for testing RAG retrieval quality).
- `GSA-TTS/va-claims-mcp-server-DEMO` — Reference for VA Lighthouse Benefits Claims API integration (future optional v2).
