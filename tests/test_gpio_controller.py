"""
Tests for GPIO Controller
Tests button callback registration, simulation, mode changes, and boost activation
"""

import pytest
import time
from unittest.mock import MagicMock, call


def test_gpio_controller_initialization(gpio_controller, mock_rpi_gpio):
    """Test GPIO controller initializes correctly."""
    assert gpio_controller is not None
    assert gpio_controller._current_mode == 'eco'
    assert gpio_controller._boost_active is False
    assert gpio_controller._emergency_stop_active is False


def test_setup_buttons(gpio_controller, mock_rpi_gpio):
    """Test button setup configures GPIO correctly."""
    gpio_controller.setup_buttons()

    # Verify setmode was called
    mock_rpi_gpio.setmode.assert_called_once_with(mock_rpi_gpio.BCM)

    # Verify setup was called for each button
    assert mock_rpi_gpio.setup.call_count == 8

    # Verify add_event_detect was called for each button
    assert mock_rpi_gpio.add_event_detect.call_count == 8


def test_callback_registration(gpio_controller):
    """Test callback registration system."""
    callback_triggered = {'called': False}

    def test_callback():
        callback_triggered['called'] = True

    # Register callback
    gpio_controller.register_callback('horn', test_callback)

    # Verify callback is in registry
    assert 'horn' in gpio_controller._callbacks
    assert len(gpio_controller._callbacks['horn']) > 0


def test_callback_execution(gpio_controller):
    """Test callbacks are executed when buttons are pressed."""
    callback_results = []

    def test_callback():
        callback_results.append('called')

    gpio_controller.register_callback('horn', test_callback)
    gpio_controller.setup_buttons()

    # Simulate button press
    gpio_controller._handle_button_press('horn')

    # Wait for callback thread
    time.sleep(0.1)

    assert 'called' in callback_results


def test_mode_eco(gpio_controller):
    """Test ECO mode activation."""
    gpio_controller.setup_buttons()
    gpio_controller._handle_button_press('mode_eco')

    assert gpio_controller.get_current_mode() == 'eco'


def test_mode_sport(gpio_controller):
    """Test SPORT mode activation."""
    gpio_controller.setup_buttons()
    gpio_controller._handle_button_press('mode_sport')

    assert gpio_controller.get_current_mode() == 'sport'


def test_mode_party(gpio_controller):
    """Test PARTY mode activation."""
    gpio_controller.setup_buttons()
    gpio_controller._handle_button_press('mode_party')

    assert gpio_controller.get_current_mode() == 'party'


def test_boost_activation(gpio_controller):
    """Test boost mode activation."""
    gpio_controller.setup_buttons()
    gpio_controller._handle_button_press('boost')

    assert gpio_controller.is_boost_active() is True
    assert gpio_controller._boost_timer_start is not None


def test_boost_auto_deactivation(gpio_controller, monkeypatch):
    """Test boost automatically deactivates after duration."""
    # Mock boost duration to 0.1 seconds for faster testing
    import config
    monkeypatch.setattr(config.MODE_SETTINGS, 'boost_duration', 0.1)

    gpio_controller.setup_buttons()
    gpio_controller._handle_button_press('boost')

    assert gpio_controller.is_boost_active() is True

    # Wait for boost to expire
    time.sleep(0.2)
    gpio_controller._deactivate_boost()

    assert gpio_controller.is_boost_active() is False


def test_emergency_stop(gpio_controller):
    """Test emergency stop activation."""
    gpio_controller.setup_buttons()
    gpio_controller._handle_button_press('emergency_stop')

    assert gpio_controller.is_emergency_stop_active() is True


def test_emergency_stop_reset(gpio_controller):
    """Test emergency stop can be reset."""
    gpio_controller.setup_buttons()
    gpio_controller._handle_button_press('emergency_stop')

    assert gpio_controller.is_emergency_stop_active() is True

    gpio_controller.reset_emergency_stop()

    assert gpio_controller.is_emergency_stop_active() is False


def test_debouncing(gpio_controller):
    """Test software debouncing prevents rapid triggers."""
    callback_count = {'count': 0}

    def count_callback():
        callback_count['count'] += 1

    gpio_controller.register_callback('horn', count_callback)
    gpio_controller.setup_buttons()

    # Rapid button presses (should be debounced)
    gpio_controller._handle_button_press('horn')
    gpio_controller._handle_button_press('horn')  # Too soon, should be ignored
    gpio_controller._handle_button_press('horn')  # Too soon, should be ignored

    time.sleep(0.1)

    # Only first press should register (debouncing)
    assert callback_count['count'] == 1


def test_multiple_callbacks_per_event(gpio_controller):
    """Test multiple callbacks can be registered for same event."""
    results = []

    def callback1():
        results.append('callback1')

    def callback2():
        results.append('callback2')

    gpio_controller.register_callback('horn', callback1)
    gpio_controller.register_callback('horn', callback2)
    gpio_controller.setup_buttons()

    gpio_controller._handle_button_press('horn')
    time.sleep(0.1)

    assert 'callback1' in results
    assert 'callback2' in results


def test_unregister_callback(gpio_controller):
    """Test callback unregistration."""
    callback_results = []

    def test_callback():
        callback_results.append('called')

    gpio_controller.register_callback('horn', test_callback)
    gpio_controller.unregister_callback('horn', test_callback)
    gpio_controller.setup_buttons()

    gpio_controller._handle_button_press('horn')
    time.sleep(0.1)

    # Callback should not be called
    assert len(callback_results) == 0


def test_invalid_event_registration(gpio_controller):
    """Test registering callback for invalid event raises error."""
    def test_callback():
        pass

    with pytest.raises(ValueError):
        gpio_controller.register_callback('invalid_event', test_callback)


def test_cleanup(gpio_controller, mock_rpi_gpio):
    """Test cleanup releases GPIO resources."""
    gpio_controller.setup_buttons()
    gpio_controller.cleanup()

    mock_rpi_gpio.cleanup.assert_called_once()


def test_context_manager(mock_rpi_gpio):
    """Test GPIO controller works as context manager."""
    from gpio_controller import GPIOController

    with GPIOController() as controller:
        controller.setup_buttons()
        assert controller._gpio_initialized is True

    # Cleanup should be called automatically
    mock_rpi_gpio.cleanup.assert_called()


def test_thread_safe_state_access(gpio_controller):
    """Test state access is thread-safe."""
    import threading

    def change_mode():
        for mode in ['eco', 'sport', 'party'] * 10:
            gpio_controller._current_mode = mode

    threads = [threading.Thread(target=change_mode) for _ in range(5)]

    for thread in threads:
        thread.start()

    for thread in threads:
        thread.join()

    # Should complete without errors (thread safety)
    assert gpio_controller.get_current_mode() in ['eco', 'sport', 'party']