# 🚀 Quick Start Guide
## Golf Cart Audio Controller

Get up and running in minutes!

---

## 📱 Development/Testing (Windows/Mac/Linux)

Perfect for testing the software before Raspberry Pi deployment!

### 1. Install Dependencies

**Windows:**
```bash
scripts\INSTALL_DEPENDENCIES.cmd
```

**Linux/Mac:**
```bash
chmod +x scripts/install_dependencies.sh
./scripts/install_dependencies.sh
```

### 2. Generate Test Audio

```bash
python3 scripts/generate_test_audio.py
```

### 3. Run Application

**Windows:**
```bash
scripts\RUN_APPLICATION.cmd
```

**Linux/Mac:**
```bash
python3 src/main.py
```

### 4. Open Web Interface

Open your browser to: **http://localhost:5000**

You can now test the GUI with your computer speakers! 🎵

---

## 🍓 Raspberry Pi Deployment

### Quick Install (One Command)

```bash
cd ~
git clone https://github.com/YOUR_USERNAME/pi-golf-cart-controller.git
cd pi-golf-cart-controller
chmod +x scripts/install_pi2.sh
./scripts/install_pi2.sh
```

The installer will:
- ✅ Update system packages
- ✅ Install all dependencies
- ✅ Configure audio hardware
- ✅ Setup GPIO access
- ✅ Generate test audio files
- ✅ Run verification tests

**Reboot after installation!**

### 3. Add Audio Files

**Required files:**
```bash
# Music (place in audio/music/)
audio/music/eco_mode.mp3
audio/music/sport_mode.mp3
audio/music/party_mode.mp3
audio/music/boost_theme.mp3

# Sound effects (place in audio/sfx/)
audio/sfx/horn.wav
audio/sfx/boost_activate.wav

# Ambient (place in audio/ambient/)
audio/ambient/nature.wav
audio/ambient/engine_idle.wav
```

**Optional files:**
```bash
audio/sfx/startup.wav
audio/sfx/shutdown.wav
```

### 4. Connect Hardware

**Buttons (with pull-up resistors):**
```
GPIO 17 → Emergency Stop
GPIO 27 → Horn
GPIO 22 → Boost
GPIO 23 → Mode Eco
GPIO 24 → Mode Sport
GPIO 25 → Mode Party
GPIO  5 → Volume Up
GPIO  6 → Volume Down
```

**Each button connects:**
```
Button → GPIO Pin
Other side → Ground
```

**USB Sound Card:**
```bash
# Plug in USB 5.1 sound card
# Verify it's detected
aplay -l

# Should show as card 1
```

### 5. Test the System

```bash
# Test without hardware
python3 test_system.py

# Should show all tests passing
```

### 6. Run!

```bash
# Start the controller
./start.sh
```

You should see:
```
========================================
🏌️  Golf Cart Audio System Starting...
========================================

✅ System Ready - Press buttons or use API
   API: http://localhost:5000/api/status
========================================
```

## First Time Use

### Test Buttons
Press each button to verify it works:
1. **Horn** - Should hear horn sound
2. **Volume Up/Down** - Should see volume changes
3. **Mode Buttons** - Should switch modes
4. **Boost** - Should activate boost mode for 5 seconds

### Test API
```bash
# In another terminal, test the API
curl http://localhost:5000/api/status

# Play horn via API
curl -X POST http://localhost:5000/api/audio/sfx/play \
  -H "Content-Type: application/json" \
  -d '{"sound": "horn.wav"}'
```

### Test Surround Sound
```bash
# Test all speakers
curl -X POST http://localhost:5000/api/surround/test_all
```

You should hear a tone from each speaker in sequence.

## Common Issues

### "No audio output"

**Check ALSA configuration:**
```bash
# List audio devices
aplay -l

# Test speaker
speaker-test -c 6 -t wav

# Check volume
alsamixer
```

**Solution:**
```bash
# Set USB card as default
nano ~/.asoundrc

# Add:
pcm.!default {
    type hw
    card 1
}
```

### "Buttons not working"

**Check GPIO:**
```bash
# Install wiringPi
sudo apt-get install wiringpi

# Check pin status
gpio readall
```

**Solution:**
- Verify wiring (button → GPIO, button → GND)
- Check pull-up resistor configuration
- Test with multimeter

### "Module not found"

**Solution:**
```bash
# Activate virtual environment
source venv/bin/activate

# Reinstall dependencies
pip install -r requirements.txt
```

