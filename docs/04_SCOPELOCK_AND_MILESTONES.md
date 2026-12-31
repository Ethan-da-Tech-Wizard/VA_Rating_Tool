# 04. Scope Lock & Milestones — VA Rating Tool (`VRT`)

**Document ID:** `VRT-SCOPE-004`  
**Status:** FINALIZED & LOCKED FOR BUILD (No New Features During Implementation)

---

## 1. Finalized Scope Lock (`v1.0.0` Complete Product)

Every feature below is **in scope for the v1.0.0 build** and has a corresponding specification in `docs/` and `pseudocode/`. **No new features will be added once implementation starts.**

### Core Capabilities (All In `v1.0.0`)
1. **Offline-First VA Knowledge Base (`vrt_knowledge.db`):**
   - Full **38 CFR Part 4 (VASRD)** ingested from official `ecfr.gov` XML/JSON.
   - **38 CFR Part 3** presumptives (`§§ 3.307, 3.309(e)`), plus **38 U.S.C. § 1116(a)(2)(L) and (M)** for MGUS and hypertension. The eCFR § 3.309(e) issue dated 2026-08-27 does not print those two names. The program follows the statute and says which sentence it is quoting. It does not tell a veteran the conditions are missing. Also secondary service connection (`§ 3.310`), Intent to File (`§ 3.155`), SMC (`§§ 3.350, 3.352`), and Age 55+ / 5-10-20 year protections (`§§ 3.327, 3.344, 3.957, 3.951(b)`).
   - **Official VA Public DBQ PDFs** (`pypdfium2` + `pdfplumber`) + **M21-1** exam/DBQ adequacy excerpts (`IV.i.3.A/C`, `V.ii.1`) + **CAVC precedent** (*DeLuca*, *Sharp*, *Mitchell*, *Correia*, *Bradley*, *Buie*, *Nieves-Rodriguez*).
2. **Talk-to-AI + Side-by-Side Document Viewer ("Show Me the Document"):**
   - **Hybrid RAG:** SQLite **FTS5 (BM25)** + **`sqlite-vec`** (`fastembed` `BAAI/bge-small-en-v1.5`) merged via RRF.
   - **Citation-Locked Gemini Coach (`google-genai`):** Plain-English answers + structured JSON (`cited_chunk_ids[]`, `verbatim_quotes[]`) verified deterministically against `vrt_knowledge.db`. Gemini, including `gemini-3.8-flash`, runs only at Google. Every helper answer needs the internet and a key stored on that computer. With no internet or no key, the program says so and shows the on-computer rating text instead. It does not pretend the model is local.
   - **Side-by-Side Document Viewer:** Automatically displays the cited **DBQ PDF page** (`pypdfium2` PNG with yellow highlight boxes) or **38 CFR / M21-1 text** (`<mark>` highlight + scroll-to-quote) right beside the AI's answer, with 1-click **"Print This Page"**.
3. **Zero-Typing Full Voice Accessibility (`piper-tts` + `pywhispercpp`):**
   - **Speech-to-Prompt (STT):** Big **"Tap to Speak"** mic button using offline **`pywhispercpp`** (`MIT`, CPU-only, zero cloud audio).
   - **Hear Responses (TTS):** Automatic or 1-tap **"Read Aloud"** using offline **`piper-tts`** (`GPL-3.0-or-later`, ~63 MB `medium` English voice served as WAV to `<audio>`), with local-only `SpeechSynthesis` fallback.
4. **High-Impact Deterministic VA Calculators & Screeners:**
   - **VA Math (`§ 4.25`):** Exact whole-person remaining-efficiency combined rating + rounding.
   - **2023 Bilateral Optimization (`§ 4.26(d)`):** Evaluates bilateral subsets and automatically selects the highest legal rating.
   - **TDIU (`§ 4.16(a)`) & SMC Screener (`§ 3.350`):** Checks **SMC-K** (ED/loss of use, additive), **SMC-S** (100% or single-disability TDIU + ≥ 60% regardless of order), and **SMC-L** (Aid & Attendance).
   - **Pyramiding Guard (`§ 4.14`)**, **Secondary Condition Explorer (`§ 3.310`)**, and **Intent to File (`§ 3.155`)** date-lock reminder.
