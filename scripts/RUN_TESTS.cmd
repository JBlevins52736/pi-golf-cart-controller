@echo off
REM Test runner - Double-click to run all tests!

set PYTHON=C:\Users\jasen\AppData\Local\Microsoft\WindowsApps\python3.13.exe
set DEV_MODE=True

echo ======================================================================
echo GOLF CART AUDIO CONTROLLER - TEST SUITE
echo ======================================================================
echo.

echo Running Test 1/4: Import Test
echo ----------------------------------------------------------------------
"%PYTHON%" "%~dp0test_imports.py"
if errorlevel 1 (
    echo.
    echo ERROR: Import test failed!
    echo Please run scripts\INSTALL_DEPENDENCIES.cmd first
    pause
    exit /b 1
)

echo.
echo.
echo Running Test 2/4: Module Test
echo ----------------------------------------------------------------------
"%PYTHON%" "%~dp0test_modules.py"

echo.
echo.
echo Running Test 3/4: New Features Test
echo ----------------------------------------------------------------------
"%PYTHON%" "%~dp0test_new_features.py"

echo.
echo.
echo Running Test 4/4: System Integration Test
echo ----------------------------------------------------------------------
"%PYTHON%" "%~dp0..\test_system.py"

echo.
echo ======================================================================
echo ALL TESTS COMPLETE!
echo ======================================================================
echo.

pause
