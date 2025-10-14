#!/bin/bash
###############################################################################
# Golf Cart Audio Controller - Raspberry Pi Installation Script
#
# This script installs and configures the Golf Cart Audio Controller on
# Raspberry Pi hardware with all required dependencies and system configuration.
#
# Usage: ./install_pi2.sh
###############################################################################

set -e  # Exit immediately on error
set -u  # Exit on undefined variable

# Color codes for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Installation settings
INSTALL_DIR="$HOME/pi-golf-cart-controller"
USER_NAME="${USER:-pi}"

###############################################################################
# Helper Functions
###############################################################################

print_header() {
    echo ""
    echo -e "${BLUE}========================================${NC}"
    echo -e "${BLUE}$1${NC}"
    echo -e "${BLUE}========================================${NC}"
    echo ""
}

print_step() {
    echo -e "${GREEN}[$1] $2${NC}"
}

print_info() {
    echo -e "${BLUE}ℹ $1${NC}"
}

print_success() {
    echo -e "${GREEN}✅ $1${NC}"
}

print_warning() {
    echo -e "${YELLOW}⚠️  $1${NC}"
}

print_error() {
    echo -e "${RED}❌ $1${NC}"
}

check_error() {
    if [ $? -ne 0 ]; then
        print_error "$1"
        exit 1
    fi
}

###############################################################################
# Platform Detection
###############################################################################

detect_platform() {
    print_step "1/8" "Detecting platform..."

    if [ ! -f "/proc/cpuinfo" ]; then
        print_error "Cannot detect platform - /proc/cpuinfo not found"
        print_error "This script is designed for Raspberry Pi only"
        exit 1
    fi

    if grep -q "Raspberry Pi" /proc/cpuinfo; then
        PI_MODEL=$(grep "Model" /proc/cpuinfo | cut -d: -f2 | xargs)
        print_success "Detected: $PI_MODEL"

        # Detect Pi 5 specifically (uses RP1 GPIO chip)
        if echo "$PI_MODEL" | grep -qi "Raspberry Pi 5"; then
            IS_PI5=true
            print_warning "Pi 5 detected - will use lgpio instead of RPi.GPIO"
        else
            IS_PI5=false
        fi
    elif grep -q "BCM" /proc/cpuinfo; then
        print_success "Detected: Raspberry Pi (BCM processor)"
        IS_PI5=false
    else
        print_error "This does not appear to be a Raspberry Pi"
        print_error "This script is designed for Raspberry Pi only"
        exit 1
    fi

    # Check if running as root
    if [ "$EUID" -eq 0 ]; then
        print_error "Please do not run this script as root"
        print_error "The script will request sudo when needed"
        exit 1
    fi

    print_info "Platform detection complete"
}

###############################################################################
# System Update
###############################################################################

update_system() {
    print_step "2/8" "Updating system packages..."

    print_info "Running apt update..."
    sudo apt update
    check_error "Failed to update package lists"

    print_info "Running apt upgrade (this may take several minutes)..."
    sudo apt upgrade -y
    check_error "Failed to upgrade packages"

    print_success "System packages updated"
}

###############################################################################
# Install System Packages
###############################################################################

install_packages() {
    print_step "3/8" "Installing system packages..."

    # List of required packages
    PACKAGES=(
        # Python and Flask
        "python3-pip"
        "python3-flask"
        "python3-flask-cors"

        # Pygame
        "python3-pygame"

        # Development tools
        "git"
        "curl"
        "wget"

        # Audio system
        "pulseaudio"
        "alsa-utils"

        # Additional dependencies for pygame/audio
        "python3-dev"
        "libasound2-dev"
        "portaudio19-dev"
        "libsdl2-dev"
        "libsdl2-mixer-2.0-0"
    )

    print_info "Installing ${#PACKAGES[@]} packages..."

    # Install all packages
    sudo apt install -y "${PACKAGES[@]}"
    check_error "Failed to install system packages"

    print_success "System packages installed"
}

###############################################################################
# Install Python Packages
###############################################################################

install_python_packages() {
    print_step "4/8" "Installing Python packages..."

    # Check if requirements.txt exists
    if [ -f "$INSTALL_DIR/requirements.txt" ]; then
        print_info "Installing from requirements.txt..."

        # Upgrade pip first
        pip3 install --upgrade pip
        check_error "Failed to upgrade pip"

        # Install requirements
        pip3 install -r "$INSTALL_DIR/requirements.txt"
        check_error "Failed to install Python packages"

        print_success "Python packages installed from requirements.txt"
    else
        print_warning "requirements.txt not found, installing core packages manually..."

        # Install core packages (without GPIO library)
        pip3 install pygame Flask Flask-CORS numpy
        check_error "Failed to install core Python packages"

        print_success "Core Python packages installed"
    fi

    # Install GPIO library based on Pi model
    if [ "$IS_PI5" = true ]; then
        print_info "Installing lgpio for Pi 5..."
        sudo apt-get install -y python3-lgpio python3-rpi-lgpio
        check_error "Failed to install lgpio"
        print_success "lgpio installed for Pi 5"
    else
        print_info "Installing RPi.GPIO for Pi 3/4..."
        pip3 install RPi.GPIO
        check_error "Failed to install RPi.GPIO"
        print_success "RPi.GPIO installed"
    fi
}

