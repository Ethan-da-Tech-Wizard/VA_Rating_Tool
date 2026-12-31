# ==============================================================================
# PROGRAM:       tests/test_custom_voice_packs.py - Human Voice Pack Tests
# PROGRAMMER:    Magi 4 (antigravity)
# LAST MODIFIED: 2026-12-31
# PURPOSE:       Verifies FR-14 human-recorded voice walkthrough packs:
#                - Saving and listing human-recorded .wav/.mp3 clips
#                - Resolving guide clips with clean fallback when missing
#                - Blocking path-traversal attempts ('../evil') and bad formats
# ==============================================================================
"""Unit Tests for Custom Human-Recorded Voice Walkthrough Packs (FR-14).

Ensures human-recorded audio overrides work safely with zero path traversal
and fall back cleanly when a specific guide clip is absent.
"""

from pathlib import Path
import tempfile
import unittest

from vrt.custom_voice_packs import (
    list_human_voice_packs,
    resolve_guide_audio,
    save_recorded_clip,
)


class TestCustomVoicePacks(unittest.TestCase):
    """Tests saving, listing, resolving, and sandboxing human voice packs."""

    def test_save_list_and_resolve_human_voice_pack(self) -> None:
        """Human-recorded clips must save, list, and resolve cleanly by slug."""
        with tempfile.TemporaryDirectory() as tmp:
            data_dir = Path(tmp) / "VRT_Data"
            # Save two human-recorded clips under pack 'ethan'
            p1 = save_recorded_clip(data_dir, "ethan", "check-my-percents", b"RIFFfakewav", ".wav")
            p2 = save_recorded_clip(data_dir, "ethan", "ask-a-question", b"ID3fakemp3", ".mp3")
            self.assertTrue(p1.is_file() and p2.is_file())

            # List packs and verify counts and slugs
            packs = list_human_voice_packs(data_dir)
            self.assertEqual(len(packs), 1)
            self.assertEqual(packs[0].pack_id, "ethan")
            self.assertEqual(packs[0].clip_count, 2)

            # Resolve present slug and confirm missing slug returns None (fallback)
            self.assertEqual(resolve_guide_audio(data_dir, "ethan", "check-my-percents"), p1.resolve())
            self.assertIsNone(resolve_guide_audio(data_dir, "ethan", "missing-guide"))

    def test_blocks_path_traversal_and_invalid_formats(self) -> None:
        """Path traversal and unsupported extensions must fail closed."""
        with tempfile.TemporaryDirectory() as tmp:
            data_dir = Path(tmp) / "VRT_Data"
            # Reject traversal in pack_id and guide_slug
            with self.assertRaises(ValueError):
                save_recorded_clip(data_dir, "../escape", "check-my-percents", b"RIFF", ".wav")
            with self.assertRaises(ValueError):
                save_recorded_clip(data_dir, "ethan", "../../etc/passwd", b"RIFF", ".wav")
            # Reject unsupported extensions and empty audio
            with self.assertRaises(ValueError):
                save_recorded_clip(data_dir, "ethan", "check-my-percents", b"#!/bin/sh", ".sh")
            with self.assertRaises(ValueError):
                save_recorded_clip(data_dir, "ethan", "check-my-percents", b"", ".wav")
            # Resolution also fails closed on traversal
            self.assertIsNone(resolve_guide_audio(data_dir, "../escape", "check-my-percents"))


if __name__ == "__main__":
    unittest.main()
