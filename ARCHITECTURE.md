# System Architecture

## Overview

The Golf Cart Audio Controller is a Raspberry Pi-based system that integrates physical button controls with a sophisticated multi-channel audio system and REST API.

## Component Diagram

```
┌─────────────────────────────────────────────────────────────┐
│                     Main Application                         │
│                      (main.py)                               │
└───────┬─────────────────┬─────────────────┬────────────────┘
        │                 │                 │
        ▼                 ▼                 ▼
┌──────────────┐  ┌──────────────┐  ┌──────────────┐
│     GPIO     │  │    Audio     │  │     API      │
│  Controller  │  │    Mixer     │  │   Server     │
└──────┬───────┘  └──────┬───────┘  └──────┬───────┘
       │                 │                 │
       │                 ▼                 │
       │         ┌──────────────┐          │
       │         │   Surround   │          │
       │         │  Controller  │          │
       │         └──────────────┘          │
       │                                   │
       ▼                                   ▼
┌──────────────┐                  ┌──────────────┐
│  8 Physical  │                  │   HTTP/REST  │
│   Buttons    │                  │   Clients    │
└──────────────┘                  └──────────────┘
```

## Modules

### 1. config.py
**Purpose:** Centralized configuration management

**Contains:**
- GPIO pin assignments
- Audio hardware settings (48kHz, 6ch, 1024 buffer)
- Default volumes and limits
- Mode configurations
- Network settings (hostname, API port)
- System paths (audio, logs, data)
- Development mode flag

**Key Features:**
- Auto-directory creation
- Configuration validation
- Helper functions for paths and mode configs

### 2. gpio_controller.py
**Purpose:** Hardware button input handling

**Features:**
- 8 input buttons with pull-up resistors
- Hardware + software debouncing (300ms)
- Thread-safe callback registration system
- State tracking (mode, boost, emergency stop)

**Button Events:**
- `emergency_stop`, `horn`, `boost`
- `mode_eco`, `mode_sport`, `mode_party`
- `volume_up`, `volume_down`

**State Management:**
- Current mode (eco/sport/party)
- Boost active flag with timer
- Emergency stop flag

### 3. audio_mixer.py
**Purpose:** Multi-channel audio playback engine

**Features:**
- 5.1 surround sound (48kHz, 6 channels)
- 8 simultaneous mixing channels
- Audio ducking (automatic volume reduction)
- Playlist management with shuffle
- Crossfading between tracks

**Channel Allocation:**
```
0-1: Music (stereo pair, looping)
2-5: Sound effects (one-shot)
6:   Ambient (looping background)
7:   Voice (notifications)
```

**Audio Categories:**
- Music: Background tracks (MP3/OGG)
- SFX: Sound effects (WAV)
- Ambient: Environmental sounds (WAV/MP3)
- Voice: Notifications (WAV)

**Advanced Features:**
- Audio file caching for performance
- Automatic ducking when voice/SFX plays
- Volume per category + master
- Thread-safe operations

### 4. surround_controller.py
**Purpose:** 5.1 surround sound control and positioning

**Features:**
- Individual channel volume control (0-100)
- Balance control (-50 to +50, left/right)
- Fade control (-50 to +50, front/rear)
- Master volume and mute
- Audio presets per mode

**Channel Mapping:**
```
0: Front Left
1: Front Right
2: Center
3: Subwoofer (LFE)
4: Rear Left
5: Rear Right
```

**Presets:**
- **Music:** Balanced 5.1, reduced bass
- **Movies:** Enhanced center + subwoofer
- **Party:** All channels max, heavy bass
- **Eco:** Front speakers only (power saving)

**Test Functions:**
- Test individual channels
- Test all channels sequentially
- Surround sweep (rotation effect)

**Hardware Fallback:**
- ALSA amixer integration for hardware control
- Automatic detection and application

### 5. api_server.py
**Purpose:** REST API for remote control

**Architecture:**
- Flask web server
- Runs in background thread (daemon)
- Thread-safe controller access
- CORS enabled for web interfaces

