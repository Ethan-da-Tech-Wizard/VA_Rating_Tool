#!/usr/bin/env python3
"""
PROGRAM:       vrt/paths.py - Frozen-Bundle & Portable Path Resolution for VRT.
PROGRAMMER:    Magi 3 (antigravity)
LAST MODIFIED: 2026-12-31
PURPOSE:       Resolves read-only bundled assets (`resources/`, `docs/`) and writable
               user/portable directories (`VRT_Data/`, `PORTABLE_MODE.txt`) uniformly
               across both source checkouts and standalone frozen desktop bundles
               (PyInstaller `.app` on macOS, `.exe` on Windows, binary on Linux).
"""

from __future__ import annotations

import os
from pathlib import Path
import sys


def is_frozen() -> bool:
    """Return True when running inside a PyInstaller or similar frozen app bundle."""
    return bool(getattr(sys, "frozen", False))


def resource_root() -> Path:
    """Return the root directory containing bundled `resources/` and `docs/` assets.

    Returns:
        `sys._MEIPASS` inside a frozen bundle, else the repository root directory.
    """
    # PyInstaller unpacks/maps bundled data files under `sys._MEIPASS`.
    meipass = getattr(sys, "_MEIPASS", None)
    if meipass:
        return Path(meipass).resolve()
    return Path(__file__).resolve().parent.parent


def app_exec_dir() -> Path:
    """Return the writable folder beside the app executable (for `PORTABLE_MODE.txt`).

    Returns:
        Parent folder of the `.app` on macOS, executable parent on Windows/Linux,
        or the repository root when running from source.
    """
    if not is_frozen():
        return Path(__file__).resolve().parent.parent

    # On macOS `.app/Contents/MacOS/VA Rating Tool`, step above `.app` bundle.
    exe_dir = Path(sys.executable).resolve().parent
    if sys.platform == "darwin" and exe_dir.name == "MacOS" and exe_dir.parent.name == "Contents":
        return exe_dir.parent.parent.parent
    return exe_dir


def is_writable_dir(path: Path) -> bool:
    """Return True if `path` exists (or can be created) and accepts file writes.

    Args:
        path: Target directory path.

    Returns:
        True when writable, False on read-only `.app` / `Program Files` bundles.
    """
    # Probe directory writability with an OS access check without mutating disk.
    try:
        if path.exists():
            return os.access(path, os.W_OK)
        return os.access(path.parent, os.W_OK)
    except OSError:
        return False
