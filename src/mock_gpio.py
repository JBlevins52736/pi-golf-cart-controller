"""
Mock GPIO Module for Development Without Raspberry Pi Hardware

Provides full RPi.GPIO interface emulation for testing and development.
Automatically used when RPi.GPIO is not available or not running on actual Pi.
"""

import sys
import time
import threading
from typing import Dict, List, Callable, Optional
from enum import IntEnum
import logging


# GPIO Constants (matching RPi.GPIO)
class GPIOMode(IntEnum):
    """GPIO pin numbering modes."""
    BCM = 11   # Broadcom SOC channel numbering
    BOARD = 10  # Board connector pin numbering


class GPIODirection(IntEnum):
    """GPIO pin direction."""
    IN = 1
    OUT = 0


class GPIOLevel(IntEnum):
    """GPIO pin level."""
    HIGH = 1
    LOW = 0


class GPIOPull(IntEnum):
    """GPIO pull-up/down resistor."""
    PUD_OFF = 20
    PUD_DOWN = 21
    PUD_UP = 22


class GPIOEdge(IntEnum):
    """GPIO edge detection."""
    RISING = 31
    FALLING = 32
    BOTH = 33


# Export constants for import
BCM = GPIOMode.BCM
BOARD = GPIOMode.BOARD
IN = GPIODirection.IN
OUT = GPIODirection.OUT
HIGH = GPIOLevel.HIGH
LOW = GPIOLevel.LOW
PUD_OFF = GPIOPull.PUD_OFF
PUD_DOWN = GPIOPull.PUD_DOWN
PUD_UP = GPIOPull.PUD_UP
RISING = GPIOEdge.RISING
FALLING = GPIOEdge.FALLING
BOTH = GPIOEdge.BOTH


