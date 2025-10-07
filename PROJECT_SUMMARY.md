# Golf Cart Audio Controller - Project Summary

## 🎯 Project Overview

A complete Raspberry Pi-based audio control system for golf carts featuring:
- **8-button GPIO control** with hardware debouncing
- **5.1 surround sound** output with individual channel control
- **Multi-channel audio mixing** (8 simultaneous sounds)
- **REST API** for remote control
- **Three driving modes** (Eco, Sport, Party) plus Boost
- **Mock GPIO** for development without hardware

## 📁 Project Structure

```
pi-golf-cart-controller/
├── src/                          # Source code
│   ├── main.py                   # Main application (356 lines)
│   ├── config.py                 # Configuration (178 lines)
│   ├── gpio_controller.py        # GPIO button handling (341 lines)
│   ├── audio_mixer.py            # Audio playback system (597 lines)
│   ├── surround_controller.py    # 5.1 surround control (584 lines)
│   ├── api_server.py             # Flask REST API (433 lines)
│   └── mock_gpio.py              # Mock GPIO for dev (565 lines)
│
├── audio/                        # Audio files
│   ├── music/                    # Background music (MP3/OGG)
│   ├── sfx/                      # Sound effects (WAV)
│   ├── ambient/                  # Ambient sounds (WAV/MP3)
│   └── voice/                    # Voice notifications (WAV)
│
├── logs/                         # Application logs
├── data/                         # Runtime data
│
├── Documentation
│   ├── README.md                 # Full documentation
│   ├── QUICKSTART.md             # Quick start guide
│   ├── API.md                    # REST API reference
│   └── ARCHITECTURE.md           # System architecture
│
├── Setup & Deployment
│   ├── requirements.txt          # Python dependencies
│   ├── setup.sh                  # Installation script
│   ├── start.sh                  # Startup script
│   ├── golfcart-audio.service    # Systemd service
│   └── .gitignore                # Git ignore rules
│
└── test_system.py                # System test suite
```

## 🔧 Core Components

### 1. Configuration System (`config.py`)
- **178 lines** of centralized configuration
- GPIO pin assignments for 8 buttons
- Audio hardware settings (48kHz, 6ch, 1024 buffer)
- Default volumes and mode settings
- Network configuration (API port, hostname)
- Auto-directory creation
- Configuration validation

### 2. GPIO Controller (`gpio_controller.py`)
- **341 lines** of button input handling
- 8 buttons with pull-up resistors
- 300ms hardware + software debouncing
- Thread-safe callback registration
- State tracking (mode, boost, emergency stop)
- Context manager support
- Mock GPIO fallback

### 3. Audio Mixer (`audio_mixer.py`)
- **597 lines** of audio playback engine
- 5.1 surround sound (6 channels)
- 8 simultaneous mixing channels
- Channel allocation:
  - 0-1: Music (stereo, looping)
  - 2-5: Sound effects (one-shot)
  - 6: Ambient (looping)
  - 7: Voice (notifications)
- Audio ducking (auto volume reduction)
- Playlist management with shuffle
- Crossfading between tracks
- Sound caching for performance
- Volume control per category

### 4. Surround Controller (`surround_controller.py`)
- **584 lines** of 5.1 channel control
- Individual channel volume (0-100)
- Balance control (-50 to +50, L/R)
- Fade control (-50 to +50, F/R)
- Four presets:
  - Music: Balanced 5.1
  - Movies: Enhanced center + sub
  - Party: Max volume + bass
  - Eco: Front speakers only
- Test functions (individual, all, sweep)
- ALSA fallback for hardware control

### 5. API Server (`api_server.py`)
- **433 lines** of REST API
- Flask web server (background thread)
- 16 endpoints:
  - Status monitoring
  - Music/SFX control
  - Volume control (master, music, SFX)
  - Surround control (balance, fade)
  - Mode switching
  - Speaker testing
- CORS enabled
- JSON request/response
- Thread-safe controller access

### 6. Main Application (`main.py`)
- **356 lines** of application coordinator
- Startup sequence:
  - Initialize pygame
  - Initialize audio systems
  - Initialize GPIO
  - Start API server
  - Play startup sound
  - Set default mode
