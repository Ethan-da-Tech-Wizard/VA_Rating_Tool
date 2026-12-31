# 01. Product Requirements Document (PRD) — VA Rating Tool (`VRT`)

**Document ID:** `VRT-PRD-001`  
**Status:** Draft for Review (Pre-Implementation)  
**Target Repository:** `Ethan-da-Tech-Wizard/VA_Rating_Tool` (GitHub)  
**Primary Users:** Any U.S. veteran, and any person still serving, in any branch, including the National Guard and the Reserve. An 80-year-old Vietnam-era veteran who can read or listen, and type or speak, must be able to use it alone. That person is the accessibility case. They are not the only user. Vietnam service is not required.

---

## 1. Executive Vision & Problem Statement

Millions of veterans walk into their VA Compensation & Pension (C&P) disability exams unprepared for how the VA actually rates disabilities under **38 CFR Part 4 (VASRD)**. Many veterans—especially older Vietnam-era veterans—downplay their pain ("I'm doing alright, doc"), forget to describe flare-ups and worst-day functional loss (*DeLuca v. Brown*, 38 CFR § 4.59), miss secondary conditions (38 CFR § 3.310), or do not realize that hypertension and MGUS are in **38 U.S.C. § 1116** even though the August 27, 2026 print of **38 CFR § 3.309(e)** does not name them.

As a result, veterans receive ratings far lower than what the law and their medical reality support—or get denied outright because the examiner never heard the specific functional facts required by the Diagnostic Code (DC) and Disability Benefits Questionnaire (DBQ).

**VA Rating Tool (`VRT`)** solves this by giving every veteran a **private, ultra-simple, plain-English C&P Exam & Claim Prep Coach** on their own computer:
- **Zero-jargon, 1-step-at-a-time guided walkthrough** before their VA exam.
- **Deterministic regulatory & VA Math engine** backed by official **38 CFR Part 4**, **M21-1**, **DBQs**, and the presumptive lists for every era, not only herbicide service.
- **Hybrid RAG + Citation-Locked Gemini Coach** that explains *what the VA examiner looks for*, *which functional details matter most (range of motion, painful motion, flare-ups, frequency, occupational impact)*, and *which secondary or presumptive conditions to ask their doctor about*—without ever fabricating a regulation or crossing into unauthorized legal representation (38 CFR § 14.629).
- **Printable C&P Exam Prep Packet ("Cheat Sheet") & Veteran-Authored Symptom Log** the veteran can print in large type and carry directly into their appointment.

---

## 2. Target User Personas

### Persona A (Primary): "Arthur" — 74-Year-Old Vietnam Veteran (Zero Tech Background)
- **Context:** Served in Vietnam (1969–1970). Has hypertension, Type 2 diabetes, bilateral knee pain, ringing in the ears (tinnitus), and trouble sleeping. Uses a basic Windows or Mac computer (sometimes only knows how to click an icon on the Desktop). Vision is not great; hates tiny text, popups, and complex menus.
- **Pain Points:**
  - Gets overwhelmed by acronyms (`VASRD`, `DBQ`, `C&P`, `TDIU`, `38 CFR`).
  - Stoic in front of doctors—says "it's fine" instead of describing what happens on a bad flare-up day or how far he can bend before pain starts.
  - Doesn't know that his hypertension and diabetes are Agent Orange presumptives, or that diabetic neuropathy in his feet can be secondary to diabetes.
- **Needs from VRT:**
  - One big desktop icon → opens cleanly to a large-print, high-contrast screen.
  - Optional **"Read Aloud"** and **"Speak Instead of Typing"** buttons.
  - Simple questions in plain English ("On your worst days, how does your knee stop you from walking or climbing stairs?").
  - A **1-page Large-Print C&P Exam Cheat Sheet** he can print and bring to his appointment.

### Persona B (Secondary): "Maya" — Post-9/11 Veteran Filing Multiple & Secondary Claims
- **Context:** Comfortable with web apps; has PTSD, migraines, sleep apnea, and radiculopathy. Wants to check how VA Math + Bilateral Factor (§ 4.26(d)) affects her combined rating and understand how M21-1 evaluates secondary conditions.
- **Needs from VRT:**
  - The same percent check Arthur uses. She can pick the burn-pit path for a covered place. Sleep apnea is not a name this page prints from § 3.320. A missing name is not a no.
  - Fast condition lookup by Diagnostic Code (`DC 9411`, `DC 8100`, `DC 6847`).
  - Exact 38 CFR Part 4 rating bracket comparison (e.g., 30% vs 50% vs 70% mental health criteria).
  - Accurate VA Math & TDIU (§ 4.16) threshold calculator.

