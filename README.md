# Golf Cart Audio Controller 🏌️🎵

A Raspberry Pi-based audio control system for golf carts featuring 8-button GPIO input, 5.1 surround sound output, and a REST API interface.

## Features

### Hardware Integration
- **8 GPIO Buttons** with hardware debouncing (300ms)
  - Emergency stop
  - Horn
  - Boost mode
  - Mode selection (Eco/Sport/Party)
  - Volume control (up/down)

- **5.1 Surround Sound**
  - USB sound card support
  - Individual channel volume control
  - Balance and fade controls
  - Audio presets per mode

### Audio System
- **Multi-channel mixing** (8 simultaneous sounds)
- **Music playback** with crossfading and playlists
- **Sound effects** with automatic audio ducking
- **Ambient sounds** (nature, engine, etc.)
- **Voice notifications**
- 48kHz sample rate, 1024 buffer

### Driving Modes
- **Eco Mode**: Front speakers only, nature ambient, power saving
- **Sport Mode**: Balanced 5.1, engine sounds, dynamic audio
- **Party Mode**: Full volume, bass boost, party music
- **Boost Mode**: Temporary 5-second power mode with boost theme

### REST API
HTTP API running on port 5000 for remote control:
- System status monitoring
- Audio playback control
- Volume and surround control
- Mode switching
- Surround speaker testing

## 🚀 Quick Start

### Development/Testing (Any Platform)

```bash
# Windows
scripts\INSTALL_DEPENDENCIES.cmd
scripts\RUN_APPLICATION.cmd

# Linux/Mac
./scripts/install_dependencies.sh
python3 src/main.py
```

Open http://localhost:5000 and test with your computer speakers!

### Raspberry Pi Deployment

```bash
cd ~
git clone https://github.com/YOUR_USERNAME/pi-golf-cart-controller.git
cd pi-golf-cart-controller
chmod +x scripts/install_raspberry_pi.sh
./scripts/install_raspberry_pi.sh
```

**See [QUICKSTART.md](QUICKSTART.md) for detailed instructions.**

---

## 📚 Documentation

- **[QUICKSTART.md](QUICKSTART.md)** - Get started in 5 minutes
- **[docs/RASPBERRY_PI_SETUP.md](docs/RASPBERRY_PI_SETUP.md)** - Complete Pi setup guide
- **[docs/PI5_COMPATIBILITY.md](docs/PI5_COMPATIBILITY.md)** - 🍓 Raspberry Pi 5 specific info
- **[docs/PI5_TROUBLESHOOTING.md](docs/PI5_TROUBLESHOOTING.md)** - 🔧 Pi 5 audio issues & fixes
- **[docs/REMOTE_ACCESS.md](docs/REMOTE_ACCESS.md)** - 📱 Control from phone/tablet/PC
- **[docs/HARDWARE_CHECKLIST.md](docs/HARDWARE_CHECKLIST.md)** - Parts list & shopping guide
- **[ARCHITECTURE.md](ARCHITECTURE.md)** - System architecture
- **[API.md](API.md)** - REST API reference
- **[docs/ALTERNATIVE_IMPLEMENTATIONS.md](docs/ALTERNATIVE_IMPLEMENTATIONS.md)** - C++/C#/Rust alternatives

---

## 🔧 Hardware Requirements

### Minimum Setup
- Raspberry Pi 3/4/5
- USB 5.1 surround sound card
- 8 push buttons connected to GPIO pins
- Speakers (5.1 setup or stereo)

**See [docs/HARDWARE_CHECKLIST.md](docs/HARDWARE_CHECKLIST.md) for complete parts list.**

### Automated Installation (Recommended)

**One-command installation on Raspberry Pi:**

```bash
# Clone the repository
cd ~
git clone https://github.com/yourusername/pi-golf-cart-controller.git
cd pi-golf-cart-controller

# Run automated installer
chmod +x scripts/install_pi2.sh
./scripts/install_pi2.sh
```

This will:
- ✅ Detect Raspberry Pi hardware
- ✅ Update system packages
- ✅ Install all dependencies (Python, Flask, Pygame, audio tools)
- ✅ Configure ALSA for USB 5.1 sound card
- ✅ Create all necessary directories
- ✅ Install systemd service
- ✅ Set up user permissions (audio, gpio groups)
- ✅ Display next steps

