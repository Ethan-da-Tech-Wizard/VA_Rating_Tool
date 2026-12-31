# 08 — UX & Accessibility Specification: VA_Rating_Tool (VRT)

**Project:** `VA_Rating_Tool` (`VRT`)  
**Design Target:** Non-tech-savvy Vietnam-era veteran using the app **alone at home with zero assistance**.  
**Last Updated:** 2026-12-31  

---

## 1. Core UX Principles ("Zero-Friction, Zero-Jargon")
1. **One Icon, One Window:** Double-click `VA Rating Tool` -> opens directly into a calm, clean native window. No terminal, no `localhost:8080` URLs to type, no login.
2. **Maximum 4 Choices on Home Screen:** Never overwhelm the user with 20 tiles or nested menus.
3. **One Question Per Screen (Wizard Flow):** During the C&P Exam Walkthrough, show **1 clear question at a time**, large Yes/No/Sometimes buttons, and an optional text/voice box.
4. **6th-Grade Plain Language:** Automatically translate VA jargon inline:
   - *"C&P Exam"* -> *"Your VA Disability Checkup Appointment"*
   - *"DBQ"* -> *"The Doctor's Checklist Form"*
   - *"Flare-up"* -> *"Your Worst Pain/Symptom Days"*
   - *"Secondary Condition"* -> *"A New Health Problem Caused by an Existing Service Injury"*

## 2. WCAG 2.2 Level AAA Visual & Motor Standards
- **Contrast (SC 1.4.6 AAA):** Minimum **7:1** contrast ratio (`#111827` dark ink on `#FFFFFF` or `#FFFDF7` warm white background; optional High-Contrast Dark Mode `#FFFFFF` on `#0B0F19`).
- **Typography (SC 1.4.12):**
  - Body text: **18px minimum** (20px default, with a top-right **`A+` / `A-` Text Size** toggle up to 26px).
  - Line height: **1.6×**; font weight: medium (`500`) so letters never wash out.
- **Click/Tap Targets (SC 2.5.5 AAA):** Every button, checkbox, and link is at least **48 × 48 px** with generous spacing (`16px` gap) for arthritic hands or tremors.
- **Voice Input & Read-Aloud:** Support OS dictation / Web Speech API microphone button ("Speak Your Answer") and a "Read This Aloud" button on every wizard step.

## 3. The 1–2 Page Printable C&P Exam Prep Packet (`@media print`)
- Every walkthrough ends with a big green **"Print My Appointment Sheet"** button (and **"Save PDF"**).
- Uses `@media print` CSS:
  - Pure black-on-white, **14pt** font, zero UI buttons/chrome.
  - Fits cleanly on **1–2 pages** the veteran can fold into their pocket and hand/reference at their C&P exam.
  - Sections: (1) My Conditions, (2) My Worst-Day Symptoms & Flare-Ups, (3) How This Affects My Daily Life & Work, (4) VA Criteria Checklist (38 CFR Part 4), (5) Reminder: *"Be honest, describe your worst days, and mention any flare-ups."*
