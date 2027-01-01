@echo off
REM One-click Windows launcher. Opens the app window, not a browser tab.
cd /d "%~dp0"
if exist "dist\VA Rating Tool\VA Rating Tool.exe" (
  start "" "dist\VA Rating Tool\VA Rating Tool.exe"
  exit /b 0
)
if exist ".venv\Scripts\python.exe" (
  ".venv\Scripts\python.exe" -m vrt.launcher
) else (
  python -m vrt.launcher
)
pause