5. **Guided C&P Exam Walkthrough & Large-Print Packet Builder:**
   - 18pt+ WCAG AAA high-contrast 1-question-per-screen wizard (*DeLuca*/*Sharp* flare-ups, *Correia* ROM/painful motion).
   - Printable 1-page **C&P Exam Cheat Sheet**, **30-Day Symptom Log**, **Doctor DBQ/Nexus Adequacy Checklist** (M21-1 `IV.i.3.A` & `V.ii.1`), and **Lay Statement Draft (21-4138 style)**.
   - Encrypted local-only vault (`~/VRT_Data/veteran_vault.db`) + fail-closed PII scrubber before any Gemini call.

### Explicitly Deferred Beyond `v1.0.0` (Out of Scope)
- Direct VA Lighthouse OAuth2 account linking / automated VA.gov claim submission (`v2.0`).
- Local LoRA fine-tuning (not needed; Gemini API + Hybrid RAG is used).

---

## 2. Build Milestones & Acceptance Gates

| Milestone | Deliverable | Hard Acceptance Gate |
|---|---|---|
| **M0: Docs & Pseudocode** *(Current)* | Finalized `docs/` (01–09), `pseudocode/` (00–09), `resources/`, GPL-3.0 `LICENSE` | Zero gaps, zero duplicate drafts, all features (including FR-11/12/13 portability, API key switcher & audible guides) locked on paper. |
| **M1: Deterministic Engines** | `va_math.py` (`§4.25/4.26(d)/4.16`), `smc_screener.py`, `presumptives.py`, `pii_scrubber.py` | 100% pass on official VA Math, Bilateral 2023 exclusion, SMC-K/S/L, & PII strip tests; ≥25% comments. |
| **M2: Corpus, word search, then embeddings only if word search fails** | `ecfr_ingest.py`, `dbq_ingest.py`, `rag_engine.py`, `doc_renderer.py` (`pypdfium2` PNG + highlights) | 38 CFR Pt 4 + DBQs indexed. Word search is first. Do not download `bge-small` until a named word-search test fails. `docs/16` wins on that download. Cited DBQ page renders with a highlight box. |
| **M3: Gemini Coach & Voice Loop** | `gemini_coach.py`, `voice_stt.py` (`pywhispercpp`), `voice_tts.py` (`piper-tts`) | Fake `chunk_id` rejected deterministically. Gemini is refused with a plain sentence when offline. Local read-aloud and tap-to-speak do not call Google. |
| **M4: Accessible UI, Walkthrough & Packet** | `app.py` (`127.0.0.1`), `cp_walkthrough.py`, `packet_builder.py`, `local_vault.py`, desktop launcher | 18pt+ WCAG AAA UI; end-to-end voice/doc/print journey passes; zero telemetry. |
| **M5: Hardening & GitHub Push** | `Ethan-da-Tech-Wizard/VA_Rating_Tool` repo + CI + `magi_github_push_gate.py` | All unit/E2E tests green on GitHub Actions; Gitleaks/CodeQL clean; zero secrets/PII. |

---

### Post-M0 Addition Requested by Ethan (2026-12-31)
- **`FR-14` Custom Human-Recorded Voice Walkthrough Packs** (`pseudocode/11_CUSTOM_HUMAN_VOICE_PACKS.pseudo.md`, `vrt/custom_voice_packs.py`): Allows Ethan, family members, or VSO volunteers to record or drop in real human `.wav`/`.mp3`/`.m4a`/`.ogg` clips under `VRT_Data/voice_packs/<pack_id>/` as an alternative to AI/computer voices, with safe fallback to the built-in voice.
- **Screen-Guide Human Voice Resolution & UX Spec** (`docs/07_UX_ACCESSIBILITY_SPEC.md` Section 2, `pseudocode/08_VOICE_STT_TTS_AND_DOC_VIEWER.pseudo.md` Part D, `vrt/voice.py`): Adds `resolve_guide_audio`, `save_human_guide_audio`, and `list_human_guides` (`human` -> `piper` -> `os_tts` -> `off` modes) plus silent automated browser testing (`localStorage['vrt-quiet'] = '1'`).
- **Perpetual RAG Updater & 2026 VA Law Updates** (`vrt/updater.py`, `resources/updates/2026_va_law_and_procedure_updates.md`): Adds auto-chunking perpetual corpus updates (Feb 27, 2026 medication rule 38 CFR § 4.10/4.130, 2026 PACT Act/CHAMPVA/DBQ & Agent Orange additions, and 44 CFR / VA math updates) with SHA-256 deduplication and CLI/API triggers.
