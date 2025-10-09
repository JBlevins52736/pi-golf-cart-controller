# Golf Cart Sound Library Guide

Complete guide to the sound system with pitch shifting, Mario Kart-style effects, and audio layering.

## Audio Layer System

### Priority Hierarchy (High to Low)

```
┌─────────────────────────────────────────┐
│ 1. MUSIC (Bluetooth/Streaming)          │  ← User music input ONLY
│    - Reserved for phone/tablet audio    │
│    - No pitch shifting                  │
│    - Volume: 80% default                │
├─────────────────────────────────────────┤
│ 2. VOICE (Announcements)                │  ← Critical notifications
│    - GPS directions                     │
│    - Warning messages                   │
│    - Volume: 100% (always loud & clear) │
├─────────────────────────────────────────┤
│ 3. SFX (Cart Sounds)                    │  ← Mario Kart-style
│    - Horn                               │
│    - Coins                              │
│    - Boost activation                   │
│    - Drift sounds                       │
│    - WITH pitch shifting                │
│    - Volume: 80% default                │
├─────────────────────────────────────────┤
│ 4. AMBIENT (Background Cart Noise)      │  ← Engine sounds
│    - Engine idle/running                │
│    - Speed-based pitch shifting         │
│    - Ducks to 30% when Bluetooth plays  │
│    - Volume: 30-40% default             │
└─────────────────────────────────────────┘
```

### Layer Mixing Behavior

| Scenario | Music | Voice | SFX | Ambient |
|----------|-------|-------|-----|---------|
| **Idle** | Silent | Silent | Silent | 40% (engine idle) |
| **Driving** | Silent | Silent | Occasional | 40% (engine + pitch) |
| **Bluetooth Music** | 80% | Silent | Occasional | 30% (ducked) |
| **Horn Pressed** | 80% | Silent | 80% (horn) | 30% |
| **Boost Mode** | Themed music | Silent | 80% (boost SFX) | 50% (high-pitch engine) |
| **Voice Navigation** | 50% (ducked) | 100% | Silent | 20% (ducked) |

---

## Pitch Shifting System

### How It Works

**Pitch Shifting** = Change tone **without** changing speed
- Higher pitch = Sounds faster/more energetic (but same tempo)
- Lower pitch = Sounds slower/heavier (but same tempo)

**Ambient/Engine Sounds** automatically pitch shift based on cart speed:
```
Speed 0%   (Idle)   → Engine at 1.0x pitch (440 Hz)
Speed 20%  (Slow)   → Engine at 1.15x pitch (506 Hz) ↑
Speed 50%  (Medium) → Engine at 1.30x pitch (572 Hz) ↑↑
Speed 75%  (Fast)   → Engine at 1.50x pitch (660 Hz) ↑↑↑
Speed 100% (Boost)  → Engine at 1.75x pitch (770 Hz) ↑↑↑↑
```

### Installation

```bash
# Install pitch shifting libraries
pip install librosa soundfile scipy

# Or use requirements.txt
pip install -r requirements.txt
```

### Pre-Processing Audio Files

Generate pitch-shifted variations for boost mode:

```python
from audio_mixer import AudioMixer

audio = AudioMixer()

# Pre-process all music files with "boost" preset
# Creates: audio/music/pitched_boost/
audio.preprocess_audio_files(preset='boost', file_pattern='*.mp3')
```

This creates higher-pitched versions of all music for boost mode!

---

## Mario Kart-Style Sounds

### Required Sound Files

Place these files in `audio/sfx/`:

| File | Description | Example Use |
|------|-------------|-------------|
| **coin.wav** | Coin collection sound | Played when... collecting coins, completing laps, achievements |
| **horn.wav** | Horn/beep sound | Horn button press |
| **boost_activate.wav** | Boost power-up sound | Boost mode activation |
| **drift.wav** | Tire skid/drift sound | Sharp turns, drifting |

### Engine Sound Variations

The system automatically generates engine variations from one base file!

**Setup:**

1. Place base engine sound:
   ```
   audio/ambient/engine_idle.wav
   ```

2. Load cart sounds (done automatically on startup):
   ```python
   audio.load_cart_sounds()
   ```

3. System generates 6 variations:
   ```
   audio/ambient/engine_variations/
   ├── engine_idle_idle.wav    (1.0x pitch)
   ├── engine_idle_slow.wav    (1.15x pitch)
   ├── engine_idle_medium.wav  (1.30x pitch)
   ├── engine_idle_fast.wav    (1.50x pitch)
   ├── engine_idle_boost.wav   (1.75x pitch)
   └── engine_idle_turbo.wav   (2.0x pitch)
   ```

### Usage Examples

```python
from audio_mixer import AudioMixer

audio = AudioMixer()

# Load cart sounds
audio.load_cart_sounds()

# Start engine at idle
audio.start_engine_sound()

# Accelerate cart (engine pitch increases automatically)
audio.set_cart_speed(0.0)   # Idle
audio.set_cart_speed(0.5)   # Medium speed → engine pitches up
audio.set_cart_speed(1.0)   # Max speed → highest pitch engine

# Play Mario Kart sounds
audio.play_coin_sound()     # Cha-ching!
audio.play_drift_sound()    # Skrrrt!
audio.play_horn()           # Beep beep!

# Stop engine
audio.stop_engine_sound()
```

