# 07. UX & Senior Accessibility Specification — VA Rating Tool (`VRT`)

**Document ID:** `VRT-UX-007`  
**Target Audience:** Non-tech-savvy senior / Vietnam-era veterans using VRT alone with zero assistance.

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
5. **Voice Support (Optional, Offline):**
   - **"Read Aloud"** button on every walkthrough card (local OS TTS).
   - **"Speak Your Answer"** microphone button (`pywhispercpp` offline) so veterans with arthritis or typing difficulty can dictate symptom descriptions privately.
6. **Print-First Output:**
   - Every walkthrough ends with a big green **"Print My Appointment Sheet"** button producing a clean, large-print **1-Page C&P Cheat Sheet** with checkboxes.
