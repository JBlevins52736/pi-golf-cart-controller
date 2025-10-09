#!/bin/bash
# Linux/Mac Installation Script for Golf Cart Audio Controller
# Installs all required Python dependencies

echo "======================================================================"
echo "GOLF CART AUDIO CONTROLLER - DEPENDENCY INSTALLER (Linux/Mac)"
echo "======================================================================"
echo ""

echo "Checking Python version..."
python3 --version
if [ $? -ne 0 ]; then
    echo "ERROR: Python 3 not found! Install Python 3.8+"
    exit 1
fi
echo ""

echo "======================================================================"
echo "STEP 1: Installing CORE dependencies (REQUIRED)"
echo "======================================================================"
echo ""

echo "Installing pygame-ce (Community Edition)..."
pip3 install pygame-ce==2.5.2
if [ $? -ne 0 ]; then
    echo "WARNING: pygame-ce failed, trying standard pygame..."
    pip3 install pygame==2.5.2
fi

echo "Installing Flask and Flask-CORS..."
pip3 install Flask==3.0.0 Flask-CORS==4.0.0

echo "Installing other core dependencies..."
pip3 install "numpy>=1.26.0" python-dotenv==1.0.0

echo "Installing testing dependencies..."
pip3 install pytest==7.4.3 pytest-mock==3.11.1 pytest-cov==4.1.0

echo ""
echo "======================================================================"
echo "STEP 2: Installing OPTIONAL dependencies (for pitch shifting)"
echo "======================================================================"
echo ""

echo "Installing audio processing libraries (this may take a while)..."
pip3 install "librosa>=0.10.1" "soundfile>=0.12.1" "scipy>=1.11.0"

echo ""
echo "======================================================================"
echo "INSTALLATION COMPLETE!"
echo "======================================================================"
echo ""

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
echo "Running import test to verify installation..."
python3 "$SCRIPT_DIR/test_imports.py"

echo ""
echo "======================================================================"
echo "If all tests passed above, you're ready to run the application!"
echo ""
echo "To run the application:"
echo "  python3 src/main.py"
echo ""
echo "To run tests:"
echo "  python3 scripts/test_modules.py"
echo "======================================================================"
echo ""
