"""
GPIO Button Controller for Golf Cart Audio System
Handles button inputs with debouncing and callback registration
"""

import threading
import time
import logging
from typing import Callable, Dict, Optional
from collections import defaultdict

import sys
import platform

# Detect Raspberry Pi model and choose appropriate GPIO library
def detect_pi_model():
    """Detect Raspberry Pi model and return appropriate GPIO library."""
    try:
        with open('/proc/device-tree/model', 'r') as f:
            model = f.read().lower()
            if 'raspberry pi 5' in model:
                return 'pi5'
            elif 'raspberry pi' in model:
                return 'pi_legacy'
    except:
        pass
    return 'mock'

PI_MODEL = detect_pi_model()
MOCK_GPIO = False

# Import appropriate GPIO library based on Pi model
if PI_MODEL == 'pi5':
    # Raspberry Pi 5 uses lgpio (RPi.GPIO doesn't work on Pi 5!)
    try:
        import lgpio as GPIO
        GPIO_LIBRARY = 'lgpio'
        MOCK_GPIO = False
        print("✅ Using lgpio for Raspberry Pi 5")
    except ImportError:
        print("⚠️  WARNING: Raspberry Pi 5 detected but lgpio not installed!")
        print("   Install with: sudo apt install python3-lgpio")
        PI_MODEL = 'mock'

if PI_MODEL == 'pi_legacy':
    # Raspberry Pi 3/4 uses RPi.GPIO
    try:
        import RPi.GPIO as GPIO
        GPIO_LIBRARY = 'RPi.GPIO'
        MOCK_GPIO = False
        print("✅ Using RPi.GPIO for Raspberry Pi 3/4")
    except (ImportError, RuntimeError):
        PI_MODEL = 'mock'

if PI_MODEL == 'mock':
    # Mock GPIO for development/testing
    from unittest.mock import MagicMock
    sys.modules['RPi'] = MagicMock()
    sys.modules['RPi.GPIO'] = MagicMock()
    import RPi.GPIO as GPIO
    GPIO_LIBRARY = 'mock'
    MOCK_GPIO = True
    print("⚠️  Using mock GPIO (development mode)")

from config import GPIO_PINS, DEV_MODE, MODES, MODE_SETTINGS


