# Bluetooth Audio Setup Guide

Complete guide for setting up Bluetooth audio input on your Golf Cart Audio Controller.

## Overview

The Bluetooth audio system allows you to:
- ✅ **Connect smartphones/tablets** via Bluetooth
- ✅ **Stream music** from Spotify, Apple Music, etc.
- ✅ **Layer Bluetooth audio** over ambient sounds
- ✅ **Automatic ducking** - Ambient audio quiets when Bluetooth plays
- ✅ **Hands-free calling** (A2DP profile support)

## Architecture

```
Phone/Tablet (Bluetooth)
    ↓
Raspberry Pi 5 (Bluetooth Receiver)
    ↓
PulseAudio (Audio Routing & Mixing)
    ↓
pygame mixer (Multi-channel Output)
    ↓
USB 5.1 Sound Card
    ↓
6 Speakers (5.1 Surround)
```

## Audio Layers

| Layer | Priority | Description | Volume Control |
|-------|----------|-------------|----------------|
| **Bluetooth** | 1 (Highest) | Phone/tablet audio | 80% default |
| **Music** | 2 | Mode background music | 50% default |
| **Ambient** | 3 | Nature/engine sounds | 30% default (ducked when BT plays) |
| **SFX** | 4 | Horn, boost sounds | 80% default |

---

## Prerequisites

### Hardware
- Raspberry Pi 5 (with built-in Bluetooth)
- Or: USB Bluetooth adapter (Bluetooth 4.0+)
- USB 5.1 surround sound card
- 6 speakers

### Software
- Raspberry Pi OS (Bookworm or later)
- PulseAudio (usually pre-installed)
- bluez and bluez-tools

---

## Installation

### Step 1: Install Bluetooth Packages

```bash
# Update system
sudo apt update

# Install Bluetooth packages
sudo apt install -y \
    bluez \
    bluez-tools \
    pulseaudio \
    pulseaudio-module-bluetooth \
    python3-pulsectl

# Install optional Python Bluetooth library
# sudo apt install -y python3-bluez
```

### Step 2: Configure Bluetooth

```bash
# Enable Bluetooth service
sudo systemctl enable bluetooth
sudo systemctl start bluetooth

# Check Bluetooth status
sudo systemctl status bluetooth

# Should show: "active (running)"
```

### Step 3: Configure PulseAudio for Bluetooth

Edit `/etc/pulse/default.pa`:

```bash
sudo nano /etc/pulse/default.pa
```

Ensure these lines are present (usually near the end):

```
### Bluetooth Audio (A2DP)
load-module module-bluetooth-policy
load-module module-bluetooth-discover
```

Restart PulseAudio:

```bash
pulseaudio -k  # Kill current instance
pulseaudio --start  # Restart
```

### Step 4: Make Raspberry Pi Discoverable

```bash
# Enter bluetoothctl interactive mode
bluetoothctl

# Inside bluetoothctl:
power on
agent on
default-agent
discoverable on
pairable on

# Exit when done
exit
```

### Step 5: Install Python Dependencies

```bash
cd ~/pi-golf-cart-controller

# Install pulsectl for Python PulseAudio control
pip3 install pulsectl

# Or install from requirements.txt
pip3 install -r requirements.txt
```

---

## Pairing Devices

### Method 1: Using the Golf Cart Controller API

Once the controller is running:

```bash
# Scan for devices
curl -X POST http://localhost:5000/api/bluetooth/scan

# Pair with a device (use MAC from scan)
curl -X POST http://localhost:5000/api/bluetooth/pair \
  -H "Content-Type: application/json" \
  -d '{"mac": "AA:BB:CC:DD:EE:FF"}'

# Connect to device
curl -X POST http://localhost:5000/api/bluetooth/connect \
  -H "Content-Type: application/json" \
  -d '{"mac": "AA:BB:CC:DD:EE:FF", "name": "My Phone"}'
```

### Method 2: Using bluetoothctl (Command Line)

```bash
# Start bluetoothctl
bluetoothctl

# Scan for devices
scan on

# Wait for your device to appear, then:
# AA:BB:CC:DD:EE:FF is your device MAC address

# Pair
pair AA:BB:CC:DD:EE:FF

# Trust (remember device)
trust AA:BB:CC:DD:EE:FF

# Connect
connect AA:BB:CC:DD:EE:FF

# Stop scanning
scan off

# Exit
exit
```

