@echo off
REM Quick installer - Just double-click this file!

echo ======================================================================
echo GOLF CART AUDIO CONTROLLER - DEPENDENCY INSTALLER
echo ======================================================================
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
echo UPGRADING PIP
echo ======================================================================
"%PYTHON%" -m pip install --upgrade pip
echo.

echo ======================================================================
echo INSTALLING CORE DEPENDENCIES (Required)
echo ======================================================================
echo.

echo [1/8] Installing pygame-ce...
"%PYTHON%" -m pip install pygame-ce==2.5.2
if errorlevel 1 (
    echo WARNING: pygame-ce failed, trying pygame...
    "%PYTHON%" -m pip install pygame==2.5.2
)

echo.
echo [2/8] Installing Flask...
"%PYTHON%" -m pip install Flask==3.0.0

echo.
echo [3/8] Installing Flask-CORS...
"%PYTHON%" -m pip install Flask-CORS==4.0.0

echo.
echo [4/8] Installing Werkzeug...
"%PYTHON%" -m pip install Werkzeug==3.0.1

echo.
echo [5/8] Installing numpy...
"%PYTHON%" -m pip install "numpy>=1.26.0"

echo.
echo [6/8] Installing python-dotenv...
"%PYTHON%" -m pip install python-dotenv==1.0.0

echo.
echo [7/8] Installing pytest suite...
"%PYTHON%" -m pip install pytest==7.4.3 pytest-mock==3.11.1 pytest-cov==4.1.0

echo.
echo ======================================================================
echo INSTALLING OPTIONAL DEPENDENCIES (for pitch shifting)
echo ======================================================================
echo This may take several minutes...
echo.

echo [8/8] Installing librosa, soundfile, scipy...
"%PYTHON%" -m pip install "librosa>=0.10.1" "soundfile>=0.12.1" "scipy>=1.11.0"

echo.
echo ======================================================================
echo INSTALLATION COMPLETE!
echo ======================================================================
echo.

echo Running verification test...
"%PYTHON%" "%~dp0test_imports.py"

echo.
echo ======================================================================
echo ALL DONE!
echo ======================================================================
echo.
echo Your Golf Cart Audio Controller is ready to use!
echo.
echo To start the application, run:
echo   "%PYTHON%" src\main.py
echo.
echo Or just double-click: scripts\RUN_APPLICATION.cmd
echo.
echo ======================================================================
echo.

pause
