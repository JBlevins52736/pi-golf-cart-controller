# Installation Scripts

This directory contains installation scripts for the Golf Cart Audio Controller.

## Scripts

### install_pi2.sh

**Full Raspberry Pi installation script** with comprehensive system configuration.

**Features:**
- ✅ Platform detection (verifies Raspberry Pi hardware)
- ✅ System update (apt update && upgrade)
- ✅ Package installation (Python, Flask, Pygame, audio tools)
- ✅ Python package installation from requirements.txt
- ✅ Directory creation (audio/, logs/, data/)
- ✅ ALSA configuration for USB 5.1 sound card
- ✅ Systemd service installation
- ✅ User permissions (audio and gpio groups)
- ✅ Progress indicators (8 steps)
- ✅ Error handling (exit on failure)
- ✅ Colored output for better readability

**Usage:**

```bash
# From project root
./scripts/install_pi2.sh
```

**What it does:**

1. **[1/8] Platform Detection**
   - Checks /proc/cpuinfo for Raspberry Pi
   - Displays Pi model
   - Ensures not running as root

2. **[2/8] System Update**
   - `sudo apt update`
   - `sudo apt upgrade -y`

3. **[3/8] Install Packages**
   - python3-pip, python3-flask, python3-flask-cors
   - python3-pygame
   - git, curl, wget
   - pulseaudio, alsa-utils
   - Development libraries (SDL2, ALSA, etc.)

4. **[4/8] Install Python Packages**
   - Upgrades pip
   - Installs from requirements.txt
   - Falls back to manual installation if needed

5. **[5/8] Create Directories**
   - `~/pi-golf-cart-controller/audio/{music,sfx,ambient,voice}`
   - `~/pi-golf-cart-controller/{logs,data}`
   - Creates .gitkeep files
   - Sets appropriate permissions

6. **[6/8] Configure System**
   - Backs up existing /etc/asound.conf
   - Creates ALSA config for USB card 1
   - Sets up 5.1 surround sound
   - Creates user ~/.asoundrc

7. **[7/8] Install Service**
   - Copies golfcart-audio.service to /etc/systemd/system/
   - Creates default service if not found
   - Runs `systemctl daemon-reload`

8. **[8/8] Configure Permissions**
   - Adds user to `audio` group
   - Adds user to `gpio` group
   - Makes scripts executable

**Post-Installation:**

After installation completes:

1. **Log out and log back in** (required for group changes)

2. **Add audio files:**
   ```bash
   ~/pi-golf-cart-controller/audio/music/eco_mode.mp3
   ~/pi-golf-cart-controller/audio/music/sport_mode.mp3
   ~/pi-golf-cart-controller/audio/music/party_mode.mp3
   ~/pi-golf-cart-controller/audio/music/boost_theme.mp3
   ~/pi-golf-cart-controller/audio/sfx/horn.wav
   ~/pi-golf-cart-controller/audio/sfx/boost_activate.wav
   ~/pi-golf-cart-controller/audio/ambient/nature.wav
   ~/pi-golf-cart-controller/audio/ambient/engine_idle.wav
   ```

3. **Test the system:**
   ```bash
   cd ~/pi-golf-cart-controller
   ./start.sh
   ```

4. **Enable auto-start:**
   ```bash
   sudo systemctl enable golfcart-audio
   sudo systemctl start golfcart-audio
   ```

**Troubleshooting:**

```bash
# Check if USB sound card is detected
aplay -l

# Test 5.1 surround sound
speaker-test -c 6 -t wav -l 1

# Check service status
sudo systemctl status golfcart-audio

# View logs
sudo journalctl -u golfcart-audio -f

# Check ALSA configuration
cat /etc/asound.conf
cat ~/.asoundrc

# Verify group membership (after logout/login)
groups
# Should show: audio gpio
```

## Requirements

- Raspberry Pi 3, 4, or 5
- Raspbian/Raspberry Pi OS (Bullseye or newer)
- Internet connection (for package downloads)
- USB 5.1 surround sound card
- Sudo privileges

