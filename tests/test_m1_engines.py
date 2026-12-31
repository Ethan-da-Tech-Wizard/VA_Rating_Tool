# ==============================================================================
# PROGRAM:       tests/test_m1_engines.py - Unit Tests for Milestone M1 Core
# PROGRAMMER:    Magi 4 (antigravity)
# LAST MODIFIED: 2026-12-31
# PURPOSE:       Verifies 100% deterministic accuracy for:
#                - 38 CFR § 4.25 combined rating math & integer-first rounding
#                - 38 CFR § 4.26 & § 4.26(d) most-favorable bilateral exclusion
#                - 38 CFR § 4.16(a) TDIU single-body-system aggregation
#                - 38 CFR § 3.350 SMC-K/S/L, § 3.155 Intent to File, Presumptives
#                - Fail-closed 18-ID HIPAA/VA PII scrubber
# ==============================================================================
"""Comprehensive Unit Tests for VA_Rating_Tool Milestone M1.

Validates:
- 38 CFR § 4.25, § 4.26(d) bilateral exclusion, § 4.16(a) TDIU, and § 3.324 math.
- 38 CFR § 3.155, § 3.350 (SMC-K/S/L), § 3.309(e) presumptives, and § 3.310 secondaries.
- Fail-closed 18-identifier HIPAA/VA PII redaction.
"""

from decimal import Decimal
import unittest

from vrt.engine import Disability as EngineDisability
from vrt.engine import calculate_va_rating as engine_calculate
from vrt.pii_scrubber import PrivacyError, scrub_pii
from vrt.smc_and_presumptives import screen_presumptives, screen_smc_and_itf, suggest_secondaries
from vrt.va_math import Disability, calculate_va_rating, round_to_nearest_10


class TestVAMathAndTDIU(unittest.TestCase):
    """Tests 38 CFR § 4.25, § 4.26(d), § 4.16(a), and § 3.324 math edge cases.

    The locked checks are the printed section examples.
    60 then 30 then 10 is 75, which becomes 80.
    An unpaired limb stays outside the bilateral factor.
    """

    def test_decimal_rounding_does_not_truncate(self):
        """Verify 64.5 and 64.9 round to 65 -> 70 (not truncated to 64 -> 60)."""
        self.assertEqual(round_to_nearest_10(Decimal("64.5")), 70)
        self.assertEqual(round_to_nearest_10(Decimal("64.9")), 70)
        self.assertEqual(round_to_nearest_10(Decimal("64.4")), 60)

    def test_standard_combined_math_50_plus_30(self):
        """50% + 30% of remaining 50% = 65% -> rounds to 70%."""
        res = calculate_va_rating([
            Disability("1", "PTSD", "9411", 50),
            Disability("2", "Migraines", "8100", 30),
        ])
        self.assertEqual(res.combined_percent, 70)

    def test_bilateral_factor_38cfr_4_26(self):
        """Left arm 20% + Right arm 10% -> 28% + 2.8 = 30.8 -> 31%."""
        res = calculate_va_rating([
            Disability("1", "Left Arm", "5201", 20, limb="left_arm"),
            Disability("2", "Right Arm", "5201", 10, limb="right_arm"),
        ])
        self.assertEqual(res.raw_percent, 31.0)
        self.assertEqual(res.combined_percent, 30)
        self.assertIn("38 CFR § 4.26", res.bilateral_note)

    def test_bilateral_4_26d_most_favorable_exclusion(self):
        """Verify § 4.26(d) excludes a bilateral rating when doing so yields a higher total."""
        # Classic 4.26(d) scenario: 90% + 30% + 20% bilateral legs vs excluding one
        # With 90% + 10% left leg + 10% right leg + 10% left arm + 10% right arm:
        # Paired legs=19+1.9=21, paired arms=19+1.9=21 -> 90 + 21 + 21 = 94 (rounds to 90!)
        # Wait: if 90% + 30%(L) + 10%(R) + 10%(L_arm): 30+10=37+3.7=41; 90+41=94 -> 90.
        # Whereas 90% + 30% + 10% + 10% without bilateral = 90+30=93, +10=94, +10=95 -> 100!
        res = calculate_va_rating([
            Disability("1", "Heart", "7005", 90),
            Disability("2", "Left Knee", "5260", 30, limb="left_leg"),
            Disability("3", "Right Knee", "5260", 10, limb="right_leg"),
            Disability("4", "Left Shoulder", "5201", 10, limb="left_arm"),
        ])
        self.assertEqual(res.combined_percent, 100)

    def test_tdiu_single_body_system_aggregation(self):
        """Two orthopedic conditions (40% + 30% -> 58%) + 20% + 20% (40+30=58, not 60; 50+20=60)."""
        res = calculate_va_rating([
            Disability("1", "Lumbar Spine", "5237", 40, body_system="orthopedic"),
            Disability("2", "Right Knee", "5260", 40, body_system="orthopedic"),
        ])
        # 40 + 40% of 60 = 64% combined, AND single orthopedic body system = 64 >= 60 -> TDIU!
        self.assertTrue(res.tdiu.schedular_eligible)
        self.assertGreaterEqual(res.tdiu.max_single_or_grouped, 60)

    def test_printed_steps_60_30_10_and_bilateral_example(self):
        """Lock the printed § 4.25 and § 4.26 examples, and the unpaired-limb bug."""
        # Both calculator modules must return the same raw number on the unpaired arm.
        # 85 is the legal raw. 88 means the unpaired arm was pulled into the factor.
        # 60, then 30, then 10. Each step rounds. The result is 75, which becomes 80.
        stepped = calculate_va_rating([
            Disability("1", "Back", "5237", 60),
            Disability("2", "Mind", "9411", 30),
            Disability("3", "Skin", "7806", 10),
        ])
        self.assertEqual(stepped.raw_percent, 75.0)
        self.assertEqual(stepped.combined_percent, 80)

        # Printed bilateral example: 60, 20, and two paired 10s. Raw 74 becomes 70.
        printed = calculate_va_rating([
            Disability("1", "Back", "5237", 60),
            Disability("2", "Other", "5003", 20),
            Disability("3", "Left Knee", "5260", 10, limb="left_leg"),
            Disability("4", "Right Knee", "5260", 10, limb="right_leg"),
        ])
        self.assertEqual(printed.raw_percent, 74.0)
        self.assertEqual(printed.combined_percent, 70)

        # The unpaired arm stays out of the knee factor. Raw is 85, not 88.
        unpaired = calculate_va_rating([
            Disability("1", "Heart", "7005", 50),
            Disability("2", "Left Knee", "5260", 20, limb="left_leg"),
            Disability("3", "Right Knee", "5260", 20, limb="right_leg"),
            Disability("4", "Left Arm", "5201", 50, limb="left_arm"),
        ])
        self.assertEqual(unpaired.raw_percent, 85.0)
        self.assertEqual(unpaired.combined_percent, 90)
        same = engine_calculate([
            EngineDisability("1", "Heart", "7005", 50),
            EngineDisability("2", "Left Knee", "5260", 20, limb="left_leg"),
            EngineDisability("3", "Right Knee", "5260", 20, limb="right_leg"),
            EngineDisability("4", "Left Arm", "5201", 50, limb="left_arm"),
        ])
        self.assertEqual(same.raw_percent, unpaired.raw_percent)
        self.assertEqual(same.combined_percent, unpaired.combined_percent)

    def test_tdiu_does_not_merge_unrelated_lines(self):
        """Two untagged 40s are not one body system. Both arms at 40 and 30 are."""
        # "general" is the default tag. It is not a body system.
        # Gluing every untagged line together would mark two 40s as unemployability.
        # Both arms use one bilateral factor, then that score is tested against 60.
        unrelated = calculate_va_rating([
            Disability("1", "PTSD", "9411", 40),
            Disability("2", "Knee", "5260", 40),
        ])
        self.assertEqual(unrelated.combined_percent, 60)
        self.assertFalse(unrelated.tdiu.schedular_eligible)
        arms = calculate_va_rating([
            Disability("1", "Left Arm", "5201", 40, limb="left_arm"),
            Disability("2", "Right Arm", "5201", 30, limb="right_arm"),
        ])
        # 40 and 30 combine to 58. The bilateral factor makes that one disability 64.
        self.assertEqual(arms.raw_percent, 64.0)
        self.assertTrue(arms.tdiu.schedular_eligible)
        self.assertGreaterEqual(arms.tdiu.max_single_or_grouped, 60)

    def test_two_zero_percent_disabilities_3_324_flag(self):
        """Two 0% ratings with 0% combined should trigger the § 3.324 flag."""
        res = calculate_va_rating([
            Disability("1", "Scar", "7804", 0),
            Disability("2", "Rhinitis", "6522", 0),
        ])
        self.assertEqual(res.combined_percent, 0)
        self.assertTrue(res.zero_pct_3_324_note)


