#!/usr/bin/env python3
"""
Generate Test Audio Files
Creates simple test audio files for the golf cart audio system
"""

import numpy as np
import soundfile as sf
from pathlib import Path

# Audio settings
SAMPLE_RATE = 48000
DURATION = 3  # seconds

# Get project root
project_root = Path(__file__).parent.parent
audio_dir = project_root / 'audio'

def generate_tone(frequency, duration, sample_rate=SAMPLE_RATE):
    """Generate a simple sine wave tone."""
    t = np.linspace(0, duration, int(sample_rate * duration))
    # Apply envelope to avoid clicks
    envelope = np.ones_like(t)
    fade_samples = int(0.05 * sample_rate)  # 50ms fade
    envelope[:fade_samples] = np.linspace(0, 1, fade_samples)
    envelope[-fade_samples:] = np.linspace(1, 0, fade_samples)

    wave = 0.3 * np.sin(2 * np.pi * frequency * t) * envelope
    return wave

def generate_stereo_tone(freq_left, freq_right, duration, sample_rate=SAMPLE_RATE):
    """Generate stereo audio with different frequencies for L/R."""
    left = generate_tone(freq_left, duration, sample_rate)
    right = generate_tone(freq_right, duration, sample_rate)
    return np.column_stack([left, right])

def generate_chirp(duration, sample_rate=SAMPLE_RATE):
    """Generate a frequency sweep (chirp)."""
    t = np.linspace(0, duration, int(sample_rate * duration))
    # Sweep from 200 Hz to 2000 Hz
    frequency = 200 + (2000 - 200) * t / duration
    phase = 2 * np.pi * np.cumsum(frequency) / sample_rate
    wave = 0.3 * np.sin(phase)

    # Apply envelope
    envelope = np.ones_like(t)
    fade_samples = int(0.05 * sample_rate)
    envelope[:fade_samples] = np.linspace(0, 1, fade_samples)
    envelope[-fade_samples:] = np.linspace(1, 0, fade_samples)

    wave = wave * envelope
    return np.column_stack([wave, wave])

print("=" * 70)
print("GOLF CART AUDIO - TEST FILE GENERATOR")
print("=" * 70)
print()

# Generate music files
music_dir = audio_dir / 'music'
print("Generating music files...")
print(f"  Location: {music_dir}")

# Test music - pleasant chord progression
print("  • test_music.wav - Pleasant tone sequence")
music_data = []
chords = [
    (262, 330, 2),  # C major
    (294, 370, 2),  # D major
    (330, 415, 2),  # E major
    (262, 330, 2),  # C major
]
for freq1, freq2, dur in chords:
    tone1 = generate_tone(freq1, dur)
    tone2 = generate_tone(freq2, dur)
    combined = np.column_stack([tone1, tone2])
    music_data.append(combined)

music_data = np.vstack(music_data)
sf.write(music_dir / 'test_music.wav', music_data, SAMPLE_RATE)

# Generate SFX files
sfx_dir = audio_dir / 'sfx'
print()
print("Generating sound effects...")
print(f"  Location: {sfx_dir}")

print("  • horn.wav - Classic car horn")
horn = generate_stereo_tone(440, 440, 1.0)  # A note
sf.write(sfx_dir / 'horn.wav', horn, SAMPLE_RATE)

print("  • beep.wav - Short beep")
beep = generate_stereo_tone(880, 880, 0.2)  # High A
sf.write(sfx_dir / 'beep.wav', beep, SAMPLE_RATE)

print("  • boost.wav - Power-up sound")
boost = generate_chirp(1.5)
sf.write(sfx_dir / 'boost.wav', boost, SAMPLE_RATE)

print("  • test_tone.wav - Stereo test (L=440Hz, R=880Hz)")
test = generate_stereo_tone(440, 880, 2.0)
sf.write(sfx_dir / 'test_tone.wav', test, SAMPLE_RATE)

# Generate ambient files
ambient_dir = audio_dir / 'ambient'
print()
print("Generating ambient sounds...")
print(f"  Location: {ambient_dir}")

print("  • nature.wav - Gentle ambient tone")
ambient = generate_stereo_tone(220, 220, 5.0)  # Low A
sf.write(ambient_dir / 'nature.wav', ambient, SAMPLE_RATE)

# Generate voice files
voice_dir = audio_dir / 'voice'
print()
print("Generating voice prompts...")
print(f"  Location: {voice_dir}")

print("  • eco_mode.wav - Eco mode notification")
eco = generate_stereo_tone(523, 523, 0.5)  # C
sf.write(voice_dir / 'eco_mode.wav', eco, SAMPLE_RATE)

print("  • sport_mode.wav - Sport mode notification")
sport = generate_stereo_tone(659, 659, 0.5)  # E
sf.write(voice_dir / 'sport_mode.wav', sport, SAMPLE_RATE)

print("  • party_mode.wav - Party mode notification")
party = generate_stereo_tone(784, 784, 0.5)  # G
sf.write(voice_dir / 'party_mode.wav', party, SAMPLE_RATE)

print()
print("=" * 70)
print("✅ TEST AUDIO FILES GENERATED SUCCESSFULLY!")
print("=" * 70)
print()
print("Generated files:")
print(f"  Music:   {len(list(music_dir.glob('*.wav')))} files")
print(f"  SFX:     {len(list(sfx_dir.glob('*.wav')))} files")
print(f"  Ambient: {len(list(ambient_dir.glob('*.wav')))} files")
print(f"  Voice:   {len(list(voice_dir.glob('*.wav')))} files")
print()
print("You can now test the audio system with your computer speakers!")
print()
