# Delivery plan and risk register

**All stages proposed.** Only D0 and the subsequent written pseudocode review are in scope today. All build and pilot gates are closed. Estimate after platform and staffing decisions. The offline design has zero model calls. Review labor, accessible testing, distribution, maintenance and support still have costs.

## Manageable stages

| Stage | Owner role | Deliverable and dependency | Exit evidence | If blocked |
|---|---|---|---|---|
| D0 | Product editor | Scope, sources, paper walkthrough, requirements and risks | Owner can identify the recommended path, alternatives and undecided issues | Narrow to worksheet and official links |
| D1 | Technical reviewer | Written pseudocode after D0 documents, scenarios and trace matrix | Trace every requirement to a flow and expected result. Preserve opposing designs separately | Correct missing states and retest by hand |
| D2 | Product owner, accredited reviewer, counsel, privacy and accessibility specialists | Review D0–D1 and the actual text to be presented | Record named approvals, limitations, planned support, distribution, rights and authority to code | Return to D0. Approval for documentation does not authorize implementation |
| P1 | Research lead | Paper-only walkthrough with synthetic scenarios after applicable review | Observed task results and revised plain language, including older users and disabled participants | Remove unnecessary steps, repeat with fresh participants |
| B1 | Engineering | Only after explicit go-ahead, implement offline navigation, notes, print and erase without lookup | Demonstrate F01–F16 and F18–F20 offline with no personal network traffic | Fall back to paper, block publication |
| B2 | Content owner | Add small reviewed resource set and deterministic lookup after source approval | F17, source expiry, withdrawal and search tests. Initial topics are exams, evidence, help, review options and uncertainty | Ship only separately reviewed static materials if approved |
| V1 | Independent testers | Privacy, security, legal, accessibility, content and performance validation | Complete release evidence, no open critical defects, successful rollback and owner acceptance | Block pilot until resolved |
| P2 | Pilot lead | Limited supported pilot, no real records required, voluntary participation | Review tasks, harms, confusion and support burden. Provide withdrawal procedure | Suspend and issue correction plan |
| R1 | Release owner | Approve named build, support contacts, refresh dates and incident coverage | Publish version, scope, known limits and validated installation routes | Keep pilot private |
| L1 | Operations | Review each release and official change, run monthly link triage and quarterly content review at minimum | Evidence log, public errata, accessible replacement instructions and documented retirement | Suppress overdue content. Retire the release if support lapses |
| X1 | Separate research lead | Optional comparison of public-only AI or retrieval alternatives after measured need | Meet [evaluation gates](../architecture/RETRIEVAL.md), counsel and budget approval | Keep deterministic edition |

## Risk register

Likelihood H/M/L is a planning judgment. Impact C means stop or recall for suspected material harm. H blocks affected features and M needs a tracked improvement. Every item is open pending evidence. Owners are required roles, not confirmed personnel.

| ID | Risk | Likelihood / impact | Lead | Prevention and sentinel | Response or closure evidence |
|---|---|---|---|---|---|
| R01 | Rating optimization distorts an account | H/C | Content | No scoring or threshold coaching. Test guarantee prompts | Withdraw copy, independent review of all adjacent prompts |
| R02 | Individualized advice crosses accreditation boundaries | M/C | Counsel | Classify functionality, output and fees, check live language | Disable disputed function pending written scope review |
| R03 | Wrong appointment or missed official action | M/C | Benefits reviewer | Route from notice, unknown branch, no inferred deadlines | Show notice and official contacts. Validate adversarial routes |
| R04 | Outdated law, wrong effective date, proposal treated as final | H/C | Source editor | Temporal versions, primary evidence, two approvals | Quarantine related cards and index. Recheck version pairs |
| R05 | Altered negation, time period or attribution | M/C | QA | Exact read-back, optional unknown, no inference | Block export. Compare synthetic cases character for character |
| R06 | Personal text sent to vendor or copied to logs | M/C | Privacy | No client AI, analytics, tracking or uploads. Inspect traffic and storage | Suspend, investigate scope, obtain notification guidance |
| R07 | Shared-device recovery, print queue or helper exposure | H/H | Privacy | Paper route, warnings and explicit inclusion. No saved journal | Remove affected distribution path or improve controls and retest |
| R08 | Accessibility barrier or cognitive overload | H/H | Accessibility | One action, large controls, paper, observed tasks | Redesign and repeat with the affected users |
| R09 | Distress or urgent health situation | M/C | Safety | Skip sensitive details, help always available, no monitoring claims | Stop flow, surface urgent resources and review safety copy |
| R10 | Loss of unsaved work | H/H | UX | Explain session limits before typing. Preserve drafts on canceled actions | Offer blank worksheet. Test refresh, crash and back behavior |
| R11 | Untrusted source, malware or malicious text | M/C | Security | No runtime imports, text rendering, distribution integrity | Withdraw build, verify clean replacement |
| R12 | Search suggests irrelevant or conflicting guidance | H/H | Retrieval | Restrict by scope and effective date, test abbreviations and ambiguity | Abstain, browse instead and add counterexample |
| R13 | Licensing, VA impersonation or endorsement confusion | M/H | Owner | No seals, provenance review and project license decision | Remove material and recheck ownership before publication |
| R14 | Vendor terms, model change, billing or key leakage | M/H | Engineering | No provider in core, future isolated experiments only | Disable experiment, revoke affected keys, inspect invoices |
| R15 | Overreliance on disability math or examples | M/H | Benefits reviewer | Link official explainer. Exclude predictions and examples tied to awards | Remove misleading claims and retest comprehension |
| R16 | Offline users miss corrections | H/H | Operations | Visible version and review dates, replaceable paper version | Publish correction instructions, suppress unsafe expired cards |
| R17 | Limited pilot excludes low-confidence users | H/H | Research | Require mixed access profiles, report subgroup failures | Expand recruiting, avoid general claims |
| R18 | Parallel contributors overwrite guidance or expose private files | M/C | Release lead | Named ownership, reviewed diff, publication allowlist | Stop release, compare source hashes and restore known-good package |

## Gate record template

Record decision ID, date, build or document identifiers, responsible person, qualification or authority, scope actually reviewed, evidence path, unresolved risks, disallowed uses, next review date, outcome and any dissent. A blank sign-off means pending. One person cannot sign both author and independent review fields for safety-critical content.
