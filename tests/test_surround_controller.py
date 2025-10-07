"""
Tests for Surround Controller
Tests channel volume control, balance, fade, mute, and presets
"""

import pytest
from unittest.mock import MagicMock


def test_surround_controller_initialization(surround_controller):
    """Test surround controller initializes correctly."""
    assert surround_controller is not None
    assert surround_controller._balance == 0
    assert surround_controller._fade == 0
    assert surround_controller._muted is False


def test_set_channel_volume(surround_controller):
    """Test setting individual channel volume."""
    result = surround_controller.set_channel_volume('front_left', 80)

    assert result is True
    assert surround_controller.get_channel_volume('front_left') == 80


def test_set_channel_volume_invalid(surround_controller):
    """Test setting volume on invalid channel."""
    result = surround_controller.set_channel_volume('invalid_channel', 80)

    assert result is False


def test_channel_volume_clamping(surround_controller):
    """Test channel volume is clamped to valid range."""
    surround_controller.set_channel_volume('front_left', 150)  # Above max
    assert surround_controller.get_channel_volume('front_left') == 100

    surround_controller.set_channel_volume('front_left', -50)  # Below min
    assert surround_controller.get_channel_volume('front_left') == 0


def test_set_balance(surround_controller):
    """Test setting left-right balance."""
    surround_controller.set_balance(-30)  # Left bias

    assert surround_controller.get_balance() == -30


def test_balance_clamping(surround_controller):
    """Test balance is clamped to valid range."""
    surround_controller.set_balance(100)  # Too far right
    assert surround_controller.get_balance() == 50

    surround_controller.set_balance(-100)  # Too far left
    assert surround_controller.get_balance() == -50


def test_balance_affects_volume(surround_controller):
    """Test balance adjusts left/right channel volumes."""
    # Set left bias
    surround_controller.set_balance(-50)

    status = surround_controller.get_status()

    # Right channels should be reduced
    assert status['effective_volumes']['front_right'] < status['effective_volumes']['front_left']


def test_set_fade(surround_controller):
    """Test setting front-rear fade."""
    surround_controller.set_fade(20)  # Rear bias

    assert surround_controller.get_fade() == 20


def test_fade_clamping(surround_controller):
    """Test fade is clamped to valid range."""
    surround_controller.set_fade(100)  # Too far rear
    assert surround_controller.get_fade() == 50

    surround_controller.set_fade(-100)  # Too far front
    assert surround_controller.get_fade() == -50


def test_fade_affects_volume(surround_controller):
    """Test fade adjusts front/rear channel volumes."""
    # Set rear bias
    surround_controller.set_fade(50)

    status = surround_controller.get_status()

    # Front channels should be reduced
    assert status['effective_volumes']['rear_left'] > status['effective_volumes']['front_left']


def test_set_master_volume(surround_controller):
    """Test setting master volume."""
    surround_controller.set_master_volume(80)

    assert surround_controller.get_master_volume() == 80


def test_master_volume_clamping(surround_controller):
    """Test master volume is clamped to valid range."""
    surround_controller.set_master_volume(150)
    assert surround_controller.get_master_volume() == 100

    surround_controller.set_master_volume(-10)
    assert surround_controller.get_master_volume() == 0


def test_mute(surround_controller):
    """Test muting audio."""
    surround_controller.set_master_volume(80)
    surround_controller.mute(True)

    assert surround_controller.is_muted() is True

    status = surround_controller.get_status()
    # All effective volumes should be 0
    for channel, volume in status['effective_volumes'].items():
        assert volume == 0.0


def test_unmute(surround_controller):
    """Test unmuting restores volume."""
    original_volume = 80
    surround_controller.set_master_volume(original_volume)
    surround_controller.mute(True)
    surround_controller.mute(False)

    assert surround_controller.is_muted() is False
    assert surround_controller.get_master_volume() == original_volume


def test_toggle_mute(surround_controller):
    """Test toggling mute state."""
    initial_state = surround_controller.is_muted()

    surround_controller.toggle_mute()

    assert surround_controller.is_muted() == (not initial_state)


def test_preset_music(surround_controller):
    """Test music preset configuration."""
    surround_controller.preset_music()

    status = surround_controller.get_status()

    # All channels should be at reasonable levels
    assert status['channel_volumes']['front_left'] == 100
    assert status['channel_volumes']['front_right'] == 100
    assert status['channel_volumes']['subwoofer'] == 80  # Reduced bass


