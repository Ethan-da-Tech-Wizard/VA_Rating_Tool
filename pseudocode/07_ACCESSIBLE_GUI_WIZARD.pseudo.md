# Pseudocode 07: Accessible Senior-First GUI Wizard & Voice Support

```text
PROGRAM: VRT_Accessible_GUI_Wizard
PURPOSE: Provide a zero-jargon, 1-button-per-step web UI on 127.0.0.1
         for any veteran or person still serving. Large type so an
         80-year-old can use it alone. Vietnam is one path, not the door.
         The page that runs today is the percent check. Do not draw a
         button for a screen that is not built.

UI STATE MACHINE:
    SCREEN_0_WELCOME:
        - Huge title: "VA Exam Prep Helper (VRT)"
        - Upfront Intent to File (VA Form 21-0966, 38 CFR § 3.155) reminder banner
        - 4 big cards:
            [1] "Prepare For My Upcoming VA Exam"
            [2] "Talk To The Helper & See Official Documents"
            [3] "Check a service path. Vietnam is one path."
            [4] "Calculate My Combined VA Rating, TDIU & SMC"
        - Top bar: [A- Text] [A+ Text] [High Contrast] [Auto-Read: ON/OFF] [Settings / API Key]

    SCREEN_AI_DOC_CHAT ("Talk To Helper & See Documents"):
        - Left Pane (Plain-English AI Coach):
            * Big [Tap To Speak] mic button (pywhispercpp offline STT) + large text box
            * AI Answer in 18pt+ text + [Hear This Aloud] button (piper-tts WAV)
            * Automatic citation pills: [See 38 CFR § 4.59] [See Knee DBQ Page 3]
        - Right Pane (Official Document Viewer):
            * Displays the exact cited DBQ PDF page (pypdfium2 PNG + yellow highlight boxes)
              OR large-print 38 CFR / M21-1 HTML with <mark> highlight
            * [Prev Page] [Next Page] [Read Highlighted Rule Aloud] [Print This Page]

    SCREEN_1_PICK_CONDITION:
        - Plain-English search box: "Type what hurts or bothers you (example: knees, ringing in ears, PTSD, blood pressure)"
        - Big clickable tiles for top 12 common veteran conditions.

    SCREEN_2_PRESUMPTIVE_CHECK (any era; no place required for the percent):
        - Path choice: anyone, chronic, herbicide, toxic, gulf, lejeune, pow, radiation, als, tropical.
        - Place and dates only when that path uses them. A miss is not a denial.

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
