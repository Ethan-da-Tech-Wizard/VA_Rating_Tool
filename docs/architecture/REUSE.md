# Build or reuse — software and source inventory

**Research snapshot • 2026-12-31 • Proposed candidates only.** No package selection, version approval, installation, redistribution, procurement or live API use has taken place. License labels are the upstream project's stated terms at review time. Review the exact release, assets, notices, transitive dependencies and deployment rights before adoption.

## Smallest practical stack

Start with standard browser controls, local document rendering, CSS for print and a short curated topic index. Use the built-in [browser print dialog](https://developer.mozilla.org/en-US/docs/Web/API/Window/print) so an ordinary printer works without a PDF service. Test pagination and print contrast on paper. Do not assume every browser can save an accessible PDF. Retain accessible HTML as the primary format.

Embed reviewed material in a single versioned package so typing never triggers a remote request. Begin with a simple reviewed vocabulary and exact matching. Add one local search package only if it improves retrieval in the [test plan](RETRIEVAL.md). Keep validation, dependency analysis, browser tests and link checking off the veteran's device. Each runtime library must justify its maintenance and download cost.

| Candidate and upstream source | Stated license | Design use and selection condition | Tradeoff or fallback |
| --- | --- | --- | --- |
| [MiniSearch](https://github.com/lucaong/minisearch) | MIT | First optional local full-text index. Benchmark exact phrases, field boosting, aliases and limited prefix matching. | In-memory index grows with the content bundle. Curated categories and exact matching remain available. |
| [FlexSearch](https://github.com/nextapps-de/flexsearch) | Apache-2.0 | Alternative to MiniSearch only after measuring device latency or memory problems. | Additional index configuration needs relevance testing. Never ship both just to compare them. |
| [SQLite FTS5](https://www.sqlite.org/fts5.html) | [Public domain for SQLite core](https://www.sqlite.org/copyright.html) | Candidate for a later desktop or maintainer-only reference library with ranked full-text search. | Adds deployment overhead in a browser. Review any wrapper independently. No reason to create a veteran database. |
| [Ajv](https://github.com/ajv-validator/ajv) | MIT | Build-time validation of source records, required fields, dates, and known topic identifiers in a JavaScript toolchain. | Shape checks cannot establish truth. Keep schemas trusted and reviewed. No runtime dynamic schema compilation. |
| [Playwright](https://github.com/microsoft/playwright) | Apache-2.0 | Automated checks of navigation, keyboard use, privacy markers, offline behavior and print rendering. | Runs outside the product. Browser engines and real devices must be checked separately. Keep private text out of video and traces. |
| [axe-core](https://github.com/dequelabs/axe-core) | MPL-2.0 | Test-time accessibility checks on every page and state. | Review obligations for redistributed or modified files. Human keyboard and screen-reader trials remain mandatory. |
| [NVDA](https://github.com/nvaccess/nvda) | Modified GNU GPL v2 or later, see upstream terms | Independent Windows screen-reader testing alongside platform-provided screen readers on Apple and Android devices. | Test tool only. Do not redistribute it with VRT or make a particular reader mandatory. |
| [lychee](https://github.com/lycheeverse/lychee) | MIT or Apache-2.0 | Check the maintained list of public references in the editorial environment. | Limit request rates, verify redirects and investigate blocked results manually. A successful connection cannot confirm content. |
| [CycloneDX for npm](https://github.com/CycloneDX/cyclonedx-node-npm) | Apache-2.0 | Generate a software bill of materials if the build uses npm. | Verify it against shipped assets. It will not replace a separate source-rights ledger. |
| [Gitleaks CLI](https://github.com/gitleaks/gitleaks) | MIT | Pre-publication scan of proposed files, artifacts and history for secrets. | Cannot guarantee detection of names, diagnoses or claim information. Require human inspection and a synthetic-data policy. Assess separate hosted integrations independently. |
| [Mozilla PDF.js](https://github.com/mozilla/pdf.js) | Apache-2.0 | Optional later public-document reader for maintainers when an official source is PDF-only. | No veteran uploads. Validate page references, table structure and reading order manually. Prefer original accessible HTML. |
| [Google Gen AI JavaScript SDK](https://github.com/googleapis/js-genai) | Apache-2.0 SDK | Later, isolated editorial experiment only if the decision gates permit. | The SDK license does not confer rights to API access, included materials, data processing or unrestricted free usage. |

### Work that remains specific to VRT

* An evidence-based topic taxonomy, reviewed memory prompts and wording that permits uncertainty. Never substitute a diagnosis, predicted rating or scripted claim for the person's account.
* Accessible interaction design, understandable privacy explanations, safe back navigation and print layouts tested with older veterans.
* Source-to-statement mappings, dated review and revocation decisions, and release controls for official guidance.
* Human assessment of factual scope, accuracy, trauma-sensitive phrasing, rights and the limits of self-help.
* A safe response to ambiguous or unsupported questions. No search library can select a legal strategy or verify a veteran's history.

## Public source infrastructure

Use documented public sources and maintain a short allowlist before considering automation. Do not scrape a signed-in portal or retrieve claim data. No external API is required to run the veteran experience.

| Official service | Appropriate editorial use | Guardrail |
| --- | --- | --- |
| [eCFR developer documentation](https://www.ecfr.gov/developers/documentation/api/v1) | Review current and dated Title 38 provisions and their organization. Track affected sections, cross-references and point-in-time scope. | Check dates and official legal sources. A retrieved paragraph alone can omit a governing note or effective date. |
| [Federal Register developer documentation](https://www.federalregister.gov/developers/documentation/api/v1) | Identify rulemaking notices, corrections and effective-date changes for reviewer attention. | Separate proposed rules from effective final provisions. Human review resolves applicability. |
| [GovInfo developer hub](https://www.govinfo.gov/developers) | Find published government documents and relevant package metadata. | Check publication date, edition and available official versions. Verify access terms and key requirements before choosing an endpoint. |
| [VA claim exams](https://www.va.gov/resources/va-claim-exam/), [evidence](https://www.va.gov/disability/how-to-file-claim/evidence-needed/), [review options](https://www.va.gov/decision-reviews/) and [representative help](https://www.va.gov/get-help-from-accredited-representative/) | Primary plain-language starting points for veteran-facing process information. | Link to the official page, document a dated review and identify the narrow question each source supports. Do not copy seals, imply endorsement or infer redistribution permission for every embedded item. |

## Acceptance checklist for any dependency

1. Identify the unmet need and compare against a standard browser feature or curated content. Record the expected improvement and how it will be measured.
2. Verify the upstream owner, exact release, license text, included assets, integrity data, release activity, supported environments, disclosures and maintenance route. Reject unreviewed third-party binaries, model weights and custom install actions.
3. Record dependency name, source, revision, integrity reference, intended use, runtime exposure, license obligations, known issues, owner role, update date, tests and replacement path. Review each transitive component and browser engine separately.
4. Pin the approved version. Bundle approved browser assets locally without a CDN or runtime package downloads. Retain applicable copyright and license notices. Review modifications, redistribution, patent and source-availability obligations before release.
5. Run tests with synthetic data, disabled networking and blocked optional tools. Inspect the actual public artifact and repository diff for credentials, personal data, hidden files, caches, local paths, recordings and document metadata. Keep a dated list of shipped components.
6. Approve only after the measured benefit outweighs the cost. A maintainer must be able to remove the package without disabling appointment notes, paper output or official help.

Accessibility test selection follows [W3C WAI guidance](https://www.w3.org/WAI/test-evaluate/tools/selecting/). Automated results identify some classes of problems. They cannot establish usability or conformance alone.