### "Permission denied on GPIO"

**Solution:**
```bash
# Add user to gpio group
sudo usermod -a -G gpio pi

# Logout and login again
```

## Advanced Configuration

### Auto-Start on Boot

```bash
# Install systemd service
sudo cp golfcart-audio.service /etc/systemd/system/
sudo systemctl daemon-reload
sudo systemctl enable golfcart-audio
sudo systemctl start golfcart-audio

# Check status
sudo systemctl status golfcart-audio

# View logs
sudo journalctl -u golfcart-audio -f
```

### Custom Configuration

Edit `src/config.py` to customize:

```python
# Change GPIO pins
GPIO_PINS = {
    'horn': 18,  # Changed from 27
    # ... etc
}

# Change volumes
VOLUME_DEFAULTS = {
    'master': 80,  # Changed from 70
    'music': 40,   # Changed from 30
    # ... etc
}

# Change API port
NETWORK = {
    'api_port': 8080,  # Changed from 5000
}
```

### Development Mode

Test on PC/Mac without Raspberry Pi:

```bash
export DEV_MODE=True
python src/main.py
```

Mock GPIO will log all operations to console.

## Next Steps

### 1. Create Playlists
```python
# In Python
from audio_mixer import AudioMixer

audio = AudioMixer()
audio.create_playlist('morning', [
    'track1.mp3',
    'track2.mp3',
    'track3.mp3'
])
audio.play_playlist('morning', shuffle=True)
```

### 2. Build Web Interface
Use the REST API to create a web dashboard:
```html
<!DOCTYPE html>
<html>
<body>
  <button onclick="setMode('party')">Party Mode</button>
  <button onclick="activateBoost()">Boost!</button>

  <script>
    const API = 'http://raspberrypi:5000/api';

    function setMode(mode) {
      fetch(`${API}/mode/${mode}`, {method: 'POST'});
    }

    function activateBoost() {
      fetch(`${API}/boost`, {method: 'POST'});
    }
  </script>
</body>
</html>
```

### 3. Add Custom Sounds
Record your own sounds and add them to the audio directories:
```bash
# Record 5 seconds of audio
arecord -d 5 -f cd custom.wav

# Move to SFX directory
mv custom.wav audio/sfx/

# Play via API
curl -X POST http://localhost:5000/api/audio/sfx/play \
  -H "Content-Type: application/json" \
  -d '{"sound": "custom.wav"}'
```

## Tips & Tricks

### Volume Control
- Master volume affects ALL audio
- Individual category volumes (music, SFX, ambient) are relative to master
- Balance/fade are independent of volume

### Modes
- **Eco:** Best for quiet cruising, battery saving
- **Sport:** Balanced audio, good for most situations
- **Party:** Maximum volume and bass, for fun times
- **Boost:** Temporary power mode, auto-deactivates

### API Usage
- API runs on port 5000 by default
- Access from any device on the same network
- Use for remote control or automation

### Audio Ducking
- Music automatically reduces when SFX or voice plays
- Ducking amount: 50% (configurable in audio_mixer.py)
- Auto-restore after sound finishes

## Troubleshooting Commands

```bash
# Check if service is running
sudo systemctl status golfcart-audio

# View logs
tail -f logs/golfcart.log

# Test GPIO
python3 -c "import RPi.GPIO as GPIO; GPIO.setmode(GPIO.BCM); print('GPIO OK')"

# Test audio
speaker-test -c 6 -t wav -l 1

# Test API
curl http://localhost:5000/api/health

# Kill stuck process
pkill -f main.py
```

## Getting Help

1. Check logs: `logs/golfcart.log`
2. Run test script: `python test_system.py`
3. Review documentation:
   - [README.md](README.md) - Full documentation
   - [API.md](API.md) - API reference
   - [ARCHITECTURE.md](ARCHITECTURE.md) - System design
4. Open an issue on GitHub

## Safety

⚠️ **Emergency Stop Button:**
- Always wire emergency stop button first
- Test it before driving
- It immediately stops ALL audio

⚠️ **Volume Levels:**
- Start with low volume and increase gradually
- High volumes can damage speakers
- Use hearing protection if needed

⚠️ **Wiring:**
- Double-check all GPIO connections
- Use proper resistors
- Insulate all connections

## Have Fun! 🏌️🎵

You're now ready to enjoy your golf cart audio system!

- Press buttons to control audio
- Use the API for remote control
- Customize to your preferences
- Share your setup with others!

**Happy golfing! ⛳**
