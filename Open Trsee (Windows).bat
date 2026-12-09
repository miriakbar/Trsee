@echo off
title Trsee
cd /d "%~dp0"
py -3 --version >nul 2>&1 && (py -3 serve.py & goto end)
python --version >nul 2>&1 && (python serve.py & goto end)
echo.
echo   Python 3 is needed to open Trsee, and it isn't installed on this computer.
echo.
echo   1. Download it from https://www.python.org/downloads/
echo   2. Run the installer. Tick "Add python.exe to PATH" on the first screen.
echo   3. Double-click "Open Trsee (Windows)" again.
echo.
:end
pause
