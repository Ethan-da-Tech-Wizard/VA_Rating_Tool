# Architecture decision record — private appointment preparation

**Proposed for review • 2026-12-31 • No software, model, paid service or deployment approved by this record.**

The product outcome is a veteran who can accurately explain what they experience, identify missing information and find the right help. Decisions about clinical care, benefit eligibility, ratings and representation stay outside the software. The app's success measure is preparation quality. A higher percentage or an award is never a target for the system to optimize.

## ADR 01 — One accessible browser experience

Choose a responsive, static browser interface with an offline-capable distribution and a paper fallback. Use the same reviewed content for screens and the blank worksheet. A veteran should be able to answer one prompt, go back, skip a question, correct an answer, read their notes and print without learning to prompt a model or managing a key. No veteran should have to install developer tools or operate a local server.

| Design choice | Reason to consider | Decision and cost |
| --- | --- | --- |
| Local browser, reviewed prompts, local search | Predictable behavior, no per-question inference cost, works on modest hardware | Choose for V1. Requires manual content care and testing across browsers. |
| Forms PDF alone | Portable, familiar, easy to hand out | Supply a blank print option. A PDF alone cannot provide the full branching and correction experience. |
| Native desktop app | Greater control of OS integrations | Defer. Signing, installation, mobile coverage and updates would multiply work. |
| Locally running model or LoRA | Potentially flexible phrasing without a cloud provider | Defer. Hardware, latency, downloads, model licensing and unpredictable rewriting add burden. No training corpus needed. |
| Hosted model with retrieval | Potentially handles diverse wording and long documents | Do not use in V1. Private disclosure, service dependence, operating cost, policy limits and inaccurate synthesis are avoidable. |
| Agent with browser or file access | Could navigate forms or retrieve records | Exclude. No logins, record access, submissions, signatures, scheduling, external actions or delegated authority. |

### Distribution decision still requiring prototype evidence

Prefer an HTTPS static entry point with offline availability after a verified first load. Host only public assets, without account creation. A self-contained offline edition may supplement this when connectivity is unreliable. Before choosing the distribution, compare first use from a link, repeat use in airplane mode and recovery from a lost cache with older adults on their own devices. For an entirely disconnected first use, distribute the blank worksheet or a previously verified offline package. An ordinary web link cannot solve that case by itself.

