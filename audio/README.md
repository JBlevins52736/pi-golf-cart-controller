

# Audio Files Guide

This directory contains all audio files for the Golf Cart Audio Controller.

## Directory Structure

```
audio/
├── music/          # Background music tracks
│   ├── eco_mode.mp3
│   ├── sport_mode.mp3
│   ├── party_mode.mp3
│   └── boost_theme.mp3
│
├── sfx/            # Sound effects
│   ├── horn.wav
│   ├── boost_activate.wav
│   ├── startup.wav (optional)
│   └── shutdown.wav (optional)
│
├── ambient/        # Ambient/environment sounds
│   ├── nature.wav
│   └── engine_idle.wav
│
└── voice/          # Voice notifications (optional)
    ├── eco_activated.wav
    ├── sport_activated.wav
    └── party_activated.wav
```

## Required Audio Files

### Music (audio/music/)

Background music tracks for each driving mode:

- **eco_mode.mp3** - Calm, relaxing music for eco mode
- **sport_mode.mp3** - Energetic music for sport mode
- **party_mode.mp3** - Upbeat party music
- **boost_theme.mp3** - High-energy music for boost mode (5 seconds)

**Format:** MP3 or OGG
**Recommended:** 128-192 kbps, 44.1 kHz or 48 kHz

### Sound Effects (audio/sfx/)

Short sound effects triggered by buttons:

- **horn.wav** - Horn sound (1-2 seconds)
- **boost_activate.wav** - Boost activation sound (0.5-1 second)
- **startup.wav** *(optional)* - System startup chime
- **shutdown.wav** *(optional)* - System shutdown chime

**Format:** WAV (recommended for low latency)
**Recommended:** 16-bit, 48 kHz, mono or stereo

### Ambient (audio/ambient/)

Looping background ambience for atmosphere:

- **nature.wav** - Nature sounds (birds, wind) for eco mode
- **engine_idle.wav** - Engine/motor sounds for sport mode

**Format:** WAV or MP3
**Recommended:** Seamless loops, 30-60 seconds, 128 kbps

### Voice (audio/voice/) - Optional

Voice notifications for mode changes:

- **eco_activated.wav** - "Eco mode activated"
- **sport_activated.wav** - "Sport mode activated"
- **party_activated.wav** - "Party mode activated"

**Format:** WAV
**Recommended:** 16-bit, 48 kHz, mono, clear speech

## File Format Recommendations

### Best Formats by Category

| Category | Primary Format | Alternative | Why |
|----------|---------------|-------------|-----|
| Music    | MP3           | OGG         | Good compression, wide compatibility |
| SFX      | WAV           | OGG         | Low latency, no decode delay |
| Ambient  | WAV/MP3       | OGG         | Depends on loop length |
| Voice    | WAV           | -           | Clear, uncompressed speech |

### Audio Specifications

**For Best Quality:**
- Sample Rate: 48 kHz (matches system configuration)
- Bit Depth: 16-bit (WAV)
- Bit Rate: 128-192 kbps (MP3/OGG)
- Channels: Stereo for music, mono for voice

**For Smaller File Size:**
- Sample Rate: 44.1 kHz
- Bit Rate: 96-128 kbps
- Channels: Mono where appropriate

## Where to Get Audio Files

### Free Sound Sources