- Main loop (60 FPS):
  - Process pygame events
  - Update boost timer
  - Handle audio transitions
- Shutdown sequence:
  - Fade out audio
  - Play shutdown sound
  - Stop API server
  - Cleanup GPIO
  - Cleanup audio
- Signal handling (SIGINT/SIGTERM)
- Context manager support

### 7. Mock GPIO (`mock_gpio.py`)
- **565 lines** of GPIO emulation
- Complete RPi.GPIO API compatibility
- Console logging of all operations
- Pin state management
- Callback support with debouncing
- Auto-detection (Pi vs. dev machine)
- Keyboard simulation helper
- Thread-safe operations

## 📊 Statistics

### Code Metrics
- **Total Lines:** ~3,054 lines of Python code
- **Total Files:** 7 Python modules
- **Test Coverage:** System test suite included
- **Documentation:** 4 comprehensive markdown files

### Features
- **8 GPIO Buttons** with callbacks
- **5.1 Surround Sound** with individual control
- **8 Audio Channels** for simultaneous playback
- **16 REST API Endpoints**
- **4 Surround Presets**
- **3 Driving Modes** + Boost
- **4 Audio Categories** (music, SFX, ambient, voice)

### Supported Formats
- **Music:** MP3, OGG, WAV
- **SFX:** WAV, OGG
- **Ambient:** WAV, MP3, OGG
- **Voice:** WAV, OGG

## 🎮 Button Mapping

```
GPIO 17 → Emergency Stop  (kills all audio)
GPIO 27 → Horn           (plays horn.wav)
GPIO 22 → Boost          (5-second power mode)
GPIO 23 → Mode Eco       (front speakers, nature)
GPIO 24 → Mode Sport     (balanced, engine)
GPIO 25 → Mode Party     (full volume, bass)
GPIO  5 → Volume Up      (+5%)
GPIO  6 → Volume Down    (-5%)
```

## 🔊 5.1 Channel Mapping

```
Channel 0: Front Left
Channel 1: Front Right
Channel 2: Center
Channel 3: Subwoofer (LFE)
Channel 4: Rear Left
Channel 5: Rear Right
```

## 🌐 API Endpoints

```
GET  /api/status                - System status
GET  /api/health                - Health check

POST /api/audio/music/play      - Play music
POST /api/audio/music/stop      - Stop music
POST /api/audio/sfx/play        - Play SFX

POST /api/audio/volume/master   - Set master volume
POST /api/audio/volume/music    - Set music volume
POST /api/audio/volume/sfx      - Set SFX volume

POST /api/audio/balance         - Set L/R balance
POST /api/audio/fade            - Set F/R fade

POST /api/surround/test_all     - Test all channels

POST /api/mode/{eco|sport|party} - Set mode
POST /api/boost                 - Activate boost
```

## 🎵 Audio Files Required

### Music (audio/music/)
- `eco_mode.mp3` - Eco mode background
- `sport_mode.mp3` - Sport mode background
- `party_mode.mp3` - Party mode background
- `boost_theme.mp3` - Boost mode theme

### Sound Effects (audio/sfx/)
- `horn.wav` - Horn sound
- `boost_activate.wav` - Boost activation
- `startup.wav` - System startup (optional)
- `shutdown.wav` - System shutdown (optional)

### Ambient (audio/ambient/)
- `nature.wav` - Nature sounds (eco mode)
- `engine_idle.wav` - Engine sound (sport mode)

## 🚀 Quick Commands

```bash
# Setup
./setup.sh

# Start
./start.sh

# Test
python test_system.py

# Install service
sudo cp golfcart-audio.service /etc/systemd/system/
sudo systemctl enable golfcart-audio
sudo systemctl start golfcart-audio

# Check status
curl http://localhost:5000/api/status

# Test speakers
curl -X POST http://localhost:5000/api/surround/test_all
```

## 🔄 Data Flow

### Button Press → Audio
```
Physical button press
  ↓
GPIO interrupt (RPi.GPIO)
  ↓
Software debounce (300ms)
  ↓
Callback lookup
  ↓
Thread spawn (daemon)
  ↓
Callback execution
  ↓
State update (mode/volume/boost)
  ↓
Audio action (mixer)
  ↓
Surround adjustment
  ↓
Speaker output
```

