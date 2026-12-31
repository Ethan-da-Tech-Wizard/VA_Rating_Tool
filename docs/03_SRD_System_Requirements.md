# 03. System Requirements Document (SRD) — VA Rating Tool (`VRT`)

**Document ID:** `VRT-SRD-003`  
**Status:** Draft for Review (Pre-Implementation)

---

## 1. High-Level System Architecture

VRT uses a **Local-First Hybrid Architecture**: deterministic VA math, regulatory lookups, and vector/keyword RAG run 100% locally on the veteran's computer, while the **Google Gemini API** provides optional plain-English coaching and practice-answer feedback using strictly scrubbed, non-PII regulatory context.

```text
+-----------------------------------------------------------------------+
|                  ACCESSIBLE FRONTEND (127.0.0.1 UI)                   |
|  - High-Contrast Large-Print Wizard (18pt+, WCAG AAA, Read-Aloud)     |
|  - Optional Offline Voice Input (pywhispercpp / faster-whisper, MIT)  |
+-----------------------------------+-----------------------------------+
                                    | HTTP/JSON (Loopback 127.0.0.1 only)
+-----------------------------------v-----------------------------------+
|                   PYTHON BACKEND (FastAPI + Uvicorn)                  |
|                                                                       |
|  +-----------------------+   +-------------------------------------+  |
|  | Deterministic Engines |   | Local Hybrid RAG (SQLite)           |  |
|  | - VA Math (§4.25/4.26)|   | - FTS5 (BM25) + sqlite-vec (RRF)    |  |
|  | - TDIU (§4.16)        |   | - fastembed (bge-small-en-v1.5 MIT) |  |
|  | - Presumptives (§3.309)|  | - Bundled 38 CFR Pt 4 + DBQ Corpus  |  |
|  +-----------------------+   +------------------+------------------+  |
|                                                 |                     |
|  +-----------------------+   +------------------v------------------+  |
|  | Local Encrypted Vault |   | Citation-Locked Gemini Coach        |  |
|  | - Symptom Logs & Notes|   | - PII Scrubber Gate (Zero PHI out)  |  |
|  | - Print/PDF Exporter  |   | - google-genai Structured JSON      |  |
|  +-----------------------+   | - Verifies chunk_id + quotes locally|  |
|                              +------------------+------------------+  |
+-------------------------------------------------|---------------------+
                                                  | HTTPS (Optional, Paid-Tier recommended)
                                   +--------------v--------------+
                                   |   Google Gemini API         |
                                   |   (gemini-flash-latest /    |
                                   |    Context Caching on Paid) |
                                   +-----------------------------+
```

---

## 2. Software & Runtime Requirements

| Component | Requirement / Choice | License | Rationale |
|---|---|---|---|
| **Language** | Python 3.10+ | PSF | Cross-platform (macOS, Windows, Linux); stdlib `sqlite3`, `http`, `json`, `decimal`. |
| **Web Server** | `FastAPI` + `Uvicorn` + `Pydantic` | MIT / BSD-3 | Binds `127.0.0.1` only; auto-opens default browser (zero Electron/Node bloat). |
| **Local RAG DB** | `sqlite3` (FTS5) + `sqlite-vec` (0.1.x) | Public Domain / MIT+Apache-2.0 | Single-file portable `vrt_knowledge.db`; hybrid BM25 + vector KNN + RRF. |
| **Embeddings** | `fastembed` + `onnxruntime` (`BAAI/bge-small-en-v1.5`) | Apache-2.0 / MIT | Runs on CPU without PyTorch (~1–2 GB saved); 100% offline capable. |
| **PDF Parsing** | `pypdfium2` + `pdfplumber` | BSD-3 / Apache-2.0 / MIT | Extracts VA DBQ PDFs & tables without AGPL-3.0 (`PyMuPDF` excluded). |
| **LLM SDK** | `google-genai` (official SDK) | Apache-2.0 | Supports Structured Outputs (`responseSchema`) & Paid-tier Context Caching. |
| **Voice Input** | `pywhispercpp` (or `faster-whisper`) | MIT | 100% offline CPU speech-to-text; no audio streamed to cloud servers. |
| **TTS (Read-Aloud)** | OS-native TTS (`speechSynthesis` local / `say` / `espeak-ng`) | OS / GPL-3.0 | Zero cloud audio transmission; helps low-vision veterans. |

---

## 3. Hardware & OS Targets

- **Operating Systems:** Windows 10/11 (x64), macOS 12+ (Apple Silicon & Intel), Linux (Ubuntu/Fedora/Arch).
- **Minimum Hardware:** 4 GB RAM (8 GB recommended if local Whisper STT is enabled), 2-core CPU, 1.5 GB free disk space (for Python runtime + `vrt_knowledge.db` + optional `bge-small-en-v1.5` ONNX + optional `whisper-tiny`/`base` model).
- **Network:**
  - **Offline Mode:** 100% functional for VA Math, Presumptive Screener, 38 CFR Part 4 & DBQ lookup, Guided Walkthrough, Symptom Log, and PDF/HTML Cheat Sheet export.
  - **Online Mode:** Required only for live eCFR corpus updates (`ecfr.gov`) and optional Gemini API coaching.

---

## 4. Security, Privacy & Network Invariants

1. **Loopback-Only Binding:** Backend server MUST bind strictly to `127.0.0.1` with a per-session random CSRF token; never bind `0.0.0.0`.
2. **Zero Veteran PII/PHI to Cloud:**
   - Veteran name, SSN, DOB, address, phone, email, and VA file number are stored **only** in the local encrypted vault and **never** included in Gemini API payloads.
   - A deterministic PII scrubber runs as a fail-closed pre-flight gate before every `google-genai` call.
3. **Gemini Free-Tier vs Paid-Tier Privacy Notice:**
   - Google's Free Tier terms allow Google to use submitted prompts to improve products; Paid Tier does not. VRT displays a clear, plain-English privacy banner when a key is entered and refuses to send personal journal text on Free-Tier mode (only anonymized condition/DC queries).
4. **No Arbitrary Code Execution:** Downloaded PDFs or eCFR XML are parsed strictly as data; no `eval()`, `pickle`, or shell execution on corpus content.
