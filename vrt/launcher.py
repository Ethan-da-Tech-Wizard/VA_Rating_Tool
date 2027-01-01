#!/usr/bin/env python3
"""
PROGRAM:       vrt/launcher.py - Standalone Desktop App Launcher for VA Rating Tool.
PROGRAMMER:    Magi 3 (antigravity)
LAST MODIFIED: 2026-12-31
PURPOSE:       Provides a true standalone Desktop App entrypoint (`python3 -m vrt.launcher`,
               `vrt`, or double-clicked `.app`/`.exe` bundle) for non-tech-savvy veterans:
                 1. Resolves bundled `resources/` & writable `PORTABLE_MODE.txt` paths cleanly
                    in both source checkouts and frozen PyInstaller bundles (`vrt.paths`).
                 2. Auto-initializes/updates `resources/vrt_knowledge.db` when writable
                    (or uses the pre-built bundled DB read-only inside `.app` / `Program Files`).
                 3. Starts Uvicorn bound strictly to `127.0.0.1` in a background thread.
                 4. Opens VRT in a **native OS desktop window** (`pywebview` WKWebView /
                    WebView2 / WebKitGTK), falling back to a chromeless standalone app
                    window (`Chrome/Edge/Brave --app=...`) before ever using a browser tab.
"""

from __future__ import annotations

import os
from pathlib import Path
import shutil
import socket
import subprocess
import sys
import threading
import time
from typing import List, Optional
import urllib.request
import webbrowser

from vrt.app import bind_host, create_app
from vrt.paths import app_exec_dir, is_frozen, is_writable_dir, resource_root
from vrt.updater import run_perpetual_update


# Default preferred loopback port for VRT.
DEFAULT_PORT = 8765


def find_free_loopback_port(preferred: int = DEFAULT_PORT) -> int:
    """Return `preferred` if available on 127.0.0.1, else an OS-assigned free port.

    Args:
        preferred: Preferred TCP port number (default: 8765).

    Returns:
        Available TCP port bound only to 127.0.0.1.
    """
    # Try preferred port first so bookmarks and state stay consistent across launches.
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        if sock.connect_ex(("127.0.0.1", preferred)) != 0:
            return preferred

    # Fall back to an ephemeral port assigned by the OS kernel.
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.bind(("127.0.0.1", 0))
        return int(sock.getsockname()[1])


def ensure_knowledge_corpus(app_root: Path) -> Path:
    """Ensure `resources/vrt_knowledge.db` is ready across writable and frozen bundles.

    Args:
        app_root: Root directory containing `resources/` (source checkout or `sys._MEIPASS`).

    Returns:
        Path to the ready `vrt_knowledge.db` file.
    """
    resources_dir = app_root / "resources"
    db_path = resources_dir / "vrt_knowledge.db"

    # Inside read-only `.app` / `Program Files` bundles, use the pre-built DB directly.
    if db_path.is_file() and (is_frozen() or not is_writable_dir(resources_dir)):
        return db_path

    # On writable checkouts/portable folders, sync static snapshots and updates/.
    resources_dir.mkdir(parents=True, exist_ok=True)
    run_perpetual_update(resources_dir, db_path, fetch_ecfr=False)
    return db_path


def format_startup_banner(url: str, app_root: Path) -> str:
    """Build a plain-English startup banner for veterans and caregivers.

    Args:
        url: Loopback URL where VRT is listening (`http://127.0.0.1:{port}`).
        app_root: Folder checked for `PORTABLE_MODE.txt`.

    Returns:
        Multi-line human-friendly console banner.
    """
    # Detect USB portable mode so veterans know where their private notes live.
    portable = (app_root / "PORTABLE_MODE.txt").is_file()
    storage_note = (
        "Portable USB mode: ON (your private notes save inside VRT_Data beside this app)"
        if portable
        else "Local storage mode: your private notes stay on this computer only"
    )
    # Return plain, reassuring instructions in short sentences.
    return (
        "\n============================================================\n"
        "  VA Rating Tool (VRT) Desktop App is starting!\n"
        f"  App address: {url}\n"
        f"  {storage_note}\n"
        "  Close the VRT app window when you are finished.\n"
        "============================================================\n"
    )