class MockGPIO:
    """
    Mock GPIO class that emulates RPi.GPIO interface.

    Provides complete GPIO emulation with:
    - Pin state management
    - Event detection and callbacks
    - Console output for all operations
    - Thread-safe callback execution
    """

    def __init__(self):
        """Initialize mock GPIO state."""
        self.logger = logging.getLogger(__name__)

        # GPIO state
        self._mode: Optional[int] = None
        self._warnings = True
        self._pin_states: Dict[int, int] = {}  # pin -> level (HIGH/LOW)
        self._pin_directions: Dict[int, int] = {}  # pin -> direction (IN/OUT)
        self._pin_pulls: Dict[int, int] = {}  # pin -> pull resistor
        self._callbacks: Dict[int, List[Dict]] = {}  # pin -> list of callback info

        # Thread safety
        self._lock = threading.Lock()

        # Last trigger time for debouncing
        self._last_trigger: Dict[int, float] = {}

        self._log("[MOCK GPIO] Mock GPIO module initialized")

    def _log(self, message: str):
        """Print mock GPIO operation to console."""
        print(message)
        self.logger.debug(message)

    def setmode(self, mode: int):
        """
        Set the pin numbering mode.

        Args:
            mode: BCM or BOARD
        """
        if mode not in (BCM, BOARD):
            raise ValueError(f"Invalid mode: {mode}. Use BCM or BOARD.")

        with self._lock:
            self._mode = mode

        mode_name = "BCM" if mode == BCM else "BOARD"
        self._log(f"[MOCK GPIO] Mode set to {mode_name}")

    def getmode(self) -> Optional[int]:
        """
        Get the current pin numbering mode.

        Returns:
            Current mode (BCM, BOARD) or None
        """
        with self._lock:
            return self._mode

    def setwarnings(self, warnings: bool):
        """
        Enable or disable warnings.

        Args:
            warnings: True to enable, False to disable
        """
        with self._lock:
            self._warnings = warnings

        self._log(f"[MOCK GPIO] Warnings {'enabled' if warnings else 'disabled'}")

    def setup(self, channel, direction, pull_up_down=PUD_OFF, initial=None):
        """
        Setup a GPIO channel.

        Args:
            channel: Pin number
            direction: IN or OUT
            pull_up_down: Pull-up/down resistor (PUD_OFF, PUD_UP, PUD_DOWN)
            initial: Initial value for output pins (HIGH or LOW)
        """
        if self._mode is None:
            raise RuntimeError("Please set pin numbering mode using setmode()")

        with self._lock:
            self._pin_directions[channel] = direction
            self._pin_pulls[channel] = pull_up_down

            # Set initial state
            if direction == OUT:
                if initial is not None:
                    self._pin_states[channel] = initial
                else:
                    self._pin_states[channel] = LOW
            else:
                # Input pins default based on pull resistor
                if pull_up_down == PUD_UP:
                    self._pin_states[channel] = HIGH
                elif pull_up_down == PUD_DOWN:
                    self._pin_states[channel] = LOW
                else:
                    self._pin_states[channel] = LOW

        # Format output message
        dir_name = "IN" if direction == IN else "OUT"
        pull_name = {
            PUD_OFF: "no pull",
            PUD_UP: "pull-up",
            PUD_DOWN: "pull-down"
        }.get(pull_up_down, "unknown")

        if direction == IN:
            self._log(f"[MOCK GPIO] Pin {channel} setup as {dir_name} with {pull_name}")
        else:
            init_val = "HIGH" if self._pin_states[channel] == HIGH else "LOW"
            self._log(f"[MOCK GPIO] Pin {channel} setup as {dir_name}, initial={init_val}")

    def output(self, channel, state):
        """
        Set the output state of a GPIO pin.

        Args:
            channel: Pin number or list of pins
            state: HIGH, LOW, or list of states
        """
        # Handle single pin or list
        channels = channel if isinstance(channel, (list, tuple)) else [channel]
        states = state if isinstance(state, (list, tuple)) else [state]

        if len(states) == 1:
            states = states * len(channels)

        for ch, st in zip(channels, states):
            with self._lock:
                if ch not in self._pin_directions:
                    raise RuntimeError(f"Pin {ch} not setup")

                if self._pin_directions[ch] != OUT:
                    raise RuntimeError(f"Pin {ch} not setup as output")

                self._pin_states[ch] = st

            state_name = "HIGH" if st == HIGH else "LOW"
            self._log(f"[MOCK GPIO] Pin {ch} output set to {state_name}")

    def input(self, channel) -> int:
        """
        Read the input state of a GPIO pin.

        Args:
            channel: Pin number

        Returns:
            Current pin state (HIGH or LOW)
        """
        with self._lock:
            if channel not in self._pin_directions:
                raise RuntimeError(f"Pin {channel} not setup")

            state = self._pin_states.get(channel, LOW)

        state_name = "HIGH" if state == HIGH else "LOW"
        self._log(f"[MOCK GPIO] Pin {channel} input read as {state_name}")
        return state

    def add_event_detect(
        self,
        channel: int,
        edge: int,
        callback: Optional[Callable] = None,
        bouncetime: int = None
    ):
        """
        Add edge detection to a GPIO channel.

        Args:
            channel: Pin number
            edge: RISING, FALLING, or BOTH
            callback: Optional callback function
            bouncetime: Optional debounce time in milliseconds
        """
        with self._lock:
            if channel not in self._pin_directions:
                raise RuntimeError(f"Pin {channel} not setup")

            if self._pin_directions[channel] != IN:
                raise RuntimeError(f"Pin {channel} not setup as input")

            # Initialize callback list for this pin
            if channel not in self._callbacks:
                self._callbacks[channel] = []

            # Store callback info
            callback_info = {
                'edge': edge,
                'callback': callback,
                'bouncetime': bouncetime or 0
            }
            self._callbacks[channel].append(callback_info)

        edge_name = {RISING: "RISING", FALLING: "FALLING", BOTH: "BOTH"}.get(edge, "UNKNOWN")
        bounce_info = f", bouncetime={bouncetime}ms" if bouncetime else ""
        self._log(f"[MOCK GPIO] Event detection added on pin {channel} for {edge_name}{bounce_info}")

    def remove_event_detect(self, channel: int):
        """
        Remove edge detection from a GPIO channel.

        Args:
            channel: Pin number
        """
        with self._lock:
            if channel in self._callbacks:
                del self._callbacks[channel]

        self._log(f"[MOCK GPIO] Event detection removed from pin {channel}")

    def add_event_callback(self, channel: int, callback: Callable):
        """
        Add a callback to an existing event detection.

        Args:
            channel: Pin number
            callback: Callback function
        """
        with self._lock:
            if channel not in self._callbacks or not self._callbacks[channel]:
                raise RuntimeError(f"No event detection on pin {channel}")

            # Add callback to first event (match RPi.GPIO behavior)
            self._callbacks[channel][0]['callback'] = callback

        self._log(f"[MOCK GPIO] Callback added to pin {channel}")

    def event_detected(self, channel: int) -> bool:
        """
        Check if an event was detected on a channel.

        Args:
            channel: Pin number

        Returns:
            True if event detected, False otherwise
        """
        # Simple implementation - always return False for now
        return False

    def wait_for_edge(self, channel: int, edge: int, timeout: int = None) -> Optional[int]:
        """
        Wait for an edge event.

        Args:
            channel: Pin number
            edge: RISING, FALLING, or BOTH
            timeout: Optional timeout in milliseconds

        Returns:
            Channel number or None if timeout
        """
        edge_name = {RISING: "RISING", FALLING: "FALLING", BOTH: "BOTH"}.get(edge, "UNKNOWN")
        self._log(f"[MOCK GPIO] Waiting for {edge_name} edge on pin {channel}")
        # Mock implementation - just wait
        time.sleep(0.1)
        return None

    def cleanup(self, channel=None):
        """
        Clean up GPIO resources.

        Args:
            channel: Optional pin number or list to clean up. If None, clean all.
        """
        if channel is None:
            # Clean up all pins
            with self._lock:
                num_pins = len(self._pin_directions)
                self._pin_states.clear()
                self._pin_directions.clear()
                self._pin_pulls.clear()
                self._callbacks.clear()
                self._last_trigger.clear()
                self._mode = None

            self._log(f"[MOCK GPIO] Cleaned up all {num_pins} GPIO pins")

        else:
            # Clean up specific pins
            channels = channel if isinstance(channel, (list, tuple)) else [channel]

            with self._lock:
                for ch in channels:
                    self._pin_states.pop(ch, None)
                    self._pin_directions.pop(ch, None)
                    self._pin_pulls.pop(ch, None)
                    self._callbacks.pop(ch, None)
                    self._last_trigger.pop(ch, None)

            self._log(f"[MOCK GPIO] Cleaned up pin(s): {channels}")

    # Simulation methods for testing

    def simulate_button_press(self, pin: int):
        """
        Simulate a button press (FALLING edge for pull-up configuration).

        Args:
            pin: Pin number to simulate
        """
        with self._lock:
            if pin not in self._pin_directions:
                self._log(f"[MOCK GPIO] Warning: Pin {pin} not setup, cannot simulate")
                return

            # Change state to LOW (button pressed)
            old_state = self._pin_states.get(pin, HIGH)
            self._pin_states[pin] = LOW

        self._log(f"[MOCK GPIO] 🔘 Button PRESSED on pin {pin}")

        # Trigger callbacks for FALLING edge
        if old_state == HIGH:
            self._trigger_callbacks(pin, FALLING)

    def simulate_button_release(self, pin: int):
        """
        Simulate a button release (RISING edge for pull-up configuration).

        Args:
            pin: Pin number to simulate
        """
        with self._lock:
            if pin not in self._pin_directions:
                self._log(f"[MOCK GPIO] Warning: Pin {pin} not setup, cannot simulate")
                return

            # Change state to HIGH (button released)
            old_state = self._pin_states.get(pin, LOW)
            self._pin_states[pin] = HIGH

        self._log(f"[MOCK GPIO] 🔘 Button RELEASED on pin {pin}")

        # Trigger callbacks for RISING edge
        if old_state == LOW:
            self._trigger_callbacks(pin, RISING)

    def _trigger_callbacks(self, pin: int, edge: int):
        """
        Trigger callbacks for a specific edge event.

        Args:
            pin: Pin number
            edge: Edge type (RISING or FALLING)
        """
        with self._lock:
            callbacks = self._callbacks.get(pin, []).copy()

        for callback_info in callbacks:
            # Check if this callback should trigger for this edge
            cb_edge = callback_info['edge']
            if cb_edge != edge and cb_edge != BOTH:
                continue

            # Check debounce time
            bouncetime = callback_info['bouncetime']
            if bouncetime > 0:
                current_time = time.time()
                last_time = self._last_trigger.get(pin, 0)

                if (current_time - last_time) * 1000 < bouncetime:
                    self._log(f"[MOCK GPIO] Callback bounced (too soon) on pin {pin}")
                    continue

                self._last_trigger[pin] = current_time

            # Execute callback in separate thread
            callback = callback_info['callback']
            if callback:
                thread = threading.Thread(
                    target=self._execute_callback,
                    args=(callback, pin),
                    daemon=True
                )
                thread.start()

    def _execute_callback(self, callback: Callable, pin: int):
        """
        Execute a callback function.

        Args:
            callback: Callback function
            pin: Pin number (passed as argument to callback)
        """
        try:
            callback(pin)
        except Exception as e:
            self._log(f"[MOCK GPIO] Error in callback for pin {pin}: {e}")


