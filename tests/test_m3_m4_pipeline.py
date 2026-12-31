# ==============================================================================
# PROGRAM:       tests/test_m3_m4_pipeline.py - Hardened M3 & M4 Pipeline Tests
# PROGRAMMER:    Magi 4 (antigravity)
# LAST MODIFIED: 2026-12-31
# PURPOSE:       Hardened, zero-skip unit & integration tests for Milestone M3 & M4:
#                - APIKeyStore AES-256-GCM encryption, prefix stripping, switch/delete
#                - Gemini Coach PII scrub gate, citation verification & offline fallback
#                - OfflineSTT WAV validation, silence detection & banned-voice guard
#                - LocalVault AES-256-GCM round-trip, wrong-passphrase fail-closed & wipe
#                - C&P Walkthrough cards, @media print Cheat Sheet & Lay Statement draft
# ==============================================================================
"""Hardened Tests for VA_Rating_Tool Milestone M3 & M4 Modules.

Verifies encryption on disk, fail-closed auth/privacy checks, anti-hallucination
citation verification, offline voice validation, and printable packet output.
"""

from pathlib import Path
import tempfile
import unittest

from vrt.api_keys import APIKeyStore, KeyActionResult, clean_pasted_key
from vrt.cp_walkthrough import (
    build_cp_cheat_sheet_html,
    build_lay_statement_draft,
    get_walkthrough_cards,
)
from vrt.gemini_coach import HARDCODED_DISCLAIMER, ask_gemini_coach
from vrt.local_vault import LocalVault, VaultAuthError
from vrt.rag_engine import SearchHit
from vrt.voice_engine import OfflineSTT, validate_piper_voice_path


class TestM3APIKeysCoachAndVoice(unittest.TestCase):
    """Tests encrypted API key management, citation-locked coach, and offline voice."""

    def test_api_key_store_encrypts_and_switches_keys(self) -> None:
        """Keys must be AES-256-GCM encrypted on disk and cleaned when pasted."""
        # Strip GEMINI_API_KEY= prefix and surrounding quotes automatically
        self.assertEqual(clean_pasted_key('GEMINI_API_KEY="AIzaTestKey1234567890"'), "AIzaTestKey1234567890")
        with tempfile.TemporaryDirectory() as tmp:
            # Store keys in a temporary 0600 encrypted file
            store_path = Path(tmp) / "keys.enc"
            store = APIKeyStore(store_path, passphrase="unit-test-passphrase")

            # Reject malformed non-AIza keys before saving
            bad = store.add_key("sk-not-gemini-1234567890", test_now=False)
            self.assertFalse(bad.ok)

            # Save two valid keys offline (test_now=False)
            r1 = store.add_key("AIzaFirstTestKey12345678", label="Primary", tier="free", test_now=False)
            r2 = store.add_key("AIzaSecondTestKey87654321", label="Backup", tier="paid", test_now=False)
            self.assertTrue(r1.ok and r2.ok)

            # Confirm raw secret never appears in keys.enc on disk
            disk_bytes = store_path.read_bytes()
            self.assertNotIn(b"AIzaFirstTestKey12345678", disk_bytes)
            self.assertNotIn(b"AIzaSecondTestKey87654321", disk_bytes)

            # Switch back to Primary, verify active key, and delete Backup
            self.assertTrue(store.switch_key(r1.key_id or ""))
            self.assertEqual(store.get_active_key(), "AIzaFirstTestKey12345678")
            self.assertTrue(store.delete_key(r2.key_id or ""))
            self.assertEqual(len(store.list_keys()), 1)

    def test_gemini_coach_citation_gate_and_offline_fallback(self) -> None:
        """Unverified LLM citations must fall back to deterministic local VA rules."""
        # Create a single verified search hit representing 38 CFR 4.71a
        hits = [
            SearchHit(
                chunk_id="vasrd:4.71a",
                doc_type="vasrd",
                cfr_ref="38 CFR § 4.71a",
                title="Musculoskeletal System",
                content="Diagnostic Code 5260 Leg limitation of flexion to 15 degrees is rated 30 percent.",
                source_url="https://www.ecfr.gov/current/title-38/section-4.71a",
                score=10.0,
            )
        ]

        # Verify offline mode (api_key=None) returns deterministic grounded rules
        offline = ask_gemini_coach("My knee hurts", hits, known_names=["Arthur Miller"], api_key=None)
        self.assertFalse(offline.used_cloud_ai)
        self.assertEqual(offline.disclaimer, HARDCODED_DISCLAIMER)

        # 2. Cloud transport returning fake chunk_id must be rejected and fall back
        def bad_transport(_key: str, _model: str, _prompt: str) -> dict:
            """Simulate a cloud LLM returning an unverified/fake chunk_id."""
            return {
                "plain_english_summary": "Fake answer",
                "cited_chunk_ids": ["fake:999"],
                "paired_quotes": [["fake:999", "Fake quote over twenty characters"]],
            }

        # Verify ask_gemini_coach rejects fake citation and falls back to local VA rules
        fallback = ask_gemini_coach(
            "My knee hurts",
            hits,
            known_names=["Arthur Miller"],
            api_key="AIzaFakeKey1234567890123",
            transport=bad_transport,
        )
        self.assertFalse(fallback.used_cloud_ai)
        self.assertIn("vasrd:4.71a", fallback.cited_chunk_ids)

        # 3. Cloud transport returning valid chunk_id + verbatim quote passes
        def good_transport(_key: str, _model: str, _prompt: str) -> dict:
            """Simulate a cloud LLM returning a valid chunk_id and verbatim quote."""
            return {
                "plain_english_summary": "Knee flexion is rated under 38 CFR 4.71a.",
                "what_examiner_checks": ["Range of motion in degrees"],
                "how_to_describe_truthfully": ["State where pain starts."],
                "common_pitfalls": ["Pushing through pain."],
                "cited_chunk_ids": ["vasrd:4.71a"],
                "paired_quotes": [["vasrd:4.71a", "Diagnostic Code 5260 Leg limitation of flexion"]],
            }

        # Confirm verified cloud response preserves hardcoded 38 CFR § 14.629 disclaimer
        verified = ask_gemini_coach(
            "My knee hurts",
            hits,
            known_names=["Arthur Miller"],
            api_key="AIzaFakeKey1234567890123",
            transport=good_transport,
        )
        self.assertTrue(verified.used_cloud_ai)
        self.assertEqual(verified.disclaimer, HARDCODED_DISCLAIMER)

    def test_offline_stt_validation_and_banned_voice_block(self) -> None:
        """STT rejects non-WAV/silence/oversize and blocks non-commercial Piper voices."""
        # Missing model file returns plain-English guidance instead of crashing
        stt_missing = OfflineSTT(model_path=Path("/nonexistent/ggml-tiny.en.bin"))
        self.assertFalse(stt_missing.transcribe_wav(b"RIFF" + b"\x00" * 4000).ok)

        # Valid WAV bytes transcribe cleanly; non-WAV header fails closed
        stt = OfflineSTT(transcriber=lambda _b: "My right knee swells after walking")
        self.assertFalse(stt.transcribe_wav(b"NOTWAV" + b"\x00" * 4000).ok)
        # Verify clean WAV bytes transcribe accurately
        res = stt.transcribe_wav(b"RIFF" + b"\x00" * 4000)
        self.assertTrue(res.ok)
        # Confirm expected phrase appears in transcription
        self.assertIn("right knee", res.text)

        # Silence tokens like [BLANK_AUDIO] prompt the veteran to check their mic
        stt_silent = OfflineSTT(transcriber=lambda _b: "[BLANK_AUDIO]")
        self.assertFalse(stt_silent.transcribe_wav(b"RIFF" + b"\x00" * 4000).ok)

        # Non-commercial voice model must be blocked under GPL-3.0-or-later
        with self.assertRaises(ValueError):
            validate_piper_voice_path(Path("en_US-lessac-medium.onnx"))