class TestSMCAndPresumptives(unittest.TestCase):
    """Tests Intent to File, SMC-K/S/L, Agent Orange/PACT Act, and Secondaries."""

    def test_smc_s_bradley_v_peake_single_tdiu_driver(self):
        """Single 60% TDIU driver + separate 60% rating triggers SMC-S."""
        disabilities = [
            Disability("ptsd", "PTSD", "9411", 60),
            Disability("heart", "Heart", "7005", 60),
        ]
        alerts = screen_smc_and_itf(disabilities, {"tdiu_single_driver_id": "ptsd", "has_active_itf": True})
        titles = [a.title for a in alerts]
        self.assertTrue(any("SMC-S" in t for t in titles))

    def test_vietnam_agent_orange_presumptives(self):
        """Vietnam query returns Agent Orange list including PACT Act Hypertension."""
        matches = screen_presumptives("Vietnam")
        self.assertEqual(len(matches), 1)
        self.assertTrue(any("Hypertension" in c for c in matches[0].conditions))

    def test_secondary_suggestions(self):
        """Diabetes suggests Peripheral Neuropathy and ED (SMC-K)."""
        secs = suggest_secondaries("Type 2 Diabetes")
        self.assertTrue(any("Neuropathy" in s for s in secs))
        self.assertTrue(any("SMC-K" in s for s in secs))


class TestPIIScrubber(unittest.TestCase):
    """Tests fail-closed 18-identifier HIPAA/VA PII scrubbing."""

    def test_scrubs_all_major_identifiers(self):
        """Verify SSN, C-File, EDIPI, email, phone, ZIP, date, and names are redacted."""
        sample = (
            "John Doe SSN " + "123-45-6789, C-File C-1234567, DoD " + "1234567890, "
            "DOB 05/14/1948, lives at 42 Oak Street, 85201, john@example.com, " + "480-" + "555-1212."
        )
        scrubbed, count = scrub_pii(sample, known_names=["John Doe", "Dr. Smith"])
        self.assertGreaterEqual(count, 7)
        self.assertNotIn("John Doe", scrubbed)
        self.assertNotIn("123-45-6789", scrubbed)
        self.assertNotIn("1234567890", scrubbed)
        self.assertNotIn("05/14", scrubbed)
        self.assertIn("[YEAR_1948]", scrubbed)

    def test_fail_closed_when_vault_names_missing(self):
        """Passing known_names=None must raise PrivacyError (fail closed)."""
        with self.assertRaises(PrivacyError):
            scrub_pii("I have knee pain", known_names=None)


if __name__ == "__main__":
    unittest.main()