# Global mock GPIO instance
_mock_gpio = MockGPIO()


# Module-level functions (matching RPi.GPIO API)
def setmode(mode):
    """Set pin numbering mode."""
    _mock_gpio.setmode(mode)


def getmode():
    """Get pin numbering mode."""
    return _mock_gpio.getmode()


def setwarnings(warnings):
    """Enable/disable warnings."""
    _mock_gpio.setwarnings(warnings)


def setup(channel, direction, pull_up_down=PUD_OFF, initial=None):
    """Setup GPIO channel."""
    _mock_gpio.setup(channel, direction, pull_up_down, initial)


def output(channel, state):
    """Set output state."""
    _mock_gpio.output(channel, state)


def input(channel):
    """Read input state."""
    return _mock_gpio.input(channel)


def add_event_detect(channel, edge, callback=None, bouncetime=None):
    """Add edge detection."""
    _mock_gpio.add_event_detect(channel, edge, callback, bouncetime)


def remove_event_detect(channel):
    """Remove edge detection."""
    _mock_gpio.remove_event_detect(channel)


def add_event_callback(channel, callback):
    """Add callback to existing event."""
    _mock_gpio.add_event_callback(channel, callback)


def event_detected(channel):
    """Check if event detected."""
    return _mock_gpio.event_detected(channel)


