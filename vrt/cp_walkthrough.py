# ==============================================================================
# PROGRAM:       vrt/cp_walkthrough.py - Guided C&P Exam Walkthrough & Packets
# PROGRAMMER:    Magi 4 (antigravity)
# LAST MODIFIED: 2026-12-31
# PURPOSE:       Provides plain-English, 1-question-per-screen C&P exam
#                preparation prompts grounded in 38 CFR §§ 4.40, 4.45, 4.59
#                (DeLuca v. Brown & Sharp v. Shulkin flare-up/painful-motion
#                rules), plus printable 1-2 page Cheat Sheet, Lay/Buddy
#                Statement formatter (VA Form 21-10210 / 21-4138 style), and
#                Inadequate Exam / HLR checklist (38 CFR § 3.2601).
# ==============================================================================
"""Guided C&P Exam Walkthrough, Cheat Sheet & Lay Statement Builder."""

from __future__ import annotations

from dataclasses import dataclass
import html
from typing import Dict, List

from vrt.gemini_coach import HARDCODED_DISCLAIMER


@dataclass(frozen=True)
class QuestionCard:
    """One plain-English walkthrough question for an upcoming VA exam."""

    step_id: str
    question: str
    why_va_asks: str
    cfr_ref: str


# Curated condition walkthroughs covering musculoskeletal, mental health, and tinnitus/general
_WALKTHROUGH_CARDS: Dict[str, List[QuestionCard]] = {
    "musculoskeletal": [
        QuestionCard(
            step_id="pain_onset",
            question="When you move this joint or back, at what point does pain start?",
            why_va_asks="38 CFR § 4.59 requires at least the minimum compensable rating when motion is painful.",
            cfr_ref="38 CFR § 4.59; DeLuca v. Brown",
        ),
        QuestionCard(
            step_id="flare_ups",
            question="What happens during your worst flare-ups? How often do they happen and how long do they last?",
            why_va_asks="Under Sharp v. Shulkin, the examiner must estimate your lost movement during flare-ups, even if you are having a good day at the exam.",
            cfr_ref="38 CFR § 4.40 & § 4.45; Sharp v. Shulkin",
        ),
        QuestionCard(
            step_id="daily_impact",
            question="What daily tasks (walking, stairs, lifting, standing, sleeping, or working) can you no longer do safely?",
            why_va_asks="VA rates functional loss—how your condition limits real daily life and work.",
            cfr_ref="38 CFR § 4.40",
        ),
    ],
    "mental_health": [
        QuestionCard(
            step_id="sleep_panic",
            question="How often do you have nightmares, panic attacks, or trouble sleeping?",
            why_va_asks="Frequency of panic attacks and sleep impairment directly affect 38 CFR § 4.130 rating levels.",
            cfr_ref="38 CFR § 4.130",
        ),
        QuestionCard(
            step_id="work_social",
            question="How does this affect your ability to hold a job, concentrate, or get along with family and coworkers?",
            why_va_asks="VA evaluates occupational and social impairment across 0% to 100% tiers.",
            cfr_ref="38 CFR § 4.130",
        ),
    ],
    "general": [
        QuestionCard(
            step_id="worst_day",
            question="Describe your worst days in your own words, how often they occur, and any missed work.",
            why_va_asks="Giving concrete, honest examples helps the examiner record accurate severity and frequency.",
            cfr_ref="38 CFR § 3.159(a)(2)",
        ),
    ],
}


def get_walkthrough_cards(category: str) -> List[QuestionCard]:
    """Returns plain-English C&P walkthrough cards for a condition category."""
    key = category.strip().lower()
    if any(k in key for k in ("knee", "back", "neck", "shoulder", "hip", "ankle", "joint", "musculo", "spine")):
        return list(_WALKTHROUGH_CARDS["musculoskeletal"])
    if any(k in key for k in ("ptsd", "mental", "anxiety", "depression", "stress")):
        return list(_WALKTHROUGH_CARDS["mental_health"])
    return list(_WALKTHROUGH_CARDS["general"])


