#!/usr/bin/env bash
# One-click Linux launcher for VA Rating Tool (VRT).
set -euo pipefail
cd "$(dirname "$0")"
if [ -x ".venv/bin/python" ]; then
  exec ".venv/bin/python" -m vrt.launcher
else
  exec python3 -m vrt.launcher
fi