def wait_for_edge(channel, edge, timeout=None):
    """Wait for edge event."""
    return _mock_gpio.wait_for_edge(channel, edge, timeout)


def cleanup(channel=None):
    """Clean up GPIO."""
    _mock_gpio.cleanup(channel)


# Simulation functions
def simulate_button_press(pin):
    """Simulate button press."""
    _mock_gpio.simulate_button_press(pin)


def simulate_button_release(pin):
    """Simulate button release."""
    _mock_gpio.simulate_button_release(pin)


# Utility functions

def is_raspberry_pi() -> bool:
    """
    Check if running on actual Raspberry Pi hardware.

    Returns:
        True if on Raspberry Pi, False otherwise
    """
    try:
        with open('/proc/cpuinfo', 'r') as f:
            cpuinfo = f.read()
            return 'Raspberry Pi' in cpuinfo or 'BCM' in cpuinfo
    except FileNotFoundError:
        return False


def auto_detect_gpio():
    """
    Automatically use real GPIO on Pi, mock GPIO otherwise.

    Returns:
        GPIO module (either real RPi.GPIO or mock_gpio)
    """
    if is_raspberry_pi():
        try:
            import RPi.GPIO as GPIO
            print("[GPIO] Using real RPi.GPIO module")
            return GPIO
        except ImportError:
            print("[GPIO] On Pi but RPi.GPIO not installed, using mock")
            return sys.modules[__name__]
    else:
        print("[GPIO] Not on Raspberry Pi, using mock GPIO")
        return sys.modules[__name__]


