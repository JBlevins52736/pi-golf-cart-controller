@echo off
REM Fix pygame installation - Replace standard pygame with pygame-ce

echo ======================================================================
echo PYGAME-CE FIX SCRIPT
echo ======================================================================
echo.
echo This will uninstall standard pygame and install pygame-ce instead.
echo.

REM Use the Python from Windows Store
set PYTHON=C:\Users\jasen\AppData\Local\Microsoft\WindowsApps\python3.13.exe

if not exist "%PYTHON%" (
    echo ERROR: Python not found at %PYTHON%
    echo Please ensure Python is installed
    pause
    exit /b 1
)

echo Using Python: %PYTHON%
"%PYTHON%" --version
echo.

echo ======================================================================
echo STEP 1: Uninstalling standard pygame
echo ======================================================================
"%PYTHON%" -m pip uninstall pygame -y

echo.
echo ======================================================================
echo STEP 2: Installing pygame-ce
echo ======================================================================
"%PYTHON%" -m pip install pygame-ce==2.5.2

echo.
echo ======================================================================
echo VERIFICATION
echo ======================================================================
echo Checking installed pygame version...
"%PYTHON%" -c "import pygame; print(f'pygame version: {pygame.version.ver}'); print(f'SDL version: {pygame.version.SDL}')"

echo.
echo ======================================================================
echo DONE!
echo ======================================================================
echo.
pause