def find_app_browser_binary(platform_name: Optional[str] = None) -> Optional[str]:
    """Locate a Chromium/Edge/Chrome binary capable of `--app=<url>` window mode.

    Args:
        platform_name: Optional `sys.platform` override for unit testing.

    Returns:
        Executable path/name if found, else None.
    """
    plat = platform_name or sys.platform
    # Check standard macOS `.app` binaries first, then PATH-based Linux/Windows binaries.
    if plat == "darwin":
        candidates = [
            "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
            "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge",
            "/Applications/Brave Browser.app/Contents/MacOS/Brave Browser",
            "/Applications/Chromium.app/Contents/MacOS/Chromium",
        ]
        for candidate in candidates:
            if Path(candidate).is_file():
                return candidate
        return None

    # On Windows and Linux, probe PATH for Chromium-family browsers supporting `--app=`.
    names = (
        ["msedge.exe", "chrome.exe", "brave.exe"]
        if plat.startswith("win")
        else ["google-chrome", "chromium", "chromium-browser", "microsoft-edge", "brave-browser"]
    )
    for name in names:
        found = shutil.which(name)
        if found:
            return found
    return None


def build_app_window_command(browser_bin: str, url: str) -> List[str]:
    """Build Chromium `--app=` standalone desktop window command (no tabs/URL bar).

    Args:
        browser_bin: Path to Chrome, Edge, Brave, or Chromium executable.
        url: Loopback URL (`http://127.0.0.1:{port}`).

    Returns:
        Subprocess argv list.
    """
    return [browser_bin, f"--app={url}", "--window-size=1200,820"]


def _wait_until_ready(url: str, timeout_sec: float = 12.0) -> bool:
    """Poll `/api/status` until the local FastAPI backend responds with 200 OK."""
    deadline = time.monotonic() + timeout_sec
    status_url = f"{url}/api/status"
    while time.monotonic() < deadline:
        try:
            with urllib.request.urlopen(status_url, timeout=1.0) as resp:
                if resp.status == 200:
                    return True
        except Exception:
            time.sleep(0.15)
    return False


def _launch_desktop_window(url: str, server: object) -> None:
    """Open VRT as a real desktop window (`pywebview` -> `--app=` -> browser fallback)."""
    # Tier 1: Native OS WebView window (`pywebview`) unless explicitly disabled.
    if os.environ.get("VRT_NO_WEBVIEW") != "1":
        try:
            import webview  # type: ignore[import-not-found]

            webview.create_window(
                "VA Rating Tool",
                url,
                width=1200,
                height=820,
                min_size=(900, 650),
            )
            webview.start()
            setattr(server, "should_exit", True)
            return
        except Exception:
            pass

    # Tier 2: Chromeless standalone app window (`--app=...`) without tabs or URL bar.
    app_browser = find_app_browser_binary()
    if app_browser:
        proc = subprocess.Popen(build_app_window_command(app_browser, url))
        proc.wait()
        setattr(server, "should_exit", True)
        return

    # Tier 3: Last-resort default browser fallback if neither webview nor --app exists.
    webbrowser.open(url)
    try:
        while not getattr(server, "should_exit", False):
            time.sleep(0.5)
    except KeyboardInterrupt:
        setattr(server, "should_exit", True)


def main(open_browser: bool = True) -> None:
    """Start VRT on 127.0.0.1, prepare corpus, and launch the desktop app window.

    Args:
        open_browser: Whether to open the desktop window / browser (True by default).
    """
    import uvicorn  # type: ignore[import-not-found]

    # Resolve bundled resources (`sys._MEIPASS` or repo root) and writable app dir.
    res_root = resource_root()
    exec_root = app_exec_dir()
    ensure_knowledge_corpus(res_root)

    # Enforce loopback-only binding so VRT never exposes veteran data to the LAN.
    host = bind_host(os.environ.get("VRT_HOST", "127.0.0.1"))
    env_port = os.environ.get("VRT_PORT")
    port = int(env_port) if env_port else find_free_loopback_port(DEFAULT_PORT)
    url = f"http://{host}:{port}"

    # Print a clear plain-English banner when stdout is attached.
    print(format_startup_banner(url, exec_root), flush=True)

    # Start Uvicorn on a background thread so native pywebview can own the main thread.
    config = uvicorn.Config(create_app(), host=host, port=port, log_level="warning")
    server = uvicorn.Server(config)
    server_thread = threading.Thread(target=server.run, daemon=True)
    server_thread.start()

    if open_browser:
        _wait_until_ready(url)
        _launch_desktop_window(url, server)
        server_thread.join(timeout=3.0)
    else:
        try:
            server_thread.join()
        except KeyboardInterrupt:
            server.should_exit = True


# Allow running directly via `python3 -m vrt.launcher`.
if __name__ == "__main__":
    main()
