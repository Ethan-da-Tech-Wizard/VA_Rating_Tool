# 09. Open-Source Tooling & License Audit — VA Rating Tool (`VRT`)

**Document ID:** `VRT-OSS-009`  
**Project License:** **`GPL-3.0-or-later`** (GNU General Public License v3.0 or later — see `LICENSE`). Copyleft ensures VRT and any redistributed modifications must remain open source with full source code available, preventing proprietary lockup.  
**Dependency License Policy:** Permissive & GPL-3.0-compatible only (**MIT, Apache-2.0, BSD-2/3-Clause, ISC, GPL-3.0, LGPL-3.0**). **Strictly excluded:** AGPL-3.0, GPL-2.0-only, SSPL, and unlicensed/proprietary code.

---

## 1. Approved Production Stack

| Layer | Package / Tool | License | Role in VRT |
|---|---|---|---|
| **Backend API** | `fastapi` + `uvicorn` + `pydantic` | MIT / BSD-3-Clause | Loopback (`127.0.0.1`) server + strict schema validation. |
| **Local Hybrid RAG** | `sqlite3` (FTS5) + `sqlite-vec` (`0.1.x`) | Public Domain / MIT+Apache-2.0 | Single-file BM25 + exact vector KNN + RRF retrieval. |
| **Offline Embeddings** | `fastembed` + `onnxruntime` (`BAAI/bge-small-en-v1.5`) | Apache-2.0 / MIT | Lightweight CPU embeddings without PyTorch (~1–2 GB saved). |
| **PDF Parsing & Doc Render** | `pypdfium2` + `pdfplumber` | BSD-3/Apache-2.0 / MIT | Extracts VA Public DBQ PDFs & renders cited pages to PNG with bounding-box highlights. |
| **Gemini LLM SDK** | `google-genai` | Apache-2.0 | Structured JSON outputs (`responseSchema`) + Paid-tier caching. |
| **Offline Voice STT** | `pywhispercpp` / `whisper.cpp` (or `faster-whisper`) | MIT | 100% local offline speech-to-text for senior accessibility. |
| **Offline Voice TTS** | `piper-tts` (`OHF-Voice/piper1-gpl`) | GPL-3.0-or-later | 100% offline CPU neural TTS (~63 MB `medium` voice) served as WAV to `<audio>`. |
| **Reference Patterns** | `deffenda/cfr-free` (`ecfr`→SQLite FTS5), `LLTLab/VetClaims-JSON`, `bhaden94/va-calculator` | MIT | Reference patterns for eCFR parsing, VA schemas, and calculator UI. |

---

## 2. Explicitly Rejected / Excluded Tools (Do Not Use)

| Tool / Repo | Reason Excluded |
|---|---|
| **`PyMuPDF` (`pymupdf`)** | **AGPL-3.0** license (excluded; replaced by `pypdfium2` + `pdfplumber`). |
| **`sqliteai/sqlite-vector`** | Source-available / restricted license (do not confuse with `asg017/sqlite-vec` MIT/Apache-2.0). |
| **`AlbertL7/VA-Disability-Calculator`** & **`ben--wood/veteran-rating-calculator`** | **No LICENSE file** (All Rights Reserved — never copy code). |
| **Browser `Web Speech API`** | Chrome/Edge stream microphone audio to cloud servers and fail offline (replaced by local `pywhispercpp`). |
