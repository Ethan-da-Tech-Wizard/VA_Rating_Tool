# Pseudocode 02 — Deterministic VA Math, Bilateral § 4.26(d), TDIU § 4.16, SMC § 3.350 & Presumptives

```text
MODULE vrt.engine

DATA STRUCTURES:
    Disability:
        id: str
        name: str
        dc_code: str
        percent: int                          // 0..100
        limb: Literal["none", "left_arm", "right_arm", "left_leg", "right_leg", "paired_skeletal_muscle"]
        muscle_group: Optional[str]           // For paired skeletal muscles under 38 CFR § 4.26(a)
        body_system: str                      // "orthopedic", "neuropsychiatric", "respiratory", etc.
        etiology: Optional[str]               // Common etiology / single accident ID
        is_combat_or_pow: bool = False

// ============================================================================
// 1. EXACT 38 CFR § 4.25 COMBINED MATH (No Decimal Truncation Bug)
// ============================================================================
FUNCTION round_half_up_int(value: Decimal) -> int:
    RETURN int(value.quantize(Decimal("1"), rounding=ROUND_HALF_UP))

FUNCTION round_to_nearest_10(value: Decimal) -> int:
    // Must round fractional value to nearest whole integer FIRST, then nearest 10
    whole = round_half_up_int(value)
    remainder = whole % 10
    IF remainder >= 5:
        RETURN min(100, whole + (10 - remainder))
    RETURN max(0, whole - remainder)

FUNCTION combine_descending(values: List[Decimal]) -> Decimal:
    // 38 CFR § 4.25: Always sort descending; round each intermediate step to nearest whole int
    ordered = sorted([Decimal(v) for v in values if v > 0], reverse=True)
    IF empty(ordered):
        RETURN Decimal(0)
    combined = round_half_up_int(ordered[0])
    FOR val IN ordered[1:]:
        step_val = round_half_up_int(val)
        remaining = Decimal(100 - combined)
        combined = round_half_up_int(Decimal(combined) + remaining * (Decimal(step_val) / Decimal(100)))
    RETURN Decimal(combined)

// ============================================================================
// 2. BILATERAL FACTOR + APRIL 2023 38 CFR § 4.26(d) MOST-FAVORABLE SUBSET
// ============================================================================
FUNCTION calculate_va_rating(disabilities: List[Disability]) -> RatingResult:
    // Note 38 CFR § 3.324: flag if 2+ 0% disabilities exist with no compensable ratings
    zero_pct_count = sum(1 for d in disabilities if d.percent == 0)
    compensable = [d for d in disabilities if d.percent > 0]

    // Baseline without bilateral factor
    raw_no_bf = combine_descending([Decimal(d.percent) for d in compensable])
    best_rounded = round_to_nearest_10(raw_no_bf)
    best_raw = raw_no_bf
    best_note = "Standard 38 CFR § 4.25 combination"

    bilateral_pool = [d for d in compensable if d.limb != "none"]
    FOR subset IN valid_paired_subsets(bilateral_pool):   // Requires >=1 matching L+R pair
        pair_raw = combine_descending([Decimal(d.percent) for d in subset])
        bf_bonus = (pair_raw * Decimal("0.10")).quantize(Decimal("0.1"), rounding=ROUND_HALF_UP)
        bf_total = round_half_up_int(pair_raw + bf_bonus)

        remaining = [Decimal(d.percent) for d in compensable if d not in subset]
        // Combine bf_total in DESCENDING order alongside remaining disabilities
        candidate_raw = combine_descending([Decimal(bf_total)] + remaining)
        candidate_rounded = round_to_nearest_10(candidate_raw)

        IF candidate_rounded > best_rounded OR (candidate_rounded == best_rounded AND candidate_raw > best_raw):
            best_rounded = candidate_rounded
            best_raw = candidate_raw
            excluded_n = len(bilateral_pool) - len(subset)
            best_note = (f"Bilateral Factor (+10%) applied per 38 CFR § 4.26"
                         + (f" with § 4.26(d) exclusion of {excluded_n} rating(s)" if excluded_n else ""))

    // 3. TDIU Schedular Aggregation (all 5 38 CFR § 4.16(a) paths + § 4.16(b) note)
    tdiu = evaluate_tdiu(compensable, best_rounded)
    RETURN RatingResult(combined_percent=best_rounded, raw_percent=float(best_raw),
                        bilateral_note=best_note, tdiu=tdiu,
                        zero_pct_3_324_note=(zero_pct_count >= 2 and best_rounded == 0))

FUNCTION evaluate_tdiu(disabilities: List[Disability], combined_pct: int) -> TDIUResult:
    // Single-disability aggregation groups under 38 CFR § 4.16(a):
    //   1) Both upper or both lower extremities  2) Common etiology/accident
    //   3) Single body system  4) Combat-incurred  5) Former POW
    group_scores = [combine_descending([Decimal(d.percent) for d in grp])
                    for grp in build_4_16a_groups(disabilities)]
    max_single = max([Decimal(d.percent) for d in disabilities] + group_scores + [Decimal(0)])
    schedular = (max_single >= 60) OR (combined_pct >= 70 AND max_single >= 40)
    RETURN TDIUResult(schedular_eligible=schedular, extraschedular_38cfr_4_16b=(not schedular),
                      form="VA Form 21-8940", citation="38 CFR § 4.16(a)/(b)")

// ============================================================================
// 3. UNIFIED SMC (38 U.S.C. § 1114 / 38 CFR § 3.350) & INTENT TO FILE (§ 3.155)
// ============================================================================
FUNCTION screen_smc_and_itf(disabilities: List[Disability], flags: Dict) -> List[BenefitAlert]:
    alerts = []
    IF NOT flags.get("has_active_itf"):
        alerts.append(BenefitAlert("Intent to File (VA Form 21-0966)", "38 CFR § 3.155",
                                   "Protects your earliest effective date for up to 1 year."))
    // SMC-K: Auto-detect DC 7522 or explicit organ/limb loss flags (subject to statutory caps)
    IF any(d.dc_code == "7522" for d in disabilities) OR flags.get("smc_k_qualifying"):
        alerts.append(BenefitAlert("SMC-K", "38 CFR § 3.350(a)", "Additional monthly pay above base rating."))
    // SMC-S: 100% single disability (or single-disability TDIU driver) + separate 60%+ combined
    driver_id = flags.get("tdiu_single_driver_id") or first_100_id(disabilities)
    IF driver_id:
        rem = combine_descending([Decimal(d.percent) for d in disabilities if d.id != driver_id])
        IF rem >= 60 OR flags.get("housebound_in_fact"):
            alerts.append(BenefitAlert("SMC-S Housebound", "38 CFR § 3.350(i)", "100% + separate 60%+ (or housebound-in-fact)."))
    IF flags.get("needs_adl_help_or_bedridden") OR flags.get("bilateral_blind_or_both_feet"):
        alerts.append(BenefitAlert("SMC-L Aid & Attendance", "38 CFR § 3.350(b)", "Ask VSO about VA Form 21-2680."))
    RETURN alerts
```