---

## Complete Sound File Structure

```
audio/
├── music/                      # USER MUSIC (Bluetooth plays here)
│   ├── eco_mode.mp3            # Calm background music
│   ├── sport_mode.mp3          # Energetic music
│   ├── party_mode.mp3          # Party music
│   ├── boost_theme.mp3         # Boost mode theme
│   └── pitched_boost/          # Auto-generated pitch-shifted versions
│       ├── eco_mode.wav        # Eco mode +2 semitones
│       ├── sport_mode.wav      # Sport mode +2 semitones
│       └── boost_theme.wav     # Boost theme +2 semitones
│
├── sfx/                        # CART SOUNDS (Mario Kart-style)
│   ├── horn.wav                # Horn button
│   ├── coin.wav                # Coin collection
│   ├── boost_activate.wav      # Boost power-up
│   ├── drift.wav               # Drift/skid sound
│   ├── startup.wav             # System startup (optional)
│   └── shutdown.wav            # System shutdown (optional)
│
├── ambient/                    # BACKGROUND CART NOISE
│   ├── engine_idle.wav         # Base engine sound (required)
│   ├── nature.wav              # Nature ambient (optional)
│   ├── rain.wav                # Rain ambient (optional)
│   └── engine_variations/      # Auto-generated engine variations
│       ├── engine_idle_idle.wav
│       ├── engine_idle_slow.wav
│       ├── engine_idle_medium.wav
│       ├── engine_idle_fast.wav
│       ├── engine_idle_boost.wav
│       └── engine_idle_turbo.wav
│
└── voice/                      # VOICE ANNOUNCEMENTS (optional)
    ├── gps_turn_left.wav       # Navigation prompts
    ├── warning_low_battery.wav # System warnings
    └── achievement_lap.wav     # Achievement sounds
```

---

## Speed-Based Audio

### How Speed Affects Sound

The cart speed (0.0 to 1.0) controls:

1. **Engine Pitch** - Higher speed = higher pitch engine
2. **Which Engine Variation Plays** - Seamless transitions between variations
3. **Ambient Ducking** - When Bluetooth music plays, ambient quiets

### Integration Example

```python
# In your main loop or speed controller:

def update_cart_audio(current_speed_mph):
    """Update audio based on cart speed."""

    # Convert MPH to normalized speed (0.0 to 1.0)
    # Assuming max speed is 15 MPH
    MAX_SPEED = 15.0
    normalized_speed = min(current_speed_mph / MAX_SPEED, 1.0)

    # Update audio system
    audio.set_cart_speed(normalized_speed)

    # Engine pitch will automatically adjust!

# Example speeds:
update_cart_audio(0)    # Idle → engine_idle_idle.wav
update_cart_audio(5)    # 5 MPH → engine_idle_slow.wav (higher pitch)
update_cart_audio(10)   # 10 MPH → engine_idle_fast.wav (even higher)
update_cart_audio(15)   # 15 MPH → engine_idle_boost.wav (highest pitch)
```

---

## Bluetooth vs Cart Sounds

### Clear Separation

**BLUETOOTH/MUSIC Layer:**
- ✅ Used **ONLY** for user music (phone/tablet streaming)
- ✅ No interference with cart sounds
- ✅ No pitch shifting (music stays at original pitch)
- ✅ Duck ambient when playing (ambient → 30%)

**CART SOUNDS (SFX + Ambient):**
- ✅ Horn, coins, drift, engine sounds
- ✅ WITH pitch shifting based on speed
- ✅ Play alongside Bluetooth music
- ✅ Independent volume control

### Example Scenario

```
User plays Spotify from phone:
├─ Bluetooth music plays at 80%      (Music Layer)
├─ Ambient engine ducks to 30%       (Ambient Layer - pitched)
├─ User presses horn                 (SFX Layer - plays over music)
└─ User collects coin                (SFX Layer - plays over music)

Result: Music + Engine (quiet) + Horn/Coin sounds all playing together!
```

---

## API Integration

### REST API Endpoints

```bash
# Set cart speed
curl -X POST http://localhost:5000/api/cart/speed \
  -H "Content-Type: application/json" \
  -d '{"speed": 0.75}'

# Play cart sounds
curl -X POST http://localhost:5000/api/cart/sounds/coin
curl -X POST http://localhost:5000/api/cart/sounds/drift
curl -X POST http://localhost:5000/api/cart/sounds/horn

# Start/stop engine
curl -X POST http://localhost:5000/api/cart/engine/start
curl -X POST http://localhost:5000/api/cart/engine/stop

# Get cart status
curl http://localhost:5000/api/cart/status
```

### Python API

```python
from audio_mixer import AudioMixer

audio = AudioMixer()

# Initialize cart sounds
audio.load_cart_sounds()

# Control engine
audio.start_engine_sound()
audio.set_cart_speed(0.6)  # 60% speed

# Play effects
audio.play_coin_sound()
audio.play_drift_sound()

# Stop engine
audio.stop_engine_sound()
```

