# Pseudocode 05: Large-Print Packet, Symptom Log & Lay Statement Builder

```text
PROGRAM: VRT_Packet_Builder
PURPOSE: Generate a large-print (16pt-18pt) 1-Page C&P Exam Cheat Sheet,
         30-day symptom diary export, and veteran-authored Lay Statement draft.

FUNCTION build_cp_cheat_sheet(vault_conn, session_id: str) -> ExportedArtifacts:
    1. Load veteran's saved walkthrough answers and symptom_logs from VAULT_DB.
    2. Never invent or embellish facts; use ONLY veteran-entered text + deterministic CFR reminders.
    3. Render Clean Large-Print HTML (with `@media print` CSS, 16pt+ font, high-contrast black-on-white):
       - Header: "My VA Exam Notes — Bring This To Your Appointment"
       - Section 1: "My Condition & Diagnostic Code Reference" (e.g., DC 5260)
       - Section 2: "My Worst Days & Flare-Ups (What I Need To Tell The Examiner)"
       - Section 3: "Key Reminders (Stop moving when pain starts; describe worst days)"
       - Section 4: "Secondary Conditions To Ask My Doctor About"
    4. Optionally render PDF via local print-to-PDF or pure-Python PDF library (ReportLab/WeasyPrint-free fallback: HTML print button).
    5. RETURN paths to HTML/PDF saved in `DATA_DIR / "exports"`.
END FUNCTION

FUNCTION build_lay_statement_draft(vault_conn, session_id: str) -> str:
    1. Format veteran's own chronological symptom entries into a clear VA Form 21-4138-style
       personal statement structure:
       - When it started / service connection context (entered by veteran)
       - Daily symptoms & frequency (entered by veteran)
       - Worst-day flare-ups & work/family impact (entered by veteran)
       - Closing truthfulness attestation line:
         "I certify that the statements on this form are true and correct to the best of my knowledge and belief."
    2. RETURN editable plain-text / Markdown / printable HTML draft.
END FUNCTION
```
