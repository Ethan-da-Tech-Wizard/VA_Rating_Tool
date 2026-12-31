# Pseudocode 07: Accessible Senior-First GUI Wizard & Voice Support

```text
PROGRAM: VRT_Accessible_GUI_Wizard
PURPOSE: Provide a zero-jargon, 1-button-per-step web UI on 127.0.0.1
         tailored for non-tech-savvy senior / Vietnam-era veterans.

UI STATE MACHINE:
    SCREEN_0_WELCOME:
        - Huge title: "VA Exam Prep Helper (VRT)"
        - 3 big cards:
            [1] "Prepare For My Upcoming VA Exam"
            [2] "Check Vietnam / Agent Orange & PACT Act Rules"
            [3] "Calculate My Combined VA Rating (VA Math)"
        - Top bar: [A- Text] [A+ Text] [High Contrast] [Settings / API Key]

    SCREEN_1_PICK_CONDITION:
        - Plain-English search box: "Type what hurts or bothers you (example: knees, ringing in ears, PTSD, blood pressure)"
        - Big clickable tiles for top 12 common veteran conditions.

    SCREEN_2_PRESUMPTIVE_CHECK (if Vietnam/PACT selected):
        - Simple checkboxes for service locations & dates -> instant plain-English results.

    SCREEN_3_WALKTHROUGH_STEP (1 question per screen):
        - Progress bar: "Question 2 of 5"
        - Large 20pt prompt + [Read This Aloud] button (local OS TTS)
        - Large text box + optional [Speak Answer] button (local pywhispercpp STT)
        - [Why the VA asks this] expandable plain-English box
        - Bottom: [Back] and big primary [Next Question]

    SCREEN_4_REVIEW_AND_PRINT:
        - Shows verified CFR / DBQ checkpoints + any missing functional details
        - Big green button: [Print My 1-Page Exam Sheet]
        - Secondary button: [Save My Notes Safely On This Computer]

VOICE INPUT HANDLER (Optional Offline STT):
    FUNCTION handle_voice_record(audio_wav_bytes):
        1. Verify local `whisper.cpp` / `pywhispercpp` model exists.
        2. Transcribe audio 100% locally in-memory (never send audio to cloud).
        3. Return plain text into the active answer box for veteran review/editing.
END FUNCTION
```
