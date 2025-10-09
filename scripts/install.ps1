# PowerShell Installation Script
# Run this with: powershell -ExecutionPolicy Bypass -File install.ps1

Write-Host "======================================================================"
Write-Host "GOLF CART AUDIO CONTROLLER - INSTALLING DEPENDENCIES"
Write-Host "======================================================================"
Write-Host ""

# Find Python
$python = "C:/Users/jasen/AppData/Local/Microsoft/WindowsApps/python3.13.exe"

if (!(Test-Path $python)) {
    Write-Host "ERROR: Python not found at $python"
    Write-Host "Trying to find python..."
    $python = (Get-Command python -ErrorAction SilentlyContinue).Source
    if (!$python) {
        Write-Host "ERROR: Python not found! Please install Python 3.8+"
        exit 1
    }
}

Write-Host "Using Python: $python"
& $python --version
Write-Host ""

Write-Host "======================================================================"
Write-Host "STEP 1: Upgrading pip"
Write-Host "======================================================================"
& $python -m pip install --upgrade pip
Write-Host ""

Write-Host "======================================================================"
Write-Host "STEP 2: Installing CORE dependencies (REQUIRED)"
Write-Host "======================================================================"
Write-Host ""

Write-Host "Installing pygame-ce (Community Edition)..."
& $python -m pip install pygame-ce==2.5.2
if ($LASTEXITCODE -ne 0) {
    Write-Host "WARNING: pygame-ce failed, trying pygame..."
    & $python -m pip install pygame==2.5.2
}

Write-Host ""
Write-Host "Installing Flask and Flask-CORS..."
& $python -m pip install Flask==3.0.0 Flask-CORS==4.0.0 Werkzeug==3.0.1

Write-Host ""
Write-Host "Installing numpy and other core dependencies..."
& $python -m pip install "numpy>=1.26.0" python-dotenv==1.0.0

Write-Host ""
Write-Host "Installing testing dependencies..."
& $python -m pip install pytest==7.4.3 pytest-mock==3.11.1 pytest-cov==4.1.0

Write-Host ""
Write-Host "======================================================================"
Write-Host "STEP 3: Installing OPTIONAL dependencies (for pitch shifting)"
Write-Host "======================================================================"
Write-Host ""

Write-Host "Installing audio processing libraries..."
Write-Host "(This may take 5-10 minutes depending on your internet speed)"
& $python -m pip install "librosa>=0.10.1" "soundfile>=0.12.1" "scipy>=1.11.0"

Write-Host ""
Write-Host "======================================================================"
Write-Host "INSTALLATION COMPLETE!"
Write-Host "======================================================================"
Write-Host ""

$scriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
Write-Host "Verifying installation..."
& $python "$scriptDir/test_imports.py"

Write-Host ""
Write-Host "======================================================================"
Write-Host "READY TO USE!"
Write-Host "======================================================================"
Write-Host ""
Write-Host "To run the application:"
Write-Host "  & '$python' src/main.py"
Write-Host ""
Write-Host "To run tests:"
Write-Host "  & '$python' scripts/test_modules.py"
Write-Host ""
Write-Host "======================================================================"
Write-Host ""

Read-Host "Press Enter to exit"
