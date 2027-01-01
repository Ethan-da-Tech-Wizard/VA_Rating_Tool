#!/usr/bin/env python3
"""
PROGRAM:       vrt/walkthrough.py - Guided C&P Exam Walkthrough & Practice-Answer Gap Engine.
PROGRAMMER:    Magi 3 (antigravity)
LAST MODIFIED: 2026-12-31
PURPOSE:       Guides veterans and active-duty service members one question at a time
               through condition-specific DBQ & CAVC criteria (DeLuca, Sharp, Mitchell,
               Correia, § 4.130, § 3.304(f)(5) MST), and checks practice answers for
               missing functional dimensions (frequency, pain onset, worst-day impact).
"""

from __future__ import annotations

from dataclasses import dataclass, field
import re
from typing import Dict, List


@dataclass(frozen=True)
class QuestionCard:
    """Single-screen accessible question card for the 1-step-at-a-time wizard."""

    question_id: str
    plain_prompt: str
    why_va_asks: str
    example_phrasing: str
    cfr_ref: str


@dataclass(frozen=True)
class GapFeedback:
    """Deterministic feedback showing covered vs missing functional exam details."""

    covered_dimensions: List[str]
    missing_dimensions: List[str]
    helpful_reminder: str


# Condition-family question decks grounded in official DBQs & CAVC precedent.
WALKTHROUGH_DECKS: Dict[str, List[QuestionCard]] = {
    # Musculoskeletal deck covers § 4.59 painful motion, DeLuca, Sharp, and Mitchell.
    "musculoskeletal": [
        # Card 1: Pinpoint exact pain-onset angle/position per 38 CFR § 4.59.
        QuestionCard(
            question_id="msk_pain_onset",
            plain_prompt="When you bend or move this joint or back, where does pain start?",
            why_va_asks="Under 38 CFR § 4.59 and DeLuca v. Brown, pain on motion qualifies for at least the minimum compensable rating.",
            example_phrasing="Example: 'Pain starts as soon as I bend my knee past halfway, and I cannot squat.'",
            cfr_ref="38 CFR § 4.59; DeLuca v. Brown",
        ),
        # Card 2: Capture flare-up frequency, duration, and triggers per Sharp v. Shulkin.
        QuestionCard(
            question_id="msk_flare_ups",
            plain_prompt="How often do you have flare-ups, how long do they last, and what triggers them?",
            why_va_asks="Under Sharp v. Shulkin (29 Vet. App. 26), examiners must estimate flare-up loss even if you feel okay during the exam.",
            example_phrasing="Example: 'Flare-ups happen 3 times a week after standing 15 minutes and last 2 days.'",
            cfr_ref="Sharp v. Shulkin, 29 Vet. App. 26",
        ),
        # Card 3: Capture worst-day functional loss per Mitchell v. Shinseki.
        QuestionCard(
            question_id="msk_worst_day",
            plain_prompt="On your worst flare-up day, what daily tasks (walking, stairs, dressing, work) can you NOT do?",
            why_va_asks="Under Mitchell v. Shinseki, functional impairment from pain—not pain alone—drives higher ratings.",
            example_phrasing="Example: 'On bad days I cannot climb stairs, need a cane, and miss work.'",
            cfr_ref="38 CFR §§ 4.40, 4.45; Mitchell v. Shinseki",
        ),
    ],
    # Mental health deck covers 38 CFR § 4.130 sleep, panic frequency, and occupational/social impact.
    "mental_health": [
        # Card 1: Sleep & nightmare frequency.
        QuestionCard(
            question_id="mh_sleep_energy",
            plain_prompt="How does this affect your sleep, nightmares, or daytime energy?",
            why_va_asks="38 CFR § 4.130 evaluates chronic sleep impairment, nightmares, and fatigue.",
            example_phrasing="Example: 'I wake up 3 to 4 times a night from nightmares and feel exhausted all day.'",
            cfr_ref="38 CFR § 4.130",
        ),
        # Card 2: Panic attacks & social avoidance.
        QuestionCard(
            question_id="mh_panic_irritability",
            plain_prompt="How often do you have panic attacks, irritability, or trouble being around people?",
            why_va_asks="Frequency of panic attacks (weekly vs near-continuous) separates 30%, 50%, and 70% brackets.",
            example_phrasing="Example: 'I have panic attacks twice a week and avoid crowded stores completely.'",
            cfr_ref="38 CFR § 4.130",
        ),
        # Card 3: Occupational & family impairment.
        QuestionCard(
            question_id="mh_work_family",
            plain_prompt="How has this affected your job, memory, or relationships with family?",
            why_va_asks="Occupational and social impairment is the core test for 38 CFR § 4.130 ratings.",
            example_phrasing="Example: 'I forgot tasks at work, argued with my supervisor, and isolate from family.'",
            cfr_ref="38 CFR § 4.130",
        ),
    ],
    # Hearing & Tinnitus deck covers 38 CFR § 4.87 DC 6260 and § 4.85 puretone/speech thresholds.
    "hearing_tinnitus": [
        # Card 1: Constant vs intermittent ringing/buzzing under DC 6260.
        QuestionCard(
            question_id="ear_tinnitus_constant",
            plain_prompt="Is the ringing, buzzing, or hissing in your ears constant or does it come and go?",
            why_va_asks="38 CFR § 4.87 DC 6260 evaluates recurrent or constant subjective tinnitus linked to service.",
            example_phrasing="Example: 'The high-pitched ringing in both ears is constant every day and keeps me awake.'",
            cfr_ref="38 CFR § 4.87, DC 6260",
        ),
        # Card 2: Noise exposure & speech understanding in crowds (§ 4.85).
        QuestionCard(
            question_id="ear_noise_speech",
            plain_prompt="What loud noises (weapons, engines, flight line, machinery) were you around in service, and do you miss words in groups?",
            why_va_asks="Audiologists test puretone thresholds and Maryland CNC word recognition under 38 CFR § 4.85.",
            example_phrasing="Example: 'I worked on flight-line jet engines without ear protection and ask people to repeat themselves.'",
            cfr_ref="38 CFR § 4.85 & § 4.87",
        ),
    ],
    # Systemic deck covers migraines, asthma, IBS, diabetes, and medication side effects.
    "systemic": [
        # Card 1: Prostrating attack / episode frequency.
        QuestionCard(
            question_id="sys_frequency",
            plain_prompt="How many days per week or month do symptoms or prostrating attacks stop your normal routine?",
            why_va_asks="Conditions like migraines (DC 8100), asthma, and IBS are rated by attack frequency and incapacitating episodes.",
            example_phrasing="Example: 'I have 3 prostrating headaches a month where I must lie in a dark room.'",
            cfr_ref="38 CFR Part 4",
        ),
        # Card 2: Continuous medication & secondary side effects.
        QuestionCard(
            question_id="sys_meds_side_effects",
            plain_prompt="What daily medications or treatments do you take, and do they cause side effects?",
            why_va_asks="Continuous medication or side effects (e.g. fatigue, GI issues, ED) can establish rating tiers or secondary claims.",
            example_phrasing="Example: 'I take daily blood pressure medication and need an inhaler every morning.'",
            cfr_ref="38 CFR § 3.310",
        ),
    ],
}

