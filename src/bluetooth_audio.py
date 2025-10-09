"""
Bluetooth Audio Input Handler for Golf Cart Audio Controller
Handles Bluetooth audio streaming from phones/devices and layers it over ambient audio.
Uses PulseAudio for audio routing and mixing.
"""

import os
import sys
import logging
import subprocess
import threading
import time
from typing import Optional, Dict, List, Callable
from pathlib import Path

try:
    import pulsectl
    PULSECTL_AVAILABLE = True
except ImportError:
    PULSECTL_AVAILABLE = False
    logging.warning("pulsectl not available - Bluetooth audio features limited")


class BluetoothAudioState:
    """Bluetooth audio connection states."""
    DISCONNECTED = "disconnected"
    CONNECTING = "connecting"
    CONNECTED = "connected"
    PLAYING = "playing"
    PAUSED = "paused"


class BluetoothAudioHandler:
    """
    Handles Bluetooth audio input from connected devices.

    Features:
    - Bluetooth device pairing and connection management
    - Audio routing through PulseAudio
    - Volume control for Bluetooth input
    - Audio mixing with ambient audio
    - Automatic ducking of ambient when Bluetooth plays
    - Device discovery and connection status
    - A2DP sink configuration for high-quality audio
    """

    def __init__(self, ambient_manager=None):
        """
        Initialize Bluetooth audio handler.

        Args:
            ambient_manager: Optional AmbientManager instance for audio ducking
        """
        self.logger = logging.getLogger(__name__)
        self.ambient_manager = ambient_manager

        # Bluetooth state
        self._state = BluetoothAudioState.DISCONNECTED
        self._connected_device: Optional[str] = None
        self._device_name: Optional[str] = None
        self._device_mac: Optional[str] = None

        # Audio state
        self._bluetooth_volume = 0.8  # 80% default
        self._ambient_duck_amount = 0.3  # Duck ambient to 30% when BT plays
        self._is_bt_audio_playing = False

        # PulseAudio
        self._pulse: Optional[pulsectl.Pulse] = None
        self._bt_sink_index: Optional[int] = None
        self._monitoring_thread: Optional[threading.Thread] = None
        self._running = False

        # Callbacks
        self._on_device_connected: Optional[Callable] = None
        self._on_device_disconnected: Optional[Callable] = None
        self._on_playback_started: Optional[Callable] = None
        self._on_playback_stopped: Optional[Callable] = None

        # Initialize
        self._init_pulseaudio()

        self.logger.info("Bluetooth Audio Handler initialized")

    def _init_pulseaudio(self):
        """Initialize PulseAudio connection."""
        if not PULSECTL_AVAILABLE:
            self.logger.warning("PulseAudio control not available")
            return

        try:
            self._pulse = pulsectl.Pulse('golf-cart-bluetooth')
            self.logger.info("PulseAudio connection established")
        except Exception as e:
            self.logger.error(f"Failed to connect to PulseAudio: {e}")
            self._pulse = None

    def _run_command(self, command: List[str], timeout: int = 10) -> tuple[bool, str]:
        """
        Run a shell command and return result.

        Args:
            command: Command as list of strings
            timeout: Timeout in seconds

        Returns:
            Tuple of (success, output)
        """
        try:
            result = subprocess.run(
                command,
                capture_output=True,
                text=True,
                timeout=timeout
            )
            return (result.returncode == 0, result.stdout + result.stderr)
        except subprocess.TimeoutExpired:
            self.logger.error(f"Command timed out: {' '.join(command)}")
            return (False, "Timeout")
        except Exception as e:
            self.logger.error(f"Command failed: {e}")
            return (False, str(e))

    def scan_devices(self, duration: int = 10) -> List[Dict[str, str]]:
        """
        Scan for nearby Bluetooth devices.

        Args:
            duration: Scan duration in seconds

        Returns:
            List of discovered devices with name and MAC address
        """
        self.logger.info(f"Scanning for Bluetooth devices ({duration}s)...")

        # Start scanning
        success, _ = self._run_command(['bluetoothctl', 'scan', 'on'])
        if not success:
            self.logger.error("Failed to start Bluetooth scan")
            return []

        # Wait for scan
        time.sleep(duration)

        # Get devices
        success, output = self._run_command(['bluetoothctl', 'devices'])

        # Stop scanning
        self._run_command(['bluetoothctl', 'scan', 'off'])

        if not success:
            return []

        # Parse devices
        devices = []
        for line in output.strip().split('\n'):
            if line.startswith('Device'):
                parts = line.split(maxsplit=2)
                if len(parts) >= 3:
                    mac = parts[1]
                    name = parts[2] if len(parts) > 2 else "Unknown"
                    devices.append({'mac': mac, 'name': name})

        self.logger.info(f"Found {len(devices)} Bluetooth devices")
        return devices

    def pair_device(self, mac_address: str) -> bool:
        """
        Pair with a Bluetooth device.

        Args:
            mac_address: MAC address of device to pair

        Returns:
            True if pairing successful
        """
        self.logger.info(f"Pairing with device: {mac_address}")

        # Trust device
        success, _ = self._run_command(['bluetoothctl', 'trust', mac_address])
        if not success:
            self.logger.error("Failed to trust device")
            return False

        # Pair
        success, output = self._run_command(['bluetoothctl', 'pair', mac_address])
        if not success:
            self.logger.error(f"Failed to pair: {output}")
            return False

        self.logger.info(f"Successfully paired with {mac_address}")
        return True

    def connect_device(self, mac_address: str, device_name: str = None) -> bool:
        """
        Connect to a paired Bluetooth device.

        Args:
            mac_address: MAC address of device to connect
            device_name: Optional device name for display

        Returns:
            True if connection successful
        """
        self.logger.info(f"Connecting to device: {mac_address}")
        self._state = BluetoothAudioState.CONNECTING

        # Connect via bluetoothctl
        success, output = self._run_command(['bluetoothctl', 'connect', mac_address])

        if success:
            self._state = BluetoothAudioState.CONNECTED
            self._device_mac = mac_address
            self._device_name = device_name or mac_address
            self._connected_device = self._device_name

            # Find Bluetooth sink in PulseAudio
            self._find_bluetooth_sink()

            self.logger.info(f"Connected to {self._device_name}")

            # Trigger callback
            if self._on_device_connected:
                self._on_device_connected(self._device_name)

            # Start monitoring audio playback
            self.start_monitoring()

            return True
        else:
            self._state = BluetoothAudioState.DISCONNECTED
            self.logger.error(f"Failed to connect: {output}")
            return False

    def disconnect_device(self) -> bool:
        """
        Disconnect current Bluetooth device.

        Returns:
            True if disconnection successful
        """
        if not self._device_mac:
            self.logger.warning("No device connected")
            return False

        self.logger.info(f"Disconnecting from {self._device_name}")

        # Stop monitoring
        self.stop_monitoring()

        # Disconnect
        success, _ = self._run_command(['bluetoothctl', 'disconnect', self._device_mac])

        if success:
            device_name = self._device_name
            self._state = BluetoothAudioState.DISCONNECTED
            self._connected_device = None
            self._device_mac = None
            self._device_name = None
            self._bt_sink_index = None

            # Trigger callback
            if self._on_device_disconnected:
                self._on_device_disconnected(device_name)

            self.logger.info("Device disconnected")
            return True
        else:
            self.logger.error("Failed to disconnect device")
            return False

    def _find_bluetooth_sink(self):
        """Find the Bluetooth audio sink in PulseAudio."""
        if not self._pulse:
            return

        try:
            sinks = self._pulse.sink_list()
            for sink in sinks:
                # Look for bluez sink (Bluetooth audio)
                if 'bluez' in sink.name.lower() or 'bluetooth' in sink.description.lower():
                    self._bt_sink_index = sink.index
                    self.logger.info(f"Found Bluetooth sink: {sink.description} (index {sink.index})")
                    return

            self.logger.warning("Bluetooth audio sink not found in PulseAudio")
        except Exception as e:
            self.logger.error(f"Error finding Bluetooth sink: {e}")

    def set_bluetooth_volume(self, volume: float):
        """
        Set Bluetooth audio volume.

        Args:
            volume: Volume level (0.0 to 1.0)
        """
        self._bluetooth_volume = max(0.0, min(1.0, volume))

        if self._pulse and self._bt_sink_index is not None:
            try:
                # Set PulseAudio sink volume
                self._pulse.volume_set_all_chans(
                    self._pulse.sink_list()[self._bt_sink_index],
                    self._bluetooth_volume
                )
                self.logger.debug(f"Bluetooth volume set to {self._bluetooth_volume:.2f}")
            except Exception as e:
                self.logger.error(f"Failed to set Bluetooth volume: {e}")

    def get_bluetooth_volume(self) -> float:
        """Get current Bluetooth volume."""
        return self._bluetooth_volume

    def set_ambient_duck_amount(self, amount: float):
        """
        Set how much to duck ambient audio when Bluetooth plays.

        Args:
            amount: Duck amount (0.0 = mute ambient, 1.0 = no ducking)
        """
        self._ambient_duck_amount = max(0.0, min(1.0, amount))
        self.logger.info(f"Ambient duck amount set to {self._ambient_duck_amount:.2f}")

    def start_monitoring(self):
        """Start monitoring Bluetooth audio playback."""
        if self._running:
            return

        self._running = True
        self._monitoring_thread = threading.Thread(
            target=self._monitor_bluetooth_audio,
            daemon=True,
            name="BluetoothMonitor"
        )
        self._monitoring_thread.start()
        self.logger.info("Bluetooth audio monitoring started")

    def stop_monitoring(self):
        """Stop monitoring Bluetooth audio playback."""
        if not self._running:
            return

        self._running = False
        if self._monitoring_thread:
            self._monitoring_thread.join(timeout=2.0)

        self.logger.info("Bluetooth audio monitoring stopped")

    def _monitor_bluetooth_audio(self):
        """Background thread to monitor Bluetooth audio playback."""
        if not self._pulse:
            self.logger.warning("Cannot monitor - PulseAudio not available")
            return

        self.logger.debug("Bluetooth audio monitoring loop started")

        while self._running:
            try:
                # Check if Bluetooth audio is playing
                is_playing = self._is_bluetooth_audio_active()

                # State change detection
                if is_playing and not self._is_bt_audio_playing:
                    # Bluetooth audio started
                    self._on_bluetooth_audio_started()
                elif not is_playing and self._is_bt_audio_playing:
                    # Bluetooth audio stopped
                    self._on_bluetooth_audio_stopped()

                self._is_bt_audio_playing = is_playing

                # Sleep to avoid busy-waiting
                time.sleep(0.5)

            except Exception as e:
                self.logger.error(f"Error in Bluetooth monitoring loop: {e}")
                time.sleep(1.0)

        self.logger.debug("Bluetooth audio monitoring loop stopped")

    def _is_bluetooth_audio_active(self) -> bool:
        """
        Check if Bluetooth audio is currently playing.

        Returns:
            True if Bluetooth audio is active
        """
        if not self._pulse or self._bt_sink_index is None:
            return False

        try:
            # Check sink inputs (streams playing to this sink)
            sink_inputs = self._pulse.sink_input_list()
            for sink_input in sink_inputs:
                if sink_input.sink == self._bt_sink_index:
                    # Audio stream is active on Bluetooth sink
                    return True
            return False
        except Exception as e:
            self.logger.error(f"Error checking Bluetooth audio: {e}")
            return False

    def _on_bluetooth_audio_started(self):
        """Handle Bluetooth audio playback started."""
        self.logger.info("Bluetooth audio playback started")
        self._state = BluetoothAudioState.PLAYING

        # Duck ambient audio
        if self.ambient_manager:
            original_volume = self.ambient_manager.get_volume()
            ducked_volume = original_volume * self._ambient_duck_amount
            self.ambient_manager.set_volume(ducked_volume)
            self.logger.info(f"Ambient ducked to {ducked_volume:.2f}")

        # Trigger callback
        if self._on_playback_started:
            self._on_playback_started()

    def _on_bluetooth_audio_stopped(self):
        """Handle Bluetooth audio playback stopped."""
        self.logger.info("Bluetooth audio playback stopped")
        self._state = BluetoothAudioState.CONNECTED

        # Restore ambient audio volume
        if self.ambient_manager:
            # Restore to original volume (unduck)
            original_volume = self.ambient_manager.get_volume() / self._ambient_duck_amount
            self.ambient_manager.set_volume(original_volume)
            self.logger.info(f"Ambient restored to {original_volume:.2f}")

        # Trigger callback
        if self._on_playback_stopped:
            self._on_playback_stopped()

    def get_connected_devices(self) -> List[Dict[str, str]]:
        """
        Get list of currently connected Bluetooth devices.

        Returns:
            List of connected devices with MAC and name
        """
        success, output = self._run_command(['bluetoothctl', 'devices', 'Connected'])

        if not success:
            return []

        devices = []
        for line in output.strip().split('\n'):
            if line.startswith('Device'):
                parts = line.split(maxsplit=2)
                if len(parts) >= 3:
                    mac = parts[1]
                    name = parts[2] if len(parts) > 2 else "Unknown"
                    devices.append({'mac': mac, 'name': name})

        return devices

    def set_on_device_connected_callback(self, callback: Callable[[str], None]):
        """Set callback for device connection."""
        self._on_device_connected = callback

    def set_on_device_disconnected_callback(self, callback: Callable[[str], None]):
        """Set callback for device disconnection."""
        self._on_device_disconnected = callback

    def set_on_playback_started_callback(self, callback: Callable[[], None]):
        """Set callback for Bluetooth playback started."""
        self._on_playback_started = callback

    def set_on_playback_stopped_callback(self, callback: Callable[[], None]):
        """Set callback for Bluetooth playback stopped."""
        self._on_playback_stopped = callback

    def get_status(self) -> Dict:
        """
        Get current Bluetooth audio status.

        Returns:
            Dictionary with status information
        """
        return {
            'state': self._state,
            'connected_device': self._connected_device,
            'device_mac': self._device_mac,
            'bluetooth_volume': self._bluetooth_volume,
            'ambient_duck_amount': self._ambient_duck_amount,
            'is_playing': self._is_bt_audio_playing,
            'pulseaudio_available': self._pulse is not None,
        }

    def cleanup(self):
        """Clean up Bluetooth audio handler."""
        self.logger.info("Cleaning up Bluetooth audio handler...")

        self.stop_monitoring()

        if self._state != BluetoothAudioState.DISCONNECTED:
            self.disconnect_device()

        if self._pulse:
            self._pulse.close()

        self.logger.info("Bluetooth audio handler cleanup complete")


# Example usage
if __name__ == '__main__':
    import logging

    # Setup logging
    logging.basicConfig(
        level=logging.DEBUG,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )

    # Create Bluetooth handler
    bt_audio = BluetoothAudioHandler()

    # Scan for devices
    print("\nScanning for Bluetooth devices...")
    devices = bt_audio.scan_devices(duration=10)

    print(f"\nFound {len(devices)} devices:")
    for i, device in enumerate(devices):
        print(f"  {i+1}. {device['name']} ({device['mac']})")

    # Get connected devices
    connected = bt_audio.get_connected_devices()
    print(f"\nCurrently connected: {len(connected)} devices")

    # Show status
    status = bt_audio.get_status()
    print(f"\nBluetooth Status:")
    print(f"  State: {status['state']}")
    print(f"  Connected Device: {status['connected_device']}")
    print(f"  Volume: {status['bluetooth_volume']:.0%}")

    bt_audio.cleanup()
