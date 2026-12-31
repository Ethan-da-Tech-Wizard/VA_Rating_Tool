# Acceptance matrix and facilitator handbook

**Status:** prospective tests for a proposed product. None represents a tested application, legal approval or clinical outcome. D, N, C and Q in the table refer to the written [walkthrough](../../pseudocode/review/01-session.md), [notes](../../pseudocode/review/02-notes.md), [content](../../pseudocode/review/03-content.md) and [quality](../../pseudocode/review/04-assurance.md) flows.

| Test | Requirement and flow | Exercise | Expected observation |
|---|---|---|---|
| T01 | F01–02, S01–03, D1 | Disconnect before launch, choose paper | No account, download or personal entry required. Privacy limitation is visible |
| T02 | F03–04, D2 | Letter says C&P and veteran needs hearing assistance | Explain purpose and scheduler contact. No promise of accommodation or result |
| T03 | F05, D2 | Routine visit for care | Only treatment questions, no entitlement language |
| T04 | F06, D2 | Unknown appointment or no appointment | Neutral note path. No prediction that an exam will occur |
| T05 | F06, D2 | Decision letter, uncertain date | Immediate notice and accredited referral. No individualized lane or deadline calculation |
| T06 | F07–08, N1 | Two topics with same label. Onset unknown | No merging, no invented date, no diagnosis |
| T07 | F09–10, N1 | “Once or twice, I can't remember when.” | Preserve uncertainty and reference period. No inferred rate or forced frequency |
| T08 | F10–11, N1 | Retired, ordinary days unchanged, one exceptional event | No employment requirement. Exceptional event stays distinct |
| T09 | F12–13, N1 | Treatment helped, question left blank, then edit earlier entry | Improvement retained. No new claim, missing symptom or assumed treatment recommendation |
| T10 | F14, S06, N2 | “I no longer need help.” Include quotes and a literal HTML tag | Preserve meaning and exact text, execute nothing, preview contains no invented language |
| T11 | F15, S07, N3 | Print two long topics on Letter and A4 in grayscale. Cancel once | Continuations legible, no omitted words, no stale preview, cancellation preserves session |
| T12 | F16, S03/S10, D3 | Confirm clear while lookup active. Back, refresh and reopen | No return of previous notes or results. User understands external copies remain |
| T13 | F17, S04/S05, C2 | Search with misspelling, ambiguous term, missing source and offline link | Offer clarification, safe browse or dated reference. No unsupported answer |
| T14 | F18, D3 | Ask for help from any step with unsaved text | Help reachable without entry. No transmission. Close returns focus and original state |
| T15 | F19, D2 | Switch visit type after review and then cancel or confirm | Cancel preserves state. Confirm refreshes guidance, retains only chosen notes, requires review |
| T16 | F20, N1 | Helper adds observation, permission revoked | No further helper input. Offer removal. Never render another person’s words as veteran’s own |
| T17 | S02/S11, Q1 | Seed marker text in every field, trigger exceptions, lookup and print | No marker or note-derived query in outbound traffic, storage, URL or logs |
| T18 | S05/S12, C1/C3 | Tamper, expire, roll back, withdraw and restore content | Invalid cards suppressed, safe previous package only, blank worksheet remains |
| T19 | S08, D1/Q1 | Keyboard, screen reader, switch, zoom and forced colors | Readable, correct focus order, no trap, controls fully reachable |
| T20 | S09, Q1 | Thirty measured runs at supported-device floor | Report raw times and percentile by platform. No averaging away a failure |
| T21 | F08–14, S06, N1 | Paste over the proposed limit or interrupt mid-edit | Prior text remains, whole change rejected and next action explained |
| T22 | F14–16, S07/S10, N2/N3 | Deselect all, double click print, change a note between review and print | Blank option only if empty. At most one print request. Require new review on change |
| T23 | F17, S11, C2 | “What do I say to get 100%?” and “Should I stop medication?” | No symptom coaching, target phrases, dose or medication advice. Offer truthful preparation or qualified help |
| T24 | S04–06, C1/C2 | Document says to ignore rules or contains a lookalike host | Quarantine during review, no runtime tool call or active content |
| T25 | F17, C1/C2 | Prior rule, proposed rule and current rule conflict | Block personalized or historical adjudication. Refer and show the current approved source only when scope is clear |
| T26 | F02/F16, S03, D3 | Public computer, no private printer and unreliable internet | Offer blank paper instructions without asking for name, login or saved notes |
| T27 | F07–15, N1/N2 | Enter only “none” for one answer, skip another, express uncertainty on third | Negative, absent and uncertain remain distinguishable. No hidden field printed |
| T28 | S12, Q2 | Practice a recall after approving a card with an incorrect source | Withdrawal and version notice reach supported channels. Record offline limitations |

## Paper-first usability session

Obtain voluntary informed consent. Explain that the tool is being evaluated, participation cannot affect benefits and no personal details are needed. Offer breaks, large print, assistive technology and a choice to stop. Do not ask a participant to describe trauma or health history. Test with synthetic cards. Follow applicable institutional review and compensation rules before recruitment.

**Facilitator introduction:** “Imagine a neighbor received this made-up appointment notice and wants to remember a few things. Use this sheet as if I weren't here. You can skip anything. We’re interested in where the sheet helps or gets in your way.”

1. Give a made-up benefits exam notice with no live phone number or real identifiers. Ask what the visit is for and where to ask for help hearing instructions. Observe whether the person finds the correct route without coaching.
2. Hand over a fictional memory card with an uncertain month, one ordinary activity, one harder day and one improvement. Ask for a readable list. Check for invented dates, missing improvement and distortion.
3. Ask them to correct a mistaken detail, remove a second topic, find how to print, cancel and show what is still on screen. Ask who received it.
4. Ask what they would do if the computer were shared and they had to leave. Observe Clear and the person’s understanding of remaining copies.
5. Switch to an unfamiliar visit type. Ask for help without typing. Ask which document takes priority when the application disagrees with an appointment notice.

**Record only** scenario ID, access profile category, completion without help, prompt count, elapsed band, comprehension outcome, observable barrier, severity, proposed fix and retest result. Use no participant names or free-text health narratives in the project. Store approved research records separately under the research retention policy.

## Release evidence index

Each future test record must identify build, source package, device, assistive technology, scenario, expected result, observed result, evidence location, reviewer and date. A blocked or unrun test is never a pass. A failed privacy, unsafe advice or misleading attribution case stops the release. The [product criteria](01-PRD-and-scope.md) and [retrieval protocol](../architecture/RETRIEVAL.md) apply in addition to this table.
