# 🏌️ Raspberry Pi Setup Guide
## Golf Cart Audio Controller

Complete guide for deploying the Golf Cart Audio Controller on Raspberry Pi 5, 4B, or 3B+.

> **🍓 Raspberry Pi 5 Users:** Pi 5 has different GPIO hardware! Our installer automatically detects and configures it. See **[PI5_COMPATIBILITY.md](PI5_COMPATIBILITY.md)** for full details.

---

## 📋 Hardware Requirements

### Required Components

1. **Raspberry Pi** (all models supported)
   - **Pi 5** (Recommended) - Best performance, requires 5V 5A PSU, uses lgpio
   - **Pi 4B 4GB** - Great performance, widely available, uses RPi.GPIO
   - **Pi 3B+** - Budget option, slower but works, uses RPi.GPIO
2. **USB 5.1 Surround Sound Card** (6-channel audio output)
   - Recommended: Sabrent USB External Sound Card
   - Alternative: Any USB audio interface with 5.1 output
3. **MicroSD Card** (16GB minimum, 32GB recommended)
4. **Power Supply** (appropriate for your Pi model)
5. **Push Buttons** (8x momentary push buttons)
6. **Speakers** (5.1 surround setup or stereo)

### Optional Components

- Bluetooth adapter (if not built into Pi model)
- LED indicators for visual feedback
- Enclosure/mounting hardware

---

## 🔌 GPIO Wiring Diagram

Connect buttons to the following GPIO pins (BCM numbering):

```
┌─────────────────────────────────────────┐
│  Raspberry Pi GPIO Connections          │
├─────────────────────────────────────────┤
│  Button            │ GPIO Pin │ Physical │
├────────────────────┼──────────┼──────────┤
│  Emergency Stop    │   17     │  Pin 11  │
│  Horn              │   27     │  Pin 13  │
│  Boost Mode        │   22     │  Pin 15  │
│  ECO Mode          │   23     │  Pin 16  │
│  SPORT Mode        │   24     │  Pin 18  │
│  PARTY Mode        │   25     │  Pin 22  │
│  Volume Up         │    5     │  Pin 29  │
│  Volume Down       │    6     │  Pin 31  │
└────────────────────┴──────────┴──────────┘

All buttons should be connected between GPIO pin and GROUND
with internal pull-up resistors enabled (configured in software)
```

### Button Wiring Schematic

```
                Button
GPIO Pin ────────┤ ├──────── GND
                (NO)

NO = Normally Open
Each button connects GPIO to Ground when pressed
```

---

## 💿 Operating System Setup

### 1. Install Raspberry Pi OS

**Recommended**: Raspberry Pi OS Lite (64-bit) for Pi 4/5, or Raspberry Pi OS Lite (32-bit) for Pi 3B+