### Persona C (Tertiary): Volunteer VSO / Family Caregiver Helping a Veteran
- **Context:** Helping an elderly parent or fellow veteran prepare for an upcoming C&P exam. Needs to export a clean, chronological symptom & flare-up log and DBQ checklist without uploading private health data to random websites.

---

## 3. Core Product Goals & Success Metrics

| Goal | Measurable Acceptance Target |
|---|---|
| **Zero-Friction Senior Usability** | A first-time user can launch VRT, select a condition, complete a 5-question C&P prep walkthrough, and print/save their Exam Cheat Sheet in **≤ 10 minutes** with **0 terminal commands**. |
| **100% Citation Grounding** | **0 unverified CFR/DC citations**: every regulatory statement generated by Gemini must map to a retrieved `chunk_id` in the local SQLite VASRD/DBQ/M21-1 corpus, verified deterministically in Python. |
| **100% Deterministic VA Math** | Combined ratings (§ 4.25), bilateral factor + 2023 exclusion rule (§ 4.26(d)), and TDIU thresholds (§ 4.16(a)) match official VA tables on **100% of test vectors**. |
| **Local-First Privacy** | **0 bytes of veteran PII/PHI** (name, SSN, DOB, VA file number, raw medical records) ever leave the user's machine—even when Gemini API is enabled. |
| **Legal Compliance (38 CFR § 14.629)** | Clear educational/self-help framing; zero claim filing, zero legal outcome predictions, zero unauthorized representation. |

---

## 4. Non-Goals (Explicitly Out of Scope)

1. **NOT an accredited VSO / attorney / claims agent:** VRT does not file VA Form 21-526EZ, hold Power of Attorney, or charge fees for claim representation.
2. **NOT a medical diagnosis tool:** VRT does not diagnose conditions or write medical nexus opinions on behalf of a doctor; it helps veterans prepare *their own* symptom descriptions and understand what clinicians document on DBQs.
3. **NOT a cloud SaaS database:** VRT does not store veteran medical histories on external servers.
4. **NOT a custom LoRA / local GPU training pipeline:** As requested, VRT uses **deterministic Python + Local Hybrid RAG + Gemini API** (no local LoRA training required).

---

## 5. Key User Journeys

1. **First-Run Setup (60 seconds):** Double-click VRT → Welcome screen in 18pt+ text → Choose "Offline Only" or paste optional Gemini API key (with clear Free-vs-Paid privacy notice) → Ready.
2. **Service path:** The person can check percents with no place. They can also pick chronic disease, herbicide service (Vietnam is one place), burn pit or toxic exposure, Gulf War undiagnosed illness, Camp Lejeune, prisoner of war, radiation, ALS, or tropical disease. A match is not a grant. A miss is not a denial. Direct service connection stays open. The program does not file.
3. **C&P Exam Walkthrough ("Before Your Appointment"):** Veteran picks a condition (e.g., "Knee Pain", "PTSD", "Tinnitus", "Migraines") → VRT walks through the exact DBQ + VASRD criteria one question at a time → Explains *DeLuca* painful motion & worst-day flare-ups → Flags common mistakes ("Don't say 'I'm fine' when asked how you're doing—describe your worst days and what you can no longer do").
4. **VA Math & Secondary Condition Explorer:** Veteran enters current/expected ratings → Deterministic calculator shows exact combined rating, Bilateral Factor (§ 4.26(d) optimization), and TDIU (§ 4.16) eligibility, plus common **documented secondary links** (e.g., Diabetes → Peripheral Neuropathy) to discuss with their doctor.
5. **Print / Export C&P Exam Cheat Sheet:** Generates a clean, large-print PDF/HTML **1-Page Exam Prep Sheet** + **30-Day Symptom & Flare-Up Log** + **Personal Lay Statement Draft** (written in the veteran's own words) to bring to the appointment.