def test_preset_movies(surround_controller):
    """Test movies preset configuration."""
    surround_controller.preset_movies()

    status = surround_controller.get_status()

    # Center and subwoofer should be boosted
    assert status['channel_volumes']['center'] == 120
    assert status['channel_volumes']['subwoofer'] == 120


def test_preset_party(surround_controller):
    """Test party preset configuration."""
    surround_controller.preset_party()

    status = surround_controller.get_status()

    # All channels at max, heavy bass
    assert status['channel_volumes']['front_left'] == 100
    assert status['channel_volumes']['subwoofer'] == 130  # Heavy bass boost


def test_preset_eco(surround_controller):
    """Test eco preset configuration."""
    surround_controller.preset_eco()

    status = surround_controller.get_status()

    # Only front speakers active
    assert status['channel_volumes']['front_left'] == 100
    assert status['channel_volumes']['front_right'] == 100
    assert status['channel_volumes']['center'] == 0
    assert status['channel_volumes']['subwoofer'] == 0
    assert status['channel_volumes']['rear_left'] == 0
    assert status['channel_volumes']['rear_right'] == 0
    assert status['fade'] == -50  # Full front


def test_apply_preset_by_name(surround_controller):
    """Test applying preset by name."""
    result = surround_controller.apply_preset('party')

    assert result is True

    status = surround_controller.get_status()
    assert status['channel_volumes']['subwoofer'] == 130


def test_apply_invalid_preset(surround_controller):
    """Test applying invalid preset name."""
    result = surround_controller.apply_preset('invalid')

    assert result is False


def test_get_status(surround_controller):
    """Test getting full surround status."""
    surround_controller.set_channel_volume('front_left', 80)
    surround_controller.set_balance(-20)
    surround_controller.set_fade(10)
    surround_controller.set_master_volume(75)

    status = surround_controller.get_status()

    assert 'channel_volumes' in status
    assert 'effective_volumes' in status
    assert 'balance' in status
    assert 'fade' in status
    assert 'master_volume' in status
    assert 'muted' in status

    assert status['balance'] == -20
    assert status['fade'] == 10
    assert status['master_volume'] == 75


def test_effective_volume_calculation(surround_controller):
    """Test effective volume combines channel, balance, fade, and master."""
    surround_controller.set_channel_volume('front_left', 100)
    surround_controller.set_balance(0)
    surround_controller.set_fade(0)
    surround_controller.set_master_volume(50)

    status = surround_controller.get_status()

    # Effective volume should be channel * master
    # 100% channel * 50% master = 50%
    assert status['effective_volumes']['front_left'] == 50.0


def test_balance_and_fade_interaction(surround_controller):
    """Test balance and fade work together correctly."""
    surround_controller.set_balance(-50)  # Full left
    surround_controller.set_fade(50)      # Full rear

    status = surround_controller.get_status()

    # Rear left should be highest (left + rear bias)
    # Front right should be lowest (reduced by both)
    assert status['effective_volumes']['rear_left'] > status['effective_volumes']['front_right']


def test_subwoofer_unaffected_by_balance_fade(surround_controller):
    """Test subwoofer is not affected by balance/fade."""
    surround_controller.set_channel_volume('subwoofer', 100)
    surround_controller.set_balance(50)
    surround_controller.set_fade(50)

    status_before = surround_controller.get_status()
    sub_volume_before = status_before['effective_volumes']['subwoofer']

    surround_controller.set_balance(-50)
    surround_controller.set_fade(-50)

    status_after = surround_controller.get_status()
    sub_volume_after = status_after['effective_volumes']['subwoofer']

    # Subwoofer should remain constant
    assert sub_volume_before == sub_volume_after


def test_thread_safety(surround_controller):
    """Test thread-safe volume operations."""
    import threading

    def change_volume():
        for i in range(100):
            surround_controller.set_channel_volume('front_left', i)

    threads = [threading.Thread(target=change_volume) for _ in range(5)]

    for thread in threads:
        thread.start()

    for thread in threads:
        thread.join()

    # Should complete without errors (thread safety)
    volume = surround_controller.get_channel_volume('front_left')
    assert 0 <= volume <= 100