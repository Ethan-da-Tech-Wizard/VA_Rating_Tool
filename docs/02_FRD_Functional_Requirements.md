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

### FR-2: Deterministic VA Math, SMC & Presumptive Engine
- **FR-2.1 Combined Rating Calculator (38 CFR § 4.25):**
  - Sort ratings descending.
  - Each step is `combined = round_half_up(combined + (100 - combined) * rating / 100)` to a whole number before the next rating. This is the table step. Skipping it turns 60, 30, and 10 into 70 instead of 80.
  - Round the final whole number to the nearest 10 once. 5 through 9 round up. 1 through 4 round down.
  - Locked checks from the printed section: 60 with 30 is 72, which becomes 70. 50 with 30 is 65, which becomes 70. Bilateral 60, 20, 10, and 10, with the two 10s paired, becomes 60, 21, and 20, then 68, then 74, then 70.
- **FR-2.2 Bilateral Factor with 2023 Exclusion Optimization (38 CFR § 4.26(d)):**
  - Identify paired extremity disabilities (left+right arm or left+right leg).
  - Compute combined rating WITH bilateral factor (+10% of bilateral subtotal) vs. WITHOUT bilateral exclusion subsets.
  - Automatically select and explain the **highest (most favorable)** legal result per the April 14, 2023 rule.
- **FR-2.3 TDIU Eligibility Checker (38 CFR § 4.16):**
  - Flag schedular TDIU eligibility when one disability is at least 60%, or the combined degree is at least 70% and one disability is at least 40%. “One disability” includes the five § 4.16(a) groups: both arms or both legs (with the bilateral factor when it applies), one cause, one body system, combat injuries, and former-prisoner disabilities. A single line that ignores those groups is the wrong test.
  - Surface extraschedular note (§ 4.16(b)) when below thresholds but unable to maintain substantially gainful employment.
- **FR-2.4 Special Monthly Compensation (SMC) Screener (38 CFR §§ 3.350, 3.352):**
  - **SMC-K (§ 3.350(a)):** Flag potential eligibility for anatomical loss / loss of use (e.g., ED secondary to diabetes/prostate cancer/medication even at 0%, loss of use of hand/foot/eye/hearing/aphonia; additive up to 3 awards).
  - **SMC-S (§ 3.350(i)):** Flag statutory housebound eligibility when **1 single 100% disability (or single-disability TDIU per *Bradley v. Peake*) + separate ≥ 60% combined disabilities** (regardless of order granted per *Buie v. Shinseki*), OR housebound-in-fact.
  - **SMC-L (§ 3.350(b), § 3.352(a)):** Flag Aid & Attendance criteria (needing regular help with dressing, feeding, hygiene, or safety).
- **FR-2.5 Pyramiding Guard (38 CFR § 4.14) & Age/Time Protections (§§ 3.327, 3.344, 3.957, 3.951):**
  - Warn when a user selects two conditions that commonly overlap (e.g., multiple mental health DCs under § 4.130).
  - Surface **Age 55+ no-routine-reexam protection (§ 3.327(b)(2)(iv))** and **5/10/20-year rating protections** + **Intent to File (VA Form 21-0966, § 3.155)** reminder.
- **FR-2.6 Presumptive Screener (38 CFR §§ 3.307, 3.309, 3.317, 3.318, 3.320, 3.320a, 3.320b):**
  - Deterministic lookup by service location/date range (Vietnam incl. Blue Water Navy, Thailand, Laos, Cambodia, Guam/American Samoa, Johnston Atoll, Korean DMZ) → outputs matching presumptive conditions with exact CFR citations.
  - The same screen offers a path for any era: chronic disease (§ 3.309(a)), herbicide places (Vietnam is one), fine particulate matter and the 2025 toxic-exposure sections (§§ 3.320, 3.320a, 3.320b), Gulf War undiagnosed illness (§ 3.317), Camp Lejeune (§ 3.309(f)), prisoner of war (§ 3.309(c)), radiation (§ 3.309(d)), ALS (§ 3.318), and tropical disease (§ 3.309(b)). No place is required to check percents. A match is not a grant. A miss is not a denial. The program does not file.