**After installation:**
1. Log out and log back in (for group permissions)
2. Add audio files (see below)
3. Run `./start.sh` to test
4. Enable auto-start: `sudo systemctl enable golfcart-audio`

See [scripts/README.md](scripts/README.md) for detailed installation documentation.

### Manual Setup

1. **Clone the repository**
```bash
git clone https://github.com/yourusername/pi-golf-cart-controller.git
cd pi-golf-cart-controller
```

2. **Run setup script**
```bash
./setup.sh
```

This auto-detects your platform:
- **Raspberry Pi:** Runs full installation with hardware setup
- **Development PC:** Installs basic dependencies for testing

3. **Add your audio files**
   - Place music tracks in `audio/music/`
   - Place sound effects in `audio/sfx/`
   - Place ambient sounds in `audio/ambient/`
   - Place voice files in `audio/voice/`

### Required Audio Files

#### Music (MP3/OGG):
- `eco_mode.mp3`
- `sport_mode.mp3`
- `party_mode.mp3`
- `boost_theme.mp3`

#### Sound Effects (WAV):
- `horn.wav`
- `boost_activate.wav`
- `startup.wav` (optional)
- `shutdown.wav` (optional)

#### Ambient (WAV/MP3):
- `nature.wav` (birds, wind, etc.)
- `engine_idle.wav` (engine sound)

## GPIO Pin Configuration

```python
GPIO_PINS = {
    'emergency_stop': 17,  # Emergency stop - kills all audio
    'horn': 27,            # Horn sound effect
    'boost': 22,           # Boost mode activation
    'mode_eco': 23,        # Switch to eco mode
    'mode_sport': 24,      # Switch to sport mode
    'mode_party': 25,      # Switch to party mode
    'volume_up': 5,        # Increase volume
    'volume_down': 6,      # Decrease volume
}
```

All buttons use **pull-up resistors** (button press = LOW).

## 5.1 Channel Mapping

```
Channel 0: Front Left
Channel 1: Front Right
Channel 2: Center
Channel 3: Subwoofer (LFE)
Channel 4: Rear Left (Surround Left)
Channel 5: Rear Right (Surround Right)
```

## Usage

### Running the Controller

**On Raspberry Pi:**
```bash
python src/main.py
```

**Development Mode (without Pi hardware):**
```bash
export DEV_MODE=True
python src/main.py
```

The system will:
1. Initialize all subsystems
2. Play startup sound (if available)
3. Set eco mode as default
4. Start API server on port 5000
5. Display "System Ready" message

### Button Controls

| Button | Action |
|--------|--------|
| Emergency Stop | Immediately stops all audio |
| Horn | Plays horn sound effect |
| Boost | Activates 5-second boost mode with boost theme |
| Mode Eco | Nature sounds, front speakers only |
| Mode Sport | Balanced audio, engine sounds |
| Mode Party | Full volume, bass boost, party music |
| Volume Up | Increase master volume by 5% |
| Volume Down | Decrease master volume by 5% |

### REST API Endpoints

**Status:**
```bash
# Get system status
curl http://localhost:5000/api/status
```

**Music Control:**
```bash
# Play music
curl -X POST http://localhost:5000/api/audio/music/play \
  -H "Content-Type: application/json" \
  -d '{"track": "party_mode.mp3", "volume": 0.8}'

# Stop music with fade
curl -X POST http://localhost:5000/api/audio/music/stop \
  -H "Content-Type: application/json" \
  -d '{"fade_out": 2000}'
```

**Sound Effects:**
```bash
# Play sound effect
curl -X POST http://localhost:5000/api/audio/sfx/play \
  -H "Content-Type: application/json" \
  -d '{"sound": "horn.wav", "volume": 1.0}'
```

**Volume Control:**
```bash
# Set master volume (0-100)
curl -X POST http://localhost:5000/api/audio/volume/master \
  -H "Content-Type: application/json" \
  -d '{"volume": 75}'

# Set music volume
curl -X POST http://localhost:5000/api/audio/volume/music \
  -H "Content-Type: application/json" \
  -d '{"volume": 50}'
```