**Endpoints:**

```
GET  /api/status           - System status
GET  /api/health           - Health check

POST /api/audio/music/play - Play music
POST /api/audio/music/stop - Stop music
POST /api/audio/sfx/play   - Play sound effect

POST /api/audio/volume/master - Set master volume
POST /api/audio/volume/music  - Set music volume
POST /api/audio/volume/sfx    - Set SFX volume

POST /api/audio/balance    - Set L/R balance
POST /api/audio/fade       - Set F/R fade

POST /api/surround/test_all - Test all channels

POST /api/mode/{mode}      - Set mode (eco/sport/party)
POST /api/boost            - Activate boost
```

**Security:**
- Listens on all interfaces (0.0.0.0)
- No authentication (LAN-only deployment)
- Emergency stop protection

### 6. mock_gpio.py
**Purpose:** GPIO emulation for development

**Features:**
- Complete RPi.GPIO API compatibility
- Console logging of all operations
- Pin state management
- Callback support with debouncing
- Auto-detection (Pi vs. development machine)

**Simulation:**
- `simulate_button_press(pin)` - Trigger callbacks
- `simulate_button_release(pin)` - Release simulation
- Keyboard mapping for interactive testing

**Installation:**
- `install_mock_gpio()` - Installs as RPi.GPIO module
- Automatic fallback on import failure

### 7. main.py
**Purpose:** Main application coordinator

**Lifecycle:**

1. **Startup Sequence:**
   ```
   Print banner
   → Initialize pygame
   → Initialize audio mixer
   → Initialize surround controller
   → Initialize GPIO controller
   → Start API server
   → Play startup.wav (optional)
   → Set eco mode
   → Print "System Ready"
   ```

2. **Main Loop (60 FPS):**
   ```
   while running:
       delta_time = clock.tick(60) / 1000.0
       Process pygame events
       Update boost timer
       Update audio transitions
   ```

3. **Shutdown Sequence:**
   ```
   Print "Shutting down"
   → Fade out all audio (2 seconds)
   → Play shutdown.wav (optional)
   → Stop API server
   → Cleanup GPIO
   → Cleanup audio
   → Quit pygame
   → Print "Shutdown complete"
   ```

**Signal Handling:**
- SIGINT (Ctrl+C) → Graceful shutdown
- SIGTERM (systemd) → Graceful shutdown

## Data Flow

### Button Press Flow
```
Physical button press
  → GPIO hardware interrupt
  → Software debouncing
  → Callback lookup
  → Thread spawning
  → Callback execution
  → State update
  → Audio action
```

### Audio Playback Flow
```
Play request
  → File lookup (with extension detection)
  → Load from cache or disk
  → Channel allocation
  → Volume calculation (category * master)
  → Auto-ducking (if needed)
  → pygame.mixer playback
  → Callback on completion
```

### API Request Flow
```
HTTP request
  → Flask routing
  → JSON parsing
  → Parameter validation
  → Emergency stop check
  → Controller method call
  → State update
  → JSON response
```

## Threading Model

### Main Thread
- Pygame event loop (60 FPS)
- Boost timer updates
- Audio transition management

### GPIO Thread
- Event detection (RPi.GPIO interrupt-driven)
- Callback execution (spawns sub-threads)

### API Thread
- Flask web server (daemon thread)
- Request handling (thread pool)

### Callback Threads
- Button callback execution (daemon threads)
- Non-blocking, fire-and-forget

## State Management

### Shared State
All state is protected by locks:

**GPIOController:**
```python
_state_lock          # Mode, boost, emergency stop
_callback_lock       # Callback registry
_debounce_lock       # Debounce timing
```

**AudioMixer:**
```python
_volume_lock         # Volume levels
_music_lock          # Music state
_playlist_lock       # Playlist state
_cache_lock          # Sound cache
```

**SurroundController:**
```python
_lock                # All surround state
```

## Configuration Management

