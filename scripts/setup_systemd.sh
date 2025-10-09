#!/bin/bash
#
# Setup systemd service for Golf Cart Audio Controller
# Configures auto-start on boot
#

set -e

# Colors
GREEN='\033[0;32m'
BLUE='\033[0;34m'
YELLOW='\033[1;33m'
NC='\033[0m'

echo ""
echo "======================================================================"
echo "  Golf Cart Audio Controller - Systemd Service Setup"
echo "======================================================================"
echo ""

# Get current user and directory
CURRENT_USER=$(whoami)
INSTALL_DIR=$(pwd)
PYTHON_PATH=$(which python3)

echo -e "${BLUE}[INFO]${NC} Current user: $CURRENT_USER"
echo -e "${BLUE}[INFO]${NC} Install directory: $INSTALL_DIR"
echo -e "${BLUE}[INFO]${NC} Python path: $PYTHON_PATH"
echo ""

# Create systemd service file
SERVICE_FILE="/etc/systemd/system/golfcart-audio.service"

echo -e "${BLUE}[INFO]${NC} Creating systemd service file..."

sudo tee $SERVICE_FILE > /dev/null <<EOF
[Unit]
Description=Golf Cart Audio Controller
After=network.target sound.target
Wants=network-online.target

[Service]
Type=simple
User=$CURRENT_USER
WorkingDirectory=$INSTALL_DIR
ExecStart=$PYTHON_PATH $INSTALL_DIR/src/main.py
Restart=always
RestartSec=10
StandardOutput=journal
StandardError=journal
Environment=PYTHONUNBUFFERED=1

# Ensure audio and GPIO access
SupplementaryGroups=audio gpio

[Install]
WantedBy=multi-user.target
EOF

echo -e "${GREEN}[SUCCESS]${NC} Service file created: $SERVICE_FILE"
echo ""

# Reload systemd
echo -e "${BLUE}[INFO]${NC} Reloading systemd daemon..."
sudo systemctl daemon-reload

# Enable service
echo -e "${BLUE}[INFO]${NC} Enabling service to start on boot..."
sudo systemctl enable golfcart-audio.service

echo ""
echo "======================================================================"
echo "  ✅ Systemd Service Configured!"
echo "======================================================================"
echo ""
echo "Service commands:"
echo ""
echo "  Start:   sudo systemctl start golfcart-audio.service"
echo "  Stop:    sudo systemctl stop golfcart-audio.service"
echo "  Restart: sudo systemctl restart golfcart-audio.service"
echo "  Status:  sudo systemctl status golfcart-audio.service"
echo "  Logs:    sudo journalctl -u golfcart-audio.service -f"
echo ""
echo "The service will now start automatically on boot!"
echo ""

read -p "Would you like to start the service now? (Y/n) " -n 1 -r
echo
if [[ ! $REPLY =~ ^[Nn]$ ]]; then
    echo -e "${BLUE}[INFO]${NC} Starting service..."
    sudo systemctl start golfcart-audio.service
    sleep 2
    echo ""
    sudo systemctl status golfcart-audio.service
fi

echo ""
echo -e "${GREEN}[SUCCESS]${NC} Setup complete!"
echo ""