* **Before entering any answers**, show whether all essential assets and the reviewed content release are available. A partial load must expose a usable fallback, not an optimistic offline label.
* **During a session**, keep one coherent content release. Avoid update prompts, sudden reloads and background refreshes that could lose answers. On a controlled return to the start screen, offer a verified update. Reject incomplete or mismatched releases.
* **While offline**, keep instructions and contact options available in text. Mark external links as requiring a connection. Make the content review date visible. If the device date is unreliable or a time-sensitive card is overdue, use the safe fallback described in [Retrieval and evaluation](RETRIEVAL.md).
* **If installed caching is chosen**, support it only in appropriate secure contexts. Test fresh load, blocked storage, missing files, an interrupted update, offline restart and eviction. Cache only versioned public files. Never cache a personalized screen, note or print artifact. A service worker is an optional delivery mechanism, not required for a paper worksheet. See [MDN service workers](https://developer.mozilla.org/en-US/docs/Web/API/Service_Worker_API/Using_Service_Workers) and [storage eviction](https://developer.mozilla.org/en-US/docs/Web/API/Storage_API/Storage_quotas_and_eviction_criteria).

### Trust boundaries and data inventory

| Boundary | Information allowed | Prohibitions and end of life |
| --- | --- | --- |
| Public source review | Official URLs, permitted excerpts or summaries, source dates, reviewer roles, revision history, synthetic examples | No real claim examples, private notes, credentials, internal correspondence or downloaded records in public projects. |
| Release package | Approved content, interface assets, prepared search index, source citations, printable blank worksheet | No private editorial drafts or secrets. Retire superseded packages and mark known unsafe revisions. |
| Static host, if used | Public asset requests and technically necessary delivery metadata such as IP address | No answer parameters, search terms, topic-specific requests, referral campaigns or user IDs. Establish and disclose host log retention before launch. |
| Browser session | Only answers the person chose to enter, progress, review choices and optional generic searches, held in volatile memory | No application-managed persistence, accounts, cookies for tracking, answers in URLs, remote telemetry, transcripts, cloud sync or model calls. Clear working data on explicit reset and guard against restoration of sensitive views. |
| Veteran-controlled handoff | Approved personal notes and separately labeled public references in the local print preview | No automatic download, mailing or submission. The person may choose a local printer or OS save option. The app cannot erase printed copies or files outside its control. |
| External destination | A fixed, reviewed official URL opened intentionally by the user | Warn before leaving. Send no search text or answers. Suppress the referring page and opener access. A destination may independently log the visit. |

**Important privacy limits.** Session-only storage means a refresh, crash or browser closure can lose work. Explain that before collection and provide a paper path. A website cannot guarantee forensic erasure. Shared printers, PDF autosave, browser restoration, screen readers, keyboards, extensions, dictation and cloud spellcheck can expose text outside app control. Do not embed speech, analytics, chat widgets, remote fonts, third-party scripts or session replay. Evaluate native assistive technology without requiring a cloud account. Ensure sensitive fields are excluded from application logs, browser titles, diagnostic messages and public issue templates. Offer prefilled demonstration text only in a separate, clearly synthetic walkthrough.

### Proposed technical release gates

1. A fresh browser profile can complete the reviewed preparation journey with networking disabled after the advertised preparation step. A completely fresh offline visit has an honest fallback.
2. With synthetic markers in every input, capture all network requests, storage, browser history, crash output and print preview. No marker leaves the process through application requests or enters application-managed persistent storage. No input can cause an outbound request. Test explicit print and link handoffs separately.
3. Browser controls and assistive technologies support the whole flow. Confirm large text, logical reading order, plain labels, visible focus, keyboard use, high contrast, motion preferences and recovery from mistakes. Follow [WCAG 2.2](https://www.w3.org/TR/WCAG22/) at AA and conduct hands-on tests.
4. Treat entered text and extracted documents as untrusted content. Render them as text. Keep private input out of resource locations and navigation decisions. Enforce a restrictive [Content Security Policy](https://developer.mozilla.org/en-US/docs/Web/Security/Practical_implementation_guides/CSP) appropriate to the chosen distribution and test it on real browsers.
5. Typed notes remain attributable to the veteran. No generated diagnosis, probability, legal claim, inferred frequency, change of negation or substitution for “I don't know.” Printed output must preserve qualifiers and clearly separate public information.
6. A second reviewer verifies the source release and rollback behavior. If the content release fails validation, keep blank note-taking available without displaying unchecked guidance.

## ADR 02 — Decision on Gemini

**Do not require Gemini for any veteran interaction.** A generous quota cannot resolve data handling, rights, accessibility or reliability concerns. No billing account, API key, model download, training job or remote database is needed to review this design.

### What the official terms mean for the project

Sources checked on 2026-12-31. These are product design constraints and procurement questions. Re-check terms and obtain qualified review before any experiment.

| Finding | Consequence |
| --- | --- |
| [Gemini API Additional Terms](https://ai.google.dev/gemini-api/terms), effective March 23, 2026, describe professional/business developer use, age and geographic conditions, and restrictions on clinical practice and medical advice. | Do not assume a direct consumer-facing integration is permitted. Resolve the exact intended use, geographic distribution and audience first. An age gate on a veteran product cannot by itself establish compliance. |
| Under the general unpaid terms Google may use submissions and responses to improve products. Human review is possible, and personal, sensitive or confidential material is expressly excluded. Regional exceptions and billing status affect classification. | Do not send a real veteran's answers, screenshots, service history, free text, search queries or files. Removing a name alone is inadequate. Apply this project rule in every region and tier. |
| Paid processing has different improvement and contractual terms. The terms still describe limited logging for safety, enforcement and required disclosures. | Paid access does not establish zero retention or compliance with a particular health privacy regime. Never assume that a cloud agreement covers this specific API, feature or workflow. |
| [Google's prohibited use policy](https://policies.google.com/terms/generative-ai/use-policy) includes limits on harmful unsupervised decisions affecting rights in sensitive domains and misleading expert claims. | No automated eligibility decisions, medical determinations, deceptive credential claims, impersonation, eligibility optimization or automated claims filing. |
| [Rate limits](https://ai.google.dev/gemini-api/docs/rate-limits) vary by project, model and tier. Requests, tokens and daily quotas can bind independently. Advertised capacity is not guaranteed. | There is no defensible universal free-user count. Check the actual project limits at experiment time. Never rotate keys to evade limits. |
| [API key guidance](https://ai.google.dev/gemini-api/docs/api-key), [structured output limitations](https://ai.google.dev/gemini-api/docs/structured-output) and [model lifecycle](https://ai.google.dev/gemini-api/docs/deprecations) require ongoing operational attention. | Never include a key in a browser, public repository, packaging artifact or support transcript. Valid structure can still carry false claims. Require fresh evaluation after a model change. |

### A bounded cost example for an optional editorial study

The [official price list](https://ai.google.dev/gemini-api/docs/pricing) displayed standard Gemini 3.1 Flash-Lite text rates of $0.25 per million input tokens and $1.50 per million output tokens including thinking. These are a dated illustration, not a procurement selection. At those rates 1,000 public-document comparisons with 4,000 input tokens and 500 billable output tokens each cost $1.00 input plus $0.75 output, or **$1.75**. This excludes retries, extra reasoning, tools, storage, hosting, review work, taxes and pricing changes. Check current availability, region, tier, pricing and actual billable tokens before relying on an estimate. A free-tier listing does not establish capacity or authorize private inputs.

**V1 model budget is $0.** Hosting, distribution, accessibility evaluation, source verification and review still have costs. If an owner later approves a paid editorial experiment, set a maximum document count, input and output limits, a separately enforced spend ceiling, a stop date and an accountable operator. Stop on quota, billing ambiguity or provider failure. Manual editorial review remains available.

### The only proposed later use

A separate maintainer-only environment could compare two already-public, rights-cleared source revisions and suggest passages for human inspection. Use a fixed allowlist of public source identifiers and independently obtained text, with an isolated credential and no access to the veteran application. The model may flag a possible difference. It cannot approve a fact, change published content, open URLs, execute tools or read arbitrary local files. Human reviewers must check the original sources and evaluate qualifiers before anything reaches a released package. See [retrieval evaluation](RETRIEVAL.md) for the experiment gate and [reuse choices](REUSE.md) for alternatives.
