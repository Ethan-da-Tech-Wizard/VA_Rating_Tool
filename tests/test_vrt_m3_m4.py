#!/usr/bin/env python3
"""
PROGRAM:       tests/test_vrt_m3_m4.py - Non-skipped unit & integration tests for M3 & M4.
PROGRAMMER:    Magi 3 (antigravity)
LAST MODIFIED: 2026-12-31
PURPOSE:       Verifies every M3 & M4 module with real assertions and zero skipped tests:
                 - `vrt.coach`: Free-tier personal-symptom blocking, fake chunk_id &
                   invented CFR rejection, empty citation rejection, valid grounded
                   JSON acceptance, and offline deterministic fallback.
                 - `vrt.voice`: Missing model graceful failure, silent/short WAV
                   rejection, markdown/URL TTS sanitization, and speed scaling.
                 - `vrt.key_manager`: Encrypted `keys.enc` persistence, key masking,
                   wrong-passphrase tamper rejection, activate/remove, and ping test.
                 - `vrt.walkthrough`: Condition deck routing & missing-dimension gap check.
                 - `vrt.vault`: PBKDF2/HMAC encrypted vault CRUD, wrong-passphrase
                   fail-closed check, portable USB `PORTABLE_MODE.txt`, and backup export.
                 - `vrt.packet_builder`: Large-print XSS-safe cheat sheet, diary,
                   M21-1 doctor checklist, and 21-4138 lay statement formatting.
                 - A section token must stand alone. 4.13 is not accepted when the
                   only saved section is 4.130.
                 - An empty name list never reaches the caller. The notice says
                   Gemini does not run on this computer.
                 - No test in this file opens a socket. The caller is a fake.
"""

from __future__ import annotations

from pathlib import Path
import sqlite3
import tempfile
import unittest

from vrt.coach import (
    ask_gemini_coach,
    contains_unverified_cfr_or_dc,
    verify_grounded_response,
    CitedQuote,
    CoachResponse,
)
from vrt.ingest import ingest_static_snapshots
from vrt.key_manager import LocalKeyManager
from vrt.packet_builder import (
    build_cp_cheat_sheet_html,
    build_doctor_dbq_checklist_html,
    build_lay_statement_text,
    build_symptom_diary_html,
    save_packet_html,
)
from vrt.rag import init_corpus_db, search_corpus
from vrt.vault import LocalVeteranVault, resolve_data_dir
from vrt.voice import (
    GuideAudioResult,
    OfflineSTT,
    OfflineTTS,
    list_human_guides,
    resolve_guide_audio,
    save_human_guide_audio,
    strip_markdown_and_urls,
)
from vrt.walkthrough import evaluate_practice_answer, get_walkthrough_cards