### API Request → Audio
```
HTTP request
  ↓
Flask routing
  ↓
JSON parsing
  ↓
Validation
  ↓
Emergency stop check
  ↓
Controller method
  ↓
State update
  ↓
Audio action
  ↓
JSON response
```

## 🎯 Key Design Decisions

### Threading Model
- **Main thread:** Pygame loop (60 FPS)
- **GPIO thread:** Event detection
- **API thread:** Flask server (daemon)
- **Callback threads:** Button handlers (daemon)

### State Management
- **Thread-safe locks** on all shared state
- **Lock hierarchy** to prevent deadlocks
- **Copy-on-read** for complex state

### Error Handling
- **Graceful degradation:** Continue on non-critical errors
- **Comprehensive logging:** All errors logged with context
- **User feedback:** Console output for important events
- **Optional features:** Startup/shutdown sounds optional

### Performance Optimizations
- **Sound caching:** Load once, reuse
- **Low latency:** 1024 sample buffer
- **Thread pooling:** Daemon threads auto-cleanup
- **Efficient locks:** Minimal lock duration

## 🔒 Safety Features

- **Emergency stop:** Immediate audio kill
- **Debouncing:** Prevents rapid triggers
- **Thread safety:** All state protected
- **Graceful shutdown:** Proper cleanup
- **Error recovery:** Continue on failures

## 📦 Dependencies

### Python Packages
- `pygame==2.5.2` - Audio playback
- `Flask==3.0.0` - REST API
- `Flask-CORS==4.0.0` - CORS support
- `numpy==1.24.3` - Test tones
- `RPi.GPIO==0.7.1` - GPIO control

### System Packages
- `python3` - Python runtime
- `libasound2-dev` - ALSA development
- `libsdl2-dev` - SDL2 for pygame
- `alsa-utils` - Audio utilities

## 🧪 Testing

### Test Script (`test_system.py`)
- GPIO controller test
- Audio mixer test
- Surround controller test
- Integration test
- Mock GPIO simulation
- Automated test suite

### Manual Testing
- Button press simulation
- API endpoint testing
- Speaker testing
- Volume control testing
- Mode switching testing

## 📈 Future Enhancements

Potential features to add:
- [ ] Bluetooth audio input
- [ ] Web-based control panel UI
- [ ] LED visualizer integration
- [ ] GPS-based auto mode switching
- [ ] Voice command support
- [ ] OTA (Over-The-Air) updates
- [ ] Custom EQ per mode
- [ ] Audio streaming from phone

## 🎓 Learning Resources

### Documentation
- [README.md](README.md) - Complete user guide
- [QUICKSTART.md](QUICKSTART.md) - 5-minute setup
- [API.md](API.md) - API reference with examples
- [ARCHITECTURE.md](ARCHITECTURE.md) - System design deep-dive

### Code Comments
- All modules heavily documented
- Docstrings on all classes/methods
- Type hints throughout
- Inline comments for complex logic

## 🏆 Achievements

✅ Complete GPIO button system with debouncing
✅ Full 5.1 surround sound control
✅ Multi-channel audio mixing (8 channels)
✅ REST API with 16 endpoints
✅ Three driving modes + boost
✅ Mock GPIO for development
✅ Comprehensive documentation
✅ System test suite
✅ Systemd service integration
✅ Auto-startup on boot
✅ Graceful shutdown sequence
✅ Thread-safe architecture
✅ Error handling and logging
✅ Audio ducking system
✅ Playlist support
✅ Crossfading
✅ Balance and fade controls
✅ Speaker testing functions

## 📝 Summary

This is a **production-ready** golf cart audio control system with:
- **Professional code quality** (type hints, docstrings, error handling)
- **Comprehensive documentation** (4 markdown guides)
- **Easy deployment** (setup scripts, systemd service)
- **Developer-friendly** (mock GPIO, test suite)
- **Feature-rich** (16 API endpoints, 4 presets, 3 modes)
- **Safe and reliable** (thread-safe, graceful shutdown, emergency stop)

**Total Development:** ~3,000 lines of Python code + ~2,000 lines of documentation

**Ready to deploy and enjoy! 🏌️🎵**
