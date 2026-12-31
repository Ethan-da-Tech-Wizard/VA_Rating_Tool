# ==============================================================================
# PROGRAM:       vrt/va_math.py - Exact 38 CFR § 4.25, § 4.26(d) & § 4.16 Engine
# PROGRAMMER:    Magi 4 (antigravity)
# LAST MODIFIED: 2026-12-31
# PURPOSE:       Implements 100% deterministic VA disability rating math:
#                - Combined Ratings Table (38 CFR § 4.25) with integer-first
#                  ROUND_HALF_UP rounding and single final rounding to nearest 10.
#                - Bilateral Factor (38 CFR § 4.26) + April 2023 § 4.26(d)
#                  most-favorable subset exclusion check.
#                - Schedular TDIU (38 CFR § 4.16(a)) including all 5 single-
#                  disability aggregation paths, plus § 4.16(b) extraschedular.
#                - 38 CFR § 3.324 two-0% employability note.
# ==============================================================================
"""Deterministic VA Disability Rating Math & TDIU Eligibility Engine.

Each combine step rounds to a whole number before the next rating.
An unpaired arm or leg stays outside the bilateral factor.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from decimal import Decimal, ROUND_HALF_UP
from itertools import combinations
from typing import Dict, List, Literal, Optional, Tuple

# Valid extremity classifications under 38 CFR § 4.26(a)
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
    """Represents a single service-connected (or candidate) VA disability.

    Args:
        id: Unique identifier for the disability entry.
        name: Plain-English condition name.
        dc_code: 4-digit VA Diagnostic Code (e.g., "6260", "5260").
        percent: Schedular rating percentage (0..100, multiples of 10).
        limb: Bilateral extremity group or "none".
        muscle_group: Optional paired skeletal muscle group name for § 4.26(a).
        body_system: Body system name for § 4.16(a) single-system TDIU grouping.
        etiology: Optional shared etiology / single-accident identifier.
        is_combat_or_pow: True if combat-incurred or former POW disability.
    """

    id: str
    name: str
    dc_code: str
    percent: int
    limb: LimbType = "none"
    muscle_group: Optional[str] = None
    body_system: str = "general"
    etiology: Optional[str] = None
    is_combat_or_pow: bool = False


@dataclass(frozen=True)
class TDIUResult:
    """Result of 38 CFR § 4.16(a)/(b) TDIU schedular & extraschedular check."""

    schedular_eligible: bool
    max_single_or_grouped: int
    extraschedular_38cfr_4_16b: bool
    form: str
    citation: str
    plain_english_note: str


@dataclass(frozen=True)
class RatingResult:
    """Complete deterministic output of calculate_va_rating()."""

    combined_percent: int
    raw_percent: float
    bilateral_note: str
    tdiu: TDIUResult
    zero_pct_3_324_note: bool
    pyramiding_warnings: List[str] = field(default_factory=list)
    cfr_refs: List[str] = field(default_factory=list)


def round_half_up_int(value: Decimal) -> int:
    """Rounds a Decimal to the nearest whole integer using 0.5-rounds-up.

    Args:
        value: Decimal value to round.

    Returns:
        Nearest integer (e.g., 64.5 -> 65, 64.4 -> 64).
    """
    # Use Decimal QUANTIZE with ROUND_HALF_UP to avoid binary float drift
    return int(value.quantize(Decimal("1"), rounding=ROUND_HALF_UP))


def round_to_nearest_10(value: Decimal) -> int:
    """Rounds a combined VA rating to the nearest multiple of 10 per 38 CFR § 4.25.

    Args:
        value: Unrounded or integer combined rating value.

    Returns:
        Final VA combined rating (0..100, multiple of 10).
    """
    # Round fractional decimals to nearest whole integer first (fixes 64.9 -> 64 bug)
    whole = round_half_up_int(value)
    remainder = whole % 10
    # 5-9 rounds up to next 10; 1-4 rounds down
    if remainder >= 5:
        return min(100, whole + (10 - remainder))
    return max(0, whole - remainder)


def combine_descending(values: List[Decimal]) -> Decimal:
    """Combines disability percentages in descending order per 38 CFR § 4.25.

    Args:
        values: List of positive disability percentages.

    Returns:
        Combined integer value (as Decimal) before final nearest-10 rounding.
    """
    # Filter non-positive values and sort strictly highest-to-lowest
    ordered = sorted([Decimal(v) for v in values if v > 0], reverse=True)
    if not ordered:
        return Decimal(0)
    # Start with the highest single disability rounded to nearest whole integer
    combined = round_half_up_int(ordered[0])
    # Combine each remaining disability against the remaining whole-person efficiency
    for val in ordered[1:]:
        step_val = round_half_up_int(val)
        remaining_efficiency = Decimal(100 - combined)
        increment = remaining_efficiency * (Decimal(step_val) / Decimal(100))
        combined = round_half_up_int(Decimal(combined) + increment)
    return Decimal(combined)


def _subset_is_one_bilateral_factor(items: Tuple[Disability, ...] | List[Disability]) -> bool:
    """True only when every rating in the subset belongs to a real pair.

    38 CFR § 4.26 gives one 10 percent factor to paired extremities. A lone
    arm or leg must stay outside that subtotal. Putting it inside changes the
    raw combined number. Both arms and both legs may sit in the same subset:
    § 4.26(b) applies one factor to all four, not two factors.

    Args:
        items: Candidate disabilities for one bilateral subtotal.

    Returns:
        True when the subset is a legal single bilateral factor.
    """
    group = list(items)
    # One rating cannot be a pair.
    if len(group) < 2:
        return False
    arms = [d for d in group if d.limb in {"left_arm", "right_arm"}]
    legs = [d for d in group if d.limb in {"left_leg", "right_leg"}]
    muscles = [d for d in group if d.limb == "paired_skeletal_muscle"]
    known = len(arms) + len(legs) + len(muscles)
    # A body rating, or any unknown limb tag, does not belong in the factor.
    if known != len(group):
        return False
    # Both sides of a pair are required. One side plus the other pair is not enough.
    if arms and {d.limb for d in arms} != {"left_arm", "right_arm"}:
        return False
    if legs and {d.limb for d in legs} != {"left_leg", "right_leg"}:
        return False
    muscle_counts: Dict[str, int] = {}
    for item in muscles:
        # A muscle rating with no group name cannot be paired.
        if not item.muscle_group:
            return False
        muscle_counts[item.muscle_group] = muscle_counts.get(item.muscle_group, 0) + 1
    if any(count < 2 for count in muscle_counts.values()):
        return False
    return bool(arms or legs or muscles)


def _valid_paired_subsets(bilateral_pool: List[Disability]) -> List[Tuple[Disability, ...]]:
    """Builds the subsets § 4.26(d) compares, without dropping a rating.

    Args:
        bilateral_pool: Compensable disabilities whose limb is not "none".

    Returns:
        Subsets that are each one legal bilateral factor. Ratings left out of a
        subset are combined afterwards. They are never discarded.
    """
    # More than 12 limb ratings: do not try every combination, and do not slice
    # someone off the list. Try the whole pool and each complete arm or leg pair.
    if len(bilateral_pool) > 12:
        candidates: List[Tuple[Disability, ...]] = []
        full = tuple(bilateral_pool)
        if _subset_is_one_bilateral_factor(full):
            candidates.append(full)
        arms = tuple(d for d in bilateral_pool if d.limb in {"left_arm", "right_arm"})
        legs = tuple(d for d in bilateral_pool if d.limb in {"left_leg", "right_leg"})
        if _subset_is_one_bilateral_factor(arms):
            candidates.append(arms)
        if _subset_is_one_bilateral_factor(legs):
            candidates.append(legs)
        if _subset_is_one_bilateral_factor(arms + legs):
            candidates.append(arms + legs)
        return candidates
    subsets: List[Tuple[Disability, ...]] = []
    # Full pool first, then smaller subsets, so a tie keeps the full pair.
    for size in range(len(bilateral_pool), 1, -1):
        for combo in combinations(bilateral_pool, size):
            if _subset_is_one_bilateral_factor(combo):
                subsets.append(combo)
    return subsets


def _one_disability_score(group: List[Disability]) -> Decimal:
    """Score one § 4.16(a) group. Extremity pairs include the bilateral factor.

    Args:
        group: Disabilities the regulation treats as one disability.

    Returns:
        Whole-number score used against the 60 and 40 thresholds.
    """
    raw = combine_descending([Decimal(item.percent) for item in group])
    # Item (1) says both arms or both legs include the bilateral factor.
    # A body-system group that also contains a non-limb rating does not.
    if _subset_is_one_bilateral_factor(group):
        bonus = (raw * Decimal("0.10")).quantize(Decimal("0.1"), rounding=ROUND_HALF_UP)
        return Decimal(round_half_up_int(raw + bonus))
    return raw


def _build_4_16a_groups(disabilities: List[Disability]) -> List[List[Disability]]:
    """Groups disabilities by the 5 single-disability aggregation rules in 38 CFR § 4.16(a).

    Args:
        disabilities: Compensable disabilities.

    Returns:
        List of disability groups eligible to be combined as "one disability" for TDIU.
    """
    groups: List[List[Disability]] = []
    # 1. Both upper extremities / both lower extremities
    uppers = [d for d in disabilities if d.limb in {"left_arm", "right_arm"}]
    lowers = [d for d in disabilities if d.limb in {"left_leg", "right_leg"}]
    if len(uppers) >= 2:
        groups.append(uppers)
    if len(lowers) >= 2:
        groups.append(lowers)

    # 2. Common etiology / single accident
    by_etiology: Dict[str, List[Disability]] = {}
    for d in disabilities:
        if d.etiology:
            by_etiology.setdefault(d.etiology, []).append(d)
    groups.extend([g for g in by_etiology.values() if len(g) >= 2])

    # 3. Single body system (orthopedic, neuropsychiatric, respiratory, etc.)
    by_system: Dict[str, List[Disability]] = {}
    for d in disabilities:
        if d.body_system and d.body_system != "general":
            by_system.setdefault(d.body_system, []).append(d)
    groups.extend([g for g in by_system.values() if len(g) >= 2])

    # 4 & 5. Combat-incurred or former POW disabilities
    combat_pow = [d for d in disabilities if d.is_combat_or_pow]
    if len(combat_pow) >= 2:
        groups.append(combat_pow)

    return groups


def evaluate_tdiu(disabilities: List[Disability], combined_pct: int) -> TDIUResult:
    """Evaluates schedular (38 CFR § 4.16(a)) and extraschedular (§ 4.16(b)) TDIU.

    Args:
        disabilities: List of compensable disabilities.
        combined_pct: Final combined VA rating percentage (0..100).

    Returns:
        TDIUResult detailing schedular eligibility and plain-English guidance.
    """
    # Score each § 4.16(a) group. Paired arms or legs include the 10 percent factor.
    group_scores = [_one_disability_score(grp) for grp in _build_4_16a_groups(disabilities)]
    individual_scores = [Decimal(d.percent) for d in disabilities]
    max_single = int(max(individual_scores + group_scores + [Decimal(0)]))

    # Schedular gate: one >= 60%, OR combined >= 70% with at least one >= 40%
    schedular = (max_single >= 60) or (combined_pct >= 70 and max_single >= 40)
    if schedular:
        note = (
            "You meet the schedular percentage rule for TDIU (100% pay rate) if your "
            "service-connected conditions prevent substantially gainful work."
        )
    else:
        note = (
            "Below schedular TDIU percentages, you can still ask an accredited VSO about "
            "extraschedular TDIU (38 CFR § 4.16(b)) if service conditions stop you from working."
        )
    return TDIUResult(
        schedular_eligible=schedular,
        max_single_or_grouped=max_single,
        extraschedular_38cfr_4_16b=not schedular,
        form="VA Form 21-8940",
        citation="38 CFR § 4.16(a)/(b)",
        plain_english_note=note,
    )


def _check_pyramiding_warnings(disabilities: List[Disability]) -> List[str]:
    """Flags potential 38 CFR § 4.14 pyramiding overlaps for review.

    Args:
        disabilities: List of disabilities entered by the user.

    Returns:
        List of plain-English pyramiding warnings.
    """
    warnings: List[str] = []
    # Check multiple mental health DCs (94xx) which are rated as a single combined mental rating
    mental_dcs = [d for d in disabilities if d.dc_code.startswith("94") and d.percent > 0]
    if len(mental_dcs) > 1:
        warnings.append(
            "38 CFR § 4.14 / § 4.130: Mental health conditions (94xx) are usually given one "
            "combined rating rather than separate ratings."
        )
    return warnings


def calculate_va_rating(disabilities: List[Disability]) -> RatingResult:
    """Computes exact VA combined rating with 38 CFR § 4.26(d) and TDIU checks.

    Args:
        disabilities: List of Disability objects.

    Returns:
        RatingResult with exact combined percentage, bilateral explanation, and TDIU info.
    """
    # Track 0% ratings for 38 CFR § 3.324 two-or-more-0% employability rule
    zero_pct_count = sum(1 for d in disabilities if d.percent == 0)
    compensable = [d for d in disabilities if d.percent > 0]

    # Step 1: Baseline combination without bilateral factor
    raw_no_bf = combine_descending([Decimal(d.percent) for d in compensable])
    best_rounded = round_to_nearest_10(raw_no_bf)
    best_raw = raw_no_bf
    best_note = "Standard 38 CFR § 4.25 combination (no bilateral factor)."

    # Step 2: Evaluate valid bilateral subsets & April 2023 § 4.26(d) exception
    bilateral_pool = [d for d in compensable if d.limb != "none"]
    for subset in _valid_paired_subsets(bilateral_pool):
        # Combine paired extremity ratings first, then add 10% bilateral factor
        pair_raw = combine_descending([Decimal(d.percent) for d in subset])
        bf_bonus = (pair_raw * Decimal("0.10")).quantize(Decimal("0.1"), rounding=ROUND_HALF_UP)
        bf_total = round_half_up_int(pair_raw + bf_bonus)

        # Combine bf_total in DESCENDING order alongside remaining disabilities
        subset_ids = {id(d) for d in subset}
        remaining = [Decimal(d.percent) for d in compensable if id(d) not in subset_ids]
        candidate_raw = combine_descending([Decimal(bf_total)] + remaining)
        candidate_rounded = round_to_nearest_10(candidate_raw)

        # Keep the result most favorable to the veteran per 38 CFR § 4.26(d)
        if candidate_rounded > best_rounded or (candidate_rounded == best_rounded and candidate_raw > best_raw):
            best_rounded = candidate_rounded
            best_raw = candidate_raw
            excluded_n = len(bilateral_pool) - len(subset)
            if excluded_n > 0:
                best_note = (
                    f"Bilateral Factor (+10%) applied per 38 CFR § 4.26(d), excluding "
                    f"{excluded_n} rating(s) to give you the highest legal total."
                )
            else:
                best_note = "Bilateral Factor (+10%) applied per 38 CFR § 4.26."

    # Step 3: Evaluate TDIU and pyramiding warnings
    tdiu = evaluate_tdiu(compensable, best_rounded)
    warnings = _check_pyramiding_warnings(disabilities)
    zero_note = zero_pct_count >= 2 and best_rounded == 0

    return RatingResult(
        combined_percent=best_rounded,
        raw_percent=float(best_raw),
        bilateral_note=best_note,
        tdiu=tdiu,
        zero_pct_3_324_note=zero_note,
        pyramiding_warnings=warnings,
        cfr_refs=["38 CFR § 4.25", "38 CFR § 4.26(d)", "38 CFR § 4.16(a)/(b)"],
    )
