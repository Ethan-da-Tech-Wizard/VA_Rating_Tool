#!/usr/bin/env python3
"""
PROGRAM:       vrt/engine.py - Deterministic VA Math, Bilateral § 4.26(d), TDIU, SMC & Presumptives.
PROGRAMMER:    Magi 3 (antigravity)
LAST MODIFIED: 2026-12-31
PURPOSE:       Implements 100% deterministic, citation-backed VA disability math and
               screening rules per 38 CFR Part 3, Part 4, and 38 U.S.C. § 1116 (PACT Act):
                 - 38 CFR § 4.25: Whole-person remaining-efficiency combined rating & rounding.
                 - 38 CFR § 4.26(d): Bilateral Factor (+10%) with April 2023 exclusion rule.
                 - 38 CFR § 4.16(a)/(b): TDIU schedular aggregation & extraschedular flag.
                 - 38 CFR § 3.350: Special Monthly Compensation (SMC-K, SMC-S, SMC-L).
                 - 38 CFR § 3.155: Intent to File (VA Form 21-0966) effective-date reminder.
                 - 38 CFR § 4.14: Avoidance of pyramiding warnings.
                 - 38 CFR §§ 3.307, 3.309(e) & 38 U.S.C. § 1116: Agent Orange & PACT Act screener.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date
from decimal import Decimal, ROUND_HALF_UP
from itertools import combinations
from typing import Any, Dict, List, Literal, Optional, Tuple


# Valid limb categories for 38 CFR § 4.26 bilateral factor pairing.
LimbType = Literal[
    "none",
    "left_arm",
    "right_arm",
    "left_leg",
    "right_leg",
    "paired_skeletal_muscle",
]


@dataclass(frozen=True)
class Disability:
    """Represents a single service-connected or claimed VA disability.

    Attributes:
        id: Unique identifier within the veteran's local list.
        name: Plain-English condition name.
        dc_code: 4-digit VASRD Diagnostic Code string (e.g. "5260", "7522").
        percent: Schedular rating percentage (0..100 in steps of 10).
        limb: Extremity/muscle category for 38 CFR § 4.26 bilateral pairing.
        muscle_group: Optional muscle-group tag for paired skeletal muscles.
        body_system: Body system key (e.g. "orthopedic", "neuropsychiatric").
        etiology: Optional shared etiology / single accident ID for § 4.16(a).
        is_combat_or_pow: True when incurred in combat or as a former POW.
    """

    id: str
    name: str
    dc_code: str = ""
    percent: int = 0
    limb: LimbType = "none"
    muscle_group: Optional[str] = None
    body_system: str = "general"
    etiology: Optional[str] = None
    is_combat_or_pow: bool = False


@dataclass(frozen=True)
class TDIUResult:
    """Result of 38 CFR § 4.16(a)/(b) Individual Unemployability evaluation."""

    schedular_eligible: bool
    extraschedular_38cfr_4_16b: bool
    max_single_or_group: int
    form: str = "VA Form 21-8940"
    citation: str = "38 CFR § 4.16(a)/(b)"


@dataclass(frozen=True)
class BenefitAlert:
    """Structured alert for SMC, Intent to File, or Pyramiding reminders."""

    title: str
    citation: str
    plain_explanation: str


@dataclass(frozen=True)
class RatingResult:
    """Complete deterministic output of `calculate_va_rating`."""

    combined_percent: int
    raw_percent: float
    bilateral_note: str
    tdiu: TDIUResult
    zero_pct_3_324_note: bool
    pyramiding_warnings: List[BenefitAlert] = field(default_factory=list)
    cfr_refs: List[str] = field(
        default_factory=lambda: ["38 CFR § 4.25", "38 CFR § 4.26(d)", "38 CFR § 4.16(a)"]
    )


@dataclass(frozen=True)
class PresumptiveMatch:
    """Represents a qualifying Vietnam / PACT Act presumptive exposure match."""

    location: str
    citation: str
    conditions: List[str]
    one_year_manifestation_conditions: List[str]


# Verified Agent Orange / PACT Act locations and inclusive service date windows.
AGENT_ORANGE_LOCATIONS: Dict[str, Tuple[date, date, str]] = {
    "vietnam": (date(1962, 1, 9), date(1975, 5, 7), "38 CFR § 3.307(a)(6); 38 U.S.C. § 1116(a)(2)"),
    "thailand": (date(1962, 1, 9), date(1976, 6, 30), "38 U.S.C. § 1116 (PACT Act)"),
    "laos": (date(1965, 12, 1), date(1969, 9, 30), "38 U.S.C. § 1116 (PACT Act)"),
    "cambodia_mimot_krek": (date(1969, 4, 16), date(1969, 4, 30), "38 U.S.C. § 1116 (PACT Act)"),
    "guam_american_samoa": (date(1962, 1, 9), date(1980, 7, 31), "38 U.S.C. § 1116 (PACT Act)"),
    "johnston_atoll": (date(1972, 1, 1), date(1977, 9, 30), "38 U.S.C. § 1116 (PACT Act)"),
    "korean_dmz": (date(1967, 9, 1), date(1971, 8, 31), "38 CFR § 3.307(a)(6) / PACT Act"),
}

# Verified herbicide presumptive conditions (38 CFR § 3.309(e) + 38 U.S.C. § 1116 PACT Act).
HERBICIDE_CONDITIONS: List[str] = [
    "Hypertension (High Blood Pressure) [PACT Act]",
    "Monoclonal Gammopathy of Undetermined Significance (MGUS) [PACT Act]",
    "Type 2 Diabetes Mellitus",
    "Ischemic Heart Disease",
    "Hypothyroidism",
    "Parkinson's Disease / Parkinsonism",
    "Prostate Cancer",
    "Bladder Cancer",
    "Respiratory Cancers (Lung, Bronchus, Larynx, Trachea)",
    "Chronic B-Cell Leukemias (including Hairy Cell)",
    "Hodgkin's Lymphoma",
    "Non-Hodgkin's Lymphoma",
    "Multiple Myeloma",
    "Soft-Tissue Sarcomas",
    "AL Amyloidosis",
]

# Conditions requiring >=10% manifestation within 1 year of last exposure.
ONE_YEAR_HERBICIDE_CONDITIONS: List[str] = [
    "Chloracne (or consistent acneform disease)",
    "Porphyria Cutanea Tarda",
    "Early-Onset Peripheral Neuropathy",
]


def round_half_up_int(value: Decimal) -> int:
    """Round a Decimal to the nearest whole integer using standard half-up rounding.

    Args:
        value: Exact Decimal value to round.

    Returns:
        Rounded integer value.
    """
    # Use ROUND_HALF_UP so .5 always rounds upward per VA combined-table rules.
    return int(value.quantize(Decimal("1"), rounding=ROUND_HALF_UP))


def round_to_nearest_10(value: Decimal) -> int:
    """Round a combined rating to the nearest 10% (ending in 5 rounds up).

    Args:
        value: Combined rating as a Decimal (0..100).

    Returns:
        Final VA combined percentage (0..100 in multiples of 10).
    """
    # Round fractional decimals to a whole integer first to prevent truncation bugs (64.6 -> 65 -> 70).
    whole = round_half_up_int(value)
    remainder = whole % 10
    if remainder >= 5:
        return min(100, whole + (10 - remainder))
    return max(0, whole - remainder)


def combine_descending(values: List[Decimal]) -> Decimal:
    """Combine disability ratings highest-to-lowest under 38 CFR § 4.25.

    Args:
        values: Sequence of Decimal percentages (> 0).

    Returns:
        Unrounded combined whole-number Decimal (0..100) prior to final nearest-10 rounding.
    """
    # Filter non-compensable values and sort strictly descending.
    ordered = sorted([Decimal(v) for v in values if v > 0], reverse=True)
    if not ordered:
        return Decimal(0)

    # Start with the highest single disability, then apply each next to remaining efficiency.
    combined = round_half_up_int(ordered[0])
    for val in ordered[1:]:
        step_val = round_half_up_int(val)
        remaining = Decimal(100 - combined)
        combined = round_half_up_int(
            Decimal(combined) + remaining * (Decimal(step_val) / Decimal(100))
        )
    return Decimal(combined)


def _is_valid_bilateral_subset(subset: Tuple[Disability, ...]) -> bool:
    """Check whether a subset of disabilities forms valid L+R bilateral pairs.

    Args:
        subset: Candidate tuple of extremity disabilities.

    Returns:
        True when every disability in the subset participates in a matching L+R pair.
    """
    limbs = {d.limb for d in subset}
    arms_ok = ("left_arm" in limbs and "right_arm" in limbs)
    legs_ok = ("left_leg" in limbs and "right_leg" in limbs)

    # Reject any disability whose opposite extremity is missing from this candidate subset.
    for item in subset:
        if item.limb in ("left_arm", "right_arm") and not arms_ok:
            return False
        if item.limb in ("left_leg", "right_leg") and not legs_ok:
            return False
        if item.limb == "paired_skeletal_muscle":
            same_group = [x for x in subset if x.muscle_group and x.muscle_group == item.muscle_group]
            if len(same_group) < 2:
                return False
    return arms_ok or legs_ok or any(d.limb == "paired_skeletal_muscle" for d in subset)


def _valid_paired_subsets(pool: List[Disability]) -> List[Tuple[Disability, ...]]:
    """Generate valid bilateral subsets to evaluate 38 CFR § 4.26(d) optimization.

    Args:
        pool: Compensable disabilities eligible for bilateral pairing.

    Returns:
        List of valid paired subsets (bounded for safety on large lists).
    """
    # Above 12 limb ratings, do not try every combination and do not drop a person.
    if len(pool) > 12:
        candidates: List[Tuple[Disability, ...]] = []
        full = tuple(pool)
        if _is_valid_bilateral_subset(full):
            candidates.append(full)
        arms = tuple(d for d in pool if d.limb in ("left_arm", "right_arm"))
        legs = tuple(d for d in pool if d.limb in ("left_leg", "right_leg"))
        if _is_valid_bilateral_subset(arms):
            candidates.append(arms)
        if _is_valid_bilateral_subset(legs):
            candidates.append(legs)
        if _is_valid_bilateral_subset(arms + legs):
            candidates.append(arms + legs)
        return candidates
    subsets: List[Tuple[Disability, ...]] = []
    for size in range(2, len(pool) + 1):
        for combo in combinations(pool, size):
            if _is_valid_bilateral_subset(combo):
                subsets.append(combo)
    return subsets


def _build_4_16a_groups(disabilities: List[Disability]) -> List[List[Disability]]:
    """Group disabilities by 38 CFR § 4.16(a) single-disability aggregation categories.

    Args:
        disabilities: List of compensable disabilities.

    Returns:
        List of disability groups treated as one disability for TDIU thresholds.
    """
    groups: List[List[Disability]] = []
    # 1. Both upper or both lower extremities. One lone arm is already one line.
    uppers = [d for d in disabilities if d.limb in ("left_arm", "right_arm")]
    lowers = [d for d in disabilities if d.limb in ("left_leg", "right_leg")]
    if len(uppers) >= 2:
        groups.append(uppers)
    if len(lowers) >= 2:
        groups.append(lowers)

    # 2. Common etiology or single accident. A single line does not need a group.
    by_etiology: Dict[str, List[Disability]] = {}
    for d in disabilities:
        if d.etiology:
            by_etiology.setdefault(d.etiology, []).append(d)
    groups.extend([grp for grp in by_etiology.values() if len(grp) >= 2])

    # 3. Single body system. "general" is the default tag, not a real body system.
    #    Lumping every untagged rating together marks two unrelated 40s as TDIU.
    by_system: Dict[str, List[Disability]] = {}
    for d in disabilities:
        if d.body_system and d.body_system != "general":
            by_system.setdefault(d.body_system, []).append(d)
    groups.extend([grp for grp in by_system.values() if len(grp) >= 2])

    # 4 & 5. Combat-incurred or former POW disabilities. The flag is shared.
    combat_pow = [d for d in disabilities if d.is_combat_or_pow]
    if len(combat_pow) >= 2:
        groups.append(combat_pow)
    return groups


def _one_disability_score(group: List[Disability]) -> Decimal:
    """Score one § 4.16(a) group. A true limb pair includes the bilateral factor.

    Args:
        group: Disabilities treated as one disability for the 60 and 40 tests.

    Returns:
        Whole-number score. Both arms at 40 and 30 become 64, which meets 60.
    """
    raw = combine_descending([Decimal(item.percent) for item in group])
    # Only a subset that is itself one legal bilateral factor gets the 10 percent.
    if _is_valid_bilateral_subset(tuple(group)):
        bonus = (raw * Decimal("0.10")).quantize(Decimal("0.1"), rounding=ROUND_HALF_UP)
        return Decimal(round_half_up_int(raw + bonus))
    return raw


def evaluate_tdiu(disabilities: List[Disability], combined_pct: int) -> TDIUResult:
    """Evaluate 38 CFR § 4.16(a)/(b) TDIU schedular eligibility.

    Args:
        disabilities: List of compensable disabilities.
        combined_pct: Final rounded combined percentage (0..100).

    Returns:
        TDIUResult indicating schedular eligibility and extraschedular note.
    """
    # Paired extremities include the bilateral factor, as § 4.16(a)(1) requires.
    group_scores = [_one_disability_score(grp) for grp in _build_4_16a_groups(disabilities)]
    max_single = max(
        [Decimal(d.percent) for d in disabilities] + group_scores + [Decimal(0)]
    )
    max_int = round_half_up_int(max_single)
    schedular = (max_int >= 60) or (combined_pct >= 70 and max_int >= 40)
    return TDIUResult(
        schedular_eligible=schedular,
        extraschedular_38cfr_4_16b=not schedular,
        max_single_or_group=max_int,
    )


def _check_pyramiding(disabilities: List[Disability]) -> List[BenefitAlert]:
    """Detect potential 38 CFR § 4.14 pyramiding overlaps across diagnostic codes.

    Args:
        disabilities: List of disabilities entered by the user.

    Returns:
        List of plain-English pyramiding warnings.
    """
    warnings: List[BenefitAlert] = []
    # Mental health ratings (DC 92xx–94xx) are generally combined into one § 4.130 rating.
    mental = [d for d in disabilities if d.dc_code.startswith(("92", "93", "94"))]
    if len(mental) > 1:
        warnings.append(
            BenefitAlert(
                title="Multiple Mental Health Conditions Selected",
                citation="38 CFR § 4.14 & § 4.130",
                plain_explanation=(
                    "VA usually combines mental health conditions (like PTSD, anxiety, and depression) "
                    "into one overall rating rather than rating each separately."
                ),
            )
        )
    return warnings


def calculate_va_rating(disabilities: List[Disability]) -> RatingResult:
    """Compute VA combined rating with 38 CFR § 4.26(d) bilateral optimization.

    Args:
        disabilities: List of Disability records (percentages 0..100).

    Returns:
        RatingResult with exact combined percentage, bilateral explanation, TDIU, and warnings.
    """
    # Validate inputs so invalid negative or >100 ratings never silently corrupt math.
    for item in disabilities:
        if item.percent < 0 or item.percent > 100:
            raise ValueError(f"Disability percent must be 0..100; got {item.percent}")

    zero_pct_count = sum(1 for d in disabilities if d.percent == 0)
    compensable = [d for d in disabilities if d.percent > 0]

    # Step 1: Baseline combination without bilateral factor.
    raw_no_bf = combine_descending([Decimal(d.percent) for d in compensable])
    best_rounded = round_to_nearest_10(raw_no_bf)
    best_raw = raw_no_bf
    best_note = "Standard 38 CFR § 4.25 combination"

    # Step 2: Evaluate valid bilateral subsets per April 2023 38 CFR § 4.26(d) rule.
    bilateral_pool = [d for d in compensable if d.limb != "none"]
    for subset in _valid_paired_subsets(bilateral_pool):
        subset_ids = {id(d) for d in subset}
        pair_raw = combine_descending([Decimal(d.percent) for d in subset])
        bf_bonus = (pair_raw * Decimal("0.10")).quantize(Decimal("0.1"), rounding=ROUND_HALF_UP)
        bf_total = round_half_up_int(pair_raw + bf_bonus)

        remaining = [Decimal(d.percent) for d in compensable if id(d) not in subset_ids]
        candidate_raw = combine_descending([Decimal(bf_total)] + remaining)
        candidate_rounded = round_to_nearest_10(candidate_raw)

        # Keep the highest legal rounded rating (tie-breaking on higher raw value).
        if candidate_rounded > best_rounded or (
            candidate_rounded == best_rounded and candidate_raw > best_raw
        ):
            best_rounded = candidate_rounded
            best_raw = candidate_raw
            excluded_n = len(bilateral_pool) - len(subset)
            best_note = (
                "Bilateral Factor (+10%) applied per 38 CFR § 4.26"
                + (f" with § 4.26(d) exclusion of {excluded_n} rating(s)" if excluded_n else "")
            )

    # Evaluate TDIU schedular eligibility and check for § 4.14 pyramiding overlaps.
    tdiu = evaluate_tdiu(compensable, best_rounded)
    warnings = _check_pyramiding(compensable)
    # Return immutable RatingResult with exact CFR citations.
    return RatingResult(
        combined_percent=best_rounded,
        raw_percent=float(best_raw),
        bilateral_note=best_note,
        tdiu=tdiu,
        zero_pct_3_324_note=(zero_pct_count >= 2 and best_rounded == 0),
        pyramiding_warnings=warnings,
    )


def screen_smc_and_itf(
    disabilities: List[Disability],
    flags: Optional[Dict[str, Any]] = None,
) -> List[BenefitAlert]:
    """Screen for Special Monthly Compensation (SMC-K/S/L) and Intent to File (§ 3.155).

    Args:
        disabilities: List of Disability records.
        flags: Optional dictionary of veteran context flags (has_active_itf,
            smc_k_qualifying, tdiu_single_driver_id, housebound_in_fact,
            needs_adl_help_or_bedridden, bilateral_blind_or_both_feet).

    Returns:
        List of BenefitAlert objects with CFR citations and plain-English guidance.
    """
    ctx = flags or {}
    alerts: List[BenefitAlert] = []

    # Remind about Intent to File (VA Form 21-0966) unless one is already active.
    if not ctx.get("has_active_itf"):
        alerts.append(
            BenefitAlert(
                title="Intent to File (VA Form 21-0966)",
                citation="38 CFR § 3.155",
                plain_explanation="Locks in your start date for up to 1 year while you gather medical records.",
            )
        )

    # SMC-K (38 CFR § 3.350(a)): additive monthly award even at 0% for ED (DC 7522) or loss of use.
    if any(d.dc_code == "7522" for d in disabilities) or ctx.get("smc_k_qualifying"):
        alerts.append(
            BenefitAlert(
                title="SMC-K (Loss of Use / Creative Organ)",
                citation="38 CFR § 3.350(a)",
                plain_explanation="Adds extra monthly compensation above your base rating (up to 3 stackable awards).",
            )
        )

    # SMC-S (38 CFR § 3.350(i)): 100% single disability (or single-driver TDIU) + separate >=60%.
    driver_id = ctx.get("tdiu_single_driver_id") or next(
        (d.id for d in disabilities if d.percent == 100), None
    )
    if driver_id:
        rem = combine_descending([Decimal(d.percent) for d in disabilities if d.id != driver_id])
        if rem >= 60 or ctx.get("housebound_in_fact"):
            alerts.append(
                BenefitAlert(
                    title="SMC-S (Statutory Housebound)",
                    citation="38 CFR § 3.350(i)",
                    plain_explanation=(
                        "Qualifies when you have one 100% condition (or single-condition TDIU) "
                        "plus separate conditions combining to 60% or more."
                    ),
                )
            )

    # SMC-L (38 CFR §§ 3.350(b), 3.352(a)): Aid and Attendance.
    if ctx.get("needs_adl_help_or_bedridden") or ctx.get("bilateral_blind_or_both_feet"):
        alerts.append(
            BenefitAlert(
                title="SMC-L (Aid & Attendance)",
                citation="38 CFR §§ 3.350(b), 3.352(a)",
                plain_explanation="Ask an accredited VSO about VA Form 21-2680 if you need daily help at home.",
            )
        )

    return alerts


def screen_presumptives(
    location: str,
    start_date: date,
    end_date: date,
) -> Optional[PresumptiveMatch]:
    """Check if service location and dates qualify for Agent Orange / PACT Act presumptives.

    Args:
        location: Normalized location key (e.g. "vietnam", "thailand", "korean_dmz").
        start_date: Veteran's arrival/start date at that location.
        end_date: Veteran's departure/end date at that location.

    Returns:
        PresumptiveMatch if the date range overlaps the qualifying window, else None.
    """
    # Validate chronological ordering of service dates before overlap check.
    if start_date > end_date:
        raise ValueError("start_date must not be after end_date")

    # Normalize location string to match AGENT_ORANGE_LOCATIONS keys.
    key = location.strip().lower().replace(" ", "_")
    entry = AGENT_ORANGE_LOCATIONS.get(key)
    if entry is None:
        return None

    win_start, win_end, citation = entry
    # Overlap check: veteran served at least 1 day inside the statutory window.
    if end_date < win_start or start_date > win_end:
        return None

    return PresumptiveMatch(
        location=key,
        citation=citation,
        conditions=list(HERBICIDE_CONDITIONS),
        one_year_manifestation_conditions=list(ONE_YEAR_HERBICIDE_CONDITIONS),
    )


def screen_all_eras_and_service_status(
    service_category: str,
    days_until_separation: Optional[int] = None,
    months_since_separation: Optional[int] = None,
) -> List[BenefitAlert]:
    """Provide tailored statutory pathways for ANY veteran era or active-duty member.

    Args:
        service_category: One of "active_duty_bdd", "recently_separated", "gulf_war_post911",
            "camp_lejeune", "radiation", "former_pow", "mst", or "vietnam".
        days_until_separation: Remaining active-duty days (used for BDD 90..180 window).
        months_since_separation: Months since discharge (used for 1-year chronic rule).

    Returns:
        List of BenefitAlert objects with exact 38 CFR / 38 U.S.C. citations.
    """
    # Validate input service category and normalize case/whitespace.
    cat = service_category.strip().lower()
    # Collect all statutory alerts matched for this service member or veteran.
    alerts: List[BenefitAlert] = []

    # 1. Active-Duty Service Members — Benefits Delivery at Discharge (BDD).
    # Filing 180 to 90 days before separation avoids post-discharge nexus hurdles.
    if cat == "active_duty_bdd":
        if days_until_separation is not None and 90 <= days_until_separation <= 180:
            # Inside the official VA/DoD BDD window.
            alerts.append(
                BenefitAlert(
                    title="Eligible Window: Benefits Delivery at Discharge (BDD)",
                    citation="38 CFR § 3.303 & § 3.400(b)(2)",
                    plain_explanation=(
                        "You are in the 180-to-90 day BDD window. File with complete Service Treatment "
                        "Records (STRs) and Separation Health Assessment Part A, and stay available for "
                        "VA exams within 45 days."
                    ),
                )
            )
        else:
            # Outside 90..180 days: guide service member to standard pre-discharge filing.
            alerts.append(
                BenefitAlert(
                    title="Active-Duty Pre-Discharge Claim Planning",
                    citation="38 CFR § 3.303",
                    plain_explanation=(
                        "If you have 90–180 days left, use BDD. If under 90 days remain, file a standard "
                        "pre-discharge claim and keep copies of every Service Treatment Record (STR)."
                    ),
                )
            )

    # 2. Recently Separated (< 12 months) — 1-Year Chronic Diseases (§ 3.309(a)).
    # Requires >=90 days continuous active service and >=10% manifestation within 1 year.
    if cat == "recently_separated" or (
        months_since_separation is not None and months_since_separation <= 12
    ):
        alerts.append(
            BenefitAlert(
                title="1-Year Post-Separation Chronic Disease Presumption",
                citation="38 CFR § 3.307(a)(3) & § 3.309(a)",
                plain_explanation=(
                    "41 chronic conditions (including hypertension, arthritis, diabetes, and peptic ulcers) "
                    "are presumed service-connected if >=10% disabling within 1 year of discharge "
                    "(3 years for TB/Hansen's, 7 years for MS, any time for ALS under § 3.318)."
                ),
            )
        )

    # 3. Gulf War & Post-9/11 Burn Pit / MUCMI (38 U.S.C. §§ 1117, 1120).
    # Covers both Track A MUCMIs (§ 3.317) and Track B respiratory/cancer presumptives (§ 3.320).
    if cat == "gulf_war_post911":
        alerts.append(
            BenefitAlert(
                title="Gulf War MUCMI & PACT Act Burn Pit Presumptives",
                citation="38 U.S.C. §§ 1117, 1120; 38 CFR §§ 3.317, 3.320",
                plain_explanation=(
                    "Covers undiagnosed illnesses, Chronic Fatigue Syndrome, Fibromyalgia, IBS, "
                    "12 respiratory conditions (asthma, rhinitis, sinusitis, COPD), and listed cancers."
                ),
            )
        )

    # 4. Camp Lejeune, Radiation, Former POW, and MST pathways.
    # Each pathway removes or eases traditional nexus proof under specific statutes.
    if cat == "camp_lejeune":
        # >=30 days at Camp Lejeune / MCAS New River (1953-08-01 to 1987-12-31).
        alerts.append(
            BenefitAlert(
                title="Camp Lejeune Contaminated Water Presumptives",
                citation="38 CFR § 3.307(a)(7) & § 3.309(f)",
                plain_explanation=">=30 days (Aug 1, 1953 – Dec 31, 1987) covers 8 presumptive diseases.",
            )
        )
    if cat == "radiation":
        # Atmospheric tests, Hiroshima/Nagasaki, DoE plants, Enewetak/Palomares/Thule.
        alerts.append(
            BenefitAlert(
                title="Radiation-Exposed Veterans (incl. Enewetak, Palomares, Thule)",
                citation="38 CFR § 3.309(d); 38 U.S.C. § 1112(c)",
                plain_explanation="Covers 21 radiogenic cancers and diseases from qualifying radiation-risk activities.",
            )
        )
    if cat == "former_pow":
        # 8 any-length conditions + 11 additional conditions for >=30 days detention.
        alerts.append(
            BenefitAlert(
                title="Former Prisoner of War (POW) Presumptives",
                citation="38 CFR § 3.309(c)",
                plain_explanation="Covers 8 conditions for any detention length and 11 more for >=30 days.",
            )
        )
    if cat == "mst":
        # Alternative corroborating behavioral markers under 38 CFR § 3.304(f)(5).
        alerts.append(
            BenefitAlert(
                title="Military Sexual Trauma (MST) Alternative Markers",
                citation="38 CFR § 3.304(f)(5)",
                plain_explanation=(
                    "VA cannot deny an MST claim solely for lacking an official report; behavioral markers "
                    "(transfer requests, work drop, panic/depression, counselor/family statements) count."
                ),
            )
        )

    # Return all matched statutory alerts for this service status/era.
    return alerts
