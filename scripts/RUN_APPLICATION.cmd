@echo off
REM Quick launcher - Double-click to run the application!

set PYTHON=C:\Users\jasen\AppData\Local\Microsoft\WindowsApps\python3.13.exe

REM Set development mode (uses mock GPIO)
set DEV_MODE=True

echo ======================================================================
echo GOLF CART AUDIO CONTROLLER
echo ======================================================================
echo.
echo Starting application in DEVELOPMENT MODE (mock GPIO)...
echo.

REM Change to project root directory (parent of scripts/)
cd /d "%~dp0.."
"%PYTHON%" src\main.py

echo.
echo Application stopped.
pause
