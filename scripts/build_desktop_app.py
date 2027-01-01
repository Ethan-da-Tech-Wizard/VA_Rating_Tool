#!/usr/bin/env python3
"""
PROGRAM:       scripts/build_desktop_app.py - Cross-OS Standalone Desktop App Builder.
PROGRAMMER:    Magi 3 (antigravity)
LAST MODIFIED: 2026-12-31
PURPOSE:       Packages VA Rating Tool (`VRT`) into a standalone double-clickable
               desktop application with zero Python/Terminal requirement for veterans:
                 1. Refreshes `resources/vrt_knowledge.db` before bundling.
                 2. Invokes PyInstaller (`--windowed --onedir`) bundling `vrt/`,
                    the full 423-chunk `resources/vrt_knowledge.db`, JSON snapshots,
                    `resources/updates/`, `docs/10_PLAIN_ANSWERS_AND_SPOKEN_GUIDES.md`,
                    and `LICENSE` (GPL-3.0-or-later).
                 3. Produces macOS `VA Rating Tool.app`, Windows `VA Rating Tool.exe`
                    folder, or Linux `VA-Rating-Tool` folder under `dist/`.
"""

from __future__ import annotations

import os
from pathlib import Path
import subprocess
import sys
from typing import List


# Ensure repository root is importable when invoked as `python scripts/build_desktop_app.py`.
REPO_ROOT = Path(__file__).resolve().parent.parent


def build_pyinstaller_args(repo_root: Path, platform_name: str | None = None) -> List[str]:
    """Construct cross-platform PyInstaller arguments for building standalone VRT.

    Args:
        repo_root: Root directory of `VA_Rating_Tool`.
        platform_name: Target platform (`sys.platform` override for unit testing).

    Returns:
        Argument list suitable for `[sys.executable, "-m", "PyInstaller", ...]`.
    """
    plat = platform_name or sys.platform
    sep = ";" if plat.startswith("win") else ":"
    launcher_path = repo_root / "vrt" / "launcher.py"

    # Bundle all offline VA corpus assets, update snapshots, spoken guides, and GPL license.
    data_specs = [
        (repo_root / "resources" / "vrt_knowledge.db", "resources"),
        (repo_root / "resources" / "official_sources.json", "resources"),
        (repo_root / "resources" / "pact_act_presumptives.json", "resources"),
        (repo_root / "resources" / "m21_1_excerpts.json", "resources"),
        (repo_root / "resources" / "section_4_85_hearing_tables.json", "resources"),
        (repo_root / "resources" / "update_sources.json", "resources"),
        (repo_root / "resources" / "updates", "resources/updates"),
        (repo_root / "docs" / "10_PLAIN_ANSWERS_AND_SPOKEN_GUIDES.md", "docs"),
        (repo_root / "LICENSE", "."),
    ]

    args: List[str] = [
        "--noconfirm",
        "--clean",
        "--onedir",
        "--windowed",
        "--name",
        "VA Rating Tool",
        "--collect-all",
        "pypdfium2",
        "--collect-all",
        "webview",
        "--hidden-import",
        "uvicorn.logging",
        "--hidden-import",
        "uvicorn.loops.auto",
        "--hidden-import",
        "uvicorn.protocols.http.auto",
        "--hidden-import",
        "uvicorn.lifespan.on",
        "--hidden-import",
        "sqlite3",
    ]

    # macOS bundle identifier so Gatekeeper/Dock treat VRT as a proper `.app`.
    if plat == "darwin":
        args.extend(["--osx-bundle-identifier", "org.vrt.varatingtool"])

    # Append `--add-data` for every asset that exists on disk.
    for src, dest in data_specs:
        if src.exists():
            args.extend(["--add-data", f"{src}{sep}{dest}"])

    args.append(str(launcher_path))
    return args


def main() -> int:
    """Refresh the bundled VA corpus and build the standalone desktop app."""
    if str(REPO_ROOT) not in sys.path:
        sys.path.insert(0, str(REPO_ROOT))

    # Ensure pre-built SQLite FTS5 corpus includes all static & update chunks.
    from vrt.launcher import ensure_knowledge_corpus

    ensure_knowledge_corpus(REPO_ROOT)

    # Invoke PyInstaller inside the active Python environment.
    cmd = [sys.executable, "-m", "PyInstaller", *build_pyinstaller_args(REPO_ROOT)]
    env = dict(os.environ)
    env["PYTHONPATH"] = str(REPO_ROOT)
    result = subprocess.run(cmd, cwd=str(REPO_ROOT), env=env)
    return int(result.returncode)


# Allow running directly via `python3 scripts/build_desktop_app.py`.
if __name__ == "__main__":
    raise SystemExit(main())
