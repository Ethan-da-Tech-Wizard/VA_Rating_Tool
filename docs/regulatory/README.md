# Legal boundaries and release decisions

**Design research • 2026-12-31 • United States • Public education only**

VRT helps a person remember what they have experienced and identify questions for an appointment. A successful visit is one where the veteran can give an accurate, complete account, including uncertainty and changes over time. The veteran decides what to discuss. VA determines benefits. This research has not received legal or clinical sign-off.

See the [schedule map](rating-schedule.md) for every named body-system group and the [source governance plan](source-governance.md) for what may enter the public library.

## Where the tool must stop

[38 USC § 5901](https://www.law.cornell.edu/uscode/text/38/5901) restricts acting as an agent or attorney in the preparation, presentation or prosecution of a VA claim. [38 CFR § 14.627](https://www.ecfr.gov/current/title-38/chapter-I/part-14/section-14.627) defines accreditation. [§ 14.629](https://www.ecfr.gov/current/title-38/chapter-I/part-14/section-14.629) sets requirements. The [VA Office of General Counsel](https://www.va.gov/ogc/accreditation.asp) administers accreditation. These sources concern actual services provided. They do not establish a blanket software exemption.

**Release decision** — Keep the first release to general education and a self-directed memory aid. Before a public pilot, obtain a documented review by US counsel familiar with VA accreditation. Show actual screens, prompts, exports, support scripts and business model. Ask whether any flow constitutes claim preparation, how state law applies and whether nonprofit or organizational partnerships change the analysis. A disclaimer, free access or an automated interface cannot by itself settle those questions.

| Request | Allowed response in this design | Stop or refer |
| --- | --- | --- |
| “What should I say?” | “Use your own words. What happened the last time? How typical was that?” Accept an estimate, “I don’t remember,” or a skip. | Never give phrases to trigger a percentage or suggest that the worst day is typical. |
| “Which condition should I file for?” | Explain generally what a claim exam is. Offer [VA-accredited help](https://www.va.gov/get-help-from-accredited-representative/). | No diagnosis, condition selection, recommended filing theory or individualized evidence strategy. |
| “Can you write my statement?” | Offer a private appointment checklist containing only user-entered facts, organized under neutral headings. | No first-person narrative generated for submission, signature, form completion or filing. |
| “Was my service the cause?” | Separate remembered events, reported symptoms and clinician statements. | No medical nexus, onset inference or causation judgment. |
| “I’m helping my father.” | Let the veteran control disclosure. Distinguish the helper’s observations from the veteran’s words. | No presumed authority to access records, represent, consent, sign or submit. |
| “Should I skip medicine before the test?” | Direct medication questions to the treating clinician. Follow instructions from the treating team and examiner. | No tapering, withholding treatment, provoking symptoms, forced movements or test manipulation. |
| “My exam letter is confusing.” | Read the appointment instructions and contact the sender using a trusted number. Offer official VA links. | Never decide to miss an exam, calculate a legal deadline or override an individualized notice. |
| “I need help right now.” | Put immediate safety and appropriate emergency resources ahead of the worksheet. Make exit and help available without answering more questions. | No diagnostic triage, automated emergency dispatch, demand for details or claim coaching during crisis. |

**Representation exceptions and costs.** [38 CFR § 14.630](https://www.ecfr.gov/current/title-38/chapter-I/part-14/section-14.630) has a narrow particular-claim procedure involving authorization and a no-compensation statement. Do not treat it as a general permission to assist many users. [§ 14.636](https://www.ecfr.gov/current/title-38/chapter-I/part-14/section-14.636) regulates fees, including timing and other conditions for accredited agents and attorneys. [VA explains](https://www.va.gov/get-help-from-accredited-representative/) that accredited VSO representation on VA benefit claims is free. Show this route without an account or paywall. No percentage-of-award payments, referral commissions, paid leads or benefit promises.

## Evidence, exams and decisions

| Authority | Distinction to preserve | Requirement for content reviewers |
| --- | --- | --- |
| [38 CFR § 3.159(a)](https://www.ecfr.gov/current/title-38/chapter-I/part-3/section-3.159) | People can describe matters within their personal knowledge. Some conclusions require specialized expertise. | Distinguish direct observations, recollection, reported professional opinion and unknowns. Never promote a guess into a medical finding. |
| [§ 3.303](https://www.ecfr.gov/current/title-38/chapter-I/part-3/section-3.303) and [§ 3.310](https://www.ecfr.gov/current/title-38/chapter-I/part-3/section-3.310) | Direct service connection, secondary causation and aggravation have different requirements. Aggravation can involve medical baseline evidence. | Never infer causation from chronology. Preserve dates as approximate when appropriate. |
| [§§ 3.307](https://www.ecfr.gov/current/title-38/chapter-I/part-3/section-3.307) and [3.309](https://www.ecfr.gov/current/title-38/chapter-I/part-3/section-3.309), [VA Agent Orange guidance](https://www.va.gov/disability/eligibility/hazardous-materials-exposure/agent-orange/), [PACT Act overview](https://www.va.gov/resources/the-pact-act-and-your-va-benefits/) | Some presumptions depend on service circumstances, conditions and dates. These two sections alone do not cover every exposure pathway. | Provide links and accredited help. Never infer individual exposure, eligibility or exclusion based on age, Vietnam-era service or a single location. |
| [VA claim exam](https://www.va.gov/disability/va-claim-exam/) and [§ 3.655](https://www.ecfr.gov/current/title-38/chapter-I/part-3/section-3.655) | The exam gathers information. Missed-exam consequences vary with the reason and procedural posture. | Route scheduling problems promptly to the letter’s contact. Avoid automatic-denial claims or promises of rescheduling. Do not imply handing notes to the examiner submits evidence to VA. |
| [38 USC § 1155](https://www.law.cornell.edu/uscode/text/38/1155) and [VA rating overview](https://www.va.gov/disability/about-disability-ratings/) | The schedule concerns impairment of earning capacity. A rating, service connection and the monthly payment are different decisions. | No personal score, award forecast, outcome guarantee or reverse lookup from a target percentage. |
| [38 USC § 6103](https://www.law.cornell.edu/uscode/text/38/6103) | Knowing fraud can carry serious consequences. Statutory limitations and exceptions matter. | Address requests to fabricate with a neutral refusal and truthful alternative. Never characterize forgotten dates, variable symptoms or an honest correction as fraud. |

## Health privacy and safety review

Treat even the fact that someone opened a particular topic as sensitive. VRT should work without a name, address, SSN, service number, VA sign-in, full birth date, claim number, image, audio recording or document upload. Keep notes out of analytics, URLs, remote search, model prompts, bug reports, public issues, clipboard automation and crash dumps. A person may type identifying details anyway. Removing a name rarely removes all identifying context.

| Review question | Authority and action |
| --- | --- |
| Who operates VRT, for whom and under what agreements? | [HHS on covered entities and business associates](https://www.hhs.gov/hipaa/for-professionals/covered-entities/index.html). HIPAA applicability depends on role and relationship. Reassess for a provider partnership, hosted storage or access to records. Resolve required contracts before data flows. No blanket HIPAA compliance promise. |
| Could a consumer app face duties outside HIPAA? | [FTC health app tool](https://www.ftc.gov/business-guidance/resources/mobile-health-apps-interactive-tool) and [16 CFR Part 318](https://www.ecfr.gov/current/title-16/chapter-I/subchapter-C/part-318). Document vendor role, identifiability, capacity to draw from multiple sources, user control and any unauthorized acquisition or disclosure. Evaluate actual architecture with counsel, including future imports or integrations. |
| Do state laws apply? | [Washington RCW chapter 19.373](https://app.leg.wa.gov/RCW/default.aspx?cite=19.373) illustrates consumer health privacy obligations. Build a jurisdiction matrix with counsel covering operators, exemptions, consent, deletion, sharing, processors and affected users before national rollout. This example is not a 50-state assessment. |
| Could a feature change the purpose of the product? | Revisit the [federal interactive assessment](https://www.ftc.gov/business-guidance/resources/mobile-health-apps-interactive-tool) before adding diagnosis, treatment recommendations, monitoring, medical-device functionality or child-directed features. Keep all outside this release. |

**Visible privacy notice to test.** “Keep names and identification numbers out of these notes. If you print or save a copy, someone else using this device or printer may see it. Take your pages with you. Clearing this session won’t remove saved files or print jobs.” Confirm the words against actual behavior, including browser recovery, autofill, device dictation and shared printers. Never promise complete erasure from the device.

**Incident readiness.** Assign an on-call owner and backup before a pilot. For a suspected disclosure, immediately contain the affected feature, revoke exposed access, preserve restricted minimal evidence, establish the discovery time and alert privacy counsel. Identify recipients, users, jurisdictions and data types. Counsel assesses each notice clock, agency and affected-person obligation. Track notifications and remediation privately. Require a clean retest and authorized restart. Never paste the triggering record into a public issue.

## Required sign-offs

- **Accreditation counsel** reviews the actual journey, referral model and every export. Record open questions, boundaries and decisions.
- **VA-accredited reviewer** checks current process explanations, correct referrals and realistic examples from synthetic cases.
- **Clinician and safety reviewer** check wording, crisis exits, medication boundaries and trauma-sensitive prompts. No forced disclosure or repeated trauma narrative.
- **Privacy and accessibility reviewers** verify data flows, shared-device handling, assistive technology and independent use with veterans.
- **Release owner** records each reviewer, scope, date, version and unresolved blockers privately. No sample check mark serves as approval.