###############################################################################
# Create Directories
###############################################################################

create_directories() {
    print_step "5/8" "Creating directories..."

    # Audio directories
    print_info "Creating audio directories..."
    mkdir -p "$INSTALL_DIR/audio/music"
    mkdir -p "$INSTALL_DIR/audio/sfx"
    mkdir -p "$INSTALL_DIR/audio/ambient"
    mkdir -p "$INSTALL_DIR/audio/voice"

    # System directories
    print_info "Creating system directories..."
    mkdir -p "$INSTALL_DIR/logs"
    mkdir -p "$INSTALL_DIR/data"

    # Create .gitkeep files to preserve directory structure
    touch "$INSTALL_DIR/audio/music/.gitkeep"
    touch "$INSTALL_DIR/audio/sfx/.gitkeep"
    touch "$INSTALL_DIR/audio/ambient/.gitkeep"
    touch "$INSTALL_DIR/audio/voice/.gitkeep"

    # Set appropriate permissions
    chmod 755 "$INSTALL_DIR/audio"
    chmod 755 "$INSTALL_DIR/logs"
    chmod 755 "$INSTALL_DIR/data"

    print_success "Directories created"
    print_info "  - $INSTALL_DIR/audio/{music,sfx,ambient,voice}"
    print_info "  - $INSTALL_DIR/{logs,data}"
}

###############################################################################
# System Configuration
###############################################################################

configure_system() {
    print_step "6/8" "Configuring system..."

    # Configure ALSA for USB sound card
    print_info "Configuring ALSA..."

    # Backup existing ALSA config if it exists
    if [ -f "/etc/asound.conf" ]; then
        print_info "Backing up existing /etc/asound.conf..."
        sudo cp /etc/asound.conf "/etc/asound.conf.backup.$(date +%Y%m%d_%H%M%S)"
        print_success "Backup created"
    fi

    # Create ALSA config for USB sound card (Card 1)
    print_info "Creating ALSA configuration for USB 5.1 sound card..."

    sudo tee /etc/asound.conf > /dev/null << 'EOF'
# ALSA configuration for USB 5.1 Sound Card (Card 1)
# Golf Cart Audio Controller

# Set USB card as default
pcm.!default {
    type hw
    card 1
}

ctl.!default {
    type hw
    card 1
}

# 5.1 surround setup
pcm.surround51 {
    type hw
    card 1
    device 0
    channels 6
}

# Dmix for software mixing
pcm.dmixer {
    type dmix
    ipc_key 1024
    slave {
        pcm "hw:1,0"
        rate 48000
        channels 6
    }
}
EOF

    check_error "Failed to create ALSA configuration"
    print_success "ALSA configured for USB 5.1 sound card"

    # Configure user ALSA config
    print_info "Creating user ALSA configuration..."

    cat > "$HOME/.asoundrc" << 'EOF'
# User ALSA configuration
# Golf Cart Audio Controller

pcm.!default {
    type hw
    card 1
}

ctl.!default {
    type hw
    card 1
}
EOF

    print_success "User ALSA configuration created"
}

###############################################################################
# Install Systemd Service
###############################################################################

install_service() {
    print_step "7/8" "Installing systemd service..."

    # Check if service file exists in project
    SERVICE_FILE="$INSTALL_DIR/golfcart-audio.service"

    if [ ! -f "$SERVICE_FILE" ]; then
        print_warning "Service file not found at $SERVICE_FILE"
        print_info "Creating default service file..."

        # Create default service file
        cat > "$SERVICE_FILE" << EOF
[Unit]
Description=Golf Cart Audio Controller
After=network.target sound.target

[Service]
Type=simple
User=$USER_NAME
WorkingDirectory=$INSTALL_DIR
ExecStart=/usr/bin/python3 $INSTALL_DIR/src/main.py
Restart=on-failure
RestartSec=10
StandardOutput=journal
StandardError=journal

# Environment
Environment="PYTHONUNBUFFERED=1"
Environment="DEV_MODE=False"

# Resource limits
Nice=-10
CPUQuota=50%
MemoryLimit=512M

[Install]
WantedBy=multi-user.target
EOF
        print_success "Default service file created"
    fi

    # Copy service file to systemd
    print_info "Installing service to systemd..."
    sudo cp "$SERVICE_FILE" /etc/systemd/system/golfcart-audio.service
    check_error "Failed to copy service file"

    # Reload systemd
    print_info "Reloading systemd daemon..."
    sudo systemctl daemon-reload
    check_error "Failed to reload systemd"

    print_success "Systemd service installed"
    print_info "Service can be managed with:"
    print_info "  sudo systemctl start golfcart-audio"
    print_info "  sudo systemctl stop golfcart-audio"
    print_info "  sudo systemctl enable golfcart-audio"
}

###############################################################################
# Configure Permissions
###############################################################################

