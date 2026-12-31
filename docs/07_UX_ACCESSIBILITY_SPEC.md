# 07. UX & Senior Accessibility Specification — VA Rating Tool (`VRT`)

**Document ID:** `VRT-UX-007`  
**Target Audience:** Any veteran or service member using VRT alone. Large type and a read-or-hear path exist so an 80-year-old can use it with no one else in the room. Vietnam service is not required.

---

## 1. Non-Negotiable Accessibility Standards

1. **Zero Terminal / Zero Setup Friction:**
   - One double-click desktop launcher (`Start_VA_Rating_Tool`) starts the local `127.0.0.1` server and opens the browser automatically.
2. **Large-Print Typography & Contrast (WCAG AAA):**
   - Base body font: **18px–20px** sans-serif (`system-ui`, `Arial`), headings **28px–36px**, line-height **1.6**.
   - High-contrast **Warm Paper** default theme (`#FAF8F5` background, `#111827` text, `#0B4F6C` primary buttons) + 1-click **High-Contrast Dark** toggle and **`A+` / `A-`** text-size buttons pinned at the top of every page.
3. **One Task / One Question Per Screen:**
   - No sidebars full of 20 links, no nested dropdowns, no pop-up modals.
   - Maximum **2–3 large buttons** per screen (`Back`, `Next`, `Read This Aloud`).
4. **Plain-English / Zero-Jargon Mode:**
   - Never show `VASRD`, `DBQ`, `C&P`, or `TDIU` without an inline plain-English label (e.g., *"Your VA Exam (called a C&P Exam)"*, *"Doctor's Checklist (DBQ)"*).
   - Plain-language symptom search: typing `"ringing in my ears"` or `"bad knees"` finds `DC 6260 (Tinnitus)` and `DC 5260 (Knee)` automatically.
5. **Voice Support (Zero-Typing Full Loop, 100% Offline):**
   - **"Read Aloud" & Auto-Speak (TTS):** Every AI response and walkthrough card has a large **"Hear This Aloud"** button (plus an **"Auto-Read Answers"** toggle) powered by offline **`piper-tts`** (`GPL-3.0-or-later`, ~63 MB `medium` English voice) served as WAV to `<audio>`, with `localService === true` Web `SpeechSynthesis` fallback.
   - **"Tap to Speak" (STT):** Large **"Speak Your Question or Answer"** microphone button powered by local offline **`pywhispercpp`** (`MIT`)—never streaming microphone audio to cloud servers.
6. **Side-by-Side "Show Me the Document" Panel:**
   - When the veteran asks the AI a question, the screen shows the plain-English answer on the left and the **actual official document** on the right (highlighted DBQ PDF page rendered via `pypdfium2`, or highlighted 38 CFR / M21-1 text) with **"Print This Page"** and **"Read Highlighted Rule Aloud"**.
7. **Print-First Output:**
   - Every walkthrough ends with a big green **"Print My Appointment Sheet"** button producing a clean, large-print **1-Page C&P Cheat Sheet** with checkboxes.

---

## 2. Post-Lock Addition: Human-Recorded Walkthrough Voices (Real Person Option)

- **Voice Source Switcher (`human` | `piper` | `os_tts` | `off`):** Veterans or caregivers can choose **"Real Human Voice"** instead of AI/computer speech so the walkthrough feels warm and never robotic or annoying.
- **Drop-In or Record:** Supports dropping `.wav`, `.mp3`, `.ogg`, or `.m4a` clips into `resources/voices/human/{screen_id}.*`, OR recording directly in the UI via **"Record My Own Voice For This Screen"**. Automatically falls back to `piper-tts` / OS TTS only if a screen has no human recording yet.
