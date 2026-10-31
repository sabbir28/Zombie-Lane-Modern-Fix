@echo off
rem Put your Zombie Lane 1.0.33 APK in this folder, then double-click this file.
rem Prefer the "py" launcher that the python.org installer adds; fall back to "python".
where py >nul 2>nul
if %errorlevel%==0 (
  py "%~dp0build.py" %*
) else (
  where python >nul 2>nul
  if errorlevel 1 (
    echo Python isn't installed. Install it from https://www.python.org/downloads/
    echo and tick "Add python.exe to PATH" in the installer, then run build again.
  ) else (
    python "%~dp0build.py" %*
  )
)
pause