configure_permissions() {
    print_step "8/8" "Configuring permissions..."

    # Add user to audio group
    print_info "Adding $USER_NAME to audio group..."
    sudo usermod -a -G audio "$USER_NAME"
    check_error "Failed to add user to audio group"
    print_success "User added to audio group"

    # Add user to gpio group
    print_info "Adding $USER_NAME to gpio group..."
    sudo usermod -a -G gpio "$USER_NAME"
    check_error "Failed to add user to gpio group"
    print_success "User added to gpio group"

    # Make scripts executable
    print_info "Making scripts executable..."
    if [ -f "$INSTALL_DIR/start.sh" ]; then
        chmod +x "$INSTALL_DIR/start.sh"
    fi
    if [ -f "$INSTALL_DIR/setup.sh" ]; then
        chmod +x "$INSTALL_DIR/setup.sh"
    fi
    if [ -f "$INSTALL_DIR/test_system.py" ]; then
        chmod +x "$INSTALL_DIR/test_system.py"
    fi

    print_success "Permissions configured"
}

###############################################################################
# Display Completion Message
###############################################################################

show_completion() {
    print_header "Installation Complete! ✅"

    echo -e "${GREEN}The Golf Cart Audio Controller has been successfully installed!${NC}"
    echo ""

    print_warning "IMPORTANT: You must log out and log back in for group changes to take effect!"
    echo ""

    echo -e "${BLUE}📁 Installation Directory:${NC}"
    echo "   $INSTALL_DIR"
    echo ""

    echo -e "${BLUE}📋 Next Steps:${NC}"
    echo ""
    echo "1. Log out and log back in (required for group permissions)"
    echo ""
    echo "2. Add audio files to the audio directories:"
    echo "   - $INSTALL_DIR/audio/music/     (eco_mode.mp3, sport_mode.mp3, party_mode.mp3, boost_theme.mp3)"
    echo "   - $INSTALL_DIR/audio/sfx/       (horn.wav, boost_activate.wav)"
    echo "   - $INSTALL_DIR/audio/ambient/   (nature.wav, engine_idle.wav)"
    echo "   - $INSTALL_DIR/audio/voice/     (optional voice notifications)"
    echo ""
    echo "3. Test the system:"
    echo "   cd $INSTALL_DIR"
    echo "   ./start.sh"
    echo ""
    echo "4. Check audio output:"
    echo "   speaker-test -c 6 -t wav -l 1"
    echo ""
    echo "5. Verify USB sound card:"
    echo "   aplay -l"
    echo "   (Should show USB card as card 1)"
    echo ""
    echo "6. Enable auto-start on boot (optional):"
    echo "   sudo systemctl enable golfcart-audio"
    echo "   sudo systemctl start golfcart-audio"
    echo ""
    echo "7. Check service status:"
    echo "   sudo systemctl status golfcart-audio"
    echo ""
    echo "8. Test API (after starting):"
    echo "   curl http://localhost:5000/api/status"
    echo ""

    echo -e "${BLUE}🔊 Audio Configuration:${NC}"
    echo "   - USB 5.1 sound card should be card 1"
    echo "   - ALSA configured in /etc/asound.conf"
    echo "   - User config in ~/.asoundrc"
    echo ""

    echo -e "${BLUE}🎮 GPIO Buttons:${NC}"
    echo "   GPIO 17 → Emergency Stop"
    echo "   GPIO 27 → Horn"
    echo "   GPIO 22 → Boost"
    echo "   GPIO 23 → Mode Eco"
    echo "   GPIO 24 → Mode Sport"
    echo "   GPIO 25 → Mode Party"
    echo "   GPIO  5 → Volume Up"
    echo "   GPIO  6 → Volume Down"
    echo ""

    echo -e "${BLUE}📖 Documentation:${NC}"
    echo "   - README.md         - Full documentation"
    echo "   - QUICKSTART.md     - Quick start guide"
    echo "   - API.md            - API reference"
    echo "   - ARCHITECTURE.md   - System architecture"
    echo ""

    echo -e "${BLUE}🔧 Troubleshooting:${NC}"
    echo "   - Logs: $INSTALL_DIR/logs/golfcart.log"
    echo "   - System logs: sudo journalctl -u golfcart-audio -f"
    echo "   - Test script: python3 $INSTALL_DIR/test_system.py"
    echo ""

    print_header "Happy Golfing! 🏌️🎵"
}

###############################################################################
# Main Installation Process
###############################################################################

main() {
    print_header "Golf Cart Audio Controller - Installation"

    print_info "This script will install and configure the Golf Cart Audio Controller"
    print_info "Installation directory: $INSTALL_DIR"
    print_info "User: $USER_NAME"
    echo ""

    # Check if running in the correct directory
    if [ ! -d "$INSTALL_DIR/src" ]; then
        print_error "Installation directory not found: $INSTALL_DIR"
        print_error "Please ensure the project is cloned to: $INSTALL_DIR"
        exit 1
    fi

    # Change to installation directory
    cd "$INSTALL_DIR"

    # Run installation steps
    detect_platform
    update_system
    install_packages
    install_python_packages
    create_directories
    configure_system
    install_service
    configure_permissions

    # Show completion message
    show_completion

    exit 0
}

# Run main installation
main "$@"
