# C | Source review, local search and corrections

F17, S04–S06, S11–S12. [Research design](../../docs/architecture/RETRIEVAL.md) · [Regulatory governance](../../docs/regulatory/source-governance.md)

## C1 · Prepare and load an approved collection

    IN a separate editorial environment containing only public material
        Register each proposed source with owner, jurisdiction, authority class,
        edition, retrieval date, effective period, passage locator and rights.
        IF rights, publisher identity or applicability are uncertain
            Hold for manual review. Do not include text in the release.
        Preserve document hierarchy, exceptions, definitions and table headings.
        Compare changed sections against the last approved version.
        Mark affected cards, translations, search aliases and tests pending.
        IF a proposal, outdated form, superseded text or case-specific decision
            Keep it out of current general guidance. Preserve review metadata.
        Draft a short card in plain language for one explicit question.
        Map each factual statement to the supporting passage and limits.
        Keep procedure separate from substantive law and a veteran's notes.
        Require independent source and accessibility review plus relevant expertise.
        Reject any personal prediction, unsupported conclusion or instruction
        to alter testimony, treatment, evidence or physical performance.
        Assign review due date, stable ID, release ID and replacement history.
        Build browsable categories and an index from approved records only.
        Run the held-out questions, broken-source cases and printed references.
        Release only after Q2 approves the entire revision as a unit.

    AT offline launch or manual package installation
        Check publisher, release integrity, compatibility, dates and withdrawals.
        Reject unknown or inconsistent time status for date-dependent guidance.
        Check every index reference against the approved card set.
        Exclude missing, expired, withdrawn, conflicting or orphaned records.
        IF an index alone fails offer browse over valid records.
        IF the package fails use independent neutral worksheet and help.
        Never silently fetch a new source or execute imported content.

## C2 · Retrieve and explain

    ON opening lookup
        Present task categories and a separate blank search field.
        Warn against entering personal details. Never copy from appointment notes.
        IF no query show categories and reviewed links.
        ELSE normalize whitespace, case and approved equivalent terms.
        Preserve negations, numbers, section letters and form identifiers.
        IF request asks for prescribed answers, guaranteed results or treatment
            Offer a reviewed limits message and appropriate support.
            Never generate tactical advice. Unrecognized requests still receive
            only preapproved cards or a safe fallback.
        Filter records by current publication status, context and review date.
        Rank exact title, approved alias, heading and relevant text in that order.
        Deduplicate by concept. Use stable title and identifier for equal ranks.
        IF multiple incompatible meanings are plausible
            Ask which broad topic is intended. Do not assume clinical meaning.
        IF matching evidence is absent or cannot resolve a conflict
            Say the tool lacks a reliable answer. Show official help or browse.
        OTHERWISE display up to three distinct cards and access to all topics.
        Include source, exact section, scope, reviewed date and next step.
        Never convert ranking to legal certainty or derive a private answer.
        Clear query and results on leaving lookup.

    WHEN a person selects an external source
        Recheck the approved fixed destination and display its official hostname.
        Show the citation even offline. Warn that a separate site may collect data.
        Only on confirmation open the fixed address without sending other context.
        If destination cannot be opened return to the offline citation.
        Do not retain the click or claim that a form was submitted.

## C3 · Maintain or withdraw

    ON official change notice, broken link, scheduled review or incident
        Identify the full dependency set by source and revision IDs.
        Quarantine affected cards and remove them from every search index.
        When answers could cause material harm, suspend affected distribution.
        Obtain authoritative new text, compare dates and exceptions, repeat C1.
        Publish an erratum identifying versions, what changed and replacement steps.
        Accept rollback only to a separately validated, still-current package.
        Do not assume offline installations received a correction.

## Optional public-only model experiment, outside release one

    Require a documented failure of the simpler lookup and fresh approval.
    Confirm provider terms, retention, rights, data classification and cost cap.
    Isolate synthetic public questions and reviewed, licensed passages.
    If any input might contain veteran data stop before contacting a provider.
    With no tools or private connections, request only candidate editorial text.
    Reject invented sources, unsupported statements, incorrect exceptions,
    contradictions and prescriptive language. Human-review each surviving claim.
    Compare with the frozen deterministic baseline on the same withheld cases.
    Stop on a safety failure, quota issue, changed terms or lack of clear gain.
    Never expose raw generation to the veteran or promote it automatically.