1. Download [Raspberry Pi Imager](https://www.raspberrypi.com/software/)
2. Flash Raspberry Pi OS to your SD card
3. Configure hostname, SSH, WiFi during imaging (Advanced Options)
4. Insert SD card and boot your Pi

### 2. Initial System Configuration

```bash
# Update system
sudo apt update && sudo apt upgrade -y

# Install system dependencies
sudo apt install -y \
    git \
    python3 \
    python3-pip \
    python3-dev \
    python3-venv \
    libasound2-dev \
    portaudio19-dev \
    libportaudio2 \
    libportaudiocpp0 \
    ffmpeg \
    pulseaudio \
    pulseaudio-utils \
    bluetooth \
    bluez \
    bluez-tools

# Enable I2C, SPI, GPIO (if needed)
sudo raspi-config
# Navigate to: Interface Options → Enable as needed
```

---

## 🔊 Audio Configuration

### 1. USB Sound Card Setup

```bash
# List audio devices
aplay -l

# You should see your USB sound card (e.g., card 1)
```

### 2. Set USB Card as Default (Optional)

Create/edit `~/.asoundrc`:

```bash
cat > ~/.asoundrc << 'EOF'
pcm.!default {
    type hw
    card 1  # Your USB sound card number
}

ctl.!default {
    type hw
    card 1
}
EOF
```

### 3. Test Audio Output

```bash
# Test stereo output
speaker-test -c 2 -t wav

# Test 5.1 surround (6 channels)
speaker-test -c 6 -t wav
```

---

## 📥 Application Installation

### Quick Install (Recommended)

```bash
# Clone repository
cd ~
git clone https://github.com/YOUR_USERNAME/pi-golf-cart-controller.git
cd pi-golf-cart-controller

# Run automated installer
chmod +x scripts/install_raspberry_pi.sh
./scripts/install_raspberry_pi.sh
```

### Manual Installation

```bash
# Clone repository
cd ~
git clone https://github.com/YOUR_USERNAME/pi-golf-cart-controller.git
cd pi-golf-cart-controller

# Install Python dependencies
pip3 install -r requirements.txt

# Generate test audio files
python3 scripts/generate_test_audio.py

# Test imports
python3 scripts/test_imports.py
```

---

## 🎵 Audio Files Setup

### Add Your Audio Files

```bash
# Navigate to audio directories
cd ~/pi-golf-cart-controller/audio

# Add your files
# - music/   → Background music (MP3, WAV, OGG)
# - sfx/     → Sound effects (WAV preferred)
# - ambient/ → Ambient sounds
# - voice/   → Voice prompts/announcements
```

### Supported Formats

- **Recommended**: WAV (lossless, best performance)
- **Supported**: MP3, OGG, FLAC

---

## 🚀 Running the Application

### Manual Start

```bash
cd ~/pi-golf-cart-controller
python3 src/main.py
```

### Auto-Start on Boot (systemd)

Create systemd service:

```bash
sudo nano /etc/systemd/system/golfcart-audio.service
```

Add the following:

```ini
[Unit]
Description=Golf Cart Audio Controller
After=network.target sound.target

[Service]
Type=simple
User=pi
WorkingDirectory=/home/pi/pi-golf-cart-controller
ExecStart=/usr/bin/python3 /home/pi/pi-golf-cart-controller/src/main.py
Restart=always
RestartSec=10
Environment=PYTHONUNBUFFERED=1

[Install]
WantedBy=multi-user.target
```

Enable and start:

```bash
sudo systemctl daemon-reload
sudo systemctl enable golfcart-audio.service
sudo systemctl start golfcart-audio.service

# Check status
sudo systemctl status golfcart-audio.service

# View logs
sudo journalctl -u golfcart-audio.service -f
```

---

## 🌐 Web Interface Access

Once running, access the web interface:

- **From Pi**: http://localhost:5000
- **From network**: http://[PI_IP_ADDRESS]:5000
- **By hostname**: http://golfcart-dev.local:5000

Find your Pi's IP:
```bash
hostname -I
```

---

## 🔧 Testing & Troubleshooting

### Run Test Suite

```bash
cd ~/pi-golf-cart-controller

# Test imports
python3 scripts/test_imports.py

# Test modules
python3 scripts/test_modules.py

# Test new features
python3 scripts/test_new_features.py

# Full system test
python3 test_system.py
```

### Common Issues

#### Audio Not Working

```bash
# Check sound card
aplay -l

# Test audio
speaker-test -c 2 -t wav

# Check volume
alsamixer

# Restart pulseaudio
pulseaudio --kill
pulseaudio --start
```

#### GPIO Permission Errors

```bash
# Add user to gpio group
sudo usermod -a -G gpio pi

# Reboot
sudo reboot
```

#### Import Errors

```bash
# Reinstall dependencies
pip3 install -r requirements.txt --force-reinstall
```

#### Web Interface Not Accessible

```bash
# Check if running
sudo systemctl status golfcart-audio.service

# Check firewall
sudo ufw allow 5000

# Check logs
sudo journalctl -u golfcart-audio.service -n 50
```

---

## 📊 Performance Optimization

### For Raspberry Pi 3B+

```bash
# Reduce audio buffer for lower latency (if needed)
# Edit src/config.py:
# AUDIO_SETTINGS = {
#     'buffer_size': 512,  # Lower = less latency, more CPU
# }

# Disable GUI (if running Desktop version)
sudo systemctl set-default multi-user.target
```

### For Raspberry Pi 4/5

Default settings should work great! These models have plenty of power.

---

## 🔄 Updating

```bash
cd ~/pi-golf-cart-controller
git pull origin main
pip3 install -r requirements.txt --upgrade
sudo systemctl restart golfcart-audio.service
```

---

## 📝 Configuration

Edit `src/config.py` to customize:

- GPIO pin assignments
- Volume defaults
- Audio buffer settings
- Network settings
- Mode configurations

---

## 🆘 Support

**Logs Location**: `~/pi-golf-cart-controller/logs/golfcart.log`

**Get Help**:
1. Check logs: `tail -f ~/pi-golf-cart-controller/logs/golfcart.log`
2. Check system status: `sudo systemctl status golfcart-audio.service`
3. Run test suite: `python3 scripts/test_imports.py`

---

## ✅ Verification Checklist

After setup, verify:

- [ ] System boots and service auto-starts
- [ ] GPIO buttons respond correctly
- [ ] Audio plays through speakers
- [ ] Web interface accessible from network
- [ ] All modes switch correctly (ECO/SPORT/PARTY)
- [ ] Volume controls work
- [ ] Boost mode activates
- [ ] Surround sound channels work (if using 5.1)

---

## 🎉 You're Ready!

Your Golf Cart Audio Controller is now ready to use on Raspberry Pi!

Enjoy your Mario Kart-style golf cart experience! 🏎️🎵
