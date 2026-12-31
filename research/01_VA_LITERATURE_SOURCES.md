# Verified VA Literature, Regulatory APIs, and Rating Math Sources

> Researched & verified for `VA_Rating_Tool` (VRT) on 2026-12-31.

## 1. eCFR API & Bulk XML (38 CFR Part 4 & Part 3)
- **eCFR Versioner API** (public REST, no API key required): `https://www.ecfr.gov/api/versioner/v1`
  - 38 CFR Part 4 (Schedule for Rating Disabilities) Full XML:
    - Current: `https://www.ecfr.gov/api/versioner/v1/full/current/title-38.xml?part=4`
    - Point-in-time: `https://www.ecfr.gov/api/versioner/v1/full/{YYYY-MM-DD}/title-38.xml?part=4`
  - 38 CFR Part 3 (Adjudication) Full XML:
    - Current: `https://www.ecfr.gov/api/versioner/v1/full/current/title-38.xml?part=3`
    - Point-in-time: `https://www.ecfr.gov/api/versioner/v1/full/{YYYY-MM-DD}/title-38.xml?part=3`
  - Supporting endpoints:
    - Structure JSON: `GET /api/versioner/v1/structure/{date}/title-38.json`
    - Versions JSON: `GET /api/versioner/v1/versions/title-38.json`
    - Search: `GET /api/search/v1/results`, `GET /api/search/v1/count`
    - OpenAPI spec: `https://www.ecfr.gov/developers/documentation/api/v1.json`
  - Requirement: Include `Accept-Encoding: gzip, deflate` on `/full/...` XML requests; respect `robots.txt`.
- **GPO GovInfo Bulk Data:** `https://www.govinfo.gov/bulkdata/ECFR` (wholesale `title-38` XML).
- **Presumptive Service Connection & PACT Act:**
  - **38 CFR § 3.307** (Chronic, tropical, POW, herbicide/Agent Orange presumptions): `https://www.ecfr.gov/current/title-38/chapter-I/part-3/subpart-A/subject-group-T8/section-3.307`
  - **38 CFR § 3.309** (Presumptive diseases — § 3.309(a) chronic, § 3.309(c) POW, § 3.309(d) ionizing radiation, § 3.309(e) herbicide agents): `https://www.ecfr.gov/current/title-38/chapter-I/part-3/subpart-A/subject-group-T8/section-3.309`
  - **PACT Act (Public Law 117-168, Aug 10, 2022):** Codified in **38 U.S.C. § 1119** (covered toxic-exposure veterans/locations/timeframes) and **38 U.S.C. § 1120** (burn pit / toxic exposure presumptive diseases). Note: statutory additions in §§ 1119–1120 can precede formal text codification in 38 CFR § 3.309; raters apply the statute + M21-1 directly.

## 2. VA M21-1 Adjudication Procedures Manual (KnowVA)
- **Portal:** `https://www.knowva.ebenefits.va.gov/`
- **Direct M21-1 TOC:** `https://www.knowva.ebenefits.va.gov/system/templates/selfservice/va_ssnew/help/customer/locale/en-US/portal/554400000001018/content/554400000073398/M21-1-Adjudication-Procedures-Manual-Table-of-Contents`
- **Role:** Internal procedural manual used by VA raters for Duty to Assist, C&P exam requests, secondary service connection, and rating procedures (agency procedural guidance, subordinate to 38 U.S.C. and 38 CFR).

## 3. Public VA Disability Benefits Questionnaires (DBQs)
- **Public DBQ Index:** `https://www.benefits.va.gov/compensation/dbq_public_forms.asp`
- **Private Medical Evidence Guidelines:** `https://www.benefits.va.gov/compensation/private_medical_evidence.asp`
- **VA Forms Search:** `https://www.va.gov/find-forms/` (for claim forms like VA Form 21-526EZ).
- **Restricted DBQs (not public; VA-trained C&P examiner only):** Initial PTSD, General Medical (initial/pension), Hearing Loss and Tinnitus, Former POW Protocol / Cold Injury Residuals.

## 4. Board of Veterans' Appeals (BVA) & CAVC Precedent
- **BVA Decisions Search:** `https://search.usa.gov/search?affiliate=bvadecisions`
- **VA Decision Reviews Hub:** `https://www.va.gov/decision-reviews/`
- **BVA Open Data Archives:** `https://catalog.data.gov/` (1992–present)
- **CAVC Court & Search:** `https://www.uscourts.cavc.gov` and `https://search.cavc.gov/`

## 5. VA Lighthouse APIs & Official Open-Source Repos
- **VA Lighthouse Developer Portal:** `https://developer.va.gov/` (Benefits Claims API v1 public OAuth 2.0, VA Forms API, Benefits Intake API, restricted Benefits Documents API).
- **Official VA GitHub:**
  - `https://github.com/department-of-veterans-affairs/vets-api`
  - `https://github.com/department-of-veterans-affairs/vets-api-clients`

## 6. Exact VA Rating Math & Secondary Service Connection
- **Combined Ratings Table (38 CFR § 4.25):** Sort highest to lowest; `Combined = A + B * (1 - A)`. Round **once** at the very end to nearest multiple of 10 (`5–9` rounds up, `1–4` rounds down).
- **Bilateral Factor (38 CFR § 4.26):** Compensable (≥10%) disabilities on both sides of paired extremities (arms, legs, paired skeletal muscles; excludes ears/eyes/internal organs). Combine paired sides via § 4.25, add 10% of that combined value, then combine as one disability.
- **38 CFR § 4.26(d) Exception (effective April 2023):** If applying the bilateral factor yields a lower final combined rating than excluding one or more bilateral disabilities (due to rounding), VA must exclude them and combine separately for the evaluation **most favorable to the veteran**.
- **Secondary Service Connection (38 CFR § 3.310):**
  - `§ 3.310(a)` Causation: condition proximately due to or the result of a service-connected disability.
  - `§ 3.310(b)` Aggravation: non-service-connected condition aggravated beyond natural progression by a service-connected disability.
