# 09 — Security, Privacy & Legal Compliance Specification: VA_Rating_Tool (VRT)

**Project:** `VA_Rating_Tool` (`VRT`)  
**Last Updated:** 2026-12-31  

---

## 1. Legal & Accreditation Boundaries (38 U.S.C. §§ 5901, 5904, 5905; 38 CFR §§ 14.629, 14.636)
- **Strict Self-Help Educational Boundary:** VRT is 100% free, open-source educational preparation software.
- **Hard Guardrails:**
  1. **Never** submits VA forms, connects to VBMS, or establishes Power of Attorney.
  2. **Never** drafts individualized legal briefs or medical nexus opinions.
  3. **Never** charges fees or suggests paid unaccredited "claim coaches" (displays an anti-claim-shark warning + direct link to free VA-accredited VSOs: `https://www.va.gov/ogc/apps/accreditation/index.asp`).

## 2. Veteran PII/PHI Privacy & Pre-LLM Redaction (38 U.S.C. §§ 5701, 7332; HIPAA Safe Harbor)
- **Local-First Storage:** All veteran symptom notes and saved prep packets remain strictly on the veteran's local disk (`~/.vrt_data/vault.db`, owner-only `0600` permissions) with a 1-click **"Delete All My Data"** button.
- **Mandatory Pre-LLM Redaction Gate:**
  - Before **any** text is sent to Gemini API (especially Free Tier, which lacks a HIPAA BAA and may be reviewed/used for training by Google), `vrt/privacy/redactor.py` deterministically redacts all **18 HIPAA Safe Harbor identifiers**:
    - SSN (`\d{3}-\d{2}-\d{4}`), VA File / C-File numbers, DoD EDIPI (10-digit IDs), MRNs
    - Full names (user-entered profile name + common patterns), street addresses, ZIP codes
    - Exact dates (month/day stripped -> year only), phone numbers, emails, URLs, IPs
  - Replaced with placeholders (`[VETERAN_NAME]`, `[SSN_REDACTED]`, `[DATE_YEAR]`).
- **100% Offline Mode:** Users can toggle **Offline Mode** (`ollama` local model or **No-AI Deterministic Mode**) where **zero bytes** ever leave the computer.

## 3. Repository & Supply-Chain Security
- `.gitignore` strictly excludes `*.db`, `.env`, `*api_key*`, `vault*`, and user data directories.
- All external downloads (eCFR XML, DBQ PDFs) verify HTTPS + SHA-256 checksums.
- Public GitHub repo (`Ethan-da-Tech-Wizard/VA_Rating_Tool`) must pass `magi_github_push_gate.py pre-push` and `post-push` CI with **zero secrets**.
