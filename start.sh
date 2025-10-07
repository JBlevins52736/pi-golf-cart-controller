#!/bin/bash
# Golf Cart Audio Controller Startup Script

# Navigate to script directory
cd "$(dirname "$0")"

# Activate virtual environment if it exists
if [ -d "venv" ]; then
    source venv/bin/activate
fi

# Set environment variables
export PYTHONPATH="${PYTHONPATH}:$(pwd)/src"

# Check if running on Raspberry Pi
if [ -f "/proc/cpuinfo" ] && grep -q "Raspberry Pi" /proc/cpuinfo; then
    echo "Detected Raspberry Pi - using hardware GPIO"
    export DEV_MODE=False
else
    echo "Not on Raspberry Pi - using mock GPIO"
    export DEV_MODE=True
fi

# Create required directories
mkdir -p audio/{music,sfx,ambient,voice}
mkdir -p logs
mkdir -p data

# Start the application
echo "Starting Golf Cart Audio Controller..."
python3 src/main.py

# Exit code
exit $?