class GPIOController:
    """
    GPIO Button Controller for handling button inputs with debouncing and callbacks.

    Features:
    - Pull-up resistor configuration for all buttons
    - 300ms debouncing for reliable button detection
    - Thread-safe callback registration and execution
    - State tracking for modes, boost, and emergency stop
    """

    # Button debounce time in milliseconds
    DEBOUNCE_TIME = 300

    # Supported button events
    SUPPORTED_EVENTS = [
        'emergency_stop',
        'horn',
        'boost',
        'mode_eco',
        'mode_sport',
        'mode_party',
        'volume_up',
        'volume_down'
    ]

    def __init__(self):
        """Initialize the GPIO controller."""
        self.logger = logging.getLogger(__name__)

        # State tracking
        self._current_mode = 'eco'  # Default mode
        self._boost_active = False
        self._emergency_stop_active = False
        self._state_lock = threading.Lock()

        # Callback registry - multiple callbacks per event
        self._callbacks: Dict[str, list] = defaultdict(list)
        self._callback_lock = threading.Lock()

        # Debounce tracking - prevent rapid repeated triggers
        self._last_trigger_time: Dict[str, float] = {}
        self._debounce_lock = threading.Lock()

        # Boost timer
        self._boost_timer: Optional[threading.Timer] = None

        # GPIO setup status
        self._gpio_initialized = False

        self.logger.info("GPIO Controller initialized")
        if MOCK_GPIO or DEV_MODE:
            self.logger.warning("Running in MOCK/DEV mode - GPIO calls will be simulated")

    def setup_buttons(self):
        """
        Initialize all button GPIO pins with pull-up resistors and interrupt detection.

        Configures each button as an input with:
        - Pull-up resistor (button press = LOW)
        - Falling edge detection (HIGH to LOW transition)
        - Debouncing
        """
        if self._gpio_initialized:
            self.logger.warning("GPIO already initialized, skipping setup")
            return

        try:
            # Set GPIO mode to BCM (Broadcom pin numbering)
            GPIO.setmode(GPIO.BCM)

            # Disable warnings for pins already in use
            GPIO.setwarnings(False)

            # Setup each button pin
            for event_name, pin_number in GPIO_PINS.items():
                if event_name not in self.SUPPORTED_EVENTS:
                    self.logger.warning(f"Unknown event '{event_name}' in GPIO_PINS, skipping")
                    continue

                # Configure pin as input with pull-up resistor
                GPIO.setup(pin_number, GPIO.IN, pull_up_down=GPIO.PUD_UP)

                # Add event detection for falling edge (button press)
                GPIO.add_event_detect(
                    pin_number,
                    GPIO.FALLING,
                    callback=lambda channel, event=event_name: self._handle_button_press(event),
                    bouncetime=self.DEBOUNCE_TIME
                )

                self.logger.info(f"Button '{event_name}' configured on GPIO {pin_number}")

            self._gpio_initialized = True
            self.logger.info("All buttons configured successfully")

        except Exception as e:
            self.logger.error(f"Error setting up GPIO buttons: {e}")
            raise

    def register_callback(self, event_name: str, callback: Callable):
        """
        Register a callback function for a button event.

        Multiple callbacks can be registered for the same event.
        Callbacks are executed in the order they were registered.

        Args:
            event_name: Name of the button event (e.g., 'horn', 'boost')
            callback: Function to call when button is pressed (no arguments)

        Raises:
            ValueError: If event_name is not supported
        """
        if event_name not in self.SUPPORTED_EVENTS:
            raise ValueError(
                f"Unsupported event '{event_name}'. "
                f"Supported events: {', '.join(self.SUPPORTED_EVENTS)}"
            )

        if not callable(callback):
            raise ValueError(f"Callback must be callable, got {type(callback)}")

        with self._callback_lock:
            self._callbacks[event_name].append(callback)

        self.logger.info(f"Registered callback for event '{event_name}'")

    def unregister_callback(self, event_name: str, callback: Callable):
        """
        Remove a specific callback for an event.

        Args:
            event_name: Name of the button event
            callback: The callback function to remove
        """
        with self._callback_lock:
            if callback in self._callbacks[event_name]:
                self._callbacks[event_name].remove(callback)
                self.logger.info(f"Unregistered callback for event '{event_name}'")

    def _handle_button_press(self, event_name: str):
        """
        Internal handler for button press events.

        Performs debouncing and triggers registered callbacks.
        Updates internal state for mode switches, boost, and emergency stop.

        Args:
            event_name: Name of the button event
        """
        # Additional software debouncing
        if not self._should_trigger(event_name):
            return

        self.logger.debug(f"Button press detected: {event_name}")

        # Update internal state based on button
        self._update_state(event_name)

        # Execute all registered callbacks for this event
        self._execute_callbacks(event_name)

    def _should_trigger(self, event_name: str) -> bool:
        """
        Check if enough time has passed since last trigger (software debouncing).

        Args:
            event_name: Name of the button event

        Returns:
            True if event should trigger, False if within debounce period
        """
        with self._debounce_lock:
            current_time = time.time()
            last_time = self._last_trigger_time.get(event_name, 0)

            # Convert debounce time to seconds
            debounce_seconds = self.DEBOUNCE_TIME / 1000.0

            if current_time - last_time < debounce_seconds:
                return False

            self._last_trigger_time[event_name] = current_time
            return True

    def _update_state(self, event_name: str):
        """
        Update internal state based on button press.

        Args:
            event_name: Name of the button event
        """
        with self._state_lock:
            # Handle mode switches
            if event_name == 'mode_eco':
                self._current_mode = 'eco'
                self.logger.info("Mode switched to: ECO")

            elif event_name == 'mode_sport':
                self._current_mode = 'sport'
                self.logger.info("Mode switched to: SPORT")

            elif event_name == 'mode_party':
                self._current_mode = 'party'
                self.logger.info("Mode switched to: PARTY")

            # Handle boost activation
            elif event_name == 'boost':
                self._activate_boost()

            # Handle emergency stop
            elif event_name == 'emergency_stop':
                self._emergency_stop_active = True
                self.logger.critical("EMERGENCY STOP ACTIVATED")

    def _activate_boost(self):
        """
        Activate boost mode for configured duration.
        Automatically deactivates after boost_duration seconds.
        """
        # Cancel existing boost timer if active
        if self._boost_timer is not None:
            self._boost_timer.cancel()

        self._boost_active = True
        self.logger.info(f"Boost activated for {MODE_SETTINGS['boost_duration']} seconds")

        # Schedule automatic deactivation
        self._boost_timer = threading.Timer(
            MODE_SETTINGS['boost_duration'],
            self._deactivate_boost
        )
        self._boost_timer.start()

    def _deactivate_boost(self):
        """Deactivate boost mode."""
        with self._state_lock:
            self._boost_active = False
            self._boost_timer = None
            self.logger.info("Boost deactivated")

    def _execute_callbacks(self, event_name: str):
        """
        Execute all registered callbacks for an event in a thread-safe manner.

        Args:
            event_name: Name of the button event
        """
        with self._callback_lock:
            callbacks = self._callbacks[event_name].copy()

        for callback in callbacks:
            try:
                # Execute callback in a separate thread for non-blocking operation
                thread = threading.Thread(
                    target=callback,
                    name=f"callback_{event_name}",
                    daemon=True
                )
                thread.start()

            except Exception as e:
                self.logger.error(f"Error executing callback for '{event_name}': {e}")

    # Public state getters

    def get_current_mode(self) -> str:
        """
        Get the current driving mode.

        Returns:
            Current mode: 'eco', 'sport', or 'party'
        """
        with self._state_lock:
            return self._current_mode

    def is_boost_active(self) -> bool:
        """
        Check if boost mode is currently active.

        Returns:
            True if boost is active, False otherwise
        """
        with self._state_lock:
            return self._boost_active

    def is_emergency_stop_active(self) -> bool:
        """
        Check if emergency stop has been triggered.

        Returns:
            True if emergency stop is active, False otherwise
        """
        with self._state_lock:
            return self._emergency_stop_active

    def reset_emergency_stop(self):
        """Reset the emergency stop state (requires manual reset)."""
        with self._state_lock:
            self._emergency_stop_active = False
            self.logger.info("Emergency stop reset")

    def cleanup(self):
        """
        Clean up GPIO resources.

        Should be called when shutting down the application.
        Cancels timers and releases GPIO pins.
        """
        self.logger.info("Cleaning up GPIO resources...")

        # Cancel boost timer if active
        if self._boost_timer is not None:
            self._boost_timer.cancel()
            self._boost_timer = None

        # Clean up GPIO
        try:
            if self._gpio_initialized:
                GPIO.cleanup()
                self._gpio_initialized = False
                self.logger.info("GPIO cleanup complete")
        except Exception as e:
            self.logger.error(f"Error during GPIO cleanup: {e}")

    def __enter__(self):
        """Context manager entry."""
        self.setup_buttons()
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit."""
        self.cleanup()


# Example usage
if __name__ == '__main__':
    # Setup logging
    logging.basicConfig(
        level=logging.DEBUG,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )

    # Example callbacks
    def on_horn():
        print("🎺 HORN PRESSED!")

    def on_boost():
        print("⚡ BOOST ACTIVATED!")

    def on_mode_change():
        print(f"Mode changed to: {controller.get_current_mode()}")

    def on_emergency():
        print("🛑 EMERGENCY STOP!")

    def on_volume_up():
        print("🔊 Volume UP")

    def on_volume_down():
        print("🔉 Volume DOWN")

    # Initialize controller
    controller = GPIOController()

    try:
        # Setup buttons
        controller.setup_buttons()

        # Register callbacks
        controller.register_callback('horn', on_horn)
        controller.register_callback('boost', on_boost)
        controller.register_callback('mode_eco', on_mode_change)
        controller.register_callback('mode_sport', on_mode_change)
        controller.register_callback('mode_party', on_mode_change)
        controller.register_callback('emergency_stop', on_emergency)
        controller.register_callback('volume_up', on_volume_up)
        controller.register_callback('volume_down', on_volume_down)

        print("GPIO Controller running. Press Ctrl+C to exit.")
        print("Current mode:", controller.get_current_mode())
        print("Boost active:", controller.is_boost_active())

        # Keep running
        while True:
            time.sleep(1)

    except KeyboardInterrupt:
        print("\nShutting down...")
    finally:
        controller.cleanup()