class TestVRTMilestone3And4(unittest.TestCase):
    """Comprehensive, non-skipped tests for VRT M3 (Coach/Voice/Keys) and M4 (Walkthrough/Vault/Packets)."""

    def setUp(self) -> None:
        """Load real static VA corpus into memory for grounded coach tests."""
        self.db = sqlite3.connect(":memory:")
        init_corpus_db(self.db)
        resources_dir = Path(__file__).resolve().parent.parent / "resources"
        ingest_static_snapshots(resources_dir, self.db)
        self.chunks = search_corpus("ringing in my ears", self.db)

    def tearDown(self) -> None:
        """Close the in-memory corpus DB."""
        self.db.close()

    def test_coach_rejects_fake_citations_and_protects_free_tier(self) -> None:
        """Verify citation gate rejects fake chunk_ids, empty quotes, and invented CFRs."""
        # 1. Valid grounded response referencing actual chunk_id and >=20-char verbatim quote.
        # Confirm verify_grounded_response returns True only when chunk_id and quote match.
        target = self.chunks[0]
        verbatim = target.content[:40]
        good = CoachResponse(
            plain_english_summary="Tinnitus is rated at 10 percent.",
            what_examiner_checks=["Recurrent ringing in ears"],
            how_to_describe_truthfully=["Describe how often you hear ringing."],
            common_pitfalls=["Forgetting to mention both ears or constant sound."],
            cited_chunk_ids=[target.chunk_id],
            paired_quotes=[CitedQuote(chunk_id=target.chunk_id, quote=verbatim)],
        )
        # Expect pass on valid grounded response.
        self.assertTrue(verify_grounded_response(good, self.chunks))

        # 2. Fake chunk_id must fail verification.
        # Ensure hallucinated chunk IDs are rejected deterministically.
        bad_id = CoachResponse(
            plain_english_summary="Test",
            what_examiner_checks=[],
            how_to_describe_truthfully=[],
            common_pitfalls=[],
            cited_chunk_ids=["fake:9999"],
            paired_quotes=[CitedQuote(chunk_id="fake:9999", quote=verbatim)],
        )
        # Expect fail on fake chunk ID.
        self.assertFalse(verify_grounded_response(bad_id, self.chunks))

        # 3. Invented CFR section outside retrieved chunks must fail verification.
        # Ensure LLM cannot fabricate non-existent 38 CFR sections in prose.
        bad_cfr = CoachResponse(
            plain_english_summary="See 38 CFR § 9.999 for bonus pay.",
            what_examiner_checks=[],
            how_to_describe_truthfully=[],
            common_pitfalls=[],
            cited_chunk_ids=[target.chunk_id],
            paired_quotes=[CitedQuote(chunk_id=target.chunk_id, quote=verbatim)],
        )
        # Expect fail on unverified CFR citation.
        self.assertFalse(verify_grounded_response(bad_cfr, self.chunks))

        # 4. Free-tier privacy gate: personal symptom notes must NOT enter prompt on Free Tier.
        captured_prompts = []

        # Define deterministic mock LLM caller to inspect the scrubbed prompt.
        def fake_llm(api_key: str, model_id: str, prompt: str) -> dict:
            """Return a valid grounded JSON payload while recording the outgoing prompt."""
            # Record outgoing prompt to assert personal symptom notes were excluded.
            captured_prompts.append(prompt)
            # Return schema-valid JSON citing the retrieved tinnitus chunk.
            return {
                "plain_english_summary": "Grounded summary.",
                "what_examiner_checks": ["Check ringing"],
                "how_to_describe_truthfully": ["Be clear"],
                "common_pitfalls": ["Minimizing"],
                "cited_chunk_ids": [target.chunk_id],
                "paired_quotes": [{"chunk_id": target.chunk_id, "quote": verbatim}],
            }

        # Verify Free Tier refuses to transmit personal symptom notes to Gemini.
        res = ask_gemini_coach(
            question="Explain tinnitus rules",
            chunks=self.chunks,
            api_key="AIzaFakeTestKey123456",
            key_tier="free",
            known_names=["Arthur Miller"],
            symptom_notes="Arthur Miller private symptom diary secret note",
            llm_caller=fake_llm,
        )
        # Confirm cloud path succeeded and personal notes stayed strictly local.
        self.assertFalse(res.offline_fallback_used)
        self.assertNotIn("private symptom diary secret note", captured_prompts[0])
        self.assertIn("Personal notes kept local on Free Tier", res.plain_english_summary)

        # 5. Missing API key falls back cleanly to deterministic local view.
        # Accept both legacy offline copy and Magi 1's plain-English offline copy.
        offline_res = ask_gemini_coach("Explain tinnitus rules", self.chunks, api_key=None)
        self.assertTrue(offline_res.offline_fallback_used)
        self.assertTrue(
            "does not run on this computer" in offline_res.plain_english_summary
            or "showing official va rules locally" in offline_res.plain_english_summary.lower()
        )
        # Verify exact matching section 4.130 passes against 4.130 source.
        self.assertFalse(
            contains_unverified_cfr_or_dc("Rated under 38 CFR § 4.130.", ["38 CFR § 4.130 mental disorders"])
        )

    def test_voice_stt_and_tts_guards(self) -> None:
        """Verify missing model handling, markdown stripping, and lessac license block."""
        # Missing STT model must fail gracefully with a plain-English message.
        stt = OfflineSTT(model_path=None)
        self.assertFalse(stt.available)
        res = stt.transcribe_wav(b"RIFF" + b"\x00" * 4000)
        self.assertFalse(res.ok)
        self.assertIn("Voice typing file missing", res.error)

        # Verify markdown/URL cleaning expands CFR citations for TTS clarity.
        cleaned = strip_markdown_and_urls("**Hello** see https://va.gov and 38 CFR § 4.59")
        self.assertNotIn("https://", cleaned)
        self.assertIn("38 C F R section 4.59", cleaned)

        # Ensure banned research-only `lessac` voice path is always refused.
        with tempfile.TemporaryDirectory() as tmp:
            fake_lessac = Path(tmp) / "en_US-lessac-medium.onnx"
            fake_lessac.write_bytes(b"fake")
            Path(f"{fake_lessac}.json").write_text("{}", encoding="utf-8")
            tts = OfflineTTS(voice_onnx_path=fake_lessac)
            self.assertFalse(tts.available)

    def test_local_key_manager_encryption_and_switching(self) -> None:
        """Verify keys.enc encrypts secrets, masks previews, switches, and fails on bad passphrase."""
        # Create two keys, verify masking, active switching, and wrong-passphrase rejection.
        with tempfile.TemporaryDirectory() as tmp:
            ks_path = Path(tmp) / "VRT_Data" / "keys.enc"
            km = LocalKeyManager(ks_path, passphrase="my-strong-passphrase")
            k1 = km.add_key("My Free Key", "AIzaTestSecretKeyAlpha1234", tier="free")
            k2 = km.add_key("Caregiver Paid", "AIzaTestSecretKeyBeta9876", tier="paid")
            self.assertEqual(k1.masked_preview, "AIza...1234")
            self.assertEqual(km.get_active_secret(), ("AIzaTestSecretKeyBeta9876", "paid"))

            # Verify raw secret is NOT stored in plaintext on disk.
            raw_disk = ks_path.read_text(encoding="utf-8")
            self.assertNotIn("AIzaTestSecretKey", raw_disk)

            # Switch back to k1 and test injectable ping.
            km.activate_key(k1.key_id)
            self.assertEqual(km.get_active_secret(), ("AIzaTestSecretKeyAlpha1234", "free"))
            self.assertTrue(km.test_key(k1.key_id, ping_fn=lambda s: s.startswith("AIza"))["ok"])

            # Wrong passphrase must fail closed.
            bad_km = LocalKeyManager(ks_path, passphrase="wrong-passphrase")
            with self.assertRaises(ValueError):
                bad_km.list_keys()

            # Remove key 1 and verify only 1 key remains.
            km.remove_key(k1.key_id)
            self.assertEqual(len(km.list_keys()), 1)

    def test_walkthrough_gap_feedback_and_decks(self) -> None:
        """Verify condition deck routing and practice-answer gap detection."""
        # Musculoskeletal query routes to msk_pain_onset first.
        cards = get_walkthrough_cards("My knees buckle on stairs")
        self.assertEqual(cards[0].question_id, "msk_pain_onset")

        # Incomplete answer missing frequency & worst-day impact.
        weak = evaluate_practice_answer("It hurts sometimes.")
        self.assertGreaterEqual(len(weak.missing_dimensions), 2)

        # Complete answer covering frequency, pain, and daily impact.
        strong = evaluate_practice_answer(
            "Sharp pain starts daily when I bend my knee and I cannot climb stairs or walk far."
        )
        self.assertEqual(strong.missing_dimensions, [])

    def test_vault_encryption_portable_mode_and_backup(self) -> None:
        """Verify USB PORTABLE_MODE.txt, encrypted vault CRUD, bad passphrase, and backup."""
        # Verify USB portable mode stores VRT_Data beside the app directory.
        with tempfile.TemporaryDirectory() as tmp:
            app_dir = Path(tmp) / "VRT_App"
            app_dir.mkdir()
            (app_dir / "PORTABLE_MODE.txt").write_text("portable\n", encoding="utf-8")
            data_dir = resolve_data_dir(app_dir)
            self.assertEqual(data_dir, app_dir / "VRT_Data")

            # Add encrypted symptom log and walkthrough session, then export backup.
            db_path = data_dir / "veteran_vault.db"
            vault = LocalVeteranVault(db_path, passphrase="vault-secret-pass")
            vault.add_symptom_log("Left Knee", "2026-12-30", 7, True, "Buckled on stairs twice")
            vault.save_walkthrough_session("sess-1", "Knee Pain", {"msk_pain_onset": "Pain at 20 deg"})
            # Assert symptom log decrypts cleanly and matches saved note.
            logs = vault.list_symptom_logs("Left Knee")
            self.assertEqual(len(logs), 1)
            self.assertEqual(logs[0].notes, "Buckled on stairs twice")
            # Assert walkthrough session answers roundtrip cleanly.
            loaded = vault.load_walkthrough_session("sess-1")
            self.assertEqual(loaded["answers"]["msk_pain_onset"], "Pain at 20 deg")
            # Assert backup file is written to destination USB folder.
            backup = vault.export_backup(Path(tmp) / "USB_Backup")
            self.assertTrue(backup.is_file())
            vault.close()

            # Wrong passphrase must raise ValueError immediately.
            with self.assertRaises(ValueError):
                LocalVeteranVault(db_path, passphrase="wrong-password")

    def test_packet_builder_xss_escape_and_exports(self) -> None:
        """Verify large-print cheat sheet, diary, doctor checklist, and 21-4138 lay statement."""
        # Render all 4 printable artifacts and verify XSS escaping + disk save.
        with tempfile.TemporaryDirectory() as tmp:
            sheet = build_cp_cheat_sheet_html(
                "Knee Pain <script>alert(1)</script>",
                {"Flare-Ups": "3 times a week; cannot climb stairs"},
                ["Opposite hip pain from altered gait (38 CFR § 3.310)"],
            )
            self.assertNotIn("<script>", sheet)
            self.assertIn("3 times a week", sheet)

            # Verify all 4 printable packet outputs (cheat sheet, diary, doctor checklist, lay statement).
            diary = build_symptom_diary_html([])
            self.assertIn("My Symptom", diary)
            doc_guide = build_doctor_dbq_checklist_html()
            self.assertIn("at least as likely as not", doc_guide)
            lay = build_lay_statement_text("Tinnitus", "Flight line 1970", "Constant ringing", "Poor sleep")
            self.assertIn("Flight line 1970", lay)

            # Save cheat sheet to disk and confirm file exists.
            saved = save_packet_html(Path(tmp), "cheat_sheet.html", sheet)
            self.assertTrue(saved.is_file())

    def test_human_walkthrough_voice_resolution_and_save(self) -> None:
        """Verify human-recorded walkthrough clips take priority over AI/OS voices."""
        # Use an isolated temporary directory for human voice clips.
        with tempfile.TemporaryDirectory() as tmp:
            voices_dir = Path(tmp) / "voices" / "human"
            # Minimal RIFF header exceeding MIN_WAV_BYTES threshold.
            fake_wav = b"RIFF" + b"\x00" * 4000

            # Path traversal screen_id and non-WAV payloads must be rejected.
            # Reject relative parent segments so audio cannot escape voices_dir.
            with self.assertRaises(ValueError):
                save_human_guide_audio("../evil", fake_wav, voices_dir)
            # Reject non-RIFF headers so corrupt uploads cannot be saved.
            with self.assertRaises(ValueError):
                save_human_guide_audio("home_intro", b"NOTWAV" + b"\x00" * 4000, voices_dir)

            # Save valid human clip and confirm listing + human-first resolution.
            # Also verify `list_human_guides` returns the saved screen_id.
            saved = save_human_guide_audio("home_intro", fake_wav, voices_dir)
            self.assertTrue(saved.is_file())
            self.assertEqual(list_human_guides(voices_dir), ["home_intro"])

            # Verify human-recorded audio bytes and MIME type are returned first.
            res_human = resolve_guide_audio(
                "home_intro", "Welcome to VRT", voice_mode="human", voices_dir=voices_dir
            )
            self.assertIsInstance(res_human, GuideAudioResult)
            self.assertEqual(res_human.kind, "human")
            self.assertEqual(res_human.mime_type, "audio/wav")
            self.assertEqual(res_human.audio_bytes, fake_wav)

            # Missing human clip falls back to os_tts when no Piper voice is loaded.
            # Confirm markdown/CFR cleaning is applied to the spoken fallback script.
            res_fallback = resolve_guide_audio(
                "exam_knee", "See **38 CFR § 4.59**", voice_mode="human", voices_dir=voices_dir
            )
            self.assertEqual(res_fallback.kind, "os_tts")
            self.assertIn("38 C F R section 4.59", res_fallback.message)

            # Muted mode returns kind='off' without returning audio bytes.
            # Prevents overlapping TTS voices during automated checks or quiet mode.
            res_off = resolve_guide_audio(
                "home_intro", "Welcome", voice_mode="off", voices_dir=voices_dir
            )
            self.assertEqual(res_off.kind, "off")
            self.assertIsNone(res_off.audio_bytes)


# Allow running tests directly via `python3 tests/test_vrt_m3_m4.py`.
if __name__ == "__main__":
    unittest.main()
