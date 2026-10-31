@echo off
rem Drag your Zombie Lane 1.0.33 APK onto this file.
if "%~1"=="" (
  echo Drag your Zombie Lane 1.0.33 APK onto build.bat to build.
  pause
  exit /b 1
)
python "%~dp0build.py" "%~1"
if errorlevel 1 py "%~dp0build.py" "%~1"
pause
