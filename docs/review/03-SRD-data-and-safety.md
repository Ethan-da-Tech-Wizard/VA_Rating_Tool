# System requirements | Offline appointment preparation

**Design for review.** See [architecture](../architecture/DECISION.md) and [content governance](../regulatory/source-governance.md). This is a behavior contract. No technology selection implies approval to build.

## Components and trust boundaries

The public release contains versioned screens, bundled guidance cards and a local lookup index. The private session contains observations and questions. The renderer combines these only on the device. No private field is an input to content publication, telemetry, source matching, a network request or model inference. A print preview contains personal information and is treated as private until discarded. Printer drivers, the operating system, browser extensions and people near a display sit outside the app's control.

| ID | Contract | Minimum evidence for a future pilot |
|---|---|---|
| S01 | All core routes work with networking disabled from cold start after installation. Default user has no developer tools, API key, Python install or admin steps. | Fresh standard account on oldest supported device, restart offline, complete workflow and cancel print |
| S02 | No application server, remote fonts, trackers, analytics, remote configuration, upload widget or background update checks. No session text in URL, local database, query parameter, clipboard automation, diagnostics or exception reports. | Inspect all requests, browser storage and logs using synthetic sentinel phrases during launch, edit, help, failure, print and erase |
| S03 | All structured state is scoped to one open view. No application-managed persistence of personal content. Disable autofill and spellcheck where supported. Provide paper alternative and warn about browser restore, keyboard services, extensions and OS retention. | Close, refresh, duplicate tab, restore, navigate Back and inspect for repopulation. Any browser that cannot meet the tested baseline is unsupported on shared devices |
| S04 | External destinations require confirmation. Show the exact official host and what will open. Use reviewed fixed HTTPS links with no appended query or referrer. Keep original session intact, present a readable offline reference. Never embed an external page. | Offline, cancel, malicious lookalike, redirect and return tests. Recheck final destinations before releasing links |
| S05 | Content package is read-only within a session. Require approved version, integrity, review status, effective interval, withdrawal record and source scope. A malformed or missing package cannot disable blank notes, print, clear or static help. | Tamper, roll clock back, remove package, expire cards, withdraw sources and rerun core scenarios |
| S06 | Treat every note and source passage as untrusted text. Never render markup, links or actions from private text. Preserve whitespace and supported scripts. Do not transform units, dates, polarity or attribution. | Compare preview with input for apostrophes, right-to-left text, literal markup, decimal values and “no longer” |
| S07 | Every content mutation increments a revision and invalidates preview. The print dialog opens only for an explicitly reviewed current revision. No silent export or automatic delivery. | Edit after preview, double click, resume after cancellation, unplug printer, change paper size, verify pagination |
| S08 | All controls operable without a mouse. No timed prompts or background voice. Follow the [walkthrough accessibility criteria](02-FRD-walkthrough.md). | Accessibility specialist report, observed unaided use, read-back and grayscale print samples |
| S09 | Initial targets on an agreed low-end reference device are startup within 3 seconds, local lookup within 500 ms and normal navigation within 250 ms at the 95th percentile over 30 recorded trials. Exclude OS printer time. | Record hardware, OS, version, cold or warm conditions, sample data, measurement method and failures. These are targets, not measurements |
| S10 | Clear cancels pending local operations, drops private references and visible text, removes preview and search, and invalidates old callbacks. A stale operation may never recreate cleared data. | Force late callbacks, browser history navigation, interrupted render and repeated erase |
| S11 | Separate public content production from the personal session. No consumer model SDK or secret in the client. A future editorial service may only ingest whitelisted public source material under separate approval. | Dependency inventory, offline test and data flow review. No model fallback on unknown questions |
| S12 | Release integrity includes reproducible source inventory, human sign-off, signed distribution where applicable, rollback and a public correction channel that does not request medical details. | Restore prior known-good package, verify correction notice, test a withdrawn source and demonstrate an offline replacement procedure |

## Logical records and invariants

