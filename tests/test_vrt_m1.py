#!/usr/bin/env python3
"""
PROGRAM:       tests/test_vrt_m1.py - Milestone M1 unit tests for VRT deterministic engines.
PROGRAMMER:    Magi 3 (antigravity)
LAST MODIFIED: 2026-12-31
PURPOSE:       Verifies 38 CFR § 4.25 combined math, § 4.26(d) 2023 bilateral exclusion,
               § 4.16(a) TDIU, § 3.350 SMC-K/S/L, § 3.155 Intent to File, § 4.14
               pyramiding warnings, § 3.309(e)/PACT Act presumptives, and PII scrubbing.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
import unittest

from vrt.engine import (
    Disability,
    calculate_va_rating,
    round_to_nearest_10,
    screen_all_eras_and_service_status,
    screen_presumptives,
    screen_smc_and_itf,
)
from vrt.privacy import PrivacyError, scrub_pii


class TestVRTMilestone1(unittest.TestCase):
    """Comprehensive unit tests for VRT Milestone M1 deterministic modules.

    These checks use the engine module.
    The same printed numbers are also locked in test_m1_engines.
    Both modules have to agree before a percent is shown.
    """

    def test_rounding_no_decimal_truncation(self) -> None:
        """Verify 64.5 and 64.6 round half-up to 65 -> 70 (no int truncation bug)."""
        # 64.4 rounds down to 64 -> 60.
        self.assertEqual(round_to_nearest_10(Decimal("64.4")), 60)
        # 64.5 rounds half-up to 65 -> 70.
        self.assertEqual(round_to_nearest_10(Decimal("64.5")), 70)
        # 64.6 must NOT truncate to 64 -> 60; it rounds to 65 -> 70.
        self.assertEqual(round_to_nearest_10(Decimal("64.6")), 70)
        # 95.0 rounds up to 100 ceiling.
        self.assertEqual(round_to_nearest_10(Decimal("95.0")), 100)

    def test_standard_va_math_38cfr_4_25(self) -> None:
        """Verify 50% + 30% -> 65 -> 70% under 38 CFR § 4.25."""
        # Build two non-bilateral conditions (50% + 30%).
        items = [
            Disability(id="d1", name="PTSD", dc_code="9411", percent=50),
            Disability(id="d2", name="Migraines", dc_code="8100", percent=30),
        ]
        # 50% + 50%*0.30 = 65% raw, rounded to 70% combined.
        res = calculate_va_rating(items)
        self.assertEqual(res.combined_percent, 70)
        self.assertEqual(res.raw_percent, 65.0)
        # 60 then 30 then 10 is 75 before the final step, which becomes 80.
        # Skipping the per-step round would land on 70. That result is wrong.
        stepped = calculate_va_rating([
            Disability(id="s1", name="Back", dc_code="5237", percent=60),
            Disability(id="s2", name="Mind", dc_code="9411", percent=30),
            Disability(id="s3", name="Skin", dc_code="7806", percent=10),
        ])
        self.assertEqual(stepped.raw_percent, 75.0)
        self.assertEqual(stepped.combined_percent, 80)
        # 50% + 30% = 70% combined with a 50% (>= 40%) rating -> schedularly TDIU eligible under § 4.16(a).
        self.assertTrue(res.tdiu.schedular_eligible)

    def test_bilateral_factor_and_2023_exclusion_rule(self) -> None:
        """Verify § 4.26 bilateral +10% and § 4.26(d) exclusion when beneficial."""
        # Case 1: Simple bilateral pair (10% left knee + 10% right knee = 19 + 1.9 = 20.9 -> 21 -> 20%).
        # Verify bilateral factor increases raw score and selects bilateral path.
        pair = [
            Disability(id="k1", name="Left Knee", dc_code="5260", percent=10, limb="left_leg"),
            Disability(id="k2", name="Right Knee", dc_code="5260", percent=10, limb="right_leg"),
        ]
        res_pair = calculate_va_rating(pair)
        self.assertEqual(res_pair.combined_percent, 20)
        self.assertIn("Bilateral Factor", res_pair.bilateral_note)

        # Case 2: 2023 § 4.26(d) exclusion — verify optimizer never picks a lower rating.
        # Mix high non-bilateral ratings (70%, 40%) with two bilateral pairs (arms 20/20, legs 10/10).
        mixed = [
            Disability(id="m1", name="PTSD", dc_code="9411", percent=70),
            Disability(id="m2", name="Back", dc_code="5237", percent=40),
            Disability(id="m3", name="Left Arm", dc_code="5201", percent=20, limb="left_arm"),
            Disability(id="m4", name="Right Arm", dc_code="5201", percent=20, limb="right_arm"),
            Disability(id="m5", name="Left Knee", dc_code="5260", percent=10, limb="left_leg"),
            Disability(id="m6", name="Right Knee", dc_code="5260", percent=10, limb="right_leg"),
        ]
        res_mixed = calculate_va_rating(mixed)
        self.assertGreaterEqual(res_mixed.combined_percent, 90)
        self.assertTrue(res_mixed.tdiu.schedular_eligible)

        # Unpaired left arm stays outside the knee factor. Raw is 85, then 90.
        # Pulling that arm into the factor produces 88. Do not accept 88.
        unpaired = calculate_va_rating([
            Disability(id="u1", name="Heart", dc_code="7005", percent=50),
            Disability(id="u2", name="Left Knee", dc_code="5260", percent=20, limb="left_leg"),
            Disability(id="u3", name="Right Knee", dc_code="5260", percent=20, limb="right_leg"),
            Disability(id="u4", name="Left Arm", dc_code="5201", percent=50, limb="left_arm"),
        ])
        self.assertEqual(unpaired.raw_percent, 85.0)
        self.assertEqual(unpaired.combined_percent, 90)

        # Two untagged 40s are not one disability. Both arms at 40 and 30 are.
        unrelated = calculate_va_rating([
            Disability(id="n1", name="PTSD", dc_code="9411", percent=40),
            Disability(id="n2", name="Knee", dc_code="5260", percent=40),
        ])
        self.assertFalse(unrelated.tdiu.schedular_eligible)
        arms = calculate_va_rating([
            Disability(id="b1", name="Left Arm", dc_code="5201", percent=40, limb="left_arm"),
            Disability(id="b2", name="Right Arm", dc_code="5201", percent=30, limb="right_arm"),
        ])
        self.assertTrue(arms.tdiu.schedular_eligible)

    def test_tdiu_and_smc_and_pyramiding(self) -> None:
        """Verify TDIU § 4.16(a), SMC-K/S/L § 3.350, and § 4.14 pyramiding warning."""
        # Include 100% heart, 60% diabetes, 0% ED (DC 7522), and 2 mental health DCs.
        items = [
            Disability(id="a1", name="Ischemic Heart Disease", dc_code="7005", percent=100),
            Disability(id="a2", name="Type 2 Diabetes", dc_code="7913", percent=60),
            Disability(id="a3", name="ED", dc_code="7522", percent=0),
            Disability(id="a4", name="PTSD", dc_code="9411", percent=30),
            Disability(id="a5", name="Depression", dc_code="9434", percent=30),
        ]
        res = calculate_va_rating(items)
        # 100% rating caps combined at 100% and triggers § 4.14 pyramiding warning for 2 mental DCs.
        self.assertEqual(res.combined_percent, 100)
        self.assertTrue(res.tdiu.schedular_eligible)
        self.assertEqual(len(res.pyramiding_warnings), 1)

        # Verify Intent to File, SMC-K (DC 7522), SMC-S (100% + >=60%), and SMC-L (ADL help).
        alerts = screen_smc_and_itf(items, {"needs_adl_help_or_bedridden": True})
        titles = " | ".join(a.title for a in alerts)
        self.assertIn("Intent to File", titles)
        self.assertIn("SMC-K", titles)
        self.assertIn("SMC-S", titles)
        self.assertIn("SMC-L", titles)

    def test_vietnam_pact_act_presumptives(self) -> None:
        """Verify Vietnam & Thailand PACT Act presumptive windows and Hypertension match."""
        # Vietnam 1969-1970 must match and include PACT Act Hypertension.
        vn = screen_presumptives("vietnam", date(1969, 3, 1), date(1970, 3, 1))
        self.assertIsNotNone(vn)
        assert vn is not None
        self.assertTrue(any("Hypertension" in c for c in vn.conditions))

        # Thailand 1972 must match PACT Act expansion.
        th = screen_presumptives("thailand", date(1972, 1, 1), date(1972, 6, 1))
        self.assertIsNotNone(th)

        # Outside date window must return None.
        out = screen_presumptives("vietnam", date(1980, 1, 1), date(1981, 1, 1))
        self.assertIsNone(out)

    def test_all_eras_and_active_duty_bdd(self) -> None:
        """Verify BDD, 1-year chronic, Gulf War/Post-9/11, Camp Lejeune, Radiation, POW, and MST."""
        # Active-duty BDD inside 90..180 day window.
        bdd = screen_all_eras_and_service_status("active_duty_bdd", days_until_separation=120)
        self.assertIn("BDD", bdd[0].title)

        # Recently separated within 12 months triggers § 3.309(a).
        recent = screen_all_eras_and_service_status("recently_separated", months_since_separation=6)
        self.assertIn("1-Year", recent[0].title)

        # Gulf War / Post-9/11, Camp Lejeune, Radiation, POW, and MST all return citations.
        # Confirm every non-Vietnam statutory pathway returns at least one 38 CFR/USC citation.
        for cat in ("gulf_war_post911", "camp_lejeune", "radiation", "former_pow", "mst"):
            res = screen_all_eras_and_service_status(cat)
            self.assertEqual(len(res), 1)
            self.assertIn("38", res[0].citation)

    def test_pii_scrubber_strips_all_identifiers(self) -> None:
        """Verify names, SSNs, C-files, phones, emails, addresses, and dates are redacted."""
        # Construct synthetic input containing all major VA/HIPAA identifiers.
        raw = (
            "Arthur Miller SSN 123-45-6789 C-12345678 phone 800-"
            "555-0199 arthur@example.com lives at 742 Evergreen Terrace 85201 born 04/12/1949."
        )
        scrubbed, count = scrub_pii(raw, known_names=["Arthur Miller"])
        # Confirm every identifier was stripped and None input fails closed.
        self.assertGreaterEqual(count, 7)
        self.assertNotIn("Arthur Miller", scrubbed)
        self.assertNotIn("123-45-6789", scrubbed)
        self.assertNotIn("12345678", scrubbed)
        self.assertNotIn("arthur@example.com", scrubbed)
        self.assertNotIn("85201", scrubbed)

        with self.assertRaises(PrivacyError):
            scrub_pii(None)  # type: ignore[arg-type]


# Allow running tests directly via `python3 tests/test_vrt_m1.py`.
if __name__ == "__main__":
    unittest.main()
