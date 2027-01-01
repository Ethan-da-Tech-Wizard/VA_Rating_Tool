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

from vrt.launcher import (
    build_app_window_command,
    ensure_knowledge_corpus,
    find_app_browser_binary,
    find_free_loopback_port,
    format_startup_banner,
)
from vrt.paths import app_exec_dir, is_frozen, resource_root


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

    def test_format_startup_banner_detects_portable_mode(self) -> None:
        """Verify plain-English startup banner detects PORTABLE_MODE.txt cleanly."""
        # Test both standard local mode and USB PORTABLE_MODE.txt detection.
        with tempfile.TemporaryDirectory() as tmp:
            app_root = Path(tmp)
            # Without PORTABLE_MODE.txt, banner reports local computer storage.
            local_banner = format_startup_banner("http://127.0.0.1:8765", app_root)
            self.assertIn("http://127.0.0.1:8765", local_banner)
            self.assertIn("Local storage mode", local_banner)

            # With PORTABLE_MODE.txt, banner confirms VRT_Data USB mode.
            (app_root / "PORTABLE_MODE.txt").write_text("portable\n", encoding="utf-8")
            usb_banner = format_startup_banner("http://127.0.0.1:8765", app_root)
            self.assertIn("Portable USB mode: ON", usb_banner)

    def test_desktop_app_window_command_and_frozen_paths(self) -> None:
        """Verify chromeless --app= command, PyInstaller args, and path helpers."""
        # Chromeless app command uses --app= without opening a regular browser tab.
        cmd = build_app_window_command("/Applications/Google Chrome.app", "http://127.0.0.1:8765")
        self.assertEqual(
            cmd,
            ["/Applications/Google Chrome.app", "--app=http://127.0.0.1:8765", "--window-size=1200,820"],
        )
        # Path helpers report source checkout cleanly when not frozen.
        self.assertFalse(is_frozen())
        self.assertTrue((resource_root() / "resources" / "vrt_knowledge.db").is_file())
        self.assertTrue(app_exec_dir().is_dir())

        # Cross-OS PyInstaller build args bundle vrt_knowledge.db and --windowed mode.
        from scripts.build_desktop_app import build_pyinstaller_args

        win_args = build_pyinstaller_args(resource_root(), platform_name="win32")
        self.assertIn("--windowed", win_args)
        self.assertIn("--onedir", win_args)
        self.assertTrue(any("vrt_knowledge.db;resources" in a for a in win_args))


# Allow running tests directly via `python3 tests/test_vrt_launcher.py`.
if __name__ == "__main__":
    unittest.main()