**Surround Control:**
```bash
# Set balance (-50 to +50)
curl -X POST http://localhost:5000/api/audio/balance \
  -H "Content-Type: application/json" \
  -d '{"balance": -20}'

# Set fade (-50 to +50)
curl -X POST http://localhost:5000/api/audio/fade \
  -H "Content-Type: application/json" \
  -d '{"fade": 10}'

# Test all surround channels
curl -X POST http://localhost:5000/api/surround/test_all
```

**Mode Control:**
```bash
# Switch to eco mode
curl -X POST http://localhost:5000/api/mode/eco

# Switch to sport mode
curl -X POST http://localhost:5000/api/mode/sport

# Switch to party mode
curl -X POST http://localhost:5000/api/mode/party

# Activate boost
curl -X POST http://localhost:5000/api/boost
```

## Configuration

Edit `src/config.py` to customize:

- GPIO pin assignments
- Audio settings (sample rate, buffer size, etc.)
- Default volumes
- Mode settings (boost duration, ambient interval)
- Network settings (hostname, API port)
- System paths

## Development

### Mock GPIO for Testing

When not running on a Raspberry Pi, the system automatically uses mock GPIO that logs all operations to console:

```
[MOCK GPIO] Pin 17 setup as IN with pull-up
[MOCK GPIO] 🔘 Button PRESSED on pin 27
[MOCK GPIO] 🔘 Button RELEASED on pin 27
```

### Testing with Keyboard Simulation

```python
from mock_gpio import simulate_keyboard_to_gpio

# Map keyboard keys to GPIO pins
simulate_keyboard_to_gpio({
    'h': 27,  # Horn
    'b': 22,  # Boost
    'e': 23,  # Mode Eco
    's': 24,  # Mode Sport
    'p': 25,  # Mode Party
    '+': 5,   # Volume up
    '-': 6,   # Volume down
})
```

### Project Structure

```
pi-golf-cart-controller/
├── src/
│   ├── main.py                  # Main application entry point
│   ├── config.py                # Configuration settings
│   ├── gpio_controller.py       # GPIO button handling
│   ├── audio_mixer.py           # Audio playback system
│   ├── surround_controller.py   # 5.1 surround control
│   ├── api_server.py            # Flask REST API
│   └── mock_gpio.py             # Mock GPIO for development
├── audio/
│   ├── music/                   # Background music tracks
│   ├── sfx/                     # Sound effects
│   ├── ambient/                 # Ambient sounds
│   └── voice/                   # Voice notifications
├── logs/                        # Application logs
├── data/                        # Runtime data
├── requirements.txt             # Python dependencies
└── README.md                    # This file
```

## Troubleshooting

### Audio Issues

**No sound output:**
```bash
# Check ALSA devices
aplay -l

# Test audio card
speaker-test -c 6 -t wav

# Verify USB sound card
cat /proc/asound/cards
```

**Crackling/Popping:**
- Increase buffer size in `config.py`
- Reduce number of simultaneous sounds
- Check USB power supply

### GPIO Issues

**Buttons not responding:**
```bash
# Check GPIO status
gpio readall

# Test individual pin
gpio read 17
```

**Button bouncing:**
- Increase `DEBOUNCE_TIME` in `gpio_controller.py`
- Add hardware capacitors (0.1µF) to buttons

### API Issues

**Port already in use:**
```bash
# Find process using port 5000
sudo lsof -i :5000

# Change port in config.py
NETWORK['api_port'] = 5001
```

## Shutdown

**Graceful shutdown:**
- Press `Ctrl+C` or send SIGTERM
- System will:
  1. Fade out all audio (2 seconds)
  2. Play shutdown sound (if available)
  3. Stop API server
  4. Clean up GPIO
  5. Exit cleanly

## License

MIT License - see LICENSE file for details

## Contributing

Contributions welcome! Please open an issue or submit a pull request.

## Credits

Built with:
- [pygame](https://www.pygame.org/) - Audio playback
- [Flask](https://flask.palletsprojects.com/) - REST API
- [RPi.GPIO](https://pypi.org/project/RPi.GPIO/) - GPIO control
- [NumPy](https://numpy.org/) - Test tone generation

---

**Made with ❤️ for golf cart enthusiasts**
