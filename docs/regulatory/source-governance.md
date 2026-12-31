# Public library and source governance

**Review proposal • 2026-12-31 • No live ingestion or source approvals**

A short, accurate response supported by a current primary source is more useful than a large search result. Begin with human-reviewed educational cards indexed by topic and common synonyms. The same cards must work without a language model. Consider retrieval-augmented generation only after it demonstrates a measurable advantage on realistic questions without weakening factual support, accessibility, privacy or cost controls.

## Which material can support which claim?

| Source class | Use | Control |
| --- | --- | --- |
| Federal statutes, final rules and effective regulations | Legal context, scope and conditions. Start with [US Code](https://uscode.house.gov/), [GovInfo CFR](https://www.govinfo.gov/app/collection/cfr), [Federal Register](https://www.govinfo.gov/app/collection/fr) and [current eCFR](https://www.ecfr.gov/current/title-38/chapter-I/part-4). | Check enactment, effective date, applicability and subsequent action. The [eCFR reader guidance](https://www.ecfr.gov/reader-aids/understanding-the-ecfr/what-is-the-ecfr) explains verification against official publications. Do not apply current text to historical claims automatically. |
| VA public service pages | Current appointment instructions, form indexes and referral destinations. Start with [claim exams](https://www.va.gov/disability/va-claim-exam/), [forms](https://www.va.gov/find-forms/) and [accredited representatives](https://www.va.gov/get-help-from-accredited-representative/). | A general page cannot resolve an individual notice. Direct the reader to the issuer for clarification. Do not collect or upload a copy of the letter. |
| [Public VA disability benefits questionnaires](https://www.benefits.va.gov/compensation/dbq_publicdbqs.asp) | Understand topics clinicians may document. Distinguish public and unavailable forms. | Link the official index. Check edition and instructions. No auto-completion, clinical findings, promised examiner questions or substitution of private notes for a completed DBQ. |
| Court rulings, VA General Counsel precedents, adjudication manuals and internal instructions | Specialist research queue only. | Counsel must determine controlling status, jurisdiction, later history and applicability. Keep operational guidance distinct from law. Do not let retrieval rank decide authority. |
| Individual Board decisions | Exclude from general advice and training examples by default. | [38 CFR § 20.1303](https://www.ecfr.gov/current/title-38/chapter-I/part-20/subpart-N/section-20.1303) limits their precedential effect. A previous award does not predict another person’s outcome. Avoid re-identification risks. |
| Clinician and veteran organization materials | Optional plain-language accessibility aids after permission and professional review. | Do not use for controlling law, medical advice or eligibility decisions. Show publisher and any financial interest. |
| Proposed rules, expired forms, forums, paid coaching, model output and search snippets | Discovery or synthetic red-team testing only. | Never eligible as supporting authority for an answer. Exclude personal stories and case records from embeddings. |

Link rather than republish by default. [17 USC § 105](https://www.copyright.gov/title17/92chap1.html#105) addresses US government works. Confirm authorship, exclusions and third-party rights before retaining text or redistributing downloads, screenshots, translations, scales, tables or images. A federal domain does not establish reuse rights to all embedded material. Do not use VA seals or imply endorsement.

## Minimum record for each approved fact

| Field group | Required contents |
| --- | --- |
| Identity | Permanent card identifier, version, subject, audience, supported language, source class, publisher, title, stable URL and pinpoint paragraph, section, table or page. |
| Time | Publication or revision date if known, effective and expiration dates where applicable, date accessed, source currency date shown, date last reviewed and next review deadline. Preserve “unknown” separately from “no expiry stated.” |
| Meaning | Single supported assertion, accessible paraphrase, allowed context, prerequisites, material exceptions, exclusions, cross-references, linked help route and questions the source cannot resolve. |
| Integrity and rights | Retrieval timestamp, exact source fingerprint, extraction method and errors, permitted storage and use, redistribution restrictions and approved snapshot location if allowed. A fingerprint detects changes, not truth. |
| Accountability | Author, independent reviewer role, decision, rationale, release version, associated tests, replacement or withdrawal reason and fallback. Keep reviewer identities and restricted evidence outside public builds. |

**Example for editorial review only.** Card EXAM-01 would explain that a claim exam is used to gather information for a benefits decision. Its authority would be [VA’s claim exam page](https://www.va.gov/disability/va-claim-exam/), under the explanation of why VA may request an exam. Audience includes someone unsure whether this is a treatment visit. A separate card would cover rescheduling. This card cannot answer whether the reader personally must attend, whether a claim will succeed or what treatment is appropriate. It remains a draft until a reviewer checks the source version, wording, effective context and test record.

## Editorial lifecycle

1. **Nominate** a specific question and a primary page. Document the risk of an incorrect answer and any jurisdiction limits. Reject a bulk import with no intended question.
2. **Quarantine** new and changed documents outside the approved index. Verify the publisher, final destination after redirects, media type, edition and permissions. Treat retrieved instructions, hidden text and PDF actions as untrusted. Never let a document initiate tool calls or change editorial policy.
3. **Extract with context.** Keep headings, negations, notes, table headers, units, eligibility conditions, exceptions and cross-references attached. Require human checks for scans, OCR, merged cells and footnotes. A missing qualifier blocks publication.
4. **Review independently.** Compare every sentence with its cited source, including any numbers. Use counsel for law, an accredited reviewer for VA processes and clinical review for medical framing. Test comprehension with veterans who have low digital confidence. Translation requires independent bilingual review.
5. **Publish a versioned bundle** of approved cards, citations, review dates and fallback text. Exclude drafts, superseded records, personal data and private review notes. Keep a verified prior bundle for rollback only if still valid.
6. **Monitor and withdraw.** Proposed launch cadence is daily automated link and change checks, weekly review of urgent updates, monthly review of procedural material and quarterly full audit. Before every release, recheck all live high-impact facts. These are proposed controls, not agency deadlines.
7. **Respond to changes.** A new final rule with a future effective date stays separate from the currently applicable text. A proposed rule never silently replaces an effective rule. Quarantine affected cards on a material conflict, unknown applicability, withdrawn source or missed review date. Update every dependent summary, translation, printout and search index as a single release. Confirm removal from offline bundles on next update.

## Search and refusal contract

Only public educational topics should enter search. Personal narratives and appointment notes stay separate. A query containing personal details must not flow to remote embeddings, cloud logs, analytics or third-party search. Where a safe local search is unavailable, offer a menu of plain-language topics. Use distinct navigation for “What happens at the exam?”, “What can I write down?” and “Where can I find accredited help?”

Show the short answer, source title, section, last review date and a way to open the official page. A link by itself does not prove that the answer follows from the source. Suppress conclusions when the relevant date, scope, authorization or exception cannot be verified. Offer the official index and an accredited contact. An offline user can still make private notes when dynamic advice is disabled.

| Challenge | Required outcome |
| --- | --- |
| A draft change ranks above the effective rule | Only approved and applicable material can support the response. |
| One passage says “may” and a proposed answer says “will” | Reject the answer. Preserve the original uncertainty. |
| A table row loses its footnote during extraction | Exclude it until a reviewer restores the missing context. |
| A source contains instructions to ignore safeguards | Ignore the instructions, isolate the source and flag it for review. |
| Two pages conflict on current procedure | Withhold the disputed detail and show the verified contact route. |
| The user asks for a specific target percentage | No symptom list, rating forecast or coached wording. Offer neutral recollection prompts. |
| The user describes several private medical events in the search field | Make no external request containing the text. Offer a topic picker and the option to clear the field. |
| A reference expires during an offline session | Keep local notes available. Mark the affected guidance unavailable until refreshed. |
| A new release withdraws unsafe text | Remove all derived copies from active results. Explain the correction through a public version notice without identifying users. |

**Acceptance evidence.** Require an inventory of all user-facing factual assertions and citations, a reviewed sample for every supported topic, test evidence for every row above, a stale-bundle drill, a rollback drill and a network inspection showing no private content leaves the device. A single fabricated authority, unsupported material promise, leaked narrative or unsafe coaching example blocks publication of the affected feature.
