# ==============================================================================
# PROGRAM:       tests/test_service_paths.py - Every-era service path checks
# PROGRAMMER:    Magi 1 (grok)
# LAST MODIFIED: 2026-12-31
# PURPOSE:       Prove the percent path is not a Vietnam-only door, and that
#                each official list cites the regulation text we actually read.
# ==============================================================================
"""Checks for the service-path notes.

Vietnam is one herbicide place.
A Gulf War veteran, a Camp Lejeune veteran, and a person with no special
place must each get a real note.
A missing list is not a denial.
No note may contain a dollar sign.
"""

from __future__ import annotations

import unittest
from datetime import date

from vrt.service_paths import explain_service


class ServicePaths(unittest.TestCase):
    """One test per path the page offers."""

    def test_anyone_does_not_require_vietnam(self) -> None:
        """The default path names every branch and does not require a war."""
        # No place and no dates. The percent check must still have a sentence.
        notes = " ".join(explain_service("anyone"))
        self.assertIn("do not have to have served in Vietnam", notes)
        self.assertIn("National Guard", notes)
        self.assertIn("still serving", notes)
        self.assertNotIn("$", notes)

    def test_chronic_names_arthritis_and_the_one_year_rule(self) -> None:
        """The chronic list is any era, and hypertension there is not herbicide."""
        # The one-year sentence and the statute sentence must stay distinct.
        notes = " ".join(explain_service("chronic"))
        self.assertIn("Arthritis", notes)
        self.assertIn("1 year", notes)
        self.assertIn("hypertension", notes)
        self.assertIn("3.309(a)", notes)

    def test_herbicide_outside_the_window_is_not_a_denial(self) -> None:
        """Vietnam dates in 1980 miss the window and must not say no."""
        # 1980 is after May 7, 1975. The miss stays a miss, not a denial.
        notes = " ".join(
            explain_service("herbicide", "vietnam", date(1980, 1, 1), date(1980, 6, 1))
        )
        self.assertIn("not a denial", notes)
        self.assertNotIn("$", notes)

    def test_herbicide_match_splits_the_statute_from_the_regulation(self) -> None:
        """A 1969 overlap names the printed list and the five statute names."""
        # The August 27, 2026 print does not name hypertension. The statute does.
        notes = " ".join(
            explain_service("herbicide", "vietnam", date(1969, 3, 1), date(1970, 3, 1))
        )
        self.assertIn("Type 2 diabetes", notes)
        self.assertIn("hypothyroidism", notes)
        self.assertIn("does not name those five", notes)
        self.assertIn("1116", notes)

    def test_iraq_toxic_names_asthma(self) -> None:
        """Iraq after August 2, 1990 is on the fine-particulate list."""
        # 3.320 prints asthma. It does not print COPD. The note must not add it.
        notes = " ".join(explain_service("toxic", "iraq", date(2005, 1, 1), date(2005, 6, 1)))
        self.assertIn("asthma", notes)
        self.assertNotIn("COPD", notes)

    def test_egypt_toxic_is_not_the_asthma_list(self) -> None:
        """Egypt is on 3.320a, not on the 3.320 asthma location list."""
        # A missing asthma line is not a no. Bladder cancer is the other section.
        notes = " ".join(explain_service("toxic", "egypt", date(2005, 1, 1), date(2005, 6, 1)))
        self.assertIn("does not name this place", notes)
        self.assertIn("urinary bladder", notes)
        self.assertIn("not a no", notes)

    def test_gulf_names_the_manifest_date(self) -> None:
        """Southwest Asia undiagnosed illness keeps the printed last day."""
        # December 31, 2026 is the day in the issue we read. Do not extend it.
        notes = " ".join(explain_service("gulf", "iraq", date(2003, 1, 1), date(2003, 6, 1)))
        self.assertIn("December 31, 2026", notes)
        self.assertIn("3.317", notes)

    def test_afghanistan_gulf_points_at_the_other_path(self) -> None:
        """Afghanistan is not the Southwest Asia undiagnosed paragraph."""
        # The burn-pit check is the path the note must name instead.
        notes = " ".join(
            explain_service("gulf", "afghanistan", date(2010, 1, 1), date(2010, 6, 1))
        )
        self.assertIn("burn-pit", notes)

    def test_lejeune_names_kidney_cancer(self) -> None:
        """1970 dates overlap Camp Lejeune and must name a printed disease."""
        # New River is in the same sentence. Vietnam is not required.
        notes = " ".join(explain_service("lejeune", "", date(1970, 1, 1), date(1970, 6, 1)))
        self.assertIn("Kidney cancer", notes)
        self.assertIn("New River", notes)

    def test_pow_names_irritable_bowel_syndrome(self) -> None:
        """The 30-day prisoner list includes irritable bowel syndrome."""
        # Any era. The note must not ask for Vietnam.
        notes = " ".join(explain_service("pow"))
        self.assertIn("Irritable bowel syndrome", notes)
        self.assertIn("30 days", notes)

    def test_radiation_names_enewetak(self) -> None:
        """Radiation-risk activities include the Enewetak cleanup."""
        # The disease count stays with the paragraph. One activity is enough to lock.
        notes = " ".join(explain_service("radiation"))
        self.assertIn("Enewetak", notes)
        self.assertIn("3.309(d)", notes)

    def test_als_names_ninety_days(self) -> None:
        """ALS is any era and asks for 90 continuous days."""
        # A later diagnosis date is allowed. The note must not pick a war.
        notes = " ".join(explain_service("als"))
        self.assertIn("90", notes)
        self.assertIn("3.318", notes)

    def test_tropical_names_malaria(self) -> None:
        """The tropical list includes malaria and is not a Vietnam list."""
        # Peacetime tropical service uses the same names.
        notes = " ".join(explain_service("tropical"))
        self.assertIn("Malaria", notes)
        self.assertIn("not a Vietnam list", notes)

    def test_half_filled_dates_are_refused(self) -> None:
        """One date is not a service period."""
        # Both blank is allowed on a path that can speak without dates.
        with self.assertRaises(ValueError):
            explain_service("lejeune", "", date(1970, 1, 1), None)

    def test_no_note_contains_a_dollar_sign(self) -> None:
        """Pay tables stay off every path."""
        # A dollar sign would be a hardcoded rate. None of these paths may have one.
        samples = [
            explain_service("anyone"),
            explain_service("chronic"),
            explain_service("pow"),
            explain_service("als"),
            explain_service("toxic", "somalia", date(1995, 1, 1), date(1995, 3, 1)),
        ]
        for notes in samples:
            for line in notes:
                self.assertNotIn("$", line)


if __name__ == "__main__":
    unittest.main()
