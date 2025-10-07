#!/bin/bash
###############################################################################
# Golf Cart Audio Controller - Setup Wrapper Script
#
# This script detects the platform and calls the appropriate installer.
###############################################################################

set -e

# Color codes
BLUE='\033[0;34m'
GREEN='\033[0;32m'
NC='\033[0m'

echo ""
echo -e "${BLUE}========================================${NC}"
echo -e "${BLUE}Golf Cart Audio Controller Setup${NC}"
echo -e "${BLUE}========================================${NC}"
echo ""

# Detect platform
if [ -f "/proc/cpuinfo" ]; then
    if grep -q "Raspberry Pi" /proc/cpuinfo || grep -q "BCM" /proc/cpuinfo; then
        echo -e "${GREEN}✅ Detected Raspberry Pi${NC}"
        echo ""
        echo "Running Raspberry Pi installation script..."
        echo ""

        # Run Pi-specific installer
        if [ -f "scripts/install_pi2.sh" ]; then
            bash scripts/install_pi2.sh
        else
            echo "❌ Error: scripts/install_pi2.sh not found"
            exit 1
        fi
    else
        echo "⚠️  Not a Raspberry Pi - installing for development mode"
        echo ""

        # Install for development (no GPIO, no audio hardware)
        echo "Installing Python dependencies..."
        pip3 install pygame Flask Flask-CORS numpy

        # Create directories
        mkdir -p audio/{music,sfx,ambient,voice}
        mkdir -p logs
        mkdir -p data

        # Make scripts executable
        chmod +x start.sh 2>/dev/null || true

        echo ""
        echo "✅ Development setup complete!"
        echo ""
        echo "Run with: DEV_MODE=True python src/main.py"
    fi
else
    echo "⚠️  Cannot detect platform - assuming development environment"
    echo ""

    # Basic setup for development
    pip3 install pygame Flask Flask-CORS numpy
    mkdir -p audio/{music,sfx,ambient,voice}
    mkdir -p logs
    mkdir -p data

    echo ""
    echo "✅ Development setup complete!"
fi

exit 0
