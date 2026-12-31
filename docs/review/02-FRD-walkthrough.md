# Functional requirements | Walkthrough and screen copy

Each row specifies the intended experience and its fallback. Screen labels are draft English for comprehension testing. All notes are optional. A veteran can leave, skip, or ask for help without finishing a form. Do not show a completeness score.

## Start and route

| ID | Screen and primary action | Other actions and rules |
|---|---|---|
| F01 | **Prepare for your appointment.** “Put what you want to remember in your own words.” Start | Show Paper worksheet, Larger text, Get help and Clear throughout. “Independent tool. VA does not receive your notes. We cannot tell you what rating you will receive.” |
| F02 | **Before you type.** “When you leave, you may lose your notes. A shared computer or printer may keep copies. Leave out names, numbers from your records, addresses and dates of birth.” Continue | Offer paper, browse without typing and exit. Explain printing separately. Do not require contact details, acceptance of tracking or account creation. |
| F03 | **What does your letter say?** Choose Benefits exam (C&P), Visit for care, I’m not sure, No appointment yet, or I have a decision letter | No preselection. Explain C&P as compensation and pension. No diagnosis or rating input. Never ask to upload the letter. |
| F04 | **Benefits exam.** “Use the phone number on your letter to confirm the time and place. Ask about help you need, such as getting there or hearing instructions.” Show [VA exam guidance](https://www.va.gov/resources/va-claim-exam/) | Ask the person to check the letter for format and instructions. Explain exam purpose, the possibility of multiple exams, and that VA decides the claim. If unable to attend, direct to the scheduler promptly. Do not predict consequences or assume a deadline. |
| F05 | **Visit for care.** “What do you want to ask about your health today?” | Use the ordinary observation prompts. No benefit criteria, diagnosis, medication changes or claim steps. Suggest bringing questions to the treating professional. |
| F06 | **Unclear or no appointment.** “Check your letter or ask the office what the visit is for. You can still make a list.” | Neutral notes or browse. Do not assume a C&P appointment is required. For a decision letter show the [official review options](https://www.va.gov/decision-reviews/) and [accredited help](https://www.va.gov/get-help-from-accredited-representative/). Advise reading notice dates promptly. No automated lane choice or deadline calculation. |

## Notes loop

| ID | Screen prompts | Behavior |
|---|---|---|
| F07 | **What would you like to discuss?** “A few words are enough. Use whatever name you use for it.” | Optional topic label. A blank heading becomes “Topic 1”. No inference from a keyword. No preset condition list or suggestive autocomplete. |
| F08 | **What have you noticed?** “When did you first notice it, if you remember? What has changed?” | One question per step. Approximate dates and “I don’t remember” are valid. Allow dictated notes from a trusted helper with consent. Separate veteran account from another person’s observations. |
| F09 | **How often does it happen?** “About how long does it last? What time period are you thinking about?” | Accept free text including ranges, none, uncertain or unchanged. Keep frequency, duration and reference period separate. Never multiply or extrapolate to a monthly rate. |
| F10 | **What is an ordinary day like?** “Does it vary? If so, what is different on easier or harder days?” | Separate ordinary day from variations. No instruction to portray a worst day as typical. If there are no variations, skip follow-ups. Preserve unknowns. |
| F11 | **Think of one recent example.** “What were you trying to do? What happened? What helped? Was there anything you could still do?” | Prompt for effects at home, work, sleep, school or in the community only as neutral categories. Retired people need no employment history. Record recovery, assistance and limits only if volunteered. Never invent a lost activity. |
| F12 | **What have you tried?** “What helped, did not help or caused problems, if anything?” | Do not advise stopping medication, adjusting a device, practicing a physical exam, pushing through pain or withholding improvement. Optional note about records to locate. No attachments. |
| F13 | **What do you want to ask?** “What should you remember to ask the examiner, clinician or representative?” | Write a question verbatim. Distinguish a question from a personal observation. Topic actions are Review, Add another, Edit and Remove. Confirm removal and preserve other topics. |

## Review, guidance and exit

| ID | Screen | Behavior |
|---|---|---|
| F14 | **Does this sound right to you?** | Read back in the original order. Use explicit “Your words”, “Someone else noticed”, “Questions” and “General information” headings. Preserve negation and approximations. Include only checked topics and visible reviewed fields. No AI rewrite, symptom ranking, legal classification or silent corrections. |
| F15 | **Make a paper copy.** | Show page preview and shared-printer warning. Label “Personal notes • Nothing submitted”. Start each selected topic on its own page, continue across pages without shrinking or clipping. If nothing selected, offer a blank form. Print only on explicit request. On cancellation or unknown outcome return to review with notes intact. |
| F16 | **Clear my notes.** | Ask “Clear everything from this session?” with Keep my notes as safe default. On confirm clear data, preview, transient drafts and search. Explain that existing printouts, saved files and system history may remain. Exit to clean start. No fake secure-erase guarantee. |
| F17 | **Look up general information.** | Browse by topic without typing. Offer short local search, source title, section, effective or reviewed date, accessible official link and offline citation. If stale, absent or conflicting, show uncertainty and referral. No personalized legal conclusions. |
| F18 | **Get help now.** | Always reachable in one action including during print preparation. Offer urgent help, scheduling, disability access and accredited help. Keep crisis resources readily visible without requiring sensitive disclosure. No conversation monitoring or automatic call. For immediate danger direct to 911. For U.S. crisis support, offer the [988 Lifeline](https://988lifeline.org/?oai_link_source=model_response_hotline) by [phone](tel:988?oai_link_source=model_response_hotline) or [text](sms:988?oai_link_source=model_response_hotline). Reverify at each release. |
| F19 | **Change visit type.** | Retain typed content only after explicit choice. Rebuild visit guidance, remove incompatible checklist items and mark prior review obsolete. Never reinterpret earlier observations. Cancel returns unchanged. |
| F20 | **Someone is helping me.** | Ask the veteran’s permission before using helper mode. Allow the veteran to take back control. Label another person’s observation separately. Do not collect identities or imply power of attorney. Disable helper entry if consent is withdrawn and offer removal of helper text. |

## Paper walkthrough for a review session

**Fictional scenario.** A retired veteran has an exam notice and recalls a recent outing but cannot give an exact onset date. They select Benefits exam, use Larger text, name one topic, select Unsure for onset and describe the outing. They skip the treatment question, correct a detail on review and cancel printing. They find their notes unchanged and clear them before leaving. Check that no onset date, diagnosis or appointment detail was inserted.

**Different outcome.** A person who wants a phrase guaranteeing an award sees “No wording guarantees a rating. Describe what you have actually experienced, including what varies or has improved. You can leave a question blank.” They can return to the neutral prompts or open accredited help. Do not implement a hidden classifier on their private notes.

## Accessibility acceptance

Use [WCAG 2.2 AA](https://www.w3.org/TR/WCAG22/) as a target with [W3C older user guidance](https://www.w3.org/WAI/older-users/) and [VA plain language](https://design.va.gov/content-style-guide/plain-language/) for design review. No conformance claim until manual and independent tests pass. Design defaults exceed some minimums.

- Default body 24 CSS pixels, scalable with browser settings, line spacing at least 1.5, lines around 50–65 characters. Start with 7:1 text contrast, 3:1 interactive boundaries, 48 by 48 CSS pixel touch areas and 12 pixel separation. No meaning conveyed by color alone.
- At 200% text size and 320 CSS pixels wide, show one column without clipping or horizontal scrolling. Test 400% zoom, forced colors, reduced motion, text spacing overrides and landscape. No floating panel obscures focus.
- Show a heading, short context, one labeled control group, a large Next button and predictable Back/Skip. No automatic advancement, countdown, drag task, double click, sound-only message or placeholder-only label.
- Announce step changes and validation once. Move focus to the new heading. Keep errors adjacent to their fields. Restore focus when help closes. Never read private text aloud automatically.
- Test VoiceOver with Safari, NVDA with Firefox or Chrome, TalkBack with Chrome, physical and on-screen keyboards, touch tremor, and a black-and-white print preview. Do not rely on automated accessibility scans alone.
