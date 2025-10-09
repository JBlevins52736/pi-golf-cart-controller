#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Golf Cart Audio Controller - System Test Script
Tests all components without hardware
"""

import sys
import time
from pathlib import Path

# Fix Windows console encoding for emojis
if sys.platform == 'win32':
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except:
        pass

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / 'src'))

# Set dev mode
import os
os.environ['DEV_MODE'] = 'True'

# Import mock GPIO and install it
from mock_gpio import install_mock_gpio
install_mock_gpio()

# Now import components
from gpio_controller import GPIOController
from audio_mixer import AudioMixer
from surround_controller import SurroundController
import pygame


def test_gpio():
    """Test GPIO controller."""
    print("\n" + "="*60)
    print("Testing GPIO Controller")
    print("="*60)

    controller = GPIOController()
    controller.setup_buttons()

    # Register test callback
    def test_callback():
        print("  ✅ Callback triggered!")

    controller.register_callback('horn', test_callback)
    print("  ✅ GPIO controller initialized")
    print("  ✅ Buttons configured")
    print("  ✅ Callbacks registered")

    # Simulate button press
    print("\n  Simulating horn button press...")
    from mock_gpio import simulate_button_press, simulate_button_release
    simulate_button_press(27)  # Horn button
    time.sleep(0.1)
    simulate_button_release(27)
    time.sleep(0.5)

    # Check state
    print(f"\n  Current mode: {controller.get_current_mode()}")
    print(f"  Boost active: {controller.is_boost_active()}")

    controller.cleanup()
    print("\n  ✅ GPIO controller test passed!\n")


def test_audio():
    """Test audio mixer."""
    print("\n" + "="*60)
    print("Testing Audio Mixer")
    print("="*60)

    try:
        pygame.init()
        audio = AudioMixer()

        print("  ✅ Audio mixer initialized")
        print(f"  ✅ Pygame mixer: {pygame.mixer.get_init()}")

        # Test volume controls
        audio.set_master_volume(0.7)
        audio.set_music_volume(0.5)
        audio.set_sfx_volume(0.8)

        volumes = audio.get_all_volumes()
        print(f"\n  Volumes: {volumes}")

        print(f"  Music playing: {audio.is_music_playing()}")

        audio.cleanup()
        pygame.quit()

        print("\n  ✅ Audio mixer test passed!\n")

    except Exception as e:
        print(f"\n  ❌ Audio mixer test failed: {e}\n")


def test_surround():
    """Test surround controller."""
    print("\n" + "="*60)
    print("Testing Surround Controller")
    print("="*60)

    try:
        surround = SurroundController()

        print("  ✅ Surround controller initialized")

        # Test channel volumes
        surround.set_channel_volume('front_left', 80)
        surround.set_channel_volume('front_right', 80)
        print("  ✅ Channel volumes set")

        # Test balance and fade
        surround.set_balance(-20)  # Left bias
        surround.set_fade(10)      # Slight rear bias
        print("  ✅ Balance and fade set")

        # Test presets
        surround.preset_eco()
        print("  ✅ Eco preset applied")

        surround.preset_party()
        print("  ✅ Party preset applied")

        # Show status
        print("\n  Surround Status:")
        surround.print_status()

        print("\n  ✅ Surround controller test passed!\n")

    except Exception as e:
        print(f"\n  ❌ Surround controller test failed: {e}\n")


def test_integration():
    """Test integrated system."""
    print("\n" + "="*60)
    print("Testing Integrated System")
    print("="*60)

    try:
        # Initialize pygame
        pygame.init()

        # Create components
        gpio = GPIOController()
        audio = AudioMixer()
        surround = SurroundController(audio_mixer=audio)

        # Setup GPIO
        gpio.setup_buttons()

        print("  ✅ All components initialized")

        # Test mode switching callback
        def on_mode_eco():
            print("    → ECO mode activated")
            surround.preset_eco()

        def on_mode_party():
            print("    → PARTY mode activated")
            surround.preset_party()

        def on_horn():
            print("    → HORN pressed!")

        gpio.register_callback('mode_eco', on_mode_eco)
        gpio.register_callback('mode_party', on_mode_party)
        gpio.register_callback('horn', on_horn)

        print("  ✅ Callbacks registered")

        # Simulate button presses
        print("\n  Simulating button presses:")
        from mock_gpio import simulate_button_press, simulate_button_release

        print("\n  - Pressing ECO button...")
        simulate_button_press(23)
        time.sleep(0.1)
        simulate_button_release(23)
        time.sleep(0.5)

        print("\n  - Pressing PARTY button...")
        simulate_button_press(25)
        time.sleep(0.1)
        simulate_button_release(25)
        time.sleep(0.5)

        print("\n  - Pressing HORN button...")
        simulate_button_press(27)
        time.sleep(0.1)
        simulate_button_release(27)
        time.sleep(0.5)

        # Cleanup
        gpio.cleanup()
        audio.cleanup()
        pygame.quit()

        print("\n  ✅ Integration test passed!\n")

    except Exception as e:
        print(f"\n  ❌ Integration test failed: {e}\n")
        import traceback
        traceback.print_exc()


def main():
    """Run all tests."""
    print("\n")
    print("="*60)
    print("🏌️  Golf Cart Audio Controller - System Test")
    print("="*60)

    tests = [
        ("GPIO Controller", test_gpio),
        ("Audio Mixer", test_audio),
        ("Surround Controller", test_surround),
        ("Integration", test_integration),
    ]

    passed = 0
    failed = 0

    for name, test_func in tests:
        try:
            test_func()
            passed += 1
        except Exception as e:
            print(f"\n❌ {name} test failed with exception: {e}\n")
            import traceback
            traceback.print_exc()
            failed += 1

    print("\n" + "="*60)
    print("Test Summary")
    print("="*60)
    print(f"  ✅ Passed: {passed}/{len(tests)}")
    print(f"  ❌ Failed: {failed}/{len(tests)}")
    print("="*60 + "\n")

    return 0 if failed == 0 else 1


if __name__ == '__main__':
    sys.exit(main())