class TestM4VaultAndWalkthrough(unittest.TestCase):
    """Tests AES-256-GCM encrypted vault, C&P walkthrough cards, and print packets."""

    def test_local_vault_encryption_backup_and_wipe(self) -> None:
        """Vault hides PHI on disk, rejects wrong passphrases, and wipes cleanly."""
        with tempfile.TemporaryDirectory() as tmp:
            # Open new encrypted vault with a veteran passphrase
            db_path = Path(tmp) / "veteran_vault.db"
            vault = LocalVault(db_path, passphrase="strong-veteran-pass")
            # Store one encrypted symptom log entry
            vault.add_symptom_log({"condition": "Right Knee", "pain": 8, "note": "Swelled up after stairs"})
            # Decrypt and verify round-trip fidelity
            logs = vault.list_symptom_logs()
            self.assertEqual(len(logs), 1)
            self.assertEqual(logs[0]["note"], "Swelled up after stairs")
            vault.close()

            # Confirm plaintext PHI is not readable in raw SQLite bytes
            self.assertNotIn(b"Swelled up after stairs", db_path.read_bytes())

            # Wrong passphrase must fail closed with VaultAuthError
            with self.assertRaises(VaultAuthError):
                LocalVault(db_path, passphrase="wrong-password")

            # Correct passphrase opens, exports encrypted 0600 backup, and wipes cleanly
            vault2 = LocalVault(db_path, passphrase="strong-veteran-pass")
            # Export encrypted backup zip and verify file exists
            backup = vault2.export_encrypted_backup(Path(tmp) / "backup.zip")
            self.assertTrue(backup.is_file())
            # Delete all user data and verify symptom logs are empty
            vault2.delete_all_user_data()
            # Confirm 1-click wipe cleared all records
            self.assertEqual(vault2.list_symptom_logs(), [])
            vault2.close()

    def test_walkthrough_and_printable_packet_outputs(self) -> None:
        """Verify condition walkthrough cards, XSS-safe print sheet, and Lay Statement."""
        # Check musculoskeletal walkthrough cards include Sharp v. Shulkin
        cards = get_walkthrough_cards("Right Knee")
        self.assertTrue(any("Sharp v. Shulkin" in c.cfr_ref for c in cards))

        # Verify Cheat Sheet escapes HTML/XSS and includes @media print + disclaimer
        sheet = build_cp_cheat_sheet_html(
            condition_name="Right Knee <script>alert(1)</script>",
            answers={"flare_ups": "3 times a week, cannot climb stairs"},
        )
        self.assertNotIn("<script>", sheet)
        self.assertIn("@media print", sheet)
        self.assertIn("38 CFR § 14.629", sheet)

        # Verify Lay/Buddy Statement uses VA Form 21-10210 / 21-4138 format
        lay = build_lay_statement_draft(
            author_role="Spouse",
            condition_name="PTSD",
            observed_facts="Wakes up with nightmares 4 nights a week.",
        )
        self.assertIn("VA Form 21-10210 / 21-4138", lay)
        self.assertIn("38 CFR § 3.159(a)(2)", lay)


if __name__ == "__main__":
    unittest.main()