### FR-3: Hybrid RAG Retrieval & Citation Verifier
- **FR-3.1 Hybrid Search:** Combine SQLite **FTS5 (BM25 lexical)** + **`sqlite-vec` (semantic cosine via `fastembed` `BAAI/bge-small-en-v1.5`)** merged with **Reciprocal Rank Fusion (RRF)** (`k=60`).
- **FR-3.2 Metadata Filtering:** Filter by `diagnostic_code`, `cfr_section`, `body_system`, or `doc_type` (`vasrd`, `dbq`, `m21_1`, `bva`).
- **FR-3.3 Deterministic Citation Verification:** Every chunk returned carries a unique `chunk_id`, `source_title`, `cfr_ref`, `effective_date`, and `sha256`. Post-LLM verification rejects any `chunk_id` or verbatim quote not present in the retrieved set.

### FR-4: Citation-Locked Gemini Exam Coach & Side-by-Side Document Viewer
- **FR-4.1 PII Scrubbing Gate:** Before any prompt is sent to Gemini (`google-genai`), run deterministic regex/NER scrubbing to strip names, SSNs, phone numbers, emails, addresses, and VA file numbers.
- **FR-4.2 Structured JSON Schema Output:** Force Gemini to return:
  - `plain_english_summary`: Reading level ≤ 8th grade, zero unexplained acronyms.
  - `what_examiner_checks`: Bullet list of exact DBQ / VASRD criteria.
  - `how_to_describe_truthfully`: Practical guidance on describing frequency, severity, duration, worst-day flare-ups, and functional loss (*DeLuca* / *Sharp* / *Mitchell*).
  - `common_pitfalls`: Mistakes veterans make (e.g., saying "I'm fine" at the door, only describing good days).
  - `cited_chunk_ids`: Mandatory list of retrieved `chunk_id`s.
  - `verbatim_quotes`: Exact quotes from the cited chunks.
  - `disclaimer`: Standard 38 CFR § 14.629 educational boundary reminder.
- **FR-4.3 Side-by-Side Official Document Display ("Show Me the Document"):**
  - Every AI answer automatically displays the cited official source right beside the response:
    - **For VA DBQ PDFs:** `pypdfium2` renders the exact cited page at `2x` resolution to PNG with server-computed yellow highlight boxes (`textpage.search` + `count_rects`/`get_rect`) around the cited lines, plus `Prev Page` / `Next Page` / `Print This Page`.
    - **For 38 CFR / M21-1 Text:** Renders in large-print HTML with `<mark>` highlights, auto-scrolled to the cited quote, with a 1-click **"Read This Rule Aloud"** button.