### Method 3: From Your Phone

1. Open Bluetooth settings on your phone
2. Look for "raspberrypi" or "golfcart-audio"
3. Tap to pair
4. Confirm pairing on both devices if prompted

---

## Usage

### Starting Bluetooth Audio System

The Bluetooth audio handler starts automatically with the main controller:

```python
# In main.py (example integration)
from bluetooth_audio import BluetoothAudioHandler
from ambient_manager import AmbientManager

# Initialize
ambient = AmbientManager(audio_mixer=audio)
bluetooth = BluetoothAudioHandler(ambient_manager=ambient)

# Start ambient audio
ambient.start(mode=AmbientMode.SHUFFLE)

# Bluetooth will automatically:
# - Detect when you play music on your phone
# - Duck ambient audio to 30%
# - Restore ambient when Bluetooth stops
```

### Playing Music from Phone

1. **Pair and connect** your phone (one-time setup)
2. **Open any music app** (Spotify, Apple Music, YouTube, etc.)
3. **Press play** on your phone
4. Music plays through the golf cart speakers!

The system automatically:
- Routes Bluetooth audio through 5.1 surround
- Reduces ambient volume to 30% while Bluetooth plays
- Restores ambient when you pause/stop

### Volume Control

```python
# Set Bluetooth input volume
bluetooth.set_bluetooth_volume(0.9)  # 90%

# Set how much to duck ambient (0.0 = mute, 1.0 = no ducking)
bluetooth.set_ambient_duck_amount(0.3)  # Ambient at 30% when BT plays

# Ambient volume
ambient.set_volume(0.4)  # 40%
```

Via API:

```bash
# Set Bluetooth volume
curl -X POST http://localhost:5000/api/bluetooth/volume \
  -H "Content-Type: application/json" \
  -d '{"volume": 0.9}'

# Set ambient duck amount
curl -X POST http://localhost:5000/api/bluetooth/duck \
  -H "Content-Type: application/json" \
  -d '{"amount": 0.3}'
```

---

## Configuration

### Auto-connect on Boot

Create a systemd service to auto-connect to known devices:

```bash
sudo nano /etc/systemd/system/bluetooth-autoconnect.service
```

```ini
[Unit]
Description=Bluetooth Auto Connect
After=bluetooth.service

[Service]
Type=oneshot
ExecStart=/usr/bin/bluetoothctl connect AA:BB:CC:DD:EE:FF
RemainAfterExit=yes

[Install]
WantedBy=multi-user.target
```

Replace `AA:BB:CC:DD:EE:FF` with your device MAC.

```bash
sudo systemctl enable bluetooth-autoconnect
sudo systemctl start bluetooth-autoconnect
```

### Set Raspberry Pi Bluetooth Name

```bash
# Edit Bluetooth configuration
sudo nano /etc/bluetooth/main.conf

# Find and edit:
[General]
Name = GolfCart-Audio
Class = 0x200414  # Audio/Video, Car Audio
DiscoverableTimeout = 0  # Always discoverable
```

Restart Bluetooth:

```bash
sudo systemctl restart bluetooth
```

---

## Troubleshooting

### Bluetooth Device Not Found

```bash
# Check Bluetooth is enabled
bluetoothctl show

# Should show "Powered: yes"

# If not:
bluetoothctl power on
```

### Audio Not Playing Through Speakers

```bash
# Check PulseAudio sinks
pactl list sinks short

# You should see:
# - Your USB sound card (alsa_output)
# - Bluetooth sink (bluez_sink)

# Set default sink to USB sound card
pactl set-default-sink alsa_output.usb-...

# Route Bluetooth to USB sound card
pactl load-module module-loopback \
  source=bluez_source.AA_BB_CC_DD_EE_FF \
  sink=alsa_output.usb-...
```

### Connection Drops

```bash
# Check Bluetooth signal strength
bluetoothctl info AA:BB:CC:DD:EE:FF

# Improve reliability:
# 1. Keep phone within 10 meters
# 2. Reduce interference (turn off Wi-Fi on same frequency)
# 3. Update Bluetooth firmware
sudo apt update && sudo apt upgrade
```

