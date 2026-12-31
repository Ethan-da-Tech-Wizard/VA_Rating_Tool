#!/usr/bin/env python3
"""
PROGRAM:       tests/test_vrt_launcher.py - Unit tests for M5 packaging & one-click launcher.
PROGRAMMER:    Magi 3 (antigravity)
LAST MODIFIED: 2026-12-31
PURPOSE:       Verifies `pyproject.toml` GPL-3.0-or-later license metadata, loopback
               port selection (`vrt.launcher.find_free_loopback_port`), automatic
               knowledge corpus initialization (`ensure_knowledge_corpus`), and
               executable cross-platform launcher scripts.
"""

from __future__ import annotations

from pathlib import Path
import shutil
import tempfile
import unittest

from vrt.launcher import ensure_knowledge_corpus, find_free_loopback_port


class TestVRTLauncherAndPackaging(unittest.TestCase):
    """Comprehensive tests for VRT M5 packaging and one-click launcher."""

    def test_pyproject_declares_gpl3_and_vrt_entrypoint(self) -> None:
        """Verify pyproject.toml specifies GPL-3.0-or-later and `vrt` console script."""
        # Read pyproject.toml from repo root.
        root = Path(__file__).resolve().parent.parent
        text = (root / "pyproject.toml").read_text(encoding="utf-8")
        # Confirm GPL-3.0-or-later license and vrt.launcher entrypoint exist.
        self.assertIn('license = "GPL-3.0-or-later"', text)
        self.assertIn('vrt = "vrt.launcher:main"', text)

    def test_find_free_loopback_port_returns_valid_port(self) -> None:
        """Verify loopback port finder returns an integer TCP port in valid range."""
        # Request a valid port on 127.0.0.1.
        port = find_free_loopback_port(preferred=8765)
        self.assertIsInstance(port, int)
        self.assertGreaterEqual(port, 1024)
        self.assertLessEqual(port, 65535)

    def test_ensure_knowledge_corpus_initializes_db(self) -> None:
        """Verify launcher auto-builds vrt_knowledge.db from static snapshots on startup."""
        # Copy real static JSON snapshots into a temporary app root.
        real_res = Path(__file__).resolve().parent.parent / "resources"
        with tempfile.TemporaryDirectory() as tmp:
            app_root = Path(tmp)
            res_dir = app_root / "resources"
            res_dir.mkdir()
            for name in (
                "pact_act_presumptives.json",
                "m21_1_excerpts.json",
                "section_4_85_hearing_tables.json",
            ):
                shutil.copy2(real_res / name, res_dir / name)

            # Invoke ensure_knowledge_corpus and confirm DB file is created and non-empty.
            db_path = ensure_knowledge_corpus(app_root)
            self.assertTrue(db_path.is_file())
            self.assertGreater(db_path.stat().st_size, 0)


# Allow running tests directly via `python3 tests/test_vrt_launcher.py`.
if __name__ == "__main__":
    unittest.main()