### config.py Structure
```python
GPIO_PINS = {pin_assignments}
AUDIO_SETTINGS = {hardware_config}
VOLUME_DEFAULTS = {default_volumes}
MODE_SETTINGS = {mode_config}
NETWORK = {api_config}
PATHS = {directory_structure}
```

### Runtime State
```python
GolfCartController:
  current_mode: str
  master_volume: int (0-100)
  boost_active: bool
  boost_timer_start: float
  emergency_stopped: bool
```

## Error Handling

### Philosophy
- **Graceful degradation:** Continue operation if possible
- **Logging:** All errors logged with context
- **User feedback:** Console output for critical issues
- **Optional features:** Startup/shutdown sounds optional

### Patterns

**Audio Files:**
```python
try:
    audio.play_sfx('sound.wav')
except FileNotFoundError:
    logger.warning("Sound file not found")
    # Continue without playing
```

**Hardware:**
```python
try:
    import RPi.GPIO as GPIO
except ImportError:
    # Fall back to mock GPIO
    from mock_gpio import install_mock_gpio
    install_mock_gpio()
```

## Performance Considerations

### Audio
- **Caching:** Sounds loaded once, reused
- **Buffer size:** 1024 samples (low latency)
- **Sample rate:** 48kHz (high quality)
- **Channels:** 8 simultaneous sounds

### Threading
- **60 FPS:** Main loop runs at 60Hz
- **Non-blocking:** Callbacks run in threads
- **Daemon threads:** Auto-cleanup on exit

### Memory
- **Sound cache:** In-memory for fast access
- **Playlist order:** Pre-computed shuffle
- **Log rotation:** 10MB max, 5 backups

## Deployment

### Development
```bash
export DEV_MODE=True
python src/main.py
```

### Production
```bash
./start.sh
# or
sudo systemctl start golfcart-audio
```

### Testing
```bash
python test_system.py
```

## Extension Points

### Adding New Buttons
1. Add GPIO pin to `config.py`
2. Add event to `GPIOController.SUPPORTED_EVENTS`
3. Register callback in `main.py`
4. Implement handler method

### Adding New Modes
1. Add mode name to `config.MODES`
2. Implement preset in `SurroundController`
3. Add music/ambient for mode
4. Add API endpoint (optional)

### Adding New Audio Categories
1. Add subdirectory to `AUDIO_SUBDIRS`
2. Add default volume to `VOLUME_DEFAULTS`
3. Add mixer method in `AudioMixer`
4. Add API endpoint (optional)

## Security Considerations

### Network
- API binds to 0.0.0.0 (all interfaces)
- No authentication (LAN-only)
- CORS enabled (for web UIs)

### GPIO
- Pull-up resistors (button = LOW)
- Debouncing prevents rapid triggers
- Emergency stop has priority

### File System
- Audio files from trusted directories only
- No user-supplied paths in API
- Log rotation prevents disk fill

## Troubleshooting

### Debug Mode
```python
LOGGING['level'] = 'DEBUG'
```

### Mock GPIO
```python
DEV_MODE = True
# or
from mock_gpio import install_mock_gpio
```

### API Testing
```bash
curl http://localhost:5000/api/status
```

### Audio Testing
```bash
speaker-test -c 6 -t wav
```

## Dependencies

### Python
- pygame (audio)
- Flask (API)
- numpy (test tones)
- RPi.GPIO (hardware, Pi only)

### System
- ALSA (audio drivers)
- libSDL2 (pygame backend)
- systemd (optional, auto-start)

## Future Enhancements

### Potential Features
- [ ] Bluetooth audio input
- [ ] Web-based control panel
- [ ] Audio visualizer (LEDs)
- [ ] GPS-based auto mode switching
- [ ] Voice commands
- [ ] OTA updates
- [ ] Audio recording/playback
- [ ] Multi-cart sync

---

**Architecture designed for:**
- Reliability (thread-safe, error handling)
- Performance (caching, threading)
- Maintainability (modular, documented)
- Extensibility (clear interfaces)
