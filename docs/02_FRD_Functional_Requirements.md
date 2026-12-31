# 02. Functional Requirements Document (FRD) — VA Rating Tool (`VRT`)

**Document ID:** `VRT-FRD-002`  
**Status:** Draft for Review (Pre-Implementation)

---

## 1. Module Breakdown

VRT is composed of **7 modular subsystems**, each independently testable:

1. **FR-1: Corpus Ingestion & Official VA Knowledge Base (`corpus_rag`)**
2. **FR-2: Deterministic VA Math & Presumptive Engine (`va_math`)**
3. **FR-3: Hybrid RAG Retrieval & Citation Verifier (`rag_engine`)**
4. **FR-4: Citation-Locked Gemini Exam Coach (`gemini_coach`)**
5. **FR-5: Guided C&P Exam Walkthrough & Simulator (`cp_walkthrough`)**
6. **FR-6: Large-Print Packet, Symptom Log & Lay Statement Builder (`packet_builder`)**
7. **FR-7: Encrypted Local Veteran Vault & PII Scrubber (`local_vault`)**

---

## 2. Detailed Functional Requirements

### FR-1: Corpus Ingestion & Official VA Knowledge Base
- **FR-1.1 eCFR Title 38 Part 4 Sync:** Fetch (or load from bundled seed snapshot) `title-38.xml` and `structure.json` from `ecfr.gov/api/versioner/v1`. Parse every Subpart A policy section (§§ 4.1–4.31) and Subpart B Diagnostic Code (`DC 5000`–`DC 9999`) into structured JSON + SQLite records.
- **FR-1.2 Public DBQ Ingestion:** Parse official VA Public DBQ PDFs (`pypdfium2` + `pdfplumber`) into structured question blocks mapped to their corresponding Diagnostic Codes.
- **FR-1.3 M21-1 & BVA Reference Indexing:** Support ingesting curated M21-1 adjudication excerpts (exam sufficiency, *DeLuca*/*Sharp* flare-up rules, private DBQ acceptance) and PII-redacted BVA precedent summaries.
- **FR-1.4 Offline Bundle:** Ship a pre-built, compressed SQLite knowledge base (`vrt_knowledge.db`) so a veteran with **zero internet** can still search all 38 CFR Part 4 criteria, presumptives, and DBQ checklists immediately.

### FR-2: Deterministic VA Math & Presumptive Engine
- **FR-2.1 Combined Rating Calculator (38 CFR § 4.25):**
  - Sort ratings descending.
  - Iteratively compute `remaining = 100 - combined; combined += remaining * (rating / 100)` using exact integer/Decimal arithmetic (matching VA's step-by-step rounding/table behavior).
  - Round final combined value to nearest 10% (ending in 5 rounds up).
- **FR-2.2 Bilateral Factor with 2023 Exclusion Optimization (38 CFR § 4.26(d)):**
  - Identify paired extremity disabilities (left+right arm or left+right leg).
  - Compute combined rating WITH bilateral factor (+10% of bilateral subtotal) vs. WITHOUT bilateral exclusion subsets.
  - Automatically select and explain the **highest (most favorable)** legal result per the April 14, 2023 rule.
- **FR-2.3 TDIU Eligibility Checker (38 CFR § 4.16):**
  - Flag schedular TDIU eligibility when **1 disability ≥ 60%** OR **combined ≥ 70% with at least 1 disability ≥ 40%**.
  - Surface extraschedular note (§ 4.16(b)) when below thresholds but unable to maintain substantially gainful employment.
- **FR-2.4 Pyramiding Guard (38 CFR § 4.14):**
  - Warn when a user selects two conditions that commonly overlap (e.g., multiple mental health DCs under § 4.130, or knee flexion vs. extension vs. instability rules).
- **FR-2.5 Presumptive Screener (38 CFR §§ 3.307, 3.309(e), PACT Act):**
  - Deterministic lookup by service location/date range (Vietnam, Thailand, Laos, Cambodia, Guam/American Samoa, Johnston Atoll, Korean DMZ, Gulf War/burn pits) → outputs matching presumptive conditions with exact CFR citations.

### FR-3: Hybrid RAG Retrieval & Citation Verifier
- **FR-3.1 Hybrid Search:** Combine SQLite **FTS5 (BM25 lexical)** + **`sqlite-vec` (semantic cosine via `fastembed` `BAAI/bge-small-en-v1.5`)** merged with **Reciprocal Rank Fusion (RRF)** (`k=60`).
- **FR-3.2 Metadata Filtering:** Filter by `diagnostic_code`, `cfr_section`, `body_system`, or `doc_type` (`vasrd`, `dbq`, `m21_1`, `bva`).
- **FR-3.3 Deterministic Citation Verification:** Every chunk returned carries a unique `chunk_id`, `source_title`, `cfr_ref`, `effective_date`, and `sha256`. Post-LLM verification rejects any `chunk_id` or verbatim quote not present in the retrieved set.

### FR-4: Citation-Locked Gemini Exam Coach
- **FR-4.1 PII Scrubbing Gate:** Before any prompt is sent to Gemini (`google-genai`), run deterministic regex/NER scrubbing to strip names, SSNs, phone numbers, emails, addresses, and VA file numbers.
- **FR-4.2 Structured JSON Schema Output:** Force Gemini to return:
  - `plain_english_summary`: Reading level ≤ 8th grade, zero unexplained acronyms.
  - `what_examiner_checks`: Bullet list of exact DBQ / VASRD criteria.
  - `how_to_describe_truthfully`: Practical guidance on describing frequency, severity, duration, worst-day flare-ups, and functional loss (*DeLuca*).
  - `common_pitfalls`: Mistakes veterans make (e.g., saying "I'm fine" at the door, only describing good days).
  - `cited_chunk_ids`: Mandatory list of retrieved `chunk_id`s.
  - `disclaimer`: Standard 38 CFR § 14.629 educational boundary reminder.
- **FR-4.3 Offline / No-Key Fallback:** If offline or no Gemini API key is configured, seamlessly render the deterministic VASRD rating ladder, DBQ questions, and *DeLuca* tips directly from SQLite with zero errors.

### FR-5: Guided C&P Exam Walkthrough & Simulator
- **FR-5.1 One-Question-Per-Screen Wizard:** Walk the veteran through condition-specific prompts derived from the official DBQ (e.g., for Mental Health: sleep, panic attacks, work relationships; for Joints: pain onset, flare-up frequency, assistive devices, missed work).
- **FR-5.2 "Practice Your Answer" Mode:** Veteran can type or speak (`pywhispercpp` / `faster-whisper`) their answer; VRT highlights which VASRD/DBQ elements they covered clearly and which functional details they forgot to mention (e.g., *"You mentioned your knee hurts, but you didn't mention how often it gives way or how far you can walk during a flare-up"*).
- **FR-5.3 Secondary Condition Discovery Prompts:** Show well-established medical/VA secondary patterns (e.g., Tinnitus → Sleep/Anxiety; Diabetes → Neuropathy/ED; Knee → Opposite Knee/Hip/Back altered gait) as questions to discuss with their treating physician.

### FR-6: Large-Print Packet, Symptom Log & Lay Statement Builder
- **FR-6.1 1-Page C&P Exam Cheat Sheet:** Export/print a large-print (16pt–18pt) PDF/HTML summary of the veteran's own symptoms, worst-day metrics, flare-up frequency, and questions for the examiner.
- **FR-6.2 30-Day Symptom & Flare-Up Diary:** Simple daily tracker (Pain 1–10, Missed Activities, Flare-Up Trigger) exportable as a clean chronological table.
- **FR-6.3 Personal Lay Statement Draft (VA Form 21-4138 Style):** Assemble the veteran's own words into a clear, readable personal statement template (never inventing facts; strictly formatting what the veteran entered).

### FR-7: Encrypted Local Veteran Vault & Privacy
- **FR-7.1 Local SQLite Storage:** Store veteran symptom logs and saved walkthroughs locally in `~/VRT_Data/veteran_vault.db` with optional passphrase encryption (AES-GCM / SQLCipher or Fernet-encrypted JSON blobs).
- **FR-7.2 Zero Telemetry:** No analytics, no crash-report uploads, no third-party trackers.
