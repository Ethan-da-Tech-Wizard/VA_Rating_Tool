# VRT | Owner review packet

**Decision requested:** Is a private appointment walkthrough with a paper alternative the right first product? This packet supports a design review only. No one has authorized implementation, tested a working app or signed off on legal or clinical suitability.

## A five-minute review

Imagine a veteran has a paper notice and wants to remember what happened on a recent outing. Start with [the worksheet](review/Appointment-worksheet.rtf). Can they explain what changed, what they can still do, what varies and what they do not remember without a prompt suggesting a particular answer? Can they tell who will receive the page?

Next read the [proposed screens](docs/review/02-FRD-walkthrough.md) through F15. Try canceling print, changing a detail and leaving the computer. If that feels difficult, simplify it on paper before spending time on software.

## Requirements first

| Order | Document | Decision to make |
|---|---|---|
| 1 | [Product requirements and scope lock](docs/review/01-PRD-and-scope.md) | Confirm audience, limits, independent-use criteria and deferred features |
| 2 | [Functional requirements and interface text](docs/review/02-FRD-walkthrough.md) | Review all 20 functions and accessibility expectations |
| 3 | [System requirements and data boundaries](docs/review/03-SRD-data-and-safety.md) | Review 12 system contracts, record definitions, privacy limits and recovery |
| 4 | [Milestones and risk register](docs/review/04-milestones-risks.md) | Assign accountable roles and decide which risks stop release |
| 5 | [Test scenarios and traceability](docs/review/05-validation-and-trace.md) | Check 28 prospective tests and the paper usability protocol |

## Evidence and technology review

- **Veteran experience.** [Appointment guide](docs/guide/APPOINTMENT.md), [evidence, exposure and review guide](docs/guide/CLAIMS.md), [forms and official sources](docs/guide/SOURCES.md).
- **Source accuracy.** [Boundaries and privacy](docs/regulatory/README.md), [rating schedule map](docs/regulatory/rating-schedule.md), [source review and withdrawal](docs/regulatory/source-governance.md).
- **Technology.** [Architecture and Gemini decision](docs/architecture/DECISION.md), [reuse and licenses](docs/architecture/REUSE.md), [retrieval and evaluation](docs/architecture/RETRIEVAL.md).

These references are a curated starting library. No complete copy of federal law, manual, case database or live retrieval index is bundled.

## Then walk through the pseudocode

1. [D · Start, choose a route, get help and exit](pseudocode/review/01-session.md)
2. [N · Record observations, review, print and recover](pseudocode/review/02-notes.md)
3. [C · Review content, retrieve local guidance and withdraw stale material](pseudocode/review/03-content.md)
4. [Q · Validate, decide on a release and handle incidents](pseudocode/review/04-assurance.md)

## Resolving differences among drafts

The linked review documents are the proposed baseline. Preserve the earlier studies for comparison. Where they disagree with this packet, use the decisions below for owner review.

| Earlier proposal | Current recommendation | What could reopen it |
|---|---|---|
| Cloud advisor reading scrubbed personal questions | No external personal prompts. Approved cards and local browsing | Separate public-only editorial experiment with measured benefit and terms review |
| Rating estimates, payment tables and simulated claim outcomes | Link to VA's official explanations. No individualized prediction | A separate, independently validated educational project for already assigned ratings |
| Vault, medical record uploads or stored symptom history | Volatile session and intentional paper output | Demonstrated need, user control, independent privacy and recovery review |
| Claims packet or drafted lay statement | Literal personal appointment notes only | Accredited and legal review before changing scope |
| Voice services or assumed AAA compliance | Accessible controls and assistive technology testing with AA as target | Independent user testing, accessibility audit and documented data path |
| “Compliant” or “verified” labels in draft studies | No legal clearance or validated performance assumed | Named reviewers, applicable law and evidence tied to a specific release |

**Earlier proposals only:** numbered files 01–09 directly under docs, top-level pseudocode files, raw research notes and resource manifests. They are neither approved instructions for veterans nor a build authorization. Do not ingest these drafts into a factual answer library.

## Decision log

| Question | Proposed answer | Status |
|---|---|---|
| Product scope | Appointment preparation and neutral education only | Owner review pending |
| Platform | Simple accessible offline-capable browser interface plus paper | Device and distribution tests pending |
| Persistence | Session only, no tracking or automatic export | Privacy review pending |
| AI | No model required in the first release | Optional research deferred |
| Guidance | Human-reviewed official sources with dated withdrawal process | Expert sign-off pending |
| Publication | Independent planning documents only | Rights and support review required before software distribution |
| Start coding | Hold until the owner has reviewed the full packet and explicitly authorizes a named milestone | Closed |

Record future decisions with date, reviewer role, scope, accepted version, unresolved questions and reason. A Git commit does not signify approval.