def build_cp_cheat_sheet_html(
    *,
    condition_name: str,
    answers: Dict[str, str],
) -> str:
    """Builds a high-contrast 1-2 page printable HTML C&P Exam Prep Sheet.

    Args:
        condition_name: Plain-English condition name (e.g., "Right Knee Pain").
        answers: Mapping of step_id -> veteran's own words.

    Returns:
        Self-contained printable HTML document with @media print CSS (14pt+ font).
    """
    safe_cond = html.escape(condition_name)
    rows = "\n".join(
        f"<li><strong>{html.escape(k.replace('_', ' ').title())}:</strong> {html.escape(v)}</li>"
        for k, v in answers.items()
        if v.strip()
    )
    if not rows:
        rows = "<li>No notes entered yet.</li>"

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>C&amp;P Exam Prep Sheet — {safe_cond}</title>
<style>
  body {{ font-family: Arial, sans-serif; color: #000; background: #fff; font-size: 14pt; line-height: 1.5; margin: 24px; }}
  h1 {{ font-size: 20pt; border-bottom: 2px solid #000; padding-bottom: 6px; }}
  .box {{ border: 2px solid #000; padding: 12px; margin: 14px 0; break-inside: avoid; }}
  .disclaimer {{ font-size: 11pt; border-top: 1px solid #444; margin-top: 20px; padding-top: 8px; }}
  @media print {{ .no-print {{ display: none; }} body {{ margin: 0.5in; }} }}
</style>
</head>
<body>
  <h1>VA Appointment Prep Sheet: {safe_cond}</h1>
  <div class="box">
    <strong>My Notes (In My Own Words):</strong>
    <ul>{rows}</ul>
  </div>
  <div class="box">
    <strong>Helpful Reminders for Your Exam:</strong>
    <ul>
      <li>Be honest. Do not say "I am fine" out of habit if you are in pain.</li>
      <li>Tell the examiner when pain starts during movement (38 CFR § 4.59) — do not push through pain.</li>
      <li>Describe your <strong>worst flare-up days</strong>, how often they happen, and how they limit daily tasks (<em>Sharp v. Shulkin</em>).</li>
    </ul>
  </div>
  <div class="box">
    <strong>After the Exam (If Something Was Missed — 38 CFR § 3.2601):</strong>
    <p>If your decision says the examiner ignored your flare-ups or lay statements, ask an accredited VSO about a <strong>Higher-Level Review (VA Form 20-0996)</strong> Duty-to-Assist error.</p>
  </div>
  <p class="disclaimer">{html.escape(HARDCODED_DISCLAIMER)}</p>
</body>
</html>"""


def build_lay_statement_draft(
    *,
    author_role: str,
    condition_name: str,
    observed_facts: str,
) -> str:
    """Formats the veteran's/buddy's own words into a VA Form 21-10210 / 21-4138 draft.

    Args:
        author_role: "Veteran" or "Spouse / Buddy".
        condition_name: Condition being described.
        observed_facts: User-entered observable facts (never invented).

    Returns:
        Formatted plain-text lay statement with 38 CFR § 14.629 disclaimer.
    """
    return (
        f"LAY / WITNESS STATEMENT DRAFT (VA Form 21-10210 / 21-4138 Format)\n"
        f"Role: {author_role.strip() or 'Veteran'}\n"
        f"Condition: {condition_name.strip()}\n"
        f"Authority: 38 CFR § 3.159(a)(2) (Competent Lay Evidence)\n\n"
        f"Statement (In Author's Own Words):\n{observed_facts.strip()}\n\n"
        f"I certify that the statements on this form are true and correct to the best of my knowledge and belief.\n\n"
        f"--- NOTE ---\n{HARDCODED_DISCLAIMER}\n"
    )
