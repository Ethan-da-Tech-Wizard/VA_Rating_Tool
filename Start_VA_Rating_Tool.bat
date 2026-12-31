@echo off
REM One-click Windows launcher for VA Rating Tool (VRT).
cd /d "%~dp0"
if exist ".venv\Scripts\python.exe" (
  ".venv\Scripts\python.exe" -m vrt.launcher
) else (
  python -m vrt.launcher
)
pause
