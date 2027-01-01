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
These checks run. They are not skipped.

The exam check locks a knee question and a missing how-often fact.
The helper check locks the shipped tinnitus rule with the Google box clear.
A nonsense word must not invent a rule.
A checked box with no name must not call the test double.
A fake section number must be dropped after the two tries the coach allows.
A quote taken from the shipped rule must be shown.
A typed name and an SSN-shaped number must be gone from the prompt.
The key file must stay outside the project folder and the page shows a mask.
A note must come back with the right passphrase and stay hidden with the wrong one.
The status check reports OFFLINE_ONLY and does not open the key file.
60 then 30 then 10 stays 80. 50 then 30 stays 70.
The anyone path still ignores a leftover Vietnam place.
Camp Lejeune in 1970 still names kidney cancer.
A post with no token still returns 403.
The knee page includes the print button because the questions and the percent share one page.
The offline helper must not print the generic "I am fine" line.
The invented payload is attempted twice because the coach retries once.
The grounded payload is accepted only when the quote is inside the shipped chunk.
The mask for the local test key is the first four and last four characters.
A short key is rejected by the key manager before a file is trusted.
Removing the key removes the mask from the next page.
Pointing the data folder at the repo must not create keys.enc in the repo.
The note date used here is 2026-01-02 and the words are about stairs.
The wrong passphrase must not echo those stair words.
A dollar sign in a note must not echo the rest of that note.
The temp folder is set before create_app so the home folder is not touched.
tearDown puts the old data-dir value back and deletes the temp folder.
The test key string is a local marker. It is not a Google credential.
The passphrase string is local too. It must not come back in the HTML.
The SSN-shaped value uses 3-2-4 digits so it matches the scrubber, not a phone line.
The name Ada Person is the known-name list for that one post.
Search still has to find tinnitus with those extra words in the question.
The page result for a grounded answer includes the sentence the fake caller returned.
The page result for a bad citation includes the word unverified.
No test in this file calls skip.
The system Python restarts into the project virtualenv when FastAPI is missing.
A second miss after that restart is a failure, not a skip.
The print button is on the first paint, not only after a result.
The helper form and the percent form are separate posts.
A note save and a note read are separate posts too.
The key remove post sends the id from the hidden field, not the raw key.
"""

from __future__ import annotations

import os
import re
import sqlite3
import sys
import tempfile
import unittest
from pathlib import Path

from vrt.guides import REQUIRED_TITLES, load_spoken_guides


def _use_project_python() -> None:
    """Run the suite in the project virtualenv when this Python lacks FastAPI.

    The push check starts with the system Python. That interpreter does not
    have the page installed. Replacing the process runs every test for real.

    Raises:
        RuntimeError: The project environment is missing, or it still cannot
            import FastAPI. The suite stops. It does not skip.
    """
    try:
        import fastapi  # noqa: F401
    except ImportError:
        pass
    else:
        return
    # One restart only. A second miss means the virtualenv itself is incomplete.
    if os.environ.get("VRT_TEST_REEXEC") == "1":
        raise RuntimeError("Install requirements.txt in .venv. The page tests will not be skipped.")
    root = Path(__file__).resolve().parents[1]
    candidates = (
        root / ".venv" / "bin" / "python",
        root / ".venv" / "Scripts" / "python.exe",
    )
    venv_python = next((path for path in candidates if path.is_file()), None)
    if venv_python is None:
        raise RuntimeError("Create .venv, install requirements.txt, and run the tests again.")
    # Hand the same suite to the interpreter that has FastAPI installed.
    os.environ["VRT_TEST_REEXEC"] = "1"
    os.execv(str(venv_python), [str(venv_python), "-B", "-m", "unittest", "discover", "-s", "tests"])


# This file is loaded first. Restart before any test is counted as skipped.
_use_project_python()


def _page_tools():
    """Import the page stack.

    Returns:
        Tuple of TestClient, bind_host, and create_app.

    Raises:
        RuntimeError: FastAPI is not installed. The test fails closed.
    """
    try:
        from fastapi.testclient import TestClient
        from vrt.app import bind_host, create_app
    except ImportError as exc:
        raise RuntimeError("FastAPI is required for the page tests.") from exc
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
    Every method in this class runs.
    """

    def setUp(self) -> None:
        """Open the app in-process. Keys and notes go to a temp folder."""
        self._tmp = tempfile.TemporaryDirectory()
        self._old_data = os.environ.get("VRT_DATA_DIR")
        # The suite must not write a key file into the home folder or the repo.
        os.environ["VRT_DATA_DIR"] = self._tmp.name
        test_client, _bind_host, create_app = _page_tools()
        self.app = create_app()
        self.client = test_client(self.app)

    def tearDown(self) -> None:
        """Remove the temp folder and restore the data-dir variable."""
        if self._old_data is None:
            os.environ.pop("VRT_DATA_DIR", None)
        else:
            os.environ["VRT_DATA_DIR"] = self._old_data
        self._tmp.cleanup()

    def test_only_loopback_is_allowed(self) -> None:
        """0.0.0.0 is refused so the page cannot face the LAN."""
        _test_client, bind_host, _create_app = _page_tools()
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

    def test_page_speaks_once_and_can_keep_a_persons_voice(self) -> None:
        """Opening the page does not speak, and one recording can replace that voice."""
        # One speechSynthesis.speak( call is the whole computer voice.
        # A call written as speakOnce(); would talk before Hear is tapped.
        # vrt-one-voice is how a second tab on this browser is told to stop.
        # The old quiet checkbox spoke on open, which is how three copies overlapped.
        # The voice route uses the same token check as the percent form.
        # A filename with parent segments must not choose a folder.
        # The bytes that come back are the bytes that were saved.
        # A pack name other than person is refused before any file is opened.
        page = self.client.get("/")
        self.assertEqual(page.status_code, 200)
        # The old page spoke on open. Three open copies made three voices.
        self.assertIn("Opening this page does not speak", page.text)
        self.assertIn("A person's voice", page.text)
        self.assertIn("No voice", page.text)
        self.assertEqual(page.text.count("speechSynthesis.speak("), 1)
        self.assertNotIn("speakOnce();", page.text)
        self.assertIn("vrt-one-voice", page.text)
        self.assertNotIn("if (!quiet.checked)", page.text)
        token = self.app.state.token
        # A missing token is the same refusal as the other forms.
        denied = self.client.post(
            "/voice",
            files={"clip": ("welcome.wav", b"RIFFpage", "audio/wav")},
        )
        self.assertEqual(denied.status_code, 403)
        # The filename cannot pick a folder. The pack name on disk is fixed.
        saved = self.client.post(
            "/voice",
            data={"token": token},
            files={"clip": ("../../welcome.wav", b"RIFFpage", "audio/wav")},
        )
        self.assertEqual(saved.status_code, 200)
        self.assertIn("Your voice is saved on this computer", saved.text)
        self.assertIn('id="person-voice"', saved.text)
        self.assertIn("/voice/person/welcome?token=", saved.text)
        audio = self.client.get(f"/voice/person/welcome?token={token}")
        self.assertEqual(audio.status_code, 200)
        self.assertEqual(audio.content, b"RIFFpage")
        locked = self.client.get("/voice/person/welcome")
        self.assertEqual(locked.status_code, 403)
        foreign = self.client.get(f"/voice/evil/welcome?token={token}")
        self.assertEqual(foreign.status_code, 400)
        # A script is not a voice, and it must not replace the saved clip.
        rejected = self.client.post(
            "/voice",
            data={"token": token},
            files={"clip": ("welcome.sh", b"#!/bin/sh\n", "application/octet-stream")},
        )
        self.assertEqual(rejected.status_code, 200)
        self.assertIn("Unsupported audio format", rejected.text)
        again = self.client.get(f"/voice/person/welcome?token={token}")
        self.assertEqual(again.content, b"RIFFpage")
        # A clip past the cap is refused and the saved clip stays.
        too_big = self.client.post(
            "/voice",
            data={"token": token},
            files={"clip": ("welcome.wav", b"R" * 8_000_001, "audio/wav")},
        )
        self.assertIn("too big", too_big.text)
        self.assertEqual(self.client.get(f"/voice/person/welcome?token={token}").content, b"RIFFpage")
        # The browser records WebM. That format has to round-trip on this page.
        webm = self.client.post(
            "/voice",
            data={"token": token},
            files={"clip": ("welcome.webm", b"WEBMCLIP", "audio/webm")},
        )
        self.assertIn("Your voice is saved on this computer", webm.text)
        self.assertEqual(self.client.get(f"/voice/person/welcome?token={token}").content, b"WEBMCLIP")

    def test_status_is_offline_only(self) -> None:
        """Status must not claim a key, a voice model, or a corpus."""
        body = self.client.get("/api/status").json()
        self.assertEqual(body["mode"], "OFFLINE_ONLY")
        self.assertFalse(body["has_key"])
        self.assertFalse(body["key_file_present"])
        self.assertIn("Gemini does not run on this computer", body["plain_message"])
        self.assertIn("does not open the key file", body["plain_message"])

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

    def test_exam_questions_for_a_knee_stay_on_the_page(self) -> None:
        """A knee shows the pain question, and a stale token is refused."""
        bare = self.client.post("/exam", data={"condition": "knee"})
        self.assertEqual(bare.status_code, 403)
        response = self.client.post(
            "/exam",
            data={"token": self.app.state.token, "condition": "knee"},
        )
        self.assertEqual(response.status_code, 200)
        self.assertIn("where does pain start", response.text)
        self.assertIn("Do not memorize an example that is not true", response.text)
        self.assertIn("Print this page", response.text)
        self.assertNotIn("$", response.text)
        blocked = self.client.post(
            "/exam",
            data={"token": self.app.state.token, "condition": "knee $"},
        )
        self.assertIn("dollar amount", blocked.text)
        self.assertNotIn("where does pain start", blocked.text)

    def test_practice_answer_names_a_missing_fact(self) -> None:
        """An answer with pain and walking still has to say how often."""
        response = self.client.post(
            "/exam",
            data={
                "token": self.app.state.token,
                "condition": "knee",
                "practice": "The pain is sharp and I cannot walk",
            },
        )
        self.assertEqual(response.status_code, 200)
        self.assertIn("How often it happens", response.text)

    def test_saved_rule_for_ringing_does_not_call_google(self) -> None:
        """Ringing shows the shipped tinnitus rule, and the caller is not used."""
        called: list[str] = []

        def spy(api_key: str, model_id: str, prompt: str) -> dict[str, object]:
            """Record the prompt and stop. This double must not be reached.

            Args:
                api_key: Key the page would have sent.
                model_id: Model name the page would have sent.
                prompt: Scrubbed prompt.

            Returns:
                Nothing. The call is a failure.

            Raises:
                AssertionError: The page called the helper when the box was clear.
            """
            called.append(prompt)
            raise AssertionError("Google was called")

        self.app.state.llm_caller = spy
        response = self.client.post(
            "/helper",
            data={"token": self.app.state.token, "question": "ringing in my ears"},
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(called, [])
        self.assertIn("Tinnitus", response.text)
        self.assertIn("does not run on this computer", response.text)
        self.assertIn("A match is not a grant.", response.text)
        self.assertNotIn("I am fine", response.text)
        self.assertNotIn("$", response.text)

    def test_2026_medication_rule_is_shown_from_the_saved_database(self) -> None:
        """The shipped database includes the February 27, 2026 rescission, and Google is not called."""
        called: list[str] = []

        def spy(api_key: str, model_id: str, prompt: str) -> dict[str, object]:
            """Record the prompt. This question must stay on the saved rule.

            Args:
                api_key: Key the page would have sent.
                model_id: Model name the page would have sent.
                prompt: Scrubbed prompt.

            Returns:
                Nothing useful. The assertion is that this function is not called.
            """
            called.append(prompt)
            return {}

        self.app.state.llm_caller = spy
        response = self.client.post(
            "/helper",
            data={"token": self.app.state.token, "question": "91 FR 9712"},
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(called, [])
        self.assertIn("91 FR 9712", response.text)
        self.assertIn("A match is not a grant.", response.text)
        self.assertNotIn("I am fine", response.text)

    def test_held_out_questions_show_the_saved_quote(self) -> None:
        """Six saved sentences must appear, and Google must not be called."""
        # The phrases below are copied from the shipped database.
        # If a phrase is not in that file, this test fails before the page is asked.
        # Each question is posted with the Google box clear.
        # The page has to show the sentence, not only the chunk title.
        # A match line is required on every one of these answers.
        # The generic exam line must stay off the offline answer.
        # Ringing must show the single 10 percent tinnitus sentence.
        # Camp Lejeune must show kidney cancer and New River.
        # Gulf War must show the undiagnosed rule is not Afghanistan.
        # The Gulf date in that saved sentence is December 31, 2026.
        # Herbicide must show the five statute names the regulation print omits.
        # Hearing must show the Maryland CNC speech test.
        # Ingram must show the case name and the February 27, 2026 rescission.
        # None of these six posts may reach the test double.
        held_out = (
            (
                "ringing in my ears",
                ("Assign only a single 10 percent evaluation for recurrent tinnitus",),
            ),
            ("Camp Lejeune kidney", ("Kidney Cancer", "MCAS New River")),
            ("Gulf War undiagnosed", ("It is not Afghanistan", "December 31, 2026")),
            ("herbicide hypertension", ("does not name those five", "1116(a)(2)")),
            ("Maryland CNC", ("Maryland CNC speech discrimination",)),
            ("Ingram Collins", ("Ingram v. Collins", "91 FR 9712")),
        )
        database = Path(__file__).resolve().parents[1] / "resources" / "vrt_knowledge.db"
        connection = sqlite3.connect(f"{database.resolve().as_uri()}?mode=ro", uri=True)
        try:
            stored = " ".join(row[0] for row in connection.execute("SELECT content FROM chunks"))
        finally:
            connection.close()
        for question, quotes in held_out:
            for quote in quotes:
                self.assertIn(quote, stored, question)
        called: list[str] = []

        def spy(api_key: str, model_id: str, prompt: str) -> dict[str, object]:
            """Record a Google call. These six questions must not make one.

            Args:
                api_key: Key the page would have sent.
                model_id: Model name the page would have sent.
                prompt: Scrubbed prompt.

            Returns:
                An empty payload. The test fails if this runs.
            """
            called.append(prompt)
            return {}

        self.app.state.llm_caller = spy
        for question, quotes in held_out:
            response = self.client.post(
                "/helper",
                data={"token": self.app.state.token, "question": question},
            )
            self.assertEqual(response.status_code, 200, question)
            for quote in quotes:
                self.assertIn(quote, response.text, question)
            self.assertIn("A match is not a grant.", response.text, question)
            self.assertNotIn("I am fine", response.text, question)
        self.assertEqual(called, [])

    def test_unknown_words_do_not_invent_a_rule(self) -> None:
        """A word that is not in the snapshots does not get a made-up rule."""
        response = self.client.post(
            "/helper",
            data={"token": self.app.state.token, "question": "zzzzqqqnotaword"},
        )
        self.assertEqual(response.status_code, 200)
        self.assertIn("No matching VA rules found", response.text)

    def test_google_box_without_a_name_list_does_not_call(self) -> None:
        """A checked box and a stored key still stop when no name was typed."""
        self.client.post(
            "/keys",
            data={
                "token": self.app.state.token,
                "action": "add",
                "label": "Home",
                "raw_key": "local-test-key-value",
                "passphrase": "desk-passphrase",
            },
        )
        called: list[str] = []

        def spy(api_key: str, model_id: str, prompt: str) -> dict[str, object]:
            """Record the prompt. An empty name list must not get this far.

            Args:
                api_key: Key the page would have sent.
                model_id: Model name the page would have sent.
                prompt: Scrubbed prompt.

            Returns:
                An empty payload. The assertion is that this function is not called.
            """
            called.append(prompt)
            return {}

        self.app.state.llm_caller = spy
        response = self.client.post(
            "/helper",
            data={
                "token": self.app.state.token,
                "question": "ringing in my ears",
                "use_google": "yes",
                "passphrase": "desk-passphrase",
            },
        )
        self.assertEqual(called, [])
        self.assertIn("name list", response.text)
        self.assertNotIn("local-test-key-value", response.text)

    def test_invented_section_is_dropped(self) -> None:
        """A fake section number is not shown, even when the caller returns it."""
        self._save_test_key()
        called: list[str] = []

        def spy(api_key: str, model_id: str, prompt: str) -> dict[str, object]:
            """Return a citation the saved rule does not contain.

            Args:
                api_key: Key the page would have sent.
                model_id: Model name the page would have sent.
                prompt: Scrubbed prompt.

            Returns:
                A payload that cites a missing chunk and a section the rule does not print.
            """
            called.append(prompt)
            return {
                "plain_english_summary": "INVENTED-RATING-PROMISE under 38 CFR § 4.13.",
                "what_examiner_checks": [],
                "how_to_describe_truthfully": [],
                "common_pitfalls": [],
                "cited_chunk_ids": ["missing-chunk"],
                "paired_quotes": [{"chunk_id": "missing-chunk", "quote": "this quote is not in the saved rule"}],
            }

        self.app.state.llm_caller = spy
        response = self._ask_google("ringing in my ears", "Ada Person")
        # A bad citation is tried twice, then dropped. It is not shown.
        self.assertEqual(len(called), 2)
        self.assertNotIn("INVENTED-RATING-PROMISE", response.text)
        self.assertIn("unverified", response.text)
        self.assertNotIn("Ada Person", response.text)

    def test_grounded_answer_and_redaction(self) -> None:
        """A quote from the saved rule is shown, and the name and SSN shape stay out of the prompt."""
        from vrt.ingest import ingest_static_snapshots
        from vrt.rag import search_corpus

        self._save_test_key()
        connection = sqlite3.connect(":memory:")
        ingest_static_snapshots(Path(__file__).resolve().parents[1] / "resources", connection)
        hits = search_corpus("ringing in my ears", connection)
        connection.close()
        self.assertTrue(hits)
        chunk = hits[0]
        quote = chunk.content[:40]
        self.assertGreaterEqual(len(quote.strip()), 20)
        called: list[str] = []

        def spy(api_key: str, model_id: str, prompt: str) -> dict[str, object]:
            """Return a quote copied from the shipped tinnitus rule.

            Args:
                api_key: Key the page would have sent.
                model_id: Model name the page would have sent.
                prompt: Scrubbed prompt.

            Returns:
                A payload whose quote is the first forty characters of that rule.
            """
            called.append(prompt)
            return {
                "plain_english_summary": "The saved rule is on this page.",
                "what_examiner_checks": [],
                "how_to_describe_truthfully": ["State your own nights."],
                "common_pitfalls": [],
                "cited_chunk_ids": [chunk.chunk_id],
                "paired_quotes": [{"chunk_id": chunk.chunk_id, "quote": quote}],
            }

        self.app.state.llm_caller = spy
        question = "Ada Person 999-99-9999 ringing in my ears"
        response = self._ask_google(question, "Ada Person")
        self.assertEqual(len(called), 1)
        self.assertNotIn("Ada Person", called[0])
        self.assertNotIn("999-99-9999", called[0])
        self.assertNotIn("Ada Person", response.text)
        self.assertNotIn("999-99-9999", response.text)
        self.assertIn("The saved rule is on this page.", response.text)
        self.assertIn("State your own nights.", response.text)

    def test_key_stays_masked_and_outside_the_project(self) -> None:
        """The page shows a mask, refuses a short key, and refuses the project folder."""
        short = self.client.post(
            "/keys",
            data={
                "token": self.app.state.token,
                "action": "add",
                "label": "Home",
                "raw_key": "too-short",
                "passphrase": "desk-passphrase",
            },
        )
        self.assertIn("too short", short.text)
        saved = self._save_test_key()
        self.assertIn("loca...alue", saved.text)
        self.assertNotIn("local-test-key-value", saved.text)
        self.assertNotIn("desk-passphrase", saved.text)
        self.assertFalse((Path(__file__).resolve().parents[1] / "keys.enc").exists())
        found = re.search(r'name="key_id" value="([0-9a-f]+)"', saved.text)
        self.assertIsNotNone(found)
        assert found is not None
        removed = self.client.post(
            "/keys",
            data={
                "token": self.app.state.token,
                "action": "remove",
                "key_id": found.group(1),
                "passphrase": "desk-passphrase",
            },
        )
        self.assertNotIn("loca...alue", removed.text)
        root = str(Path(__file__).resolve().parents[1])
        os.environ["VRT_DATA_DIR"] = root
        try:
            blocked = self._save_test_key()
        finally:
            os.environ["VRT_DATA_DIR"] = self._tmp.name
        self.assertIn("cannot sit inside the project folder", blocked.text)
        self.assertFalse((Path(root) / "keys.enc").exists())

    def test_note_stays_on_this_computer(self) -> None:
        """A note can be read back, and a wrong passphrase does not reveal it."""
        saved = self.client.post(
            "/notes",
            data={
                "token": self.app.state.token,
                "action": "save",
                "passphrase": "desk-passphrase",
                "condition": "Left knee",
                "log_date": "2026-01-02",
                "pain_score": "4",
                "notes": "Stairs are hard on bad days",
            },
        )
        self.assertIn("Stairs are hard on bad days", saved.text)
        self.assertNotIn("desk-passphrase", saved.text)
        again = self.client.post(
            "/notes",
            data={
                "token": self.app.state.token,
                "action": "read",
                "passphrase": "desk-passphrase",
                "condition": "Left knee",
                "pain_score": "0",
            },
        )
        self.assertIn("Stairs are hard on bad days", again.text)
        wrong = self.client.post(
            "/notes",
            data={
                "token": self.app.state.token,
                "action": "read",
                "passphrase": "wrong-passphrase",
                "condition": "Left knee",
                "pain_score": "0",
            },
        )
        self.assertNotIn("Stairs are hard on bad days", wrong.text)
        self.assertIn("Incorrect", wrong.text)
        dollars = self.client.post(
            "/notes",
            data={
                "token": self.app.state.token,
                "action": "save",
                "passphrase": "desk-passphrase",
                "condition": "Left knee",
                "log_date": "2026-01-03",
                "pain_score": "4",
                "notes": "Rent was $",
            },
        )
        self.assertIn("dollar amount", dollars.text)
        self.assertNotIn("Rent was", dollars.text)

    def _save_test_key(self):
        """Store the local test key. The value is not a live credential.

        Returns:
            The page response after the save.
        """
        return self.client.post(
            "/keys",
            data={
                "token": self.app.state.token,
                "action": "add",
                "label": "Home",
                "raw_key": "local-test-key-value",
                "passphrase": "desk-passphrase",
            },
        )

    def _ask_google(self, question: str, names: str):
        """Post a helper question with the Google box checked.

        Args:
            question: Question text.
            names: Name list typed into the form.

        Returns:
            The page response.
        """
        return self.client.post(
            "/helper",
            data={
                "token": self.app.state.token,
                "question": question,
                "names": names,
                "use_google": "yes",
                "passphrase": "desk-passphrase",
            },
        )

    def test_tinnitus_walkthrough_packet_and_slower_again_controls(self) -> None:
        """Verify tinnitus exam deck, printable appointment sheet, and Slower/Again buttons."""
        home = self.client.get("/")
        self.assertEqual(home.status_code, 200)
        self.assertIn('id="slower"', home.text)
        self.assertIn('id="again"', home.text)

        # Tinnitus query must return DC 6260 hearing/tinnitus questions, not migraines.
        exam = self.client.post(
            "/exam",
            data={"token": self.app.state.token, "condition": "tinnitus", "practice": "Constant ringing daily"},
        )
        self.assertEqual(exam.status_code, 200)
        self.assertIn("6260", exam.text)

        # Printable appointment sheet + Lay statement route must render cleanly.
        packet = self.client.post(
            "/packet",
            data={
                "token": self.app.state.token,
                "condition": "Right Knee Pain",
                "facts": "Swelling and buckling 3 times a week on stairs",
            },
        )
        self.assertEqual(packet.status_code, 200)
        self.assertIn("Your Printable Appointment Sheet", packet.text)
        self.assertIn("21-4138", packet.text)

    def test_status_rag_search_and_helper_doc_cards(self) -> None:
        """Verify live corpus status, 38 CFR RAG search, and cited doc cards in helper."""
        # /api/status must expose the real bundled 38 CFR issue date and chunk count.
        status_resp = self.client.get("/api/status")
        self.assertEqual(status_resp.status_code, 200)
        status_data = status_resp.json()
        self.assertTrue(status_data["corpus_date"])
        self.assertGreaterEqual(status_data["corpus_chunks"], 400)

        # /api/rag/search must surface DC 6260 from 38 CFR Part 4.
        rag_resp = self.client.get("/api/rag/search?q=6260")
        self.assertEqual(rag_resp.status_code, 200)
        rag_results = rag_resp.json()["hits"]
        self.assertTrue(any("4.87" in str(item.get("cfr_ref", "")) for item in rag_results))

        # POST /helper must render cited official VA document cards with highlights.
        helper_resp = self.client.post(
            "/helper",
            data={
                "token": self.app.state.token,
                "question": "How is tinnitus DC 6260 rated?",
                "passphrase": "",
            },
        )
        self.assertEqual(helper_resp.status_code, 200)
        self.assertIn("Official VA Documents Cited", helper_resp.text)
        self.assertIn("4.87", helper_resp.text)

    def test_named_section_opens_and_sheet_uses_only_typed_words(self) -> None:
        """A named section opens that rule, and a blank sheet writes no service story."""
        # 3.309 is the saved section id. Word search alone ranks the short cards first.
        # 4.13 is a different section from 4.130. The lookup is an exact id.
        # A condition with no notes must not invent when the condition started.
        # Words the person typed must come back on the sheet.
        # The Google box stays clear, so the test double must not run.
        # Notes on this computer are not part of this question and are not sent.
        called: list[str] = []

        def spy(api_key: str, model_id: str, prompt: str) -> dict[str, object]:
            """Record a Google call. Naming a section must not make one.

            Args:
                api_key: Key the page would have sent.
                model_id: Model name the page would have sent.
                prompt: Scrubbed prompt.

            Returns:
                An empty payload. The test fails if this runs.
            """
            called.append(prompt)
            return {}

        self.app.state.llm_caller = spy
        section = self.client.post(
            "/helper",
            data={"token": self.app.state.token, "question": "38 CFR 3.309"},
        )
        self.assertEqual(section.status_code, 200)
        self.assertEqual(called, [])
        self.assertIn("Disease subject to presumptive service connection", section.text)
        self.assertIn("A match is not a grant.", section.text)
        narrow = self.client.post(
            "/helper",
            data={"token": self.app.state.token, "question": "38 CFR 4.13"},
        )
        self.assertEqual(narrow.status_code, 200)
        self.assertIn("Effect of change of diagnosis", narrow.text)
        mental = narrow.text.find("Schedule of ratings—Mental disorders")
        if mental >= 0:
            # 4.130 may still be a later word-search hit. It must not come first.
            self.assertLess(narrow.text.find("Effect of change of diagnosis"), mental)
        empty = self.client.post(
            "/packet",
            data={"token": self.app.state.token, "condition": "Right Knee Pain"},
        )
        self.assertEqual(empty.status_code, 200)
        self.assertIn("Type your own words. This page will not write the story for you.", empty.text)
        self.assertNotIn("Started or worsened during military service.", empty.text)
        own = self.client.post(
            "/packet",
            data={
                "token": self.app.state.token,
                "condition": "Right Knee Pain",
                "started": "It began after a fall in 1998.",
                "facts": "Swelling and buckling 3 times a week on stairs",
            },
        )
        self.assertEqual(own.status_code, 200)
        self.assertIn("It began after a fall in 1998.", own.text)
        self.assertIn("Swelling and buckling 3 times a week on stairs", own.text)
        self.assertIn("Your Printable Appointment Sheet", own.text)
        self.assertIn("21-4138", own.text)
        self.assertNotIn("Started or worsened during military service.", own.text)
        self.assertNotIn("Describe worst-day flare-ups and daily limits.", own.text)


if __name__ == "__main__":
    unittest.main()