## Installation Steps

### Quick Install

```bash
# 1. Clone repository
cd ~
git clone <repository-url> pi-golf-cart-controller

# 2. Run installer
cd pi-golf-cart-controller
./scripts/install_pi2.sh

# 3. Log out and back in

# 4. Add audio files (see above)

# 5. Start
./start.sh
```

### Manual Install

If you prefer to install manually, follow these steps:

```bash
# Update system
sudo apt update
sudo apt upgrade -y

# Install packages
sudo apt install -y \
    python3-pip python3-flask python3-flask-cors \
    python3-pygame git curl wget pulseaudio alsa-utils \
    python3-dev libasound2-dev portaudio19-dev \
    libsdl2-dev libsdl2-mixer-2.0-0

# Install Python packages
pip3 install -r requirements.txt

# Create directories
mkdir -p audio/{music,sfx,ambient,voice}
mkdir -p logs data

# Configure ALSA (see script for full config)
# Add user to groups
sudo usermod -a -G audio pi
sudo usermod -a -G gpio pi

# Install service
sudo cp golfcart-audio.service /etc/systemd/system/
sudo systemctl daemon-reload

# Log out and back in
```

## ALSA Configuration

The installer creates two ALSA configuration files:

### /etc/asound.conf (System-wide)

```
pcm.!default {
    type hw
    card 1
}

ctl.!default {
    type hw
    card 1
}

pcm.surround51 {
    type hw
    card 1
    device 0
    channels 6
}
```

### ~/.asoundrc (User-specific)

```
pcm.!default {
    type hw
    card 1
}

ctl.!default {
    type hw
    card 1
}
```

This configures the USB sound card (assumed to be card 1) as the default audio output.

## Systemd Service

The service file installed at `/etc/systemd/system/golfcart-audio.service`:

```ini
[Unit]
Description=Golf Cart Audio Controller
After=network.target sound.target

[Service]
Type=simple
User=pi
WorkingDirectory=/home/pi/pi-golf-cart-controller
ExecStart=/usr/bin/python3 /home/pi/pi-golf-cart-controller/src/main.py
Restart=on-failure
RestartSec=10

[Install]
WantedBy=multi-user.target
```

**Manage the service:**

```bash
# Start
sudo systemctl start golfcart-audio

# Stop
sudo systemctl stop golfcart-audio

# Restart
sudo systemctl restart golfcart-audio

# Enable auto-start
sudo systemctl enable golfcart-audio

# Disable auto-start
sudo systemctl disable golfcart-audio

# Check status
sudo systemctl status golfcart-audio

# View logs
sudo journalctl -u golfcart-audio -f
```

## Error Handling

The script exits immediately on any error with a descriptive message.

**Common errors:**

- **Not a Raspberry Pi:** Script checks /proc/cpuinfo
- **Running as root:** Script requires normal user (uses sudo when needed)
- **Package install failed:** Check internet connection
- **Group add failed:** Requires sudo privileges
- **Service install failed:** Check service file exists

## Color-Coded Output

- 🔵 **Blue:** Headers and info
- 🟢 **Green:** Success messages and progress
- 🟡 **Yellow:** Warnings
- 🔴 **Red:** Errors

## Development vs Production

**This script is for production Raspberry Pi deployment.**

For development on PC/Mac:
```bash
# Use the main setup.sh which detects platform
./setup.sh
```

Or manual dev setup:
```bash
pip3 install pygame Flask Flask-CORS numpy
mkdir -p audio/{music,sfx,ambient,voice} logs data
export DEV_MODE=True
python src/main.py
```

## Support

If you encounter issues:

1. Check the error message (script exits with description)
2. Review logs: `~/pi-golf-cart-controller/logs/golfcart.log`
3. Check service logs: `sudo journalctl -u golfcart-audio -f`
4. Verify hardware: `aplay -l`, `speaker-test -c 6 -t wav`
5. Open an issue on GitHub

## License

Same as main project (MIT License)