---

## Creating Your Own Sounds

### Recording Engine Sounds

1. **Record base engine at idle** (1-2 seconds, looping)
   - Format: WAV, 48kHz, mono or stereo
   - Clean loop (seamless when repeated)

2. **Let the system generate variations**
   ```python
   audio.load_cart_sounds('audio/ambient/my_engine.wav')
   ```

3. **System creates 6 pitch variations automatically!**

### Recording Sound Effects

**Coin Sound:**
- Short, bright, satisfying "ding" or "chime"
- 0.3-0.5 seconds
- Example: Bell hit, xylophone note, cash register

**Horn Sound:**
- Clear, attention-grabbing beep
- 0.5-1.0 seconds
- Example: Car horn, bicycle bell, airhorn

**Boost Sound:**
- Ascending, energetic "whoosh" or "power-up"
- 1-2 seconds
- Example: Rocket boost, turbo spin-up

**Drift Sound:**
- Tire screech or skid
- 0.5-1.5 seconds (can loop)
- Example: Rubber on pavement, brake squeal

---

## Advanced Features

### Custom Pitch Shift Presets

```python
from pitch_shifter import PitchShiftPreset, PitchShifter

# Create custom preset
my_preset = PitchShiftPreset(
    name='ultra_boost',
    semitones=4.0,      # 4 semitones up
    tempo_factor=1.3,   # 30% faster
    description='Ultra fast boost mode'
)

# Apply to file
shifter = PitchShifter()
shifter.pitch_shift_file(
    Path('audio/music/boost_theme.mp3'),
    Path('audio/music/boost_theme_ultra.wav'),
    semitones=4.0,
    tempo_factor=1.3
)
```

### Batch Processing

```python
# Process entire directory
shifter.batch_process_directory(
    input_dir=Path('audio/music'),
    output_dir=Path('audio/music/boosted'),
    semitones=2.0,      # +2 semitones
    tempo_factor=1.15,  # 15% faster
    file_pattern='*.mp3'
)
```

---

## Troubleshooting

### No Pitch Shifting

**Problem:** Sounds play but don't pitch shift

**Solution:**
```bash
# Install librosa
pip install librosa soundfile scipy

# Verify installation
python -c "import librosa; print('librosa OK')"
```

### Engine Sounds Not Loading

**Problem:** `engine_idle.wav` not found

**Solution:**
```bash
# Check file exists
ls audio/ambient/engine_idle.wav

# Or use custom engine file
audio.load_cart_sounds(Path('audio/ambient/my_engine.wav'))
```

### Choppy Engine Transitions

**Problem:** Engine sound clicks when changing speed

**Solution:**
- Use longer engine samples (2-3 seconds minimum)
- Ensure clean loops (use Audacity's "Find Zero Crossings")
- Increase crossfade duration in code

---

## Performance Tips

### Pre-process vs Real-time

**Pre-processing (Recommended):**
- ✅ Generate variations once during setup
- ✅ Fast playback (no CPU overhead)
- ✅ High quality (librosa's best algorithm)

**Real-time:**
- ⚠️ CPU-intensive
- ⚠️ May cause audio glitches on slower systems
- ✅ Dynamic (can adjust on the fly)

**Best Practice:**
```python
# Setup (once):
audio.load_cart_sounds()  # Generates variations

# Runtime (real-time):
audio.set_cart_speed(0.7)  # Just switches between pre-generated files
```

---

## Sound Design Tips

### Creating Great Cart Sounds

**Engine:**
- Use real golf cart or small engine recording
- Or synthesize using white noise + low-pass filter
- Make it loop seamlessly
- Keep it subtle (not too loud or annoying)

**Coins:**
- Bright, high-pitched, short
- Multiple coin sounds for variety
- Slightly randomize pitch each play

**Horn:**
- Distinctive but not obnoxious
- Match the cart's character (fun vs serious)
- Consider using actual golf cart horn

**Boost:**
- Energetic, ascending pitch
- Creates excitement and urgency
- Mix whoosh + power hum + musical rise

---

## Files Created

| File | Purpose |
|------|---------|
| [src/pitch_shifter.py](src/pitch_shifter.py) | Pitch shifting engine |
| [src/audio_mixer.py](src/audio_mixer.py) | Integrated cart sounds + layers |
| [requirements.txt](requirements.txt) | Added librosa dependencies |

---

## Summary

✅ **4 Audio Layers** - Music (BT), Voice, SFX (cart), Ambient (engine)
✅ **Pitch Shifting** - Speed-based engine sounds
✅ **Mario Kart Sounds** - Coins, drift, boost, horn
✅ **Auto-generation** - 6 engine variations from 1 file
✅ **Bluetooth Reserved** - Music layer for user audio only
✅ **Independent Control** - Each layer has separate volume

**Next:** Add your sound files and enjoy Mario Kart-style audio on your golf cart! 🏎️🎵

For more info:
- [README.md](README.md) - Main documentation
- [BLUETOOTH_SETUP.md](BLUETOOTH_SETUP.md) - Bluetooth audio guide
- [API.md](API.md) - API reference