# Deterministic keyword markers checking whether a practice answer includes key exam facts.
FREQUENCY_RE = re.compile(
    r"\b(?:daily|every day|each day|weekly|per week|a week|per month|a month|times|hours?|days?|always|constant)\b",
    re.IGNORECASE,
)
SEVERITY_RE = re.compile(
    r"\b(?:pain|ache|sharp|numb|tingl|burn|swell|stiff|panic|nightmare|dizzy|ringing|short of breath|throbbing|severe)\b",
    re.IGNORECASE,
)
IMPACT_RE = re.compile(
    r"\b(?:walk|stand|stairs|lift|sleep|work|drive|dress|cane|brace|miss|cannot|can't|unable|stop|lie down|avoid)\b",
    re.IGNORECASE,
)


def pick_deck_for_condition(condition_query: str) -> str:
    """Select the matching walkthrough deck key from a plain-English condition query.

    Args:
        condition_query: User's condition name or symptom phrase.

    Returns:
        Deck key (`"musculoskeletal"`, `"mental_health"`, or `"systemic"`).
    """
    # Normalize query for case-insensitive keyword matching.
    q = (condition_query or "").lower()
    # Route trauma, mood, panic, sleep, and MST queries to the § 4.130 deck.
    if any(w in q for w in ("ptsd", "anxiety", "depress", "mental", "panic", "mst", "sleep", "nightmare")):
        return "mental_health"
    # Route hearing, ringing, ear, and tinnitus queries to the DC 6260 / § 4.85 deck.
    if any(w in q for w in ("tinnitus", "ringing", "buzzing", "ear", "hearing", "deaf")):
        return "hearing_tinnitus"
    # Route joint, spine, and mobility queries to the DeLuca/Sharp/Mitchell deck.
    if any(w in q for w in ("knee", "back", "spine", "shoulder", "hip", "ankle", "neck", "joint", "arthritis", "buckle")):
        return "musculoskeletal"
    # Default to systemic frequency/medication deck (migraines, asthma, IBS, diabetes).
    return "systemic"


def get_walkthrough_cards(condition_query: str) -> List[QuestionCard]:
    """Return the ordered list of QuestionCards for a given condition.

    Args:
        condition_query: Condition or symptom phrase.

    Returns:
        List of QuestionCard items.
    """
    # Resolve condition deck key and return a shallow copy of its cards.
    deck_key = pick_deck_for_condition(condition_query)
    return list(WALKTHROUGH_DECKS[deck_key])


def evaluate_practice_answer(answer_text: str) -> GapFeedback:
    """Check a veteran's practice answer for key functional dimensions.

    Args:
        answer_text: Plain-English practice answer typed or spoken by the veteran.

    Returns:
        GapFeedback highlighting covered and missing details.
    """
    # Trim whitespace and initialize covered/missing dimension trackers.
    text = (answer_text or "").strip()
    covered: List[str] = []
    missing: List[str] = []

    # Check 1: Frequency / duration (how often it happens).
    if FREQUENCY_RE.search(text):
        covered.append("How often / how long it lasts")
    else:
        missing.append("How often it happens (days per week or month)")

    # Check 2: Symptom / pain onset description.
    if SEVERITY_RE.search(text):
        covered.append("What the symptom or pain feels like")
    else:
        missing.append("What it feels like and where pain or symptoms start")

    # Check 3: Real-world functional impact (walking, stairs, sleep, work).
    if IMPACT_RE.search(text):
        covered.append("What daily activities it limits")
    else:
        missing.append("What daily tasks you cannot do on your worst days (walking, stairs, sleep, work)")

    # Compose plain-English coaching summary based on missing functional dimensions.
    if not missing:
        reminder = "Great answer! You covered frequency, symptoms, and real-life impact clearly and truthfully."
    else:
        reminder = "Good start. Before your exam, consider also mentioning: " + "; ".join(missing) + "."

    # Return structured GapFeedback for the 1-step-at-a-time walkthrough UI.
    return GapFeedback(
        covered_dimensions=covered,
        missing_dimensions=missing,
        helpful_reminder=reminder,
    )
