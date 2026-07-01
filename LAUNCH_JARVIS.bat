@echo off
title JARVIS Launcher
cd /d "%~dp0"

echo.
echo  Starting JARVIS...
echo.

:: Use python (not pythonw) so errors are visible if something goes wrong
python launch_jarvis.py

if %errorlevel% neq 0 (
    echo.
    echo  Something went wrong. See error above.
    pause
)
