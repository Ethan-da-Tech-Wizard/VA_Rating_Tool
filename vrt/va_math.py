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
"""Deterministic VA Disability Rating Math & TDIU Eligibility Engine."""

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


def _has_valid_bilateral_pair(items: Tuple[Disability, ...] | List[Disability]) -> bool:
    """Checks whether a subset contains at least one matching left+right pair.

    Args:
        items: Candidate bilateral disabilities.

    Returns:
        True if both arms, both legs, or 2+ in the same paired muscle group exist.
    """
    limbs = {d.limb for d in items}
    # Check upper extremity pair (left + right arm)
    if "left_arm" in limbs and "right_arm" in limbs:
        return True
    # Check lower extremity pair (left + right leg)
    if "left_leg" in limbs and "right_leg" in limbs:
        return True
    # Check paired skeletal muscle groups under 38 CFR § 4.26(a)
    muscle_counts: Dict[str, int] = {}
    for d in items:
        if d.limb == "paired_skeletal_muscle" and d.muscle_group:
            muscle_counts[d.muscle_group] = muscle_counts.get(d.muscle_group, 0) + 1
            if muscle_counts[d.muscle_group] >= 2:
                return True
    return False


def _valid_paired_subsets(bilateral_pool: List[Disability]) -> List[Tuple[Disability, ...]]:
    """Generates candidate subsets containing at least one valid bilateral pair.

    Args:
        bilateral_pool: Compensable disabilities with non-"none" limb values.

    Returns:
        List of subsets to evaluate under the 38 CFR § 4.26(d) exception.
    """
    if not _has_valid_bilateral_pair(bilateral_pool):
        return []
    # Cap combinatorial explosion if a profile has >10 bilateral ratings
    pool = bilateral_pool[:10]
    subsets: List[Tuple[Disability, ...]] = []
    # Always include the full bilateral pool first, then smaller subsets
    for size in range(len(pool), 1, -1):
        for combo in combinations(pool, size):
            if _has_valid_bilateral_pair(combo):
                subsets.append(combo)
    return subsets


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
    # Compute combined score for each § 4.16(a) aggregation group
    group_scores = [combine_descending([Decimal(d.percent) for d in grp]) for grp in _build_4_16a_groups(disabilities)]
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
