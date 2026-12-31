# Pseudocode 04: Guided C&P Exam Walkthrough & Simulator Engine

```text
PROGRAM: VRT_CP_Exam_Walkthrough
PURPOSE: Guide a veteran one question at a time through DBQ & DeLuca criteria
         for their upcoming C&P appointment, then highlight gaps in their practice answer.

FUNCTION start_walkthrough(db_conn, vault_conn, condition_input: str) -> WalkthroughSession:
    1. Resolve condition_input (plain English or DC) via `hybrid_search` -> primary DC + DBQ.
    2. Load deterministic question deck for that body system / DBQ:
       - Musculoskeletal:
           Q1: "Where does pain start when you bend or move it?" (38 CFR § 4.59)
           Q2: "How often do you have flare-ups, and how long do they last?" (DeLuca)
           Q3: "On your worst flare-up day, what daily tasks can you NOT do?"
           Q4: "Does it weaken, lock, swell, or give way after repeated use?"
           Q5: "Do you use a brace, cane, or miss work because of it?"
       - Mental Health (38 CFR § 4.130):
           Q1: "How does this affect your sleep, nightmares, or energy?"
           Q2: "How often do you have panic attacks, irritability, or trouble around people?"
           Q3: "How has this affected your job, friendships, or family?"
           Q4: "Do you ever forget tasks, lose focus, or need reminders?"
       - Presumptive / Systemic (Diabetes, Hypertension, Migraines, Sleep Apnea, Tinnitus):
           System-specific frequency/medication/incapacitating-episode prompts.
    3. Persist session state in VAULT_DB (`walkthrough_sessions`) so veteran never loses progress.
    4. RETURN first QuestionCard(plain_prompt, why_va_asks_this, example_phrasing).
END FUNCTION

FUNCTION evaluate_practice_answer(session, question_id, veteran_answer_text, coach_fn) -> GapFeedback:
    1. Save veteran's verbatim answer locally in VAULT_DB.
    2. Deterministic checklist coverage check:
       - Check for presence of key functional dimensions required by the DC/DBQ:
         * Frequency (days/week or times/month)
         * Severity / Pain onset point
         * Worst-day functional impact (walking, stairs, lifting, sleep, work)
    3. IF Gemini Coach enabled:
       - Send scrubbed answer + DC criteria to `ask_gemini_coach()` for gentle, encouraging feedback:
         "You clearly explained X. Before your exam, consider also telling the doctor Y."
    4. ELSE:
       - Return deterministic checklist feedback showing covered vs missing functional dimensions.
END FUNCTION
```
