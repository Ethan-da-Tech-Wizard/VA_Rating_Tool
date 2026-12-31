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
| **PDF Parsing & Doc Viewer** | `pypdfium2` + `pdfplumber` | BSD-3 / Apache-2.0 / MIT | Extracts VA DBQ PDFs & renders cited pages to PNG with yellow highlight boxes. |
| **LLM SDK** | `google-genai` (official SDK) | Apache-2.0 | Supports Structured Outputs (`responseSchema`) & Paid-tier Context Caching. |
| **Voice Input (STT)** | `pywhispercpp` (or `faster-whisper`) | MIT | 100% offline CPU speech-to-text; no audio streamed to cloud servers. |
| **Voice Output (TTS)** | `piper-tts` (`OHF-Voice/piper1-gpl`) | GPL-3.0-or-later | 100% offline neural WAV synthesis (~63 MB `medium` voice) + local `SpeechSynthesis` fallback. |

---

## 3. Storage Footprint & Computer Requirements (Canonical FastAPI + FTS5 + `pywhispercpp` Stack)

### 3.1 App Bundle Disk Footprint (`PyInstaller --onedir`)
- **Minimal Core (Reading, Typing, OS Voice, VA Math, Local FTS5 Search):** **~120 – 180 MB** (Python + FastAPI + Uvicorn + `pypdfium2` + `vrt_knowledge.db` FTS5). Exact final bundle size is measured at M5 build time (`docs/16_INTERNET_STORAGE_AND_MINIMUMS.md`).
- **With Offline "Tap to Speak" (`pywhispercpp` + `ggml-tiny.en.bin`):** Adds **77.7 MB** for `ggml-tiny.en.bin` + C++ runtime.
- **With Optional Local Neural TTS (`piper-tts` + `en_US-ljspeech-medium` or `en_US-joe-medium`):** Adds **~63 MB** for the public-domain/CC0 voice model (default uses OS built-in voice at `0 MB`).

### 3.2 Minimum vs. Recommended Computer Specifications
| Resource | Minimum | Recommended |
|---|---|---|
| **RAM** | **4 GB** *(Reading, typing, OS voice, VA math, FTS5 search, `pypdfium2`)* | **8 GB+** *(Required planning floor when offline `pywhispercpp` Tap-to-Speak is enabled)* |
| **CPU** | Dual-core x86_64 with **AVX2** (2013+) or **Apple Silicon (M1+)** | Quad-core+ x86_64 (2020+) or **Apple Silicon (M1–M4)** |
| **OS** | **Windows 10 (1809+) 64-bit**, **macOS 12+**, or **Linux 64-bit** (Ubuntu 22.04+ / Fedora 38+) | **Windows 11 64-bit**, **macOS 13+ (Apple Silicon)**, **Ubuntu 24.04 LTS** |
| **Free Disk Space** | **2.0 GB free** *(headroom for bundle + SQLite WAL + printed exports)* | **3 – 5 GB free** *(for updates + saved PDFs/case files)* |
| **Audio (Optional)** | Working microphone + speakers/headphones for Voice STT/TTS | Same |

### 3.3 Honest Internet vs. Offline Capability Split
- **REQUIRES INTERNET (Cannot run offline):**
  - **Conversational Gemini AI Coach (`google-genai`, e.g., `gemini-3.8-flash` / `gemini-3.5-flash-lite`):** `google-genai` is strictly a cloud API client; it **always** requires an active internet connection and a valid API key. (Note: `gemini-2.5-flash` and `gemini-2.5-pro` were deprecated Dec 1, 2026.)
  - **Live `ecfr.gov` Rule Updates:** Checking for new 38 CFR updates requires internet.
- **WORKS 100% WITHOUT INTERNET:**
  - **Deterministic VA Engine:** Combined rating math (`§ 4.25`), bilateral factor (`§ 4.26(d)`), TDIU (`§ 4.16(a)/(b)`), SMC-K/S/L (`§ 3.350`), Intent to File (`§ 3.155`), and Agent Orange / PACT Act presumptives (`§ 3.309`).
  - **Local FTS5 Corpus Search & Document Viewer:** Searching `vrt_knowledge.db` (external-content FTS5 + `chunk_dcs`) and viewing/highlighting DBQs & 38 CFR text via `pypdfium2` PNG + CSS highlights.
  - **Offline Voice & Printing:** `pywhispercpp` Speech-to-Text, OS Voice / `piper-tts` Read-Aloud, Guided Walkthroughs, Lay Statement drafts, and Printable Cheat Sheets.

---

## 4. Security, Privacy & Network Invariants

1. **Loopback-Only Binding:** Backend server MUST bind strictly to `127.0.0.1` with a per-session random CSRF token; never bind `0.0.0.0`.
2. **Zero Veteran PII/PHI to Cloud:**
   - Veteran name, SSN, DOB, address, phone, email, and VA file number are stored **only** in the local encrypted vault and **never** included in Gemini API payloads.
   - A deterministic PII scrubber runs as a fail-closed pre-flight gate before every `google-genai` call.
3. **Gemini Free-Tier vs Paid-Tier Privacy Notice:**
   - Google's Free Tier terms allow Google to use submitted prompts to improve products; Paid Tier does not. VRT displays a clear, plain-English privacy banner when a key is entered and refuses to send personal journal text on Free-Tier mode (only anonymized condition/DC queries).
4. **No Arbitrary Code Execution:** Downloaded PDFs or eCFR XML are parsed strictly as data; no `eval()`, `pickle`, or shell execution on corpus content.
