"""
GPIO Wrapper - Universal GPIO Interface
Provides unified API for RPi.GPIO (Pi 3/4) and lgpio (Pi 5)
"""

import sys
from typing import Callable

# Detect Pi model and import appropriate library
def detect_pi_model():
    """Detect Raspberry Pi model."""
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


class GPIOWrapper:
    """
    Unified GPIO interface that works across all Raspberry Pi models.

    Automatically detects Pi model and uses:
    - lgpio for Raspberry Pi 5
    - RPi.GPIO for Raspberry Pi 3/4/Zero
    - Mock GPIO for development
    """

    # Constants
    BCM = 'BCM'
    BOARD = 'BOARD'
    IN = 'IN'
    OUT = 'OUT'
    PUD_UP = 'PUD_UP'
    PUD_DOWN = 'PUD_DOWN'
    RISING = 'RISING'
    FALLING = 'FALLING'
    BOTH = 'BOTH'

    def __init__(self):
        self.pi_model = PI_MODEL
        self.gpio_handle = None
        self._mock_mode = False
        self._callbacks = {}  # Store callbacks for lgpio
        self._polling_thread = None
        self._polling_active = False

        if self.pi_model == 'pi5':
            try:
                import lgpio
                self.gpio_lib = lgpio
                self.library_name = 'lgpio'
                print("✅ GPIO Wrapper: Using lgpio for Raspberry Pi 5")
            except ImportError:
                print("⚠️  WARNING: Pi 5 detected but lgpio not installed!")
                print("   Install with: sudo apt install python3-lgpio")
                self._setup_mock()

        elif self.pi_model == 'pi_legacy':
            try:
                import RPi.GPIO as GPIO
                self.gpio_lib = GPIO
                self.library_name = 'RPi.GPIO'
                print("✅ GPIO Wrapper: Using RPi.GPIO for Raspberry Pi 3/4")
            except (ImportError, RuntimeError):
                self._setup_mock()
        else:
            self._setup_mock()

    def _setup_mock(self):
        """Setup mock GPIO for development."""
        from unittest.mock import MagicMock
        self.gpio_lib = MagicMock()
        self.library_name = 'mock'
        self._mock_mode = True
        print("⚠️  GPIO Wrapper: Using mock GPIO (development mode)")

    def setmode(self, mode):
        """Set GPIO numbering mode (BCM or BOARD)."""
        if self._mock_mode:
            return

        if self.library_name == 'lgpio':
            # lgpio only uses BCM numbering, no need to set mode
            pass
        else:
            # RPi.GPIO
            self.gpio_lib.setmode(self.gpio_lib.BCM if mode == 'BCM' else self.gpio_lib.BOARD)

    def setup(self, pin, direction, pull_up_down=None):
        """Setup a GPIO pin."""
        if self._mock_mode:
            return

        if self.library_name == 'lgpio':
            # Open chip if not already opened
            if self.gpio_handle is None:
                self.gpio_handle = self.gpio_lib.gpiochip_open(0)

            # lgpio setup
            if direction == self.IN:
                flags = self.gpio_lib.SET_PULL_UP if pull_up_down == self.PUD_UP else 0
                self.gpio_lib.gpio_claim_input(self.gpio_handle, pin, flags)
            else:
                self.gpio_lib.gpio_claim_output(self.gpio_handle, pin)
        else:
            # RPi.GPIO
            pud = None
            if pull_up_down == self.PUD_UP:
                pud = self.gpio_lib.PUD_UP
            elif pull_up_down == self.PUD_DOWN:
                pud = self.gpio_lib.PUD_DOWN

            if pud:
                self.gpio_lib.setup(pin, self.gpio_lib.IN if direction == self.IN else self.gpio_lib.OUT, pull_up_down=pud)
            else:
                self.gpio_lib.setup(pin, self.gpio_lib.IN if direction == self.IN else self.gpio_lib.OUT)

    def input(self, pin):
        """Read GPIO pin state."""
        if self._mock_mode:
            return 0

        if self.library_name == 'lgpio':
            return self.gpio_lib.gpio_read(self.gpio_handle, pin)
        else:
            return self.gpio_lib.input(pin)

    def output(self, pin, state):
        """Write GPIO pin state."""
        if self._mock_mode:
            return

        if self.library_name == 'lgpio':
            self.gpio_lib.gpio_write(self.gpio_handle, pin, 1 if state else 0)
        else:
            self.gpio_lib.output(pin, state)

    def add_event_detect(self, pin, edge, callback=None, bouncetime=None):
        """Add edge detection for a pin."""
        if self._mock_mode:
            return

        if self.library_name == 'lgpio':
            # lgpio doesn't have built-in event detection like RPi.GPIO
            # We'll use a polling approach with callbacks stored
            import threading
            import time

            if callback:
                self._callbacks[pin] = {
                    'callback': callback,
                    'edge': edge,
                    'last_state': self.gpio_lib.gpio_read(self.gpio_handle, pin),
                    'last_call': 0,
                    'bouncetime': (bouncetime / 1000.0) if bouncetime else 0.3  # Convert ms to seconds
                }

                # Start polling thread if not already running
                if not self._polling_active:
                    self._polling_active = True
                    self._polling_thread = threading.Thread(target=self._poll_gpio_events, daemon=True)
                    self._polling_thread.start()
        else:
            # RPi.GPIO
            edge_type = self.gpio_lib.BOTH
            if edge == self.RISING:
                edge_type = self.gpio_lib.RISING
            elif edge == self.FALLING:
                edge_type = self.gpio_lib.FALLING

            if bouncetime:
                self.gpio_lib.add_event_detect(pin, edge_type, callback=callback, bouncetime=bouncetime)
            else:
                self.gpio_lib.add_event_detect(pin, edge_type, callback=callback)

    def _poll_gpio_events(self):
        """Poll GPIO pins for events (lgpio only)."""
        import time

        while self._polling_active:
            current_time = time.time()

            for pin, data in list(self._callbacks.items()):
                try:
                    current_state = self.gpio_lib.gpio_read(self.gpio_handle, pin)
                    last_state = data['last_state']

                    # Check for edge
                    edge_detected = False
                    if data['edge'] == self.FALLING and last_state == 1 and current_state == 0:
                        edge_detected = True
                    elif data['edge'] == self.RISING and last_state == 0 and current_state == 1:
                        edge_detected = True
                    elif data['edge'] == self.BOTH and current_state != last_state:
                        edge_detected = True

                    # Trigger callback if edge detected and debounce time passed
                    if edge_detected and (current_time - data['last_call']) > data['bouncetime']:
                        data['callback'](pin)
                        data['last_call'] = current_time

                    data['last_state'] = current_state
                except:
                    pass

            time.sleep(0.01)  # Poll every 10ms

    def remove_event_detect(self, pin):
        """Remove edge detection from a pin."""
        if self._mock_mode:
            return

        if self.library_name == 'lgpio':
            # Remove callback
            if pin in self._callbacks:
                del self._callbacks[pin]
            # Stop polling if no more callbacks
            if not self._callbacks:
                self._polling_active = False
        else:
            self.gpio_lib.remove_event_detect(pin)

    def cleanup(self, pin=None):
        """Cleanup GPIO resources."""
        if self._mock_mode:
            return

        if self.library_name == 'lgpio':
            # Stop polling
            self._polling_active = False
            if self._polling_thread:
                self._polling_thread.join(timeout=1.0)

            if self.gpio_handle is not None:
                if pin is not None:
                    self.gpio_lib.gpio_free(self.gpio_handle, pin)
                else:
                    # Close entire chip
                    self.gpio_lib.gpiochip_close(self.gpio_handle)
                    self.gpio_handle = None
        else:
            if pin:
                self.gpio_lib.cleanup(pin)
            else:
                self.gpio_lib.cleanup()

    def setwarnings(self, state):
        """Enable/disable warnings."""
        if self._mock_mode:
            return

        if self.library_name == 'RPi.GPIO':
            self.gpio_lib.setwarnings(state)
        # lgpio doesn't have warnings


# Create singleton instance
gpio = GPIOWrapper()
