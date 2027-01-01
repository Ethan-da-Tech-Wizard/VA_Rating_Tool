#!/usr/bin/env bash
# One-click Linux launcher. Opens the app window, not a browser tab.
set -euo pipefail
cd "$(dirname "$0")"
if [ -x "dist/VA Rating Tool/VA Rating Tool" ]; then
  exec "dist/VA Rating Tool/VA Rating Tool"
fi
if [ -x ".venv/bin/python" ]; then
  exec ".venv/bin/python" -m vrt.launcher
else
  exec python3 -m vrt.launcher
fi