- **FR-4.4 Offline / No-Key Fallback:** If offline or no Gemini API key is configured, seamlessly render the deterministic VASRD rating ladder, DBQ questions, and *DeLuca*/*Sharp* tips directly from SQLite alongside the document viewer with zero errors.

### FR-5: Guided C&P Exam Walkthrough, Voice I/O & Simulator
- **FR-5.1 Zero-Typing Voice Loop (Offline STT + TTS):**
  - **Speech-to-Prompt (STT):** Veteran can tap a large **"Speak Your Question or Answer"** button powered by local offline `pywhispercpp` (`MIT`)—never streaming audio to cloud servers.
  - **Hear Responses (TTS):** Veteran can tap **"Read Aloud"** (or enable **Auto-Read Responses**) powered by offline **`piper-tts`** (`GPL-3.0-or-later`, `medium` ~63 MB voice) served as WAV to HTML5 `<audio>`, with `localService === true` Web `SpeechSynthesis` fallback.
- **FR-5.2 One-Question-Per-Screen Wizard:** Walk the veteran through condition-specific prompts derived from the official DBQ (e.g., for Mental Health: sleep, panic attacks, work relationships; for Joints: pain onset, flare-up frequency, assistive devices, missed work).
- **FR-5.3 "Practice Your Answer" Mode:** Veteran types or speaks their answer; VRT highlights which VASRD/DBQ elements they covered clearly and which functional details they forgot to mention (e.g., *"You mentioned your knee hurts, but you didn't mention how often it gives way or how far you can walk during a flare-up"*).
- **FR-5.4 Secondary Condition Discovery Prompts:** Show well-established medical/VA secondary patterns (e.g., Diabetes → Neuropathy / ED [SMC-K] / Kidney; Hypertension → Heart / Stroke; Prostate Cancer → ED [SMC-K] / Urinary; Tinnitus → Sleep / Anxiety; Knee → Opposite Knee / Hip / Back altered gait) as questions to discuss with their treating physician.

### FR-6: Large-Print Packet, Symptom Log, DBQ Checklist & Lay Statement Builder
- **FR-6.1 1-Page C&P Exam Cheat Sheet:** Export/print a large-print (16pt–18pt) PDF/HTML summary of the veteran's own symptoms, worst-day metrics, flare-up frequency, and questions for the examiner.
- **FR-6.2 30-Day Symptom & Flare-Up Diary:** Simple daily tracker (Pain 1–10, Missed Activities, Flare-Up Trigger) exportable as a clean chronological table.
- **FR-6.3 Doctor DBQ / Nexus Adequacy Checklist (M21-1 `IV.i.3.A/C` & `V.ii.1`):** Printable 1-page guide the veteran can hand to their private doctor explaining what makes a private DBQ/nexus letter legally "adequate for rating purposes" (signature/credentials, `"at least as likely as not"` ≥ 50% wording, clinical rationale, and *Sharp* flare-up estimates).
- **FR-6.4 Personal Lay Statement Draft (VA Form 21-4138 Style):** Assemble the veteran's own words into a clear, readable personal statement template (never inventing facts; strictly formatting what the veteran entered).

### FR-7: Encrypted Local Veteran Vault, Multi-Key Manager & Audible Onboarding
- **FR-7.1 Local SQLite Storage & Portable USB Mode:** Store veteran symptom logs and saved walkthroughs locally in `~/VRT_Data/veteran_vault.db` (or `./VRT_Data/` beside the app when running off a portable USB flash drive) with optional passphrase encryption (AES-256-GCM).
- **FR-7.2 Multi-Profile API Key Manager (Zero Keys in Repo):**
  - Store user-supplied Gemini API keys strictly locally in OS Keyring or AES-256-GCM encrypted `keys.enc` (`chmod 0600`)—never in GitHub or config files.
  - Allow veterans/caregivers to **add, name, test (1-click ping), switch, or delete multiple API keys** (or toggle **"Offline Only"**) in 2 clicks.
- **FR-7.3 Audible Step-by-Step Walkthroughs for Every Sub-Need:**
  - Every screen (Home, Exam Prep, Talk to AI + Show Document, VA Math & SMC, Agent Orange/PACT Act, API Key Setup, Print Sheet) has a **"Hear Guide For This Screen"** button powered by offline `piper-tts` so an 80-year-old who cannot or prefers not to read gets clear spoken instructions.
- **FR-7.4 Zero Telemetry:** No analytics, no crash-report uploads, no third-party trackers, and no central server.

### FR-8: Offline Voice-First Interaction (Speech-to-Text & Read-Aloud TTS)
- **FR-8.1 Zero-Typing Speech-to-Text (STT):** Every text box and AI prompt includes a large (`≥ 48×48 px`) **"Tap to Speak"** microphone button powered 100% offline by `pywhispercpp` (`ggml-tiny.en.bin`, ~78 MB, MIT) + client-side JS `AudioContext` 16 kHz mono WAV capture (handles mic missing/denied/muted gracefully in plain English).
- **FR-8.2 Hear Every Response Aloud (TTS):** Every AI response, walkthrough question, and legal summary includes a **"Read Aloud"** button, an **"Auto-Read Responses"** toggle, and a **Slow / Normal** speed selector using the OS built-in voice (`SpeechSynthesis` localService) or GPL-compatible `piper-tts` (`en_US-ljspeech-medium` Public Domain / `en_US-joe-medium` CC0; **never** `en_US-lessac-medium`).

### FR-9: Conversational AI Helper with Side-by-Side Document Viewer
- **FR-9.1 Split-Screen Document & AI View:** Left pane renders Public VA DBQ PDF pages via **`pypdfium2`** (PNG + CSS highlight boxes) or high-contrast highlighted 38 CFR / M21-1 / Lay Statement HTML (`<mark>`); right pane shows the conversational AI Helper with large text and **"Read Aloud"**.
- **FR-9.2 Auto-Open & Highlight Cited Documents:** Whenever the AI cites a `chunk_id` or DBQ, the left pane automatically opens that document, jumps to the cited page, and highlights the matching section.

### FR-10: High-Impact Benefits & Exam-Adequacy Checklists
- **FR-10.1 Intent to File (38 CFR § 3.155 / VA Form 21-0966):** Prominent check reminding veterans to protect their earliest effective date (up to 12 months back pay).
- **FR-10.2 TDIU & SMC Screeners:** Deterministic checks for **TDIU** (38 CFR § 4.16(a) all 5 single-disability aggregation paths, § 4.16(b) extraschedular, VA Form 21-8940) and **SMC-K / SMC-S / SMC-L** (38 U.S.C. § 1114 / 38 CFR § 3.350).
- **FR-10.3 Inadequate C&P Exam & HLR Checklist:** Plain-English checklist helping veterans spot if an examiner omitted *DeLuca*/*Sharp* flare-up estimates or ignored lay statements (`21-10210` / `21-4138`), explaining the **Higher-Level Review (38 CFR § 3.2601 / VA Form 20-0996)** Duty-to-Assist path.

