# 06 — VA Regulatory & Literature Corpus Specification: VA_Rating_Tool (VRT)

**Project:** `VA_Rating_Tool` (`VRT`)  
**Last Updated:** 2026-12-31  

---

## 1. Authoritative Data Sources & Ingestion Endpoints

| Source | Authority Level | Official Endpoint / Location | What It Provides to VRT |
|---|---|---|---|
| **38 CFR Part 4 (VASRD)** | Binding Federal Regulation | `https://www.ecfr.gov/api/versioner/v1/full/current/title-38.xml?part=4` (GPO fallback: `govinfo.gov/bulkdata/ECFR`) | Exact Diagnostic Codes (`DC xxxx`), symptom criteria for 0%–100%, Combined Ratings Table (§ 4.25), Bilateral Factor (§ 4.26 & § 4.26(d)). |
| **38 CFR Part 3 (Adjudication)** | Binding Federal Regulation | `https://www.ecfr.gov/api/versioner/v1/full/current/title-38.xml?part=3` | Service connection rules, § 3.307 & § 3.309 presumptives (Agent Orange, POW, radiation), § 3.310 secondary causation/aggravation, § 3.159 Duty to Assist. |
| **PACT Act (Pub. L. 117-168)** | Binding Federal Statute | **38 U.S.C. §§ 1119–1120** (`uscode.house.gov` / VA.gov PACT Act rules) | Burn pit & toxic exposure presumptive conditions and covered locations/eras (applied even before eCFR text updates). |
| **VA M21-1 Adjudication Manual** | Agency Procedural Guide | `https://www.knowva.ebenefits.va.gov/` (M21-1 TOC) | How VA raters evaluate C&P exams, inadequate exams, lay evidence, flare-ups (*Sharp v. Shulkin*), and functional loss (*DeLuca v. Brown*). |
| **Public VA DBQs** | Official Exam Forms | `https://www.benefits.va.gov/compensation/dbq_public_forms.asp` | Exact questions & objective measurements examiners check during C&P exams (excluding restricted Initial PTSD, General Medical, Hearing/Tinnitus, Former POW). |
| **BVA & CAVC Decisions** | Appellate / Binding Precedent | `https://search.usa.gov/search?affiliate=bvadecisions`, `https://search.cavc.gov/`, `LLTLab/VetClaims-JSON` | Real-world examples of why claims succeed or get remanded (e.g., examiner failed to address flare-ups or range of motion after repetitive use). |

---

## 2. Exact VA Rating Math Rules (Engine Spec)

### 2.1 Combined Ratings Table (38 CFR § 4.25)
1. Sort all compensable ratings (`10` to `100`) from **highest to lowest**.
2. Start with `remaining_efficiency = 100.0`, `combined = 0.0`.
3. For each rating `r`:
   - `contribution = remaining_efficiency * (r / 100.0)`
   - `combined += contribution`
   - `remaining_efficiency -= contribution`
4. **Single Final Rounding:** Round `combined` **once** at the very end to the nearest multiple of 10 (`x % 10 >= 5` rounds up; `1–4` rounds down).

### 2.2 Bilateral Factor & April 2023 Exception (38 CFR § 4.26 & § 4.26(d))
1. Applies when compensable (≥10%) disabilities affect **both** sides of paired extremities (left + right arms, left + right legs, or paired skeletal muscles; **never** ears/eyes/internal organs).
2. Combine the paired extremity ratings via § 4.25 (unrounded), add **10% of that combined value** (`val * 1.10`), round to nearest integer per VA table, and treat as one single disability in the § 4.25 sort.
3. **38 CFR § 4.26(d) Mandatory Check (Effective April 2023):**
   - If applying the bilateral factor lowers the final rounded rating (can happen near 95%→100% thresholds when a single high rating would otherwise be pulled down), VRT **must** compute subsets excluding one or more bilateral ratings and return the **highest legally valid final rating**.

---

## 3. High-Impact Presumptive & Secondary Knowledge Base
- **Vietnam / Agent Orange (38 CFR § 3.307(a)(6), § 3.309(e), PACT Act):** Type 2 diabetes mellitus, ischemic heart disease, hypertension (added by PACT Act), peripheral neuropathy (early-onset), Parkinson's disease, prostate cancer, respiratory cancers, soft-tissue sarcomas, chloracne, Hodgkin's, non-Hodgkin's lymphoma, multiple myeloma, AL amyloidosis, hypothyroidism, bladder cancer, Parkinsonism.
- **Key Secondary Links (38 CFR § 3.310):**
  - *Diabetes Type 2* → Peripheral neuropathy, diabetic retinopathy, erectile dysfunction (SMC-K), nephropathy, hypertension.
  - *PTSD / Mental Health* → Obstructive sleep apnea (aggravation/causation), GERD, migraines, bruxism/TMJ, hypertension.
  - *Knee / Ankle / Hip Injury* → Contralateral joint strain (altered gait), lumbar spine strain, radiculopathy.
  - *Lumbar / Cervical Spine* → Upper/lower extremity radiculopathy (sciatica), which can trigger bilateral factor if both legs/arms are affected!
