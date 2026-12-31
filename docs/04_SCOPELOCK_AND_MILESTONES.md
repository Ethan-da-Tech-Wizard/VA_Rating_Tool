# 04. Scope Lock & Milestones — VA Rating Tool (`VRT`)

**Document ID:** `VRT-SCOPE-004`  
**Status:** Locked for Phase 0 → Phase 1 Execution

---

## 1. Scope Lock (What Is In vs. Out)

### IN SCOPE — MVP (`v1.0.0`)
1. **Offline-First Knowledge Base (`vrt_knowledge.db`):**
   - Full 38 CFR Part 4 (VASRD) ingested from official `ecfr.gov` XML/JSON.
   - Top 25 most common VA DBQ checklists (Musculoskeletal/Joints, Back/Neck, PTSD/Mental Health, Tinnitus/Hearing, Migraines, Sleep Apnea, Diabetes, Hypertension, Peripheral Neuropathy, GERD, Asthma).
   - Complete 38 CFR § 3.309(e) + PACT Act Vietnam/Agent Orange presumptive rules.
2. **Deterministic VA Math Engine:**
   - Combined Rating (§ 4.25), Bilateral Factor + 2023 exclusion rule (§ 4.26(d)), TDIU threshold check (§ 4.16(a)), Pyramiding warnings (§ 4.14).
3. **Hybrid RAG + Citation-Locked Gemini Coach:**
   - SQLite FTS5 + `sqlite-vec` (`bge-small-en-v1.5`) + RRF retrieval.
   - `google-genai` Structured JSON coach with mandatory `cited_chunk_ids` verification + PII scrubber + full offline fallback.
4. **Senior-First Guided C&P Exam Wizard (`127.0.0.1` UI):**
   - 18pt+ WCAG AAA high-contrast UI, 1 question per screen, plain-English explanations, *DeLuca* painful-motion/flare-up prompts.
   - Printable 1-page **C&P Exam Cheat Sheet** + **Personal Symptom Log** + **Lay Statement Draft**.

### DEFERRED — `v1.1.0` (Post-MVP)
1. **Offline Voice Input & Read-Aloud:** Bundled `pywhispercpp` (`tiny`/`base` GGML) dictation button + local TTS read-aloud.
2. **Expanded DBQ & BVA Library:** All 70+ public VA DBQs + curated BVA decision pattern examples.
3. **Encrypted Local Vault Passphrase UI:** Optional passphrase lock + one-click encrypted backup file for caregivers.

### DEFERRED — `v2.0.0` (Future / Optional)
1. **VA Lighthouse API Integration:** OAuth2-consented read-only import of veteran's existing service history / current ratings (requires VA Developer app approval).
2. **One-Click Native Installers:** Signed macOS `.app` / Windows `.exe` via `pywebview` + PyInstaller/Briefcase.

---

## 2. Phased Milestones & Acceptance Gates

| Milestone | Deliverable | Hard Acceptance Gate (Definition of Done) |
|---|---|---|
| **M0: Docs & Pseudocode** *(Current)* | Complete `docs/` (PRD, FRD, SRD, Scope, Risks, RAG, UX, Domain, OSS) + complete `pseudocode/` | All 9 docs + 8 pseudocode specs written, reviewed by Ethan, zero placeholder sections. |
| **M1: Deterministic Core** | `va_math.py`, `presumptives.py`, `pii_scrubber.py` + unit tests | 100% pass on official VA Math & § 4.26(d) test vectors; 100% PII strip rate on synthetic tests; ≥ 25% comment density. |
| **M2: Corpus & Hybrid RAG** | `ecfr_ingest.py`, `dbq_ingest.py`, `rag_engine.py` + `vrt_knowledge.db` | Official 38 CFR Part 4 parsed cleanly; hybrid RRF retrieval returns exact DC chunks in < 150 ms offline. |
| **M3: Gemini Coach & Walkthrough** | `gemini_coach.py`, `cp_walkthrough.py` + mock/live tests | 0 unverified citations (fake `chunk_id` rejected deterministically); offline fallback works with 0 network. |
| **M4: Accessible UI & Packet Export** | `app.py` (`127.0.0.1`), `packet_builder.py`, desktop launcher | Non-tech user journey completed end-to-end; 18pt+ contrast verified; printable Cheat Sheet generated cleanly. |
| **M5: Hardening & GitHub Release** | `Ethan-da-Tech-Wizard/VA_Rating_Tool` repo + CI + `pre-push` gate | 100% unit/E2E tests green on GitHub Actions; Gitleaks/CodeQL clean; zero secrets/PII. |
