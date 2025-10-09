#!/bin/bash
###############################################################################
# Golf Cart Audio Controller - Uninstall Script
#
# This script removes the Golf Cart Audio Controller from your Raspberry Pi,
# including all system configurations and the systemd service.
#
# Usage: ./uninstall.sh
###############################################################################

set -e  # Exit immediately on error

# Color codes for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Installation settings
INSTALL_DIR="$HOME/pi-golf-cart-controller"
USER_NAME="${USER:-pi}"
SERVICE_NAME="golfcart-audio"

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
# Confirmation Prompt
###############################################################################

confirm_uninstall() {
    print_header "Golf Cart Audio Controller - Uninstall"

    print_warning "This will remove:"
    echo "  - Systemd service ($SERVICE_NAME)"
    echo "  - ALSA audio configuration"
    echo "  - Python virtual environment (if present)"
    echo ""

    print_info "The following will be KEPT:"
    echo "  - Project directory: $INSTALL_DIR"
    echo "  - Audio files in $INSTALL_DIR/audio/"
    echo "  - Log files in $INSTALL_DIR/logs/"
    echo "  - System packages (Python, pip, etc.)"
    echo ""

    print_warning "User group memberships (audio, gpio) will be KEPT"
    echo ""

    read -p "Are you sure you want to uninstall? (yes/no): " -r
    echo
    if [[ ! $REPLY =~ ^[Yy][Ee][Ss]$ ]]; then
        print_info "Uninstall cancelled"
        exit 0
    fi
}

###############################################################################
# Stop and Remove Systemd Service
###############################################################################

remove_service() {
    print_step "1/5" "Removing systemd service..."

    # Check if service exists
    if systemctl list-unit-files | grep -q "$SERVICE_NAME.service"; then

        # Stop service if running
        if systemctl is-active --quiet "$SERVICE_NAME"; then
            print_info "Stopping $SERVICE_NAME service..."
            sudo systemctl stop "$SERVICE_NAME"
            check_error "Failed to stop service"
            print_success "Service stopped"
        else
            print_info "Service is not running"
        fi

        # Disable service if enabled
        if systemctl is-enabled --quiet "$SERVICE_NAME" 2>/dev/null; then
            print_info "Disabling $SERVICE_NAME service..."
            sudo systemctl disable "$SERVICE_NAME"
            check_error "Failed to disable service"
            print_success "Service disabled"
        fi

        # Remove service file
        print_info "Removing service file..."
        sudo rm -f "/etc/systemd/system/$SERVICE_NAME.service"
        check_error "Failed to remove service file"

        # Reload systemd
        print_info "Reloading systemd daemon..."
        sudo systemctl daemon-reload
        check_error "Failed to reload systemd"

        print_success "Systemd service removed"
    else
        print_info "Service not found (already removed or not installed)"
    fi
}

###############################################################################
# Restore ALSA Configuration
###############################################################################

restore_alsa() {
    print_step "2/5" "Restoring ALSA configuration..."

    # Check for backup of system ALSA config
    if [ -f "/etc/asound.conf" ]; then
        # Find most recent backup
        BACKUP=$(ls -t /etc/asound.conf.backup.* 2>/dev/null | head -n 1)

        if [ -n "$BACKUP" ]; then
            print_info "Restoring ALSA config from backup: $BACKUP"
            sudo cp "$BACKUP" /etc/asound.conf
            check_error "Failed to restore ALSA config"
            print_success "System ALSA config restored from backup"
        else
            print_warning "No backup found for /etc/asound.conf"
            read -p "Remove current /etc/asound.conf? (yes/no): " -r
            if [[ $REPLY =~ ^[Yy][Ee][Ss]$ ]]; then
                sudo rm -f /etc/asound.conf
                print_success "System ALSA config removed"
            else
                print_info "Keeping current /etc/asound.conf"
            fi
        fi
    else
        print_info "No system ALSA config found"
    fi

    # Remove user ALSA config
    if [ -f "$HOME/.asoundrc" ]; then
        print_info "Removing user ALSA config (~/.asoundrc)..."

        # Check if it's our config
        if grep -q "Golf Cart Audio Controller" "$HOME/.asoundrc" 2>/dev/null; then
            rm -f "$HOME/.asoundrc"
            print_success "User ALSA config removed"
        else
            print_warning "User ALSA config exists but doesn't appear to be ours"
            print_info "Keeping ~/.asoundrc"
        fi
    else
        print_info "No user ALSA config found"
    fi
}

