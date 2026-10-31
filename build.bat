@echo off
rem Drag your Zombie Lane 1.0.33 APK onto this file.
if "%~1"=="" (
  echo Drag your Zombie Lane 1.0.33 APK file onto this build file to start.
  pause
  exit /b 1
)
rem Prefer the "py" launcher that the python.org installer adds; fall back to "python".
where py >nul 2>nul
if %errorlevel%==0 (
  py "%~dp0build.py" "%~1"
) else (
  python "%~dp0build.py" "%~1"
)
pause
