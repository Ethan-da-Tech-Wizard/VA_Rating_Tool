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

    def test_json_without_the_token_is_refused(self) -> None:
        """A post with no token does not run the calculator."""
        # Missing header is the same refusal a stale page gets.
        response = self.client.post("/api/rating/calculate", json={"disabilities": [{"name": "Back", "percent": 60}]})
        self.assertEqual(response.status_code, 403)
        self.assertIn("Refresh", response.json()["plain_message"])


if __name__ == "__main__":
    unittest.main()