# Keyboard simulation helper

def simulate_keyboard_to_gpio(gpio_pin_map: Dict[str, int]):
    """
    Map keyboard keys to GPIO button presses for interactive testing.

    Args:
        gpio_pin_map: Dictionary mapping keys to GPIO pins
                      Example: {'h': 27, 'b': 22, 'e': 23}

    Example:
        simulate_keyboard_to_gpio({
            'h': 27,  # Horn
            'b': 22,  # Boost
            'e': 23,  # Mode Eco
            's': 24,  # Mode Sport
            'p': 25,  # Mode Party
            '+': 5,   # Volume up
            '-': 6,   # Volume down
        })
    """
    try:
        import sys
        import tty
        import termios
    except ImportError:
        print("[MOCK GPIO] Keyboard simulation requires Unix-like system")
        return

    print("\n[MOCK GPIO] Keyboard simulation active:")
    for key, pin in gpio_pin_map.items():
        print(f"  Press '{key}' to simulate button on GPIO {pin}")
    print("  Press 'q' to quit\n")

    old_settings = termios.tcgetattr(sys.stdin)
    try:
        tty.setcbreak(sys.stdin.fileno())

        while True:
            char = sys.stdin.read(1)

            if char == 'q':
                print("\n[MOCK GPIO] Keyboard simulation stopped")
                break

            if char in gpio_pin_map:
                pin = gpio_pin_map[char]
                simulate_button_press(pin)
                time.sleep(0.1)  # Short press
                simulate_button_release(pin)
            else:
                print(f"[MOCK GPIO] Unknown key: {char}")

    finally:
        termios.tcsetattr(sys.stdin, termios.TCSADRAIN, old_settings)


# Install mock GPIO as RPi.GPIO in sys.modules
def install_mock_gpio():
    """Install mock GPIO as RPi.GPIO module."""
    if 'RPi' not in sys.modules:
        # Create RPi package
        import types
        rpi_module = types.ModuleType('RPi')
        sys.modules['RPi'] = rpi_module

    if 'RPi.GPIO' not in sys.modules:
        # Install this module as RPi.GPIO
        sys.modules['RPi.GPIO'] = sys.modules[__name__]
        print("[MOCK GPIO] Mock GPIO installed as RPi.GPIO")


# Example usage and testing
if __name__ == '__main__':
    # Setup logging
    logging.basicConfig(
        level=logging.DEBUG,
        format='%(asctime)s - %(levelname)s - %(message)s'
    )

    print("=== Mock GPIO Test ===\n")

    # Test basic GPIO operations
    setmode(BCM)
    setup(17, IN, pull_up_down=PUD_UP)
    setup(27, IN, pull_up_down=PUD_UP)
    setup(18, OUT)

    # Test output
    output(18, HIGH)
    output(18, LOW)

    # Test input
    state = input(17)
    print(f"Pin 17 state: {state}")

    # Test event detection
    def button_callback(pin):
        print(f">>> Callback triggered for pin {pin}!")

    add_event_detect(17, FALLING, callback=button_callback, bouncetime=300)

    # Simulate button presses
    print("\nSimulating button presses:")
    simulate_button_press(17)
    time.sleep(0.5)
    simulate_button_release(17)
    time.sleep(0.5)

    # Quick press (should be debounced)
    simulate_button_press(17)
    simulate_button_release(17)
    time.sleep(0.1)
    simulate_button_press(17)  # Too soon, should be ignored
    simulate_button_release(17)

    # Cleanup
    time.sleep(1)
    cleanup()

    print("\n=== Test Complete ===")
