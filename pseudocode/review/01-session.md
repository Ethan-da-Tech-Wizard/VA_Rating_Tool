# D | Session lifecycle and routing

Written design only. F01–F06, F16, F18–F20 and S01–S05, S08, S10. [Notes](02-notes.md) · [Content](03-content.md) · [Tests](../../docs/review/05-validation-and-trace.md)

## D1 · Enter and navigate

    ON a fresh launch or restoration of a discarded session
        Do not recover prior text, history, previews or local files.
        Start a new display generation. Cancel work from earlier generations.
        Set visit type to unset, helper off, revision zero, review absent.
        Start with an empty topic list and the published large-text preference.
        Load embedded labels, independent status, privacy summary, help and paper path.
        Ask C1 to verify the bundled content separately.
        IF verification fails
            Disable lookup and policy-dependent guidance.
            Keep neutral notes, help, print, clear and paper paths available.
        Show Start, Paper, Larger text, General information and Get help.
        Move focus to the screen heading and announce it once.

    ON a supported action
        Ignore events from another generation, retired screen or busy print request.
        Handle help and clear before ordinary navigation.
        IF a confirmation dialog is active
            Accept only that choice or help. Escape chooses the safe cancellation.
        ELSE IF text size changes
            Reflow without dropping drafts. Restore focus to the same control.
        ELSE IF Paper
            Show blank worksheet with privacy warning and optional print.
            Never include existing answers in the blank worksheet.
        ELSE IF Browse
            Enter C2 with no private context or inherited answer text.
        ELSE IF Start
            Explain shared-device risk, session loss and printing limits.
            Offer paper, exit or continue. Only continue opens the visit choice.
        ELSE IF Back
            Preserve valid local edits. If invalid, offer correction or explicit discard.
            Return to previous valid screen without submitting or duplicating a topic.
        ELSE IF Next or Skip
            Validate just the active field under N1. No health detail is required.
            Advance only on explicit user action.
        ELSE
            Keep the current step and display a plain recovery action.
        After navigation, update progress in words and focus the new heading.
        Never announce the contents of private notes without an explicit user action.

## D2 · Choose a route from the notice

    WHEN the person chooses or revises a visit
        IF the previous route has drafts or a reviewed preview
            Offer Cancel, Keep observations with new route, or Discard and switch.
            Cancel leaves the old state untouched.
            Discard requires confirmation before removing private answers.
            Remove old appointment guidance and review selection upon switching.
            Invalidate prior preview and advance the revision.
        Store only the selected visit type, never a copy of the notice.
        CASE benefits exam
            Show current exam purpose, confirmation and accommodation card.
            IF a visit is missed or cannot be attended
                Show current official scheduler and missed-appointment instructions.
                Do not invent an excuse, issue a deadline or predict denial.
        CASE visit for care
            Show question list for the treating professional.
            Skip exam logistics and benefit criteria.
        CASE uncertain
            Offer to check the notice or ask the scheduling office.
            Do not decide the appointment type for the person.
        CASE no appointment
            Show general evidence and accredited help topics, if current.
            Explain that an exam may not be necessary only from approved guidance.
        CASE decision letter
            Display notice-first review guidance, official review options and referral.
            Do not calculate dates, choose a lane or ask for the letter.
        OTHERWISE stay at visit selection with a clear uncertainty option.
        IF required guidance is unavailable
            Show the scope limitation and neutral contact instructions.
        Offer N1 for observations, N2 to review existing notes, C2 or exit.
        A person wanting only questions can go directly to that prompt.

## D3 · Interruptions and ending

    WHEN Get help is selected
        Save a return location and focus target in the current view.
        Show static urgent support, scheduling, accessibility and accredited help.
        Separate urgent support from ordinary appointment guidance.
        No questionnaire, note analysis, automatic call or data forwarding.
        On close restore the same draft, position and focus if still valid.

    WHEN the person asks to clear, start over or exit with private notes
        Explain consequences and offer Keep as default.
        IF canceled, restore the original context without changing the revision.
        IF confirmed
            First retire the generation to reject late callbacks.
            Cancel pending lookups and detach printable and preview surfaces.
            Drop topics, draft buffers, search state, helper mode and return history.
            Clear visible inputs, validation messages and accessibility feedback.
            Do not promise to erase system storage, saved copies or printer queues.
            Show clean start and the external-copy warning.
    WHEN the page loses visibility
        Conceal the private surface where supported. Do not time out the user.
        Resume only on an explicit action. This is not authentication.
    WHEN the application is closed or a crash occurs
        Do not write a recovery copy. Acknowledge possible loss on next launch
        with general guidance only. Never infer what the previous user entered.
    WHEN history restores a previously discarded page
        Start fresh under D1. Do not replay old events or render old answers.

**Failure invariant.** Help cannot depend on search, a model, a valid plan, contact details or connectivity. Once an OS print dialog owns focus, control returns to the application only when the dialog closes.
