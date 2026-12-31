#!/usr/bin/env python3
"""
PROGRAM:       vrt/packet_builder.py - Large-Print C&P Cheat Sheet & Lay Statement Builder.
PROGRAMMER:    Magi 3 (antigravity)
LAST MODIFIED: 2026-12-31
PURPOSE:       Generates accessible, printable (16pt–18pt high-contrast HTML) appointment
               artifacts strictly from the veteran's own entered words:
                 1. 1-Page C&P Exam Cheat Sheet ("Bring This To Your Appointment").
                 2. 30-Day Symptom & Flare-Up Diary Table.
                 3. Doctor DBQ/Nexus Adequacy Checklist (M21-1 IV.i.3.A/C & V.ii.1).
                 4. Personal Lay Statement Draft (VA Form 21-4138 style).
"""

from __future__ import annotations

import html
from pathlib import Path
from typing import Dict, List, Optional

from vrt.vault import SymptomLogEntry


# Shared large-print CSS optimized for older adults and clean black-on-white printing.
PRINT_CSS = """
body { font-family: Arial, sans-serif; font-size: 16pt; line-height: 1.5; color: #000; background: #fff; max-width: 820px; margin: 24px auto; padding: 0 16px; }
h1 { font-size: 22pt; border-bottom: 2px solid #000; padding-bottom: 6px; }
h2 { font-size: 18pt; margin-top: 20px; }
.box { border: 2px solid #000; padding: 12px 16px; margin: 14px 0; }
table { width: 100%; border-collapse: collapse; margin-top: 12px; font-size: 14pt; }
th, td { border: 1px solid #000; padding: 8px; text-align: left; }
@media print { .no-print { display: none; } }
"""


def build_cp_cheat_sheet_html(
    condition_name: str,
    answers: Dict[str, str],
    secondary_notes: Optional[List[str]] = None,
) -> str:
    """Render a large-print 1-page C&P Exam Cheat Sheet from veteran-entered notes.

    Args:
        condition_name: Plain-English condition name.
        answers: Dictionary of walkthrough question_id -> veteran's own words.
        secondary_notes: Optional secondary conditions to ask their doctor about.

    Returns:
        XSS-escaped, print-ready HTML document string.
    """
    esc_cond = html.escape(condition_name)
    answer_items = "".join(
        f"<li><strong>{html.escape(k)}:</strong> {html.escape(v)}</li>"
        for k, v in answers.items()
        if v and v.strip()
    ) or "<li>No notes entered yet.</li>"

    sec_items = "".join(
        f"<li>{html.escape(s)}</li>" for s in (secondary_notes or [])
    ) or "<li>Ask your doctor if any other symptoms are caused by this condition (38 CFR § 3.310).</li>"

    return f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><title>VA Exam Notes - {esc_cond}</title>
<style>{PRINT_CSS}</style></head><body>
<h1>My VA Exam Notes: {esc_cond}</h1>
<div class="box">
  <h2>1. My Worst Days &amp; Flare-Ups (What I Need To Tell The Examiner)</h2>
  <ul>{answer_items}</ul>
</div>
<div class="box">
  <h2>2. Key Appointment Reminders (Truthful &amp; Complete)</h2>
  <ul>
    <li>Do not minimize symptoms or say &ldquo;I&rsquo;m fine&rdquo; out of habit.</li>
    <li>Stop moving during joint range-of-motion tests as soon as pain begins (38 CFR &sect; 4.59).</li>
    <li>Describe your worst flare-up days, how often they happen, and what daily tasks you cannot do (<em>Sharp v. Shulkin</em>).</li>
  </ul>
</div>
<div class="box">
  <h2>3. Possible Related Conditions To Ask My Doctor About</h2>
  <ul>{sec_items}</ul>
</div>
</body></html>"""


def build_symptom_diary_html(entries: List[SymptomLogEntry]) -> str:
    """Render a chronological large-print Symptom & Flare-Up Diary table.

    Args:
        entries: List of decrypted SymptomLogEntry objects.

    Returns:
        Print-ready HTML table string.
    """
    rows = "".join(
        f"<tr><td>{html.escape(e.log_date)}</td><td>{html.escape(e.condition_tag)}</td>"
        f"<td>{e.pain_score}/10</td><td>{'YES' if e.flare_up else 'No'}</td>"
        f"<td>{html.escape(e.notes)}</td></tr>"
        for e in entries
    ) or "<tr><td colspan='5'>No symptom diary entries recorded yet.</td></tr>"

    return f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><title>My Symptom Diary</title>
<style>{PRINT_CSS}</style></head><body>
<h1>My Symptom &amp; Flare-Up Diary</h1>
<table>
  <thead><tr><th>Date</th><th>Condition</th><th>Pain</th><th>Flare-Up</th><th>What Happened</th></tr></thead>
  <tbody>{rows}</tbody>
</table>
</body></html>"""


def build_doctor_dbq_checklist_html() -> str:
    """Render a 1-page Doctor DBQ & Nexus Adequacy Checklist (M21-1 IV.i.3.A/C & V.ii.1)."""
    return f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><title>Doctor DBQ &amp; Nexus Checklist</title>
<style>{PRINT_CSS}</style></head><body>
<h1>Checklist For Your Treating Doctor (M21-1 Adequacy Guide)</h1>
<div class="box">
  <ul>
    <li><strong>Signed &amp; Credentialed (M21-1 IV.i.3.A):</strong> Include clinician signature, printed name, medical license number, and specialty.</li>
    <li><strong>All Required DBQ Boxes Answered (M21-1 IV.i.3.C.1.a):</strong> Answer every applicable section including pain onset, repetitive-use loss, and flare-up estimates (<em>Sharp v. Shulkin</em>).</li>
    <li><strong>Nexus Standard (M21-1 V.ii.1):</strong> State whether the condition is &ldquo;at least as likely as not&rdquo; (&ge; 50% probability) caused or aggravated by service or a service-connected condition, with medical rationale (avoid vague words like &ldquo;might&rdquo; or &ldquo;could&rdquo;).</li>
  </ul>
</div>
</body></html>"""


def build_lay_statement_text(
    condition_name: str,
    service_context: str,
    daily_symptoms: str,
    flare_up_impact: str,
) -> str:
    """Assemble a veteran-authored VA Form 21-4138 style Lay Statement draft.

    Args:
        condition_name: Plain-English condition name.
        service_context: When/where it began (entered by veteran).
        daily_symptoms: Veteran's description of daily symptoms.
        flare_up_impact: Veteran's description of worst days and work/family impact.

    Returns:
        Editable plain-text lay statement strictly using veteran-provided facts.
    """
    return (
        f"STATEMENT IN SUPPORT OF CLAIM — {condition_name.strip()}\n\n"
        f"1. When It Started / Service Context:\n{service_context.strip()}\n\n"
        f"2. Daily Symptoms & Frequency:\n{daily_symptoms.strip()}\n\n"
        f"3. Worst Days, Flare-Ups & Daily Impact:\n{flare_up_impact.strip()}\n\n"
        "I certify that the statements on this form are true and correct to the best of "
        "my knowledge and belief.\n"
    )


def save_packet_html(export_dir: Path, filename: str, html_text: str) -> Path:
    """Write a generated HTML packet safely inside `export_dir`."""
    export_dir.mkdir(parents=True, exist_ok=True)
    safe_name = Path(filename).name
    out_path = export_dir / safe_name
    out_path.write_text(html_text, encoding="utf-8")
    return out_path