### FR-11: Easy Multi-Key API Switcher & Zero-Secrets Architecture
- **FR-11.1 Zero Secrets in Repo:** Zero API keys, tokens, or credentials ever exist in source code or GitHub.
- **FR-11.2 1-Click Key Switcher UI:** Veterans (or family helpers) can add, label, test, save offline ("Save without testing"), switch, or delete Gemini API keys inside Settings with large buttons (`≥ 48×48 px`), stored locally in OS Keyring / AES-256-GCM `keys.enc`.
- **FR-11.3 Automatic Quota Fallback:** If a Gemini key hits a rate/quota limit (`429`), VRT automatically offers to switch to a saved backup key or **Deterministic Offline Mode** (never asking the veteran to install a second local chat program).

### FR-12: Full Audible Walkthroughs for Every Screen & Sub-Need
- **FR-12.1 "Hear How This Works" Button:** Every screen and sub-workflow has a prominent **"Hear How This Works"** button with **Hear / Slower / Pause / Again** controls covering all 13 mandatory spoken guides defined in `docs/10_PLAIN_ANSWERS_AND_SPOKEN_GUIDES.md`.

### FR-13: 100% Standalone Portability & Offline-First Operation
- **FR-13.1 Zero Centralized Server:** Every veteran runs VRT on their own Windows, macOS, or Linux computer (`PyInstaller --onedir` or portable USB folder). Multiple people can share the app freely (**GNU GPL-3.0-or-later**) while keeping each person's medical notes strictly private on their own device.
- **FR-13.2 Honest Internet vs. Offline Boundary:** All deterministic VA math, presumptives, local FTS5 corpus search (`vrt_knowledge.db`), `pypdfium2` DBQ/CFR viewer, guided walkthroughs, printing, and offline STT/TTS work with **no internet**. **Conversational Gemini AI (`google-genai`, e.g., `gemini-3.8-flash`) ALWAYS requires an active internet connection and an API key**; when offline, VRT honestly informs the user and seamlessly provides deterministic 38 CFR criteria and DBQ checklists instead.

---

### Post-M0 Addition Requested by Ethan (2026-12-31)

### FR-14: Custom Human-Recorded Voice Walkthrough Packs
- **FR-14.1 Drop-In Human Audio Overrides:** Ethan, family members, or VSO volunteers can place real human-recorded `.wav`, `.mp3`, or `.m4a` audio files in `VRT_Data/voice_packs/<pack_name>/<guide-slug>.wav` (mapped to the 13 spoken guide slugs).
- **FR-14.2 3-Way Voice Mode Selector:** Veterans who find AI/computer voices annoying or hard to follow can switch cleanly between **Human Voice Pack**, **Computer Voice**, or **Silent (Text Only)** in one tap.
- **FR-14.3 Safe Fallback:** If a human pack lacks a clip for one specific screen, VRT falls back smoothly to the computer voice for that screen without errors.
