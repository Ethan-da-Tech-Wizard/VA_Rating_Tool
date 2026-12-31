# Pseudocode 02: Deterministic VA Math & Presumptive Engine

```text
PROGRAM: VRT_VA_Math_And_Presumptives
PURPOSE: Exact deterministic implementation of 38 CFR § 4.25 (Combined Ratings),
         38 CFR § 4.26(d) (Bilateral Factor + 2023 Exclusion Optimization),
         38 CFR § 4.16(a) (TDIU Thresholds), and 38 CFR § 3.309(e) (Presumptives).

DATA TYPES:
    DisabilityInput:
        name: str
        percent: int                 # 0..100 in steps of 10
        limb: Literal["none", "left_arm", "right_arm", "left_leg", "right_leg"]
        diagnostic_code: Optional[str]

FUNCTION combine_sequence(ratings_desc: List[int]) -> Decimal:
    # 38 CFR § 4.25 whole-person remaining-efficiency formula
    efficiency = Decimal("100")
    combined   = Decimal("0")
    FOR r IN sort_descending(ratings_desc):
        IF r <= 0: CONTINUE
        added = (efficiency * Decimal(r) / Decimal("100")).quantize(Decimal("1"), ROUND_HALF_UP)
        combined = combined + added
        efficiency = Decimal("100") - combined
    RETURN combined

FUNCTION round_to_nearest_10(value: Decimal) -> int:
    # Values ending in 5 round UP (e.g., 65 -> 70, 64 -> 60)
    remainder = int(value) % 10
    IF remainder >= 5:
        RETURN min(100, int(value) + (10 - remainder))
    RETURN max(0, int(value) - remainder)

FUNCTION calculate_va_rating(disabilities: List[DisabilityInput]) -> RatingResult:
    1. Filter compensable disabilities (percent > 0).
    2. Identify bilateral pairs:
       - arms_paired = (any left_arm) AND (any right_arm)
       - legs_paired = (any left_leg) AND (any right_leg)
       - bilateral_pool = all disabilities belonging to a paired extremity group.
       - non_bilateral  = all other disabilities.
    3. Baseline (no bilateral factor):
       - raw_no_bf = combine_sequence([d.percent for d in disabilities])
       - best_rounded = round_to_nearest_10(raw_no_bf)
       - best_raw = raw_no_bf
       - best_explanation = "Standard combined rating (38 CFR § 4.25)"
    4. 38 CFR § 4.26(d) Optimization (evaluate bilateral subsets so bilateral factor NEVER lowers rating):
       - FOR subset IN non_empty_valid_paired_subsets(bilateral_pool):
           bf_combined = combine_sequence([d.percent for d in subset])
           bf_bonus    = (bf_combined * Decimal("0.10")).quantize(Decimal("0.1"), ROUND_HALF_UP)
           bf_total    = bf_combined + bf_bonus
           # Combine bf_total as a single value with remaining disabilities
           remaining   = [d.percent for d in (disabilities - subset)]
           raw_with_bf = combine_with_float_first(bf_total, remaining)
           rounded_bf  = round_to_nearest_10(raw_with_bf)
           IF rounded_bf > best_rounded OR (rounded_bf == best_rounded AND raw_with_bf > best_raw):
               best_rounded = rounded_bf
               best_raw = raw_with_bf
               best_explanation = f"Bilateral Factor applied (+{bf_bonus}% on {len(subset)} paired conditions) per 38 CFR § 4.26(d)"
    5. Check TDIU Schedular Eligibility (38 CFR § 4.16(a)):
       - has_60_single = any(d.percent >= 60 for d in disabilities)
       - has_40_and_70 = (best_rounded >= 70) AND any(d.percent >= 40 for d in disabilities)
       - tdiu_eligible = has_60_single OR has_40_and_70
    6. Check Pyramiding Warnings (38 CFR § 4.14):
       - Flag if multiple mental health DCs (94xx) or overlapping spine/joint DCs appear.
    7. RETURN RatingResult(combined_percent=best_rounded, raw_percent=best_raw,
                            bilateral_note=best_explanation, tdiu_eligible=tdiu_eligible,
                            pyramiding_warnings=warnings, cfr_refs=["38 CFR § 4.25", "38 CFR § 4.26(d)", "38 CFR § 4.16(a)"])
END FUNCTION

FUNCTION screen_presumptives(location: str, start_date: date, end_date: date) -> List[PresumptiveMatch]:
    1. Match (location, start_date, end_date) deterministically against verified 38 CFR § 3.307 / § 3.309(e) table:
       - Vietnam (1962-01-09..1975-05-07), Thailand (1962-01-09..1976-06-30),
         Laos (1965-12-01..1969-09-30), Cambodia Mimot/Krek (1969-04-16..1969-04-30),
         Guam/American Samoa (1962-01-09..1980-07-31), Johnston Atoll (1972-01-01..1977-09-30),
         Korean DMZ (1967-09-01..1971-08-31).
    2. IF matched:
       - RETURN full list of § 3.309(e) conditions (including PACT Act Hypertension & MGUS)
         with exact 1-year manifestation notes where applicable.
END FUNCTION
```