| Record | Fields | Limits and lifecycle |
|---|---|---|
| Session | phase, visit type, helper permission, accessibility choices, ordered topic IDs, active topic, private revision, reviewed revision, selected fields, display generation | Volatile only. Initial visit unset, helper off, generation unique to this view. Clear replaces the entire record |
| Topic | opaque local ID, optional display label, position, answer map, review selections | Never key by diagnosis or name. Generate independent IDs for duplicate labels. Warn at ten topics and offer print or continue. Never drop prior topics |
| Answer | prompt ID, status, literal text, source person, approximate flag, inclusion choice | Status is unanswered, skipped, unsure, explicitly none or entered. Preserve a veteran’s actual words even if unsure. No blank becomes a negative. Helper observations never merged into first person |
| Guidance card | stable ID, title, plain-language body, context, exact citation, official URL, source class, effective dates, applicable jurisdiction, last review, next review, reviewer roles, version, status | Link factual assertions to a passage. Restrict to approved context. Exclude superseded, disputed and incomplete records from delivery |
| Search | manually entered public topic, approved filters, visible results | Keep separate from answers. Clear when leaving lookup. No history or remote search suggestions |
| Preview | session generation, revision, selected topics and fields, continuation pages, visible print status | Derived on demand. No application file or hidden postback. Never reuse across sessions |
| Feedback | release version, public card ID, defect category | Separate manual channel only. Do not collect a note sample, email or record number by default |

### Input and recovery rules

- Each question can accept ordinary text. A soft prompt at 1,000 characters offers a separate note. Define and usability-test the hard bound before development. Proposed maximum is 8,000 Unicode characters per answer. Reject over-limit paste in full with a clear message and keep the prior draft. Never silently truncate or split a character.
- Back saves the current draft only in the active view. Skip on an answered field asks whether to keep or discard. Unknown and “none” are separate deliberate choices. Removal and clearing require confirmation. If a control fails, leave the existing data untouched.
- A refresh, shutdown or browser crash can lose the session. Explain before entry. No secret autosave, backup file or recovery question. Give the user a printable blank alternative immediately.
- Page headers display topic number, continuation number and general disclaimer. Omit helper or personal content unless affirmatively included on review. Use at least 16-point body text in large-print mode and support US Letter and A4. Split at sentence or word boundaries when possible. Print at actual size without clipped edges.

## Threat and response model

| Threat | Prevention and detection | Residual risk and action |
|---|---|---|
| Shoulder surfing, public kiosk, shared printer | Privacy notice, paper path, no automatic speech, preview and Clear | External copies remain possible. Tell the person to collect pages and check the print queue |
| Sensitive phrase reaches cloud spellcheck, logs or crash tooling | No third-party client services. Local settings and synthetic network inspection | Extensions, malware and OS services may bypass the app. Do not guarantee secrecy on untrusted devices |
| Malicious source instructs an agent or a note embeds executable markup | Isolate editorial tooling, allowlist sources, render plain text, ban active content | Treat any execution or unauthorized link as a release blocker |
| Unreviewed policy change or poisoned search result | Versioned primary evidence, quoted context under license, two-person review, date filters | Offline copies can become stale. Show review date and fail to neutral guidance |
| Unapproved copy impersonates VA | Independent identity, no seals, verifiable publisher and distribution instructions | Report impersonation through a vetted public channel. Never solicit records for support |
| Accidental data inclusion in repository | Publish from explicit documentation allowlist, inspect staged diff and history, deny local sessions, example records, forms and keys | Stop distribution, revoke exposed credentials if applicable, involve privacy lead and counsel, investigate affected copies before resuming |

## Operational failure procedure

1. Stop new distribution for material safety, privacy or evidence errors. Record the affected version and finding without personal data. Assign incident lead and severity.
2. Quarantine the affected card or build. Reproduce with synthetic input, determine whether anyone or any service received data, preserve minimal approved evidence and seek qualified notification guidance. Never promise legal timelines without review.
3. Replace with the last safe version only if its sources are still valid. Otherwise ship a neutral worksheet and official contacts. Offline copies require a visible replacement advisory.
4. Independently verify the repair against the original case and neighboring routes. Record approvers, dates, affected versions and preventive tests. Reopen only after sign-off.
