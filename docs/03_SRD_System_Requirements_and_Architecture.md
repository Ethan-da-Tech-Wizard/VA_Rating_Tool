# 03 — System Requirements & Architecture (SRD): VA_Rating_Tool (VRT)

**Project:** `VA_Rating_Tool` (`VRT`)  
**Last Updated:** 2026-12-31  

---

## 1. High-Level System Architecture

```
+-------------------------------------------------------------------+
|  1-Click Native Desktop Window (NiceGUI + pywebview, WCAG AAA)    |
+-------------------------------------------------------------------+
         |                        |                        |
         v                        v                        v
+-----------------+    +--------------------+    +------------------+
| Deterministic   |    | Pre-Exam           |    | Privacy &        |
| 38 CFR Engine   |    | Walkthrough Engine |    | Redaction Gate   |
| - § 4.25 Math   |    | - DBQ Checklists   |    | - 18 HIPAA IDs   |
| - § 4.26(d)     |    | - Flare-Up Prompts |    | - Local SQLite   |
| - Presumptives  |    | - Print/PDF Packet |    | - Delete-All     |
+-----------------+    +--------------------+    +------------------+
                                |                          |
                                v                          v
+-------------------------------------------------------------------+
|  Hybrid RAG Engine (sqlite-vec + SQLite FTS5 / bm25s + RRF)       |
|  Corpus: 38 CFR Part 4 & 3 | M21-1 | Public DBQs | BVA/CAVC       |
+-------------------------------------------------------------------+
         |                                                 |
         v (PII-Redacted Only)                             v (100% Local)
+-------------------------+                     +-------------------+
| Gemini API (google-genai|                     | Ollama (Optional) |
| Free/Paid Tier BYOK)    |                     | Offline Fallback  |
+-------------------------+                     +-------------------+
```

## 2. Component Specifications

### 2.1 Corpus Ingestion Pipeline (`vrt/ingest/`)
- **Inputs:**
  - `eCFR Versioner API`: `title-38.xml?part=4` and `part=3` (with `Accept-Encoding: gzip, deflate`).
  - `Public DBQ PDFs`: parsed via `pdfplumber` (tables/checkboxes) + `pypdfium2` (fast text).
  - `M21-1` & `BVA/CAVC`: structured JSON/HTML/text chunks with metadata (`source_type`, `cfr_section`, `diagnostic_code`, `effective_date`, `url`).
- **Chunking Strategy:**
  - **Structure-aware** (never split mid-diagnostic-code!): each 38 CFR Part 4 Diagnostic Code (`DC xxxx`) and its rating criteria table (0%–100%) stays intact in one parent chunk, with child sub-chunks if needed.
- **Storage:** Single portable SQLite database (`data/vrt_corpus.db`) containing:
  - `chunks` table (metadata + full text + source URL + SHA-256)
  - `chunks_fts` (SQLite FTS5 virtual table for exact Diagnostic Code & legal term BM25)
  - `chunks_vec` (`sqlite-vec` `vec0` virtual table for semantic embeddings)

### 2.2 Hybrid Retrieval & Reciprocal Rank Fusion (RRF) (`vrt/rag/`)
- Query runs both:
  1. **Lexical Search (FTS5/BM25):** Exact matches for diagnostic codes (`6260`, `9411`), CFR sections (`4.26`, `3.309`), and VA terms (`radiculopathy`, `DeLuca`).
  2. **Vector Search (`sqlite-vec`):** Semantic matches for layperson descriptions (*"my ears won't stop ringing"* -> `DC 6260 Tinnitus`; *"numbness in my feet from diabetes"* -> `Diabetic Peripheral Neuropathy DC 8520`).
- Results are merged via **Reciprocal Rank Fusion (RRF)**: `score(d) = sum(1 / (60 + rank_i(d)))` and top-K chunks with metadata are passed to the answer generator.

### 2.3 Deterministic 38 CFR & Math Engine (`vrt/engine/`)
- Pure Python, zero-LLM, 100% unit-tested:
  - `combine_ratings(ratings: list[int]) -> CombinedResult`
  - `apply_bilateral_factor(extremity_pairs, other_ratings) -> BilateralResult` (implements **38 CFR § 4.26(d)** optimal-subset check!)
  - `screen_presumptives(service_eras, locations, conditions) -> list[PresumptiveMatch]`
  - `suggest_secondaries(primary_conditions) -> list[SecondaryLink]`

### 2.4 LLM Orchestrator & Anti-Hallucination Gate (`vrt/llm/`)
- **Provider Abstraction:**
  - `GeminiProvider` (`google-genai` SDK, configurable model e.g. `gemini-2.5-flash` / current Flash/Pro).
  - `OllamaProvider` (`ollama-python`, `http://localhost:11434`).
  - `DeterministicOnlyProvider` (zero-LLM fallback returning structured CFR criteria + DBQ checklist directly).
- **Mandatory Pre-Flight Redaction:** Every prompt passes through `redact_pii()` before leaving the local process.
- **Citation Gate:** Post-processes LLM output to verify every cited CFR section/DC exists in the retrieved chunks; attaches a `[Verified Sources]` footer with direct links.

### 2.5 Accessible Desktop UI (`vrt/ui/`)
- Built with **NiceGUI** (`ui.run(native=True, title="VA Rating Tool (VRT)")`) + **pywebview**.
- Bundled with **PyInstaller** into a standalone macOS `.app` / Windows `.exe` / Linux AppImage so non-tech-savvy veterans never touch Python or a terminal.

## 3. Hardware & Environment Requirements
- **OS:** macOS 12+, Windows 10/11, Ubuntu/Fedora/Arch Linux.
- **RAM:** Minimum 4 GB (8 GB+ recommended if running local Ollama; Gemini API / Deterministic mode runs comfortably in < 512 MB RAM).
- **Disk:** ~250–500 MB for app + pre-built `vrt_corpus.db` (no multi-GB PyTorch/Docling required in base install).
- **Network:** Optional! Works **100% offline** for calculator, 38 CFR lookup, DBQ checklists, and C&P prep packet printing; internet only needed for optional corpus updates or Gemini API calls.
