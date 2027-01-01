#!/bin/bash
# One-click macOS launcher. Opens the app window, not a browser tab.
set -e
cd "$(dirname "$0")"
if [ -d "dist/VA Rating Tool.app" ]; then
  open "dist/VA Rating Tool.app"
  exit 0
fi
if [ -x ".venv/bin/python" ]; then
  exec ".venv/bin/python" -m vrt.launcher
else
  exec python3 -m vrt.launcher
fi