### No Sound from Bluetooth

1. Check Bluetooth volume on phone (should be 80%+)
2. Check Bluetooth volume in Golf Cart system
3. Check PulseAudio routing

```bash
# Show audio streams
pactl list sink-inputs

# Adjust Bluetooth volume
pactl set-sink-input-volume 0 50%
```

### Permission Denied Errors

```bash
# Add user to bluetooth group
sudo usermod -aG bluetooth $USER

# Log out and back in
```

---

## API Endpoints

### Scan for Devices
```bash
POST /api/bluetooth/scan
Response: {"devices": [{"mac": "...", "name": "..."}]}
```

### Pair Device
```bash
POST /api/bluetooth/pair
Body: {"mac": "AA:BB:CC:DD:EE:FF"}
Response: {"success": true, "device": "..."}
```

### Connect Device
```bash
POST /api/bluetooth/connect
Body: {"mac": "AA:BB:CC:DD:EE:FF", "name": "My Phone"}
Response: {"success": true, "device": "My Phone"}
```

### Disconnect Device
```bash
POST /api/bluetooth/disconnect
Response: {"success": true}
```

### Get Status
```bash
GET /api/bluetooth/status
Response: {
  "state": "connected",
  "device": "My Phone",
  "volume": 0.8,
  "is_playing": true
}
```

### Set Volume
```bash
POST /api/bluetooth/volume
Body: {"volume": 0.9}
Response: {"success": true, "volume": 0.9}
```

---

## Advanced Features

### Multi-device Support

Connect multiple devices (only one can play at a time):

```bash
# Trust multiple devices
bluetoothctl trust AA:BB:CC:DD:EE:FF  # Phone 1
bluetoothctl trust 11:22:33:44:55:66  # Phone 2

# Last connected device will be active audio source
```

### Scheduled Ambient Changes

```python
# Example: Different ambient for day/night
import schedule
from ambient_manager import AmbientMode

def daytime_ambient():
    ambient.set_playlist(['birds.wav', 'wind.wav'])
    ambient.start(AmbientMode.SHUFFLE)

def nighttime_ambient():
    ambient.set_playlist(['crickets.wav', 'night.wav'])
    ambient.start(AmbientMode.SHUFFLE)

# Schedule
schedule.every().day.at("06:00").do(daytime_ambient)
schedule.every().day.at("20:00").do(nighttime_ambient)
```

### Call Handling

For hands-free calling via Bluetooth:

```bash
# Install ofono for call handling
sudo apt install ofono

# Configure in /etc/pulse/default.pa
load-module module-bluetooth-policy auto_switch=2
```

---

## Performance Tips

### Reduce Audio Latency

```bash
# Edit PulseAudio config
sudo nano /etc/pulse/daemon.conf

# Set:
default-sample-rate = 48000
alternate-sample-rate = 48000
default-fragments = 4
default-fragment-size-msec = 5

# Restart
pulseaudio -k && pulseaudio --start
```

### Optimize Bluetooth Range

- Keep phone in pocket or holder (within 5-10 meters)
- Use external Bluetooth antenna if needed
- Minimize metal/water between devices

### Battery Saving

```bash
# Disconnect when not in use
curl -X POST http://localhost:5000/api/bluetooth/disconnect
```

---

## Files Created

| File | Purpose |
|------|---------|
| [src/bluetooth_audio.py](src/bluetooth_audio.py) | Bluetooth audio handler |
| [src/ambient_manager.py](src/ambient_manager.py) | Ambient audio manager |
| [src/audio_mixer.py](src/audio_mixer.py) | Audio mixing and layering |

---

## Next Steps

1. ✅ Install Bluetooth packages
2. ✅ Configure PulseAudio
3. ✅ Pair your phone
4. ✅ Test audio playback
5. 🎵 Enjoy music on your golf cart!

For more information, see:
- [README.md](../README.md) - Main documentation
- [QUICKSTART.md](../QUICKSTART.md) - Quick setup guide
- [RASPBERRY_PI_SETUP.md](RASPBERRY_PI_SETUP.md) - Pi installation guide
- [API.md](../API.md) - API reference

**Happy cruising! 🏌️🎵📱**