**Music (Royalty-Free):**
- [Free Music Archive](https://freemusicarchive.org/) - Creative Commons music
- [Incompetech](https://incompetech.com/) - Kevin MacLeod's royalty-free music
- [Bensound](https://www.bensound.com/) - Free music for projects
- [YouTube Audio Library](https://www.youtube.com/audiolibrary) - Free music and SFX

**Sound Effects:**
- [Freesound](https://freesound.org/) - Community sound effects library
- [Zapsplat](https://www.zapsplat.com/) - Free SFX downloads
- [SoundBible](http://soundbible.com/) - Free sound clips
- [BBC Sound Effects](https://sound-effects.bbcrewind.co.uk/) - BBC archive

**Ambient Sounds:**
- [Freesound](https://freesound.org/) - Search "nature loop" or "ambient"
- [Ambient Mixer](https://www.ambient-mixer.com/) - Create custom ambient mixes

**Voice/TTS:**
- [Google Text-to-Speech](https://cloud.google.com/text-to-speech) - Generate voice files
- [Amazon Polly](https://aws.amazon.com/polly/) - Text-to-speech service
- Record your own with [Audacity](https://www.audacityteam.org/)

### Commercial Sources

- [AudioJungle](https://audiojungle.net/) - Premium audio marketplace
- [Pond5](https://www.pond5.com/) - Stock audio and music
- [Premium Beat](https://www.premiumbeat.com/) - Royalty-free music

## Creating Your Own Audio

### Recording Sound Effects

Use [Audacity](https://www.audacityteam.org/) (free) to record and edit:

```bash
# Install Audacity (Raspberry Pi)
sudo apt install audacity

# Record audio:
1. Open Audacity
2. Click record button
3. Speak/play sound
4. Stop recording
5. Trim silence
6. Export as WAV (File → Export → WAV)
```

### Converting Audio Formats

Use `ffmpeg` to convert between formats:

```bash
# Install ffmpeg
sudo apt install ffmpeg

# Convert MP4 to MP3
ffmpeg -i input.mp4 -vn -ar 48000 -b:a 192k output.mp3

# Convert any format to WAV
ffmpeg -i input.mp3 -ar 48000 -ac 2 output.wav

# Create seamless loop (fade in/out)
ffmpeg -i input.wav -af "afade=t=in:st=0:d=0.5,afade=t=out:st=29.5:d=0.5" loop.wav

# Trim audio
ffmpeg -i input.wav -ss 00:00:10 -t 00:00:05 output.wav
#         Start at 10s     Duration 5s
```

### Creating Test Tones

Generate test tones for speaker testing:

```bash
# 440 Hz tone (1 second)
ffmpeg -f lavfi -i "sine=frequency=440:duration=1" -ar 48000 test_tone.wav

# Different frequencies for each speaker
ffmpeg -f lavfi -i "sine=f=220:d=1" front_left.wav      # Low A
ffmpeg -f lavfi -i "sine=f=440:d=1" front_right.wav     # Middle A
ffmpeg -f lavfi -i "sine=f=880:d=1" center.wav          # High A
```

## Testing Audio Files

### Test Playback on Pi

```bash
# List audio devices
aplay -l

# Play WAV file
aplay -D hw:1,0 audio/sfx/horn.wav

# Play MP3 file (requires mpg123)
mpg123 audio/music/eco_mode.mp3

# Test with system
python3 -c "
from src.audio_mixer import AudioMixer
mixer = AudioMixer()
mixer.play_sfx('horn.wav')
"
```

### Test 5.1 Surround

```bash
# Test all speakers sequentially
speaker-test -D hw:1,0 -c 6 -t wav

# Test specific channel
speaker-test -D hw:1,0 -c 6 -s 1 -t wav  # Front left

# Channel mapping:
# 0 = Front Left
# 1 = Front Right
# 2 = Center
# 3 = Subwoofer
# 4 = Rear Left
# 5 = Rear Right
```

### Verify File Properties

```bash
# Check file info
ffprobe audio/music/eco_mode.mp3

# Check sample rate
soxi audio/sfx/horn.wav | grep "Sample Rate"

# Check duration
ffprobe -i audio/music/eco_mode.mp3 -show_entries format=duration -v quiet -of csv="p=0"
```

## File Size Guidelines

### Recommended Sizes

- **Music tracks:** 3-5 MB each (3-4 minutes at 192 kbps)
- **Sound effects:** 50-500 KB each (1-3 seconds)
- **Ambient loops:** 1-3 MB each (30-60 seconds)
- **Voice clips:** 20-100 KB each (1-5 seconds)

**Total:** Approximately 50-100 MB for complete audio set

### Optimization Tips

**Reduce file size without quality loss:**

```bash
# Optimize MP3
ffmpeg -i input.mp3 -b:a 128k -ar 44100 output.mp3

# Reduce WAV file size (mono if applicable)
ffmpeg -i stereo.wav -ac 1 mono.wav

# Compress to OGG (better than MP3 at low bitrates)
ffmpeg -i input.wav -c:a libvorbis -q:a 4 output.ogg
```

## Important Notes

⚠️ **Files Not in Git Repository**

Audio files are excluded from git (see `.gitignore`) because:
- Large file sizes
- Licensing restrictions
- Personal content

You must add your own audio files after cloning the repository.

⚠️ **Licensing**

- Ensure you have rights to use all audio
- Check Creative Commons licenses
- Keep attribution where required
- Commercial use may require licenses

⚠️ **Performance**

- Larger files = more memory usage
- System caches sounds in RAM
- Keep files reasonably sized
- Use compressed formats (MP3/OGG) for music
- Use WAV for sound effects (low latency)

⚠️ **Looping**

For seamless loops:
- Create with fade in/out
- Ensure exact loop points
- Test with system before deploying
- Use loop-friendly formats (OGG supports loop metadata)

## Quick Setup Checklist

- [ ] Create audio directory structure
- [ ] Download/create required music files
- [ ] Download/create sound effects
- [ ] Download/create ambient sounds
- [ ] (Optional) Create voice notifications
- [ ] Convert files to recommended formats
- [ ] Test each file with `aplay` or `mpg123`
- [ ] Verify 5.1 surround with `speaker-test`
- [ ] Test with audio controller system
- [ ] Adjust volumes in `src/config.py` if needed

## Troubleshooting

**Issue: Files not playing**
- Check file exists in correct directory
- Verify file format (use `file audio/sfx/horn.wav`)
- Test with `aplay` directly
- Check file permissions: `chmod 644 audio/**/*`

**Issue: Poor quality or distortion**
- Check sample rate matches system (48 kHz)
- Reduce bitrate if clipping
- Normalize audio levels with Audacity
- Check for corrupted files

**Issue: Stuttering/lag**
- Use WAV for sound effects (faster)
- Reduce file sizes
- Check CPU usage during playback
- Increase buffer size in config if needed

**Issue: Wrong speaker plays sound**
- Test channel mapping with `speaker-test`
- Check ALSA configuration
- Verify cable connections
- May need to remap in `/etc/asound.conf`

## Additional Resources

- [Audacity Manual](https://manual.audacityteam.org/)
- [FFmpeg Documentation](https://ffmpeg.org/documentation.html)
- [ALSA Configuration](https://www.alsa-project.org/wiki/Asoundrc)
- [Pygame Mixer Docs](https://www.pygame.org/docs/ref/mixer.html)

---

**Need help? Check the main [README.md](../README.md) or [TROUBLESHOOTING.md](../docs/TROUBLESHOOTING.md)**