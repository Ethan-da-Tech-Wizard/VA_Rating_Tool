# Pseudocode 03 — Deterministic 38 CFR Rating Engine (Math, Bilateral § 4.26(d), Presumptives)

```text
MODULE vrt.engine

// ============================================================================
// 1. EXACT VA COMBINED RATINGS TABLE (38 CFR § 4.25)
// ============================================================================
FUNCTION round_to_nearest_10(value: float) -> int:
    // 38 CFR § 4.25: 5-9 rounds UP, 1-4 rounds DOWN (single final rounding only)
    nearest_int = round_half_up(value)
    remainder = nearest_int % 10
    IF remainder >= 5:
        RETURN min(100, nearest_int + (10 - remainder))
    ELSE:
        RETURN max(0, nearest_int - remainder)

FUNCTION combine_raw_ratings(ratings: list[int]) -> float:
    // Validate each rating is in {10, 20, ..., 100}
    valid = sorted([r for r in ratings if r > 0], reverse=True)
    remaining = 100.0
    combined = 0.0
    FOR r IN valid:
        step_add = remaining * (r / 100.0)
        combined += step_add
        remaining -= step_add
    RETURN combined

// ============================================================================
// 2. BILATERAL FACTOR + APRIL 2023 38 CFR § 4.26(d) EXCEPTION
// ============================================================================
FUNCTION calculate_va_rating(
    extremity_ratings: list[BilateralItem],  // e.g. [(arm_left, 20), (arm_right, 10)]
    other_ratings: list[int]
) -> RatingCalculationResult:
    // Identify paired compensable extremities (arms, legs, paired skeletal muscles)
    paired_groups = find_valid_bilateral_pairs(extremity_ratings)
    all_bilateral_items = flatten(paired_groups)

    // Baseline: combine everything WITHOUT bilateral factor
    raw_no_bilateral = combine_raw_ratings([x.rating for x in extremity_ratings] + other_ratings)
    best_rounded = round_to_nearest_10(raw_no_bilateral)
    best_method  = "standard_no_bilateral"
    best_raw     = raw_no_bilateral

    IF not empty(paired_groups):
        // Test full bilateral subset AND § 4.26(d) subsets (excluding 1+ items if higher)
        FOR subset IN non_empty_bilateral_subsets(all_bilateral_items):
            IF not still_has_valid_pair(subset):
                CONTINUE
            excluded = [x.rating for x in all_bilateral_items if x not in subset]
            bilateral_combined = combine_raw_ratings([x.rating for x in subset])
            bilateral_with_10pct = round_half_up(bilateral_combined * 1.10)

            candidate_raw = combine_raw_ratings([bilateral_with_10pct] + excluded + other_ratings)
            candidate_rounded = round_to_nearest_10(candidate_raw)

            // 38 CFR § 4.26(d): Pick the evaluation MOST FAVORABLE to the veteran
            IF candidate_rounded > best_rounded OR (candidate_rounded == best_rounded AND candidate_raw > best_raw):
                best_rounded = candidate_rounded
                best_raw     = candidate_raw
                best_method  = "bilateral_38cfr_4_26" IF empty(excluded) ELSE "bilateral_4_26d_most_favorable"

    RETURN RatingCalculationResult(
        final_rating=best_rounded,
        unrounded_combined=round(best_raw, 2),
        method_used=best_method,
        explanation=build_step_by_step_math_trace(...)
    )

// ============================================================================
// 3. PRESUMPTIVE & SECONDARY CONDITION SCREENER
// ============================================================================
FUNCTION screen_presumptives(era: str, locations: list[str], diagnoses: list[str]) -> list[PresumptiveMatch]:
    // Deterministic lookup against curated 38 CFR § 3.307, § 3.309, PACT Act (38 U.S.C. §§ 1119-1120)
    matches = []
    FOR rule IN PRESUMPTIVE_RULE_TABLE:
        IF era_matches(era, rule.eras) AND location_matches(locations, rule.locations):
            FOR diag IN diagnoses:
                IF fuzzy_or_exact_match(diag, rule.conditions):
                    matches.append(PresumptiveMatch(condition=diag, citation=rule.cfr_or_usc, note=rule.plain_english_note))
    RETURN matches

FUNCTION suggest_secondaries(primary_conditions: list[str]) -> list[SecondaryLink]:
    // Curated 38 CFR § 3.310 causation/aggravation graph for veteran to discuss with doctor/VSO
    RETURN [link FOR link IN SECONDARY_GRAPH WHERE link.primary IN primary_conditions]
```
