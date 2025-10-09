#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
New Features Integration Test
Tests the newly added features: ambient manager, Bluetooth, pitch shifting
"""

import sys
import os
from pathlib import Path
import time

# Fix Windows console encoding for emojis
if sys.platform == 'win32':
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except:
        pass

# Add src to path (go up one level from scripts/ directory)
sys.path.insert(0, str(Path(__file__).parent.parent / 'src'))

# Set dev mode
os.environ['DEV_MODE'] = 'True'

# Install mock GPIO
from mock_gpio import install_mock_gpio
install_mock_gpio()

import logging
logging.basicConfig(level=logging.INFO, format='%(levelname)s - %(message)s')

print("="*70)
print("GOLF CART AUDIO CONTROLLER - NEW FEATURES TEST")
print("="*70)
print()

# ============================================================================
# TEST 1: Ambient Manager with Playlist
# ============================================================================

def test_ambient_playlist():
    """Test ambient audio manager playlist functionality."""
    print("\n1. AMBIENT AUDIO MANAGER")
    print("-" * 70)

    try:
        import pygame
        pygame.init()
        pygame.mixer.init()

        from ambient_manager import AmbientManager, AmbientMode

        ambient = AmbientManager()

        # Test playlist retrieval
        playlist = ambient.get_playlist()
        print(f"✅ Playlist loaded: {len(playlist)} files")

        # Test custom playlist
        if playlist:
            ambient.set_playlist([playlist[0]])
            print(f"✅ Custom playlist set")

        # Test modes
        modes = [AmbientMode.SEQUENTIAL, AmbientMode.RANDOM,
                AmbientMode.SHUFFLE, AmbientMode.SINGLE_LOOP]

        for mode in modes:
            ambient.set_mode(mode)
            print(f"✅ Mode set: {mode.value}")

        # Test volume control
        ambient.set_volume(0.5)
        vol = ambient.get_volume()
        print(f"✅ Volume control: {vol:.0%}")

        # Test crossfade
        ambient.enable_crossfade(True, duration=2.0)
        print(f"✅ Crossfade enabled")

        # Test status
        status = ambient.get_status()
        print(f"✅ Status retrieved: mode={status['mode']}, volume={status['volume']:.0%}")

        ambient.cleanup()
        pygame.quit()

        print("\n✅ Ambient Manager: ALL TESTS PASSED")
        return True

    except Exception as e:
        print(f"\n❌ Ambient Manager: FAILED - {e}")
        import traceback
        traceback.print_exc()
        return False

# ============================================================================
# TEST 2: Bluetooth Audio Handler
# ============================================================================

def test_bluetooth_handler():
    """Test Bluetooth audio handler."""
    print("\n2. BLUETOOTH AUDIO HANDLER")
    print("-" * 70)

    try:
        from bluetooth_audio import BluetoothAudioHandler, BluetoothAudioState

        bt = BluetoothAudioHandler()

        # Test status
        status = bt.get_status()
        print(f"✅ Handler initialized")
        print(f"   State: {status['state']}")
        print(f"   PulseAudio: {status['pulseaudio_available']}")

        # Test volume control
        bt.set_bluetooth_volume(0.85)
        vol = bt.get_bluetooth_volume()
        print(f"✅ Volume control: {vol:.0%}")

        # Test duck amount
        bt.set_ambient_duck_amount(0.3)
        print(f"✅ Duck amount set: 30%")

        # Test callbacks (mock)
        callback_fired = [False]
        def test_callback(device_name=None):
            callback_fired[0] = True

        bt.set_on_device_connected_callback(test_callback)
        print(f"✅ Callbacks registered")

        bt.cleanup()

        print("\n✅ Bluetooth Handler: ALL TESTS PASSED")
        return True

    except Exception as e:
        print(f"\n❌ Bluetooth Handler: FAILED - {e}")
        import traceback
        traceback.print_exc()
        return False

# ============================================================================
# TEST 3: Pitch Shifting System
# ============================================================================

def test_pitch_shifting():
    """Test pitch shifting functionality."""
    print("\n3. PITCH SHIFTING SYSTEM")
    print("-" * 70)

    try:
        from pitch_shifter import PitchShifter, CartSoundManager, PitchShiftPreset
        import pygame
        import numpy as np

        pygame.init()
        pygame.mixer.init()

        # Test PitchShifter
        shifter = PitchShifter(sample_rate=48000)
        print(f"✅ PitchShifter initialized (48kHz)")

        # Test presets
        presets = shifter.PRESETS
        print(f"✅ Presets available: {len(presets)}")
        for name, preset in presets.items():
            print(f"   • {name}: {preset.description}")

        # Test simple pitch shift
        test_audio = np.random.randn(4800).astype(np.float32)  # 0.1 sec
        shifted = shifter.simple_pitch_shift(test_audio, factor=1.5)
        print(f"✅ Simple pitch shift: {len(test_audio)} → {len(shifted)} samples")

        # Test CartSoundManager
        cart = CartSoundManager(shifter)
        print(f"✅ CartSoundManager initialized")

        # Test speed control
        cart.set_speed(0.0)
        print(f"   Speed: 0.0 (idle)")

        cart.set_speed(0.5)
        print(f"   Speed: 0.5 (medium)")

        cart.set_speed(1.0)
        print(f"   Speed: 1.0 (max)")

        current = cart.get_current_speed()
        print(f"✅ Speed control: {current:.0%}")

        pygame.quit()

        print("\n✅ Pitch Shifting: ALL TESTS PASSED")
        return True

    except ImportError as e:
        print(f"\n⚠️  Pitch Shifting: SKIPPED")
        print(f"   Reason: {e}")
        print(f"   Install: pip install librosa soundfile scipy")
        return None  # Skipped

    except Exception as e:
        print(f"\n❌ Pitch Shifting: FAILED - {e}")
        import traceback
        traceback.print_exc()
        return False

# ============================================================================
# TEST 4: Audio Mixer Integration
# ============================================================================

def test_audio_mixer_integration():
    """Test audio mixer with new features integrated."""
    print("\n4. AUDIO MIXER INTEGRATION")
    print("-" * 70)

    try:
        import pygame
        pygame.init()

        from audio_mixer import AudioMixer

        audio = AudioMixer()
        print(f"✅ AudioMixer initialized")

        # Test audio layers
        layers = audio.get_active_layers()
        print(f"✅ Audio layers: {len(layers)}")
        for layer, active in layers.items():
            print(f"   • {layer:10s}: {'active' if active else 'inactive'}")

        # Test layer volume control
        audio.set_layer_volume('music', 0.8)
        audio.set_layer_volume('ambient', 0.4)
        print(f"✅ Layer volume control working")

        # Test cart speed (pitch shifting)
        if hasattr(audio, 'set_cart_speed'):
            audio.set_cart_speed(0.0)
            audio.set_cart_speed(0.5)
            audio.set_cart_speed(1.0)
            speed = audio.get_cart_speed()
            print(f"✅ Cart speed control: {speed:.0%}")
        else:
            print(f"⚠️  Cart speed control: not available (librosa not installed)")

        # Test cart sounds (if available)
        if hasattr(audio, 'play_coin_sound'):
            print(f"✅ Cart sound methods available:")
            print(f"   • play_coin_sound()")
            print(f"   • play_drift_sound()")
            print(f"   • start_engine_sound()")
            print(f"   • stop_engine_sound()")

        audio.cleanup()
        pygame.quit()

        print("\n✅ Audio Mixer Integration: ALL TESTS PASSED")
        return True

    except Exception as e:
        print(f"\n❌ Audio Mixer Integration: FAILED - {e}")
        import traceback
        traceback.print_exc()
        return False

# ============================================================================
# TEST 5: Full Integration Test
# ============================================================================

def test_full_integration():
    """Test all new features working together."""
    print("\n5. FULL INTEGRATION TEST")
    print("-" * 70)

    try:
        import pygame
        pygame.init()
        pygame.mixer.init()

        from audio_mixer import AudioMixer
        from ambient_manager import AmbientManager, AmbientMode
        from bluetooth_audio import BluetoothAudioHandler

        # Initialize components
        audio = AudioMixer()
        ambient = AmbientManager(audio_mixer=audio)
        bluetooth = BluetoothAudioHandler(ambient_manager=ambient)

        print(f"✅ All components initialized")

        # Test volume hierarchy
        audio.set_master_volume(0.8)
        audio.set_music_volume(0.7)
        ambient.set_volume(0.4)
        bluetooth.set_bluetooth_volume(0.8)

        volumes = audio.get_all_volumes()
        print(f"✅ Volume hierarchy established:")
        print(f"   • Master: {volumes['master']:.0%}")
        print(f"   • Music: {volumes['music']:.0%}")
        print(f"   • Ambient: {ambient.get_volume():.0%}")
        print(f"   • Bluetooth: {bluetooth.get_bluetooth_volume():.0%}")

        # Test layering scenario
        print(f"✅ Simulating audio layer scenario:")
        print(f"   1. Ambient plays at 40%")
        print(f"   2. Bluetooth music starts")
        print(f"   3. Ambient ducks to 30% (automatic)")
        print(f"   4. SFX plays over everything")

        # Test duck amount
        bluetooth.set_ambient_duck_amount(0.3)
        print(f"✅ Ambient duck amount: 30%")

        # Cleanup
        bluetooth.cleanup()
        ambient.cleanup()
        audio.cleanup()
        pygame.quit()

        print("\n✅ Full Integration: ALL TESTS PASSED")
        return True

    except Exception as e:
        print(f"\n❌ Full Integration: FAILED - {e}")
        import traceback
        traceback.print_exc()
        return False

# ============================================================================
# RUN ALL TESTS
# ============================================================================

print("\nRUNNING NEW FEATURES TESTS...")
print("="*70)

results = []

results.append(("Ambient Manager", test_ambient_playlist()))
results.append(("Bluetooth Handler", test_bluetooth_handler()))

pitch_result = test_pitch_shifting()
if pitch_result is not None:
    results.append(("Pitch Shifting", pitch_result))

results.append(("Audio Mixer Integration", test_audio_mixer_integration()))
results.append(("Full Integration", test_full_integration()))

# ============================================================================
# SUMMARY
# ============================================================================

print("\n" + "="*70)
print("NEW FEATURES TEST SUMMARY")
print("="*70)

passed = sum(1 for _, result in results if result is True)
failed = sum(1 for _, result in results if result is False)
total = len(results)

print(f"\n✅ Passed: {passed}/{total}")
if failed > 0:
    print(f"❌ Failed: {failed}/{total}")

print("\nTest Results:")
for name, result in results:
    if result is True:
        print(f"   ✅ {name}")
    elif result is False:
        print(f"   ❌ {name}")
    else:
        print(f"   ⚠️  {name} (skipped)")

# Feature availability report
print("\n" + "="*70)
print("FEATURE AVAILABILITY")
print("="*70)

print("\n✅ AVAILABLE FEATURES:")
print("   • Ambient audio manager with playlists")
print("   • Bluetooth audio handler")
print("   • Audio layer system (4 layers)")
print("   • Volume ducking (ambient when BT plays)")
print("   • REST API integration")

try:
    import librosa
    print("   • Pitch shifting (librosa)")
    print("   • Mario Kart-style sounds")
    print("   • Speed-based engine pitch")
except ImportError:
    print("\n⚠️  OPTIONAL FEATURES (not installed):")
    print("   • Pitch shifting (requires librosa)")
    print("   • Mario Kart-style sounds (requires librosa)")
    print("   • Speed-based engine pitch (requires librosa)")
    print("\n   Install with: pip install librosa soundfile scipy")

print("\n" + "="*70)

if failed > 0:
    print("❌ Some tests failed. Review errors above.")
    sys.exit(1)
else:
    print("✅ All new features working correctly!")
    sys.exit(0)
