# ==============================================================================
# PROGRAM:       tests/test_local_page.py - Local percent page checks
# PROGRAMMER:    Magi 1 (grok)
# LAST MODIFIED: 2026-12-31
# PURPOSE:       Prove the local page serves the honest helper sentence, refuses
#                another bind address, and returns the printed VA percents.
# ==============================================================================
"""Checks for the local percent page.

No network listen is started.
The printed step 60, 30, 10 must come back as 80.
The page must say Gemini is not on this computer.
The first screen must say Vietnam is not required.
The anyone path must ignore a leftover place.
Camp Lejeune dates in 1970 must name a printed disease.
A dollar sign on the page is a failure.
"""

from __future__ import annotations

import unittest

from vrt.guides import REQUIRED_TITLES, load_spoken_guides


def _page_tools():
    """Import the page stack. The push gate's system Python may not have it.

    Returns:
        Tuple of TestClient, bind_host, and create_app.

    Raises:
        ImportError: FastAPI is not installed in this interpreter.
    """
    # Imported here so a missing package skips the page tests instead of erroring.
    from fastapi.testclient import TestClient
    from vrt.app import bind_host, create_app
    return TestClient, bind_host, create_app


class SpokenGuides(unittest.TestCase):
    """Every required script is long enough and has no phone number."""

    def test_required_scripts_load(self) -> None:
        """Every required title is present and at least 80 words."""
        # Load from the plain-answers page, not from a copied string in the test.
        guides = load_spoken_guides()
        self.assertEqual(list(guides), REQUIRED_TITLES)
        for title, script in guides.items():
            self.assertGreaterEqual(len(script.split()), 80, title)


class LocalPage(unittest.TestCase):
    """The page on this computer, exercised without opening a port.

    TestClient does not bind a socket.
    System Python skips this class when FastAPI is missing.
    The venv run is the one that posts the form.
    """

    def setUp(self) -> None:
        """Open the app in-process. Nothing listens on a port."""
        try:
            test_client, _bind_host, create_app = _page_tools()
        except ImportError:
            self.skipTest("fastapi is not installed in this interpreter")
            return
        self.app = create_app()
        self.client = test_client(self.app)

    def test_only_loopback_is_allowed(self) -> None:
        """0.0.0.0 is refused so the page cannot face the LAN."""
        try:
            _test_client, bind_host, _create_app = _page_tools()
        except ImportError:
            self.skipTest("fastapi is not installed in this interpreter")
            return
        self.assertEqual(bind_host("127.0.0.1"), "127.0.0.1")
        with self.assertRaises(ValueError):
            bind_host("0.0.0.0")

    def test_home_tells_the_truth_about_the_helper(self) -> None:
        """The first screen says the helper is not local."""
        response = self.client.get("/")
        self.assertEqual(response.status_code, 200)
        self.assertIn("Gemini does not run on this computer", response.text)
        self.assertIn("Check my percents", response.text)
        self.assertIn("do not have to have served in Vietnam", response.text)
        self.assertIn('name="path"', response.text)
        self.assertIn('name="token"', response.text)

    def test_status_is_offline_only(self) -> None:
        """Status must not claim a key, a voice model, or a corpus."""
        body = self.client.get("/api/status").json()
        self.assertEqual(body["mode"], "OFFLINE_ONLY")
        self.assertFalse(body["has_key"])
        self.assertIn("Gemini does not run on this computer", body["plain_message"])

    def test_form_locks_the_printed_steps(self) -> None:
        """60, then 30, then 10 must show 80, and no dollar sign."""
        # The token is minted per process. The form has to send that same token.
        token = self.app.state.token
        response = self.client.post(
            "/",
            data={
                "token": token,
                "name_1": "Back",
                "percent_1": "60",
                "limb_1": "none",
                "name_2": "Mind",
                "percent_2": "30",
                "limb_2": "none",
                "name_3": "Skin",
                "percent_3": "10",
                "limb_3": "none",
            },
        )
        self.assertEqual(response.status_code, 200)
        self.assertIn("The combined percent on the VA table is 80.", response.text)
        self.assertNotIn("$", response.text)

    def test_anyone_path_ignores_a_leftover_place(self) -> None:
        """A Vietnam place with no dates must not block the percent check."""
        # The anyone path is the door. Dates are not required for the percent.
        # A leftover Vietnam place must not demand a service date.
        # 50 combined with 30 is 65, and the final step makes that 70.
        token = self.app.state.token
        response = self.client.post(
            "/",
            data={
                "token": token,
                "path": "anyone",
                "place": "vietnam",
                "name_1": "Back",
                "percent_1": "50",
                "limb_1": "none",
                "name_2": "Knee",
                "percent_2": "30",
                "limb_2": "none",
            },
        )
        self.assertEqual(response.status_code, 200)
        self.assertIn("The combined percent on the VA table is 70.", response.text)
        self.assertIn("do not have to have served in Vietnam", response.text)
        self.assertNotIn("$", response.text)

    def test_camp_lejeune_names_a_printed_disease(self) -> None:
        """A date inside the water window must name kidney cancer."""
        # 1970 overlaps August 1, 1953 through December 31, 1987.
        # The page cannot add up separate visits. One span is the check.
        token = self.app.state.token
        response = self.client.post(
            "/",
            data={
                "token": token,
                "path": "lejeune",
                "start": "1970-01-01",
                "end": "1970-06-01",
                "name_1": "Water",
                "percent_1": "10",
                "limb_1": "none",
            },
        )
        self.assertEqual(response.status_code, 200)
        self.assertIn("Kidney cancer", response.text)
        self.assertIn("not a denial", response.text)
        self.assertNotIn("$", response.text)

    def test_json_without_the_token_is_refused(self) -> None:
        """A post with no token does not run the calculator."""
        # Missing header is the same refusal a stale page gets.
        response = self.client.post("/api/rating/calculate", json={"disabilities": [{"name": "Back", "percent": 60}]})
        self.assertEqual(response.status_code, 403)
        self.assertIn("Refresh", response.json()["plain_message"])


if __name__ == "__main__":
    unittest.main()
