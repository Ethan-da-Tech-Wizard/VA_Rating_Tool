# N | Observation, review and print lifecycle

F07–F16, F20 and S02–S03, S06–S08, S10. [Session](01-session.md) · [Data definitions](../../docs/review/03-SRD-data-and-safety.md)

## N1 · Capture and update

    WHEN starting another topic
        IF ten topics already exist, offer review or continue without deleting any.
        Create a new opaque local identity even if the title matches another.
        Preserve insertion order. Use an editable optional heading.
        Keep a draft separate from the last accepted answer.

    FOR each relevant prompt in the walkthrough
        Present one plain question and equally available Skip and Unsure choices.
        Use branches based only on explicit controls.
        Sequence label, onset, changes, frequency, reference period, duration,
        ordinary day, variations, example, what helped, records and questions.
        IF variations explicitly absent
            Skip variation details without inventing an answer.
            If earlier details exist ask whether to keep or remove them.
        IF another person will enter an observation
            Require veteran permission for helper mode.
            Mark the observation as another person's. Never assume authorship.
        IF permission withdrawn
            Stop further helper entry, deselect helper text, offer its removal.
            Invalidate previous review even if the text remains.
        IF Back, Skip, Next or Save is chosen
            Reject stale field actions and double activation.
            Validate length without changing the person's wording.
            IF over the limit retain the earlier draft and explain the limit.
            IF skipping would replace text, offer Keep or Discard.
            IF status is unsure allow the person's own qualifying words.
            IF status is none require that explicit choice.
            IF empty leave unanswered unless another explicit status applies.
            Commit the new record only after the action is resolved.
            On every change advance revision and invalidate old preview.
        IF the veteran chooses to stop early, offer N2 with existing notes.

    WHEN removing one topic
        Identify by stable ID and show its visible title or number.
        Ask for confirmation. On cancellation make no change.
        On confirmation remove only that topic and its selections.
        Advance revision. Restore focus to a surviving topic or Add another.
        Do not merge, relabel clinical concepts or recompute another answer.

## N2 · Read back without generating claims

    WHEN entering review
        Assemble an ordered list from committed topics only.
        Omit unanswered and skipped fields. Preserve intentional negatives.
        For an unsure response display the uncertainty label and literal text.
        Group veteran observations, observer notes, records and questions.
        Separate all public guidance from private text.
        Render strings as inert text, preserving punctuation and line breaks.
        For each field offer Edit, Include or Exclude.
        Never silently select another person's notes for print.
        IF the user edits anything return through N1 and regenerate the review.
        IF no printable fields are selected
            Explain that no private notes are selected.
            Offer a blank sheet, selection, more notes or clear.
        ELSE on explicit acceptance
            Bind selected field identities to current generation and revision.
            Create a preview from that exact selection and mark it reviewed.
            On any later selection change invalidate it and repeat acceptance.
        Never invent a rating, convert an estimate, summarize privately entered
        language, or infer a condition from a described limitation.

## N3 · Personal print and recovery

    WHEN Print is requested
        IF a request is already active ignore the duplicate.
        IF current generation, revision or selection differs from review
            Discard obsolete preview. Return to N2 with explanation.
        Present shared-printer and PDF retention warning.
        IF canceled retain notes and leave print idle.
        ELSE reserve one request associated with this generation.
        Start a new topic page with the independent personal-notes label.
        Place each field in reviewed order. Keep question and first line together.
        IF content exceeds available height
            Continue on a labeled page. Break long unspaced strings safely.
            Never trim, omit, invent text or shrink below selected type size.
        Compare ordered source text to preview text excluding layout headers.
        IF content differs, overflows or rendering fails
            Block printing, unlock, preserve data and offer manual transcription.
        ELSE after final confirmation and a last revision check
            Open the system print dialog locally without a remote service.
        WHEN the system returns or printing is unavailable
            Release the request. Ignore callbacks for a retired generation.
            Do not assert the printer produced a copy.
            Return to review and offer retry, paper fallback or Clear.

**Manual test oracle.** If the veteran entered an uncertain date, changed one word, excluded the helper observation and canceled printing, the current preview must contain the corrected literal wording and uncertainty. It must contain no helper content, inferred date, claim conclusion, diagnostic label or hidden field.