###############################################################################
# Remove Python Virtual Environment
###############################################################################

remove_venv() {
    print_step "3/5" "Removing Python virtual environment..."

    if [ -d "$INSTALL_DIR/venv" ]; then
        print_info "Removing virtual environment at $INSTALL_DIR/venv..."
        rm -rf "$INSTALL_DIR/venv"
        check_error "Failed to remove virtual environment"
        print_success "Virtual environment removed"
    else
        print_info "No virtual environment found"
    fi
}

###############################################################################
# Clean Python Cache Files
###############################################################################

clean_python_cache() {
    print_step "4/5" "Cleaning Python cache files..."

    if [ -d "$INSTALL_DIR" ]; then
        print_info "Removing __pycache__ directories..."
        find "$INSTALL_DIR" -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true

        print_info "Removing .pyc files..."
        find "$INSTALL_DIR" -type f -name "*.pyc" -delete 2>/dev/null || true

        print_info "Removing .pyo files..."
        find "$INSTALL_DIR" -type f -name "*.pyo" -delete 2>/dev/null || true

        print_success "Python cache cleaned"
    else
        print_info "Installation directory not found"
    fi
}

###############################################################################
# Optional: Remove Project Directory
###############################################################################

remove_project_directory() {
    print_step "5/5" "Project directory cleanup..."

    echo ""
    print_warning "The project directory still contains:"
    echo "  - Source code"
    echo "  - Audio files"
    echo "  - Log files"
    echo "  - Configuration files"
    echo ""

    read -p "Remove entire project directory $INSTALL_DIR? (yes/no): " -r
    echo

    if [[ $REPLY =~ ^[Yy][Ee][Ss]$ ]]; then
        print_info "Removing project directory..."
        rm -rf "$INSTALL_DIR"
        check_error "Failed to remove project directory"
        print_success "Project directory removed"
    else
        print_info "Keeping project directory: $INSTALL_DIR"
        print_info "You can manually remove it later with: rm -rf $INSTALL_DIR"
    fi
}

###############################################################################
# Display Completion Message
###############################################################################

show_completion() {
    print_header "Uninstall Complete! ✅"

    echo -e "${GREEN}The Golf Cart Audio Controller has been uninstalled.${NC}"
    echo ""

    print_info "What was removed:"
    echo "  ✅ Systemd service"
    echo "  ✅ ALSA configuration (restored from backup if available)"
    echo "  ✅ Python virtual environment"
    echo "  ✅ Python cache files"

    if [ ! -d "$INSTALL_DIR" ]; then
        echo "  ✅ Project directory"
    fi
    echo ""

    print_info "What remains:"
    echo "  📦 System packages (python3-pip, pygame, Flask, etc.)"
    echo "  👥 User group memberships (audio, gpio)"

    if [ -d "$INSTALL_DIR" ]; then
        echo "  📁 Project directory: $INSTALL_DIR"
    fi
    echo ""

    print_info "Optional cleanup:"
    echo ""
    echo "To remove system packages installed during setup:"
    echo "  sudo apt remove python3-pygame python3-flask python3-flask-cors"
    echo "  sudo apt autoremove"
    echo ""

    echo "To remove user from audio/gpio groups:"
    echo "  sudo deluser $USER_NAME audio"
    echo "  sudo deluser $USER_NAME gpio"
    echo ""

    if [ -d "$INSTALL_DIR" ]; then
        echo "To manually remove the project directory:"
        echo "  rm -rf $INSTALL_DIR"
        echo ""
    fi

    print_info "To reinstall, run:"
    echo "  cd $INSTALL_DIR && ./scripts/install_pi2.sh"
    echo ""

    print_header "Goodbye! 👋"
}

###############################################################################
# Main Uninstall Process
###############################################################################

main() {
    # Check if running as root
    if [ "$EUID" -eq 0 ]; then
        print_error "Please do not run this script as root"
        print_error "The script will request sudo when needed"
        exit 1
    fi

    # Confirm uninstall
    confirm_uninstall

    # Run uninstall steps
    remove_service
    restore_alsa
    remove_venv
    clean_python_cache
    remove_project_directory

    # Show completion message
    show_completion

    exit 0
}

# Run main uninstall
main "$@"
