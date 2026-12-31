#!/usr/bin/env python3
"""
PROGRAM:       vrt/launcher.py - Zero-Friction One-Click Launcher for VA Rating Tool.
PROGRAMMER:    Magi 3 (antigravity)
LAST MODIFIED: 2026-12-31
PURPOSE:       Provides a single-click startup entrypoint (`python3 -m vrt.launcher` or `vrt`)
               tailored for non-tech-savvy senior veterans:
                 1. Auto-initializes/updates `resources/vrt_knowledge.db` from bundled
                    static snapshots and `resources/updates/` if needed.
                 2. Selects a free loopback-only (`127.0.0.1`) port (preferring 8765).
                 3. Starts Uvicorn in a background thread, waits for `/api/status` 200 OK,
                    and opens the veteran's default browser automatically.
"""

from __future__ import annotations

import os
from pathlib import Path
import socket
import threading
import time
import urllib.request
import webbrowser

from vrt.app import bind_host, create_app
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
    # Try preferred port first so bookmarks stay consistent across launches.
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        if sock.connect_ex(("127.0.0.1", preferred)) != 0:
            return preferred

    # Fall back to an ephemeral port assigned by the OS kernel.
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.bind(("127.0.0.1", 0))
        return int(sock.getsockname()[1])


def ensure_knowledge_corpus(app_root: Path) -> Path:
    """Ensure `resources/vrt_knowledge.db` exists and includes any `resources/updates/` files.

    Args:
        app_root: Root directory of VA_Rating_Tool.

    Returns:
        Path to the ready `vrt_knowledge.db` file.
    """
    # Resolve resources directory and run incremental offline snapshot sync.
    resources_dir = app_root / "resources"
    resources_dir.mkdir(parents=True, exist_ok=True)
    db_path = resources_dir / "vrt_knowledge.db"
    run_perpetual_update(resources_dir, db_path, fetch_ecfr=False)
    return db_path


def _wait_and_open_browser(url: str, timeout_sec: float = 10.0) -> None:
    """Poll `/api/status` until ready, then open the default web browser once.

    Args:
        url: Base loopback URL (`http://127.0.0.1:{port}`).
        timeout_sec: Maximum seconds to wait for Uvicorn startup.
    """
    # Poll loopback health endpoint until server accepts connections.
    deadline = time.monotonic() + timeout_sec
    status_url = f"{url}/api/status"
    while time.monotonic() < deadline:
        try:
            with urllib.request.urlopen(status_url, timeout=1.0) as resp:
                if resp.status == 200:
                    webbrowser.open(url)
                    return
        except Exception:
            time.sleep(0.2)


def main(open_browser: bool = True) -> None:
    """Start VRT on 127.0.0.1, ensure local RAG corpus is ready, and open browser.

    Args:
        open_browser: Whether to auto-open the default browser (True in normal launches).
    """
    import uvicorn  # type: ignore[import-not-found]

    # Resolve app root and ensure knowledge corpus is up to date before serving.
    app_root = Path(__file__).resolve().parent.parent
    ensure_knowledge_corpus(app_root)

    # Enforce loopback-only binding so VRT never exposes veteran data to the LAN.
    host = bind_host(os.environ.get("VRT_HOST", "127.0.0.1"))
    env_port = os.environ.get("VRT_PORT")
    port = int(env_port) if env_port else find_free_loopback_port(DEFAULT_PORT)
    url = f"http://{host}:{port}"

    # Launch browser opener on a daemon thread so it triggers right after server binds.
    if open_browser:
        threading.Thread(
            target=_wait_and_open_browser,
            args=(url,),
            daemon=True,
        ).start()

    # Run FastAPI application synchronously on the chosen loopback port.
    uvicorn.run(create_app(), host=host, port=port)


# Allow running directly via `python3 -m vrt.launcher`.
if __name__ == "__main__":
    main()
