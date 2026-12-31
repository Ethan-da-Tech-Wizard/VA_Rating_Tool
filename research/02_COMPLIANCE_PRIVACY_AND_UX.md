# Verified Compliance, Privacy/Redaction, and Accessibility Standards

> Researched & verified for `VA_Rating_Tool` (VRT) on 2026-12-31.

## 1. VA Accreditation & Unauthorized Practice of Law (UPL) Boundaries
- **38 U.S.C. § 5901 & 38 CFR § 14.629(b)(1):** Prohibits assisting a claimant in the *preparation, presentation, or prosecution* of a VA benefits claim without formal VA Office of the General Counsel (OGC) accreditation (VSO representative, claims agent, or attorney).
- **38 U.S.C. § 5904(c)(1) & 38 CFR § 14.636(c):** Prohibits charging any fee for services provided before VA issues notice of an initial decision on a claim.
- **Permissible Self-Help Software Scope (What VRT DOES):**
  - Explains publicly available 38 CFR Part 4 (VASRD) rating criteria, M21-1 procedures, and public DBQs in plain language.
  - Provides neutral, veteran-controlled symptom-logging, flare-up tracking, and C&P exam prep checklists.
  - Computes deterministic VA math (38 CFR § 4.25, § 4.26(d)) and links to free VA-accredited VSOs (`https://www.va.gov/ogc/apps/accreditation/index.asp`).
- **Prohibited Scope (What VRT NEVER DOES):**
  - Never drafts claim-specific legal briefs or individualized nexus letters.
  - Never fills out or submits VA forms (e.g., 21-526EZ) or connects to VBMS on a veteran's behalf.
  - Never establishes Power of Attorney (21-22/22a), guarantees a rating increase, or charges any fee.
- **Anti-Claim-Shark Notice (38 U.S.C. § 5905):** Display a prominent plain-English notice that VRT is free educational self-help software and warn veterans never to pay unaccredited "claim coaches" upfront or back-pay percentage fees.

## 2. Veteran PII/PHI Privacy & Pre-LLM Redaction
- **Statutes:** **38 U.S.C. § 5701** (VA claim file confidentiality), **38 U.S.C. § 7332** (heightened nondisclosure for substance use, HIV, sickle cell), **Privacy Act of 1974 (5 U.S.C. § 552a)**, and **HIPAA Safe Harbor (45 CFR § 164.514(b)(2))** (18 identifiers).
- **Local-First Rule:** Veteran inputs, symptom logs, and C&P prep sheets live strictly on the veteran's own machine (local SQLite/vault) with a 1-click "Delete All My Data" button.
- **Pre-LLM Redaction Gate:** Before any prompt is sent to an external API (e.g., Gemini API), deterministic local scrubbing strips SSNs, VA C-File numbers, DoD EDIPI, exact DOBs/service dates, full names, addresses/ZIPs, phone/email, and MRNs, replacing them with placeholders (`[VETERAN_NAME]`, `[SSN_REDACTED]`).
- **API Reality Note:** Consumer/free-tier Gemini API keys do not carry a HIPAA BAA; therefore, **zero raw PII/PHI** may ever be sent to a free-tier cloud LLM. (Offline Ollama mode keeps 100% of queries on-device.)

## 3. Elderly / Vietnam-Era Veteran Accessibility (WCAG 2.2 AAA + Plain Language)
- **Visual Contrast (WCAG 2.2 SC 1.4.6 AAA):** Minimum **7:1** contrast for normal text, **4.5:1** for large text.
- **Typography & Spacing (SC 1.4.12):** Minimum **18px** body text, medium/semibold weights, line-height ≥ **1.5×**, paragraph spacing ≥ **2×**.
- **Motor & Target Size (SC 2.5.5 AAA):** All buttons/controls ≥ **44 × 44 CSS px** (easy for tremors/arthritis).
- **Reading Level (Plain Writing Act of 2010 & SC 3.1.5 AAA):** Target **6th-grade reading level**, active voice, immediate plain-English explanations for VA jargon (`C&P exam`, `DBQ`, `VASRD`, `nexus`).
- **Printable C&P Cheat Sheet:** Dedicated `@media print` high-contrast black-on-white 1–2 page summary (`≥14pt` print font) veterans can bring to their in-person C&P exam.
