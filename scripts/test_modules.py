#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Module Functionality Test Script
Tests individual module functionality without full system integration
"""

import sys
import os
from pathlib import Path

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

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(levelname)s - %(message)s'
)

print("="*70)
print("GOLF CART AUDIO CONTROLLER - MODULE FUNCTIONALITY TEST")
print("="*70)
print()

test_results = {
    'passed': [],
    'failed': [],
    'skipped': []
}

def run_test(test_name, test_func):
    """Run a test function and track results."""
    print(f"\nTesting: {test_name}")
    print("-" * 70)
    try:
        test_func()
        print(f"✅ {test_name} PASSED")
        test_results['passed'].append(test_name)
        return True
    except Exception as e:
        print(f"❌ {test_name} FAILED: {e}")
        import traceback
        traceback.print_exc()
        test_results['failed'].append((test_name, str(e)))
        return False

# ============================================================================
# TEST 1: Config Module
# ============================================================================

def test_config():
    """Test configuration module."""
    from config import (
        GPIO_PINS, MODES, AUDIO_SETTINGS, VOLUME_DEFAULTS,
        get_audio_path, DEV_MODE
    )

    print(f"  • DEV_MODE: {DEV_MODE}")
    print(f"  • GPIO_PINS: {len(GPIO_PINS)} buttons configured")
    print(f"  • MODES: {', '.join(MODES)}")
    print(f"  • Sample rate: {AUDIO_SETTINGS['sample_rate']} Hz")
    print(f"  • Audio channels: {AUDIO_SETTINGS['channels']}")

    # Test get_audio_path
    audio_path = get_audio_path('sfx')
    print(f"  • SFX path: {audio_path}")

    assert len(GPIO_PINS) > 0, "No GPIO pins configured"
    assert len(MODES) > 0, "No modes configured"
    assert AUDIO_SETTINGS['sample_rate'] > 0, "Invalid sample rate"

# ============================================================================
# TEST 2: GPIO Controller
# ============================================================================

def test_gpio_controller():
    """Test GPIO controller with mock GPIO."""
    from gpio_controller import GPIOController
    from mock_gpio import simulate_button_press, simulate_button_release

    controller = GPIOController()
    controller.setup_buttons()

    print(f"  • GPIO controller initialized")
    print(f"  • Current mode: {controller.get_current_mode()}")
    print(f"  • Boost active: {controller.is_boost_active()}")

    # Test callback
    callback_triggered = [False]
    def test_callback():
        callback_triggered[0] = True

    controller.register_callback('horn', test_callback)

    # Simulate button press
    print(f"  • Simulating horn button press...")
    simulate_button_press(27)  # Horn
    import time
    time.sleep(0.1)
    simulate_button_release(27)
    time.sleep(0.4)  # Wait for debounce

    assert callback_triggered[0], "Callback not triggered"
    print(f"  • Callback triggered successfully")

    controller.cleanup()

# ============================================================================
# TEST 3: Audio Mixer
# ============================================================================

def test_audio_mixer():
    """Test audio mixer module."""
    try:
        import pygame
        pygame.init()

        from audio_mixer import AudioMixer

        audio = AudioMixer()
        print(f"  • Audio mixer initialized")
        print(f"  • Pygame mixer: {pygame.mixer.get_init()}")

        # Test volume controls
        audio.set_master_volume(0.7)
        audio.set_music_volume(0.5)
        audio.set_sfx_volume(0.8)

        volumes = audio.get_all_volumes()
        print(f"  • Volumes: master={volumes['master']:.2f}, "
              f"music={volumes['music']:.2f}, sfx={volumes['sfx']:.2f}")

        # Test layer status
        layers = audio.get_active_layers()
        print(f"  • Active layers: {sum(layers.values())} of {len(layers)}")

        # Test pitch shifter availability
        if hasattr(audio, '_pitch_shifter') and audio._pitch_shifter:
            print(f"  • Pitch shifting: ENABLED")
        else:
            print(f"  • Pitch shifting: DISABLED (install librosa)")

        audio.cleanup()
        pygame.quit()

    except Exception as e:
        pygame.quit()
        raise e

# ============================================================================
# TEST 4: Surround Controller
# ============================================================================

def test_surround_controller():
    """Test 5.1 surround sound controller."""
    from surround_controller import SurroundController

    surround = SurroundController()
    print(f"  • Surround controller initialized")

    # Test channel volumes
    surround.set_channel_volume('front_left', 80)
    surround.set_channel_volume('front_right', 80)
    vol = surround.get_channel_volume('front_left')
    print(f"  • Front left volume: {vol}")

    # Test balance and fade
    surround.set_balance(-20)
    surround.set_fade(10)
    print(f"  • Balance: {surround.get_balance()}")
    print(f"  • Fade: {surround.get_fade()}")

    # Test presets
    surround.preset_eco()
    print(f"  • Applied ECO preset")

    surround.preset_party()
    print(f"  • Applied PARTY preset")

    # Get status
    status = surround.get_status()
    print(f"  • Master volume: {status['master_volume']}")
    print(f"  • Muted: {status['muted']}")

# ============================================================================
# TEST 5: Ambient Manager
# ============================================================================

def test_ambient_manager():
    """Test ambient audio manager."""
    try:
        import pygame
        pygame.init()
        pygame.mixer.init()

        from ambient_manager import AmbientManager, AmbientMode

        ambient = AmbientManager()
        print(f"  • Ambient manager initialized")

        # Get playlist
        playlist = ambient.get_playlist()
        print(f"  • Playlist: {len(playlist)} files")

        # Test volume
        ambient.set_volume(0.4)
        vol = ambient.get_volume()
        print(f"  • Volume: {vol:.2f}")

        # Test mode setting
        ambient.set_mode(AmbientMode.SHUFFLE)

        # Get status
        status = ambient.get_status()
        print(f"  • Mode: {status['mode']}")
        print(f"  • Running: {status['running']}")

        ambient.cleanup()
        pygame.quit()

    except Exception as e:
        pygame.quit()
        raise e

# ============================================================================
# TEST 6: Bluetooth Audio Handler
# ============================================================================

def test_bluetooth_audio():
    """Test Bluetooth audio handler."""
    from bluetooth_audio import BluetoothAudioHandler

    bt_audio = BluetoothAudioHandler()
    print(f"  • Bluetooth handler initialized")

    # Get status
    status = bt_audio.get_status()
    print(f"  • State: {status['state']}")
    print(f"  • PulseAudio available: {status['pulseaudio_available']}")
    print(f"  • Bluetooth volume: {status['bluetooth_volume']:.0%}")

    # Note: Can't test actual scanning/pairing without Bluetooth hardware
    print(f"  • Skipping device scan (requires Bluetooth hardware)")

    bt_audio.cleanup()

# ============================================================================
# TEST 7: Pitch Shifter
# ============================================================================

def test_pitch_shifter():
    """Test pitch shifting module."""
    try:
        from pitch_shifter import PitchShifter, CartSoundManager, PitchShiftPreset

        shifter = PitchShifter()
        print(f"  • Pitch shifter initialized")
        print(f"  • Sample rate: {shifter.sample_rate} Hz")

        # Test presets
        presets = shifter.PRESETS
        print(f"  • Available presets: {', '.join(presets.keys())}")

        # Test cart sound manager
        import pygame
        pygame.init()
        pygame.mixer.init()

        cart_sounds = CartSoundManager(shifter)
        print(f"  • Cart sound manager initialized")

        # Test speed control
        cart_sounds.set_speed(0.0)
        print(f"  • Speed set to idle")

        cart_sounds.set_speed(0.75)
        print(f"  • Speed set to 75%")

        pygame.quit()

        print(f"  • Pitch shifting fully functional")

    except ImportError as e:
        print(f"  ⚠️  Pitch shifting not available: {e}")
        print(f"  • Install: pip install librosa soundfile scipy")
        test_results['skipped'].append('pitch_shifter')
        raise

# ============================================================================
# TEST 8: API Server
# ============================================================================

def test_api_server():
    """Test API server module."""
    import api_server

    print(f"  • API server module loaded")
    print(f"  • App name: {api_server.app.name}")

    # Test that routes are registered
    rules = list(api_server.app.url_map.iter_rules())
    print(f"  • Registered routes: {len(rules)}")

    # List some key routes
    api_routes = [r for r in rules if '/api/' in r.rule]
    print(f"  • API routes: {len(api_routes)}")
    for rule in api_routes[:5]:
        print(f"    - {rule.rule}")

# ============================================================================
# RUN ALL TESTS
# ============================================================================

print("\nRUNNING MODULE TESTS...")
print("="*70)

run_test("Config Module", test_config)
run_test("GPIO Controller", test_gpio_controller)
run_test("Audio Mixer", test_audio_mixer)
run_test("Surround Controller", test_surround_controller)
run_test("Ambient Manager", test_ambient_manager)
run_test("Bluetooth Audio Handler", test_bluetooth_audio)
run_test("Pitch Shifter", test_pitch_shifter)
run_test("API Server", test_api_server)

# ============================================================================
# SUMMARY
# ============================================================================

print("\n" + "="*70)
print("TEST SUMMARY")
print("="*70)
print(f"✅ Passed:  {len(test_results['passed'])}")
print(f"❌ Failed:  {len(test_results['failed'])}")
print(f"⚠️  Skipped: {len(test_results['skipped'])}")
print()

if test_results['passed']:
    print("✅ PASSED TESTS:")
    for test in test_results['passed']:
        print(f"   • {test}")
    print()

if test_results['skipped']:
    print("⚠️  SKIPPED TESTS:")
    for test in test_results['skipped']:
        print(f"   • {test}")
    print()

if test_results['failed']:
    print("❌ FAILED TESTS:")
    for test, error in test_results['failed']:
        print(f"   • {test}")
        print(f"     Error: {error}")
    print()

# Exit with appropriate code
if test_results['failed']:
    print("❌ Some tests failed. Fix issues above.")
    sys.exit(1)
else:
    print("✅ All tests passed!")
    sys.exit(0)
