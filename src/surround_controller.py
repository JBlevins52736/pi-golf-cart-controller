"""
5.1 Surround Sound Controller for Golf Cart Audio System
Manages individual channel volumes, balance, fade, and surround presets
"""

import logging
import subprocess
import threading
import time
from typing import Dict, Optional, Tuple
from enum import IntEnum

import pygame
from pygame import mixer
import numpy as np

from config import AUDIO_CARD_ID, VOLUME_DEFAULTS


class SurroundChannel(IntEnum):
    """5.1 Surround channel mapping for USB sound card."""
    FRONT_LEFT = 0
    FRONT_RIGHT = 1
    CENTER = 2
    SUBWOOFER = 3  # LFE (Low Frequency Effects)
    REAR_LEFT = 4
    REAR_RIGHT = 5


class SurroundController:
    """
    5.1 Surround Sound Controller with individual channel control.

    Features:
    - Individual channel volume control (0-100)
    - Left-right balance control (-50 to +50)
    - Front-rear fade control (-50 to +50)
    - Master volume and mute
    - Audio presets for different modes
    - Test tone generation for each channel
    - ALSA fallback for hardware control
    """

    # Channel name to enum mapping
    CHANNEL_MAP = {
        'front_left': SurroundChannel.FRONT_LEFT,
        'front_right': SurroundChannel.FRONT_RIGHT,
        'center': SurroundChannel.CENTER,
        'subwoofer': SurroundChannel.SUBWOOFER,
        'rear_left': SurroundChannel.REAR_LEFT,
        'rear_right': SurroundChannel.REAR_RIGHT,
    }

    # Test tone settings
    TEST_TONE_FREQUENCY = 440  # Hz (A4 note)
    TEST_TONE_DURATION = 1.0   # seconds
    TEST_TONE_SAMPLE_RATE = 48000

    def __init__(self, audio_mixer=None):
        """
        Initialize the surround sound controller.

        Args:
            audio_mixer: Optional AudioMixer instance for integration
        """
        self.logger = logging.getLogger(__name__)
        self.audio_mixer = audio_mixer

        # Channel volume state (0-100)
        self._channel_volumes: Dict[str, int] = {
            'front_left': 100,
            'front_right': 100,
            'center': 100,
            'subwoofer': 100,
            'rear_left': 100,
            'rear_right': 100,
        }

        # Position controls (-50 to +50)
        self._balance = 0  # Left-Right balance
        self._fade = 0     # Front-Rear fade

        # Master controls
        self._master_volume = VOLUME_DEFAULTS['master']
        self._muted = False
        self._pre_mute_volume = self._master_volume

        # Thread safety
        self._lock = threading.Lock()

        # Calculate initial effective volumes
        self._effective_volumes: Dict[str, float] = {}
        self._update_effective_volumes()

        self.logger.info("5.1 Surround Controller initialized")

    # Individual channel volume control

    def set_channel_volume(self, channel_name: str, volume: int) -> bool:
        """
        Set volume for a specific channel.

        Args:
            channel_name: Channel name ('front_left', 'front_right', 'center',
                         'subwoofer', 'rear_left', 'rear_right')
            volume: Volume level (0-100)

        Returns:
            True if successful, False otherwise
        """
        if channel_name not in self.CHANNEL_MAP:
            self.logger.error(f"Invalid channel name: {channel_name}")
            return False

        # Clamp volume to valid range
        volume = max(0, min(100, volume))

        with self._lock:
            self._channel_volumes[channel_name] = volume
            self._update_effective_volumes()

        self.logger.info(f"Channel '{channel_name}' volume set to {volume}")
        return True

    def get_channel_volume(self, channel_name: str) -> Optional[int]:
        """
        Get volume for a specific channel.

        Args:
            channel_name: Channel name

        Returns:
            Volume level (0-100) or None if invalid channel
        """
        with self._lock:
            return self._channel_volumes.get(channel_name)

    # Position-based mixing

    def set_balance(self, balance: int):
        """
        Set left-right balance.

        Args:
            balance: Balance value (-50 to +50)
                    -50 = full left (reduce right channels)
                     0  = centered
                    +50 = full right (reduce left channels)
        """
        balance = max(-50, min(50, balance))

        with self._lock:
            self._balance = balance
            self._update_effective_volumes()

        self.logger.info(f"Balance set to {balance}")

    def set_fade(self, fade: int):
        """
        Set front-rear fade.

        Args:
            fade: Fade value (-50 to +50)
                  -50 = full front (reduce rear channels)
                   0  = centered
                  +50 = full rear (reduce front channels and center)
        """
        fade = max(-50, min(50, fade))

        with self._lock:
            self._fade = fade
            self._update_effective_volumes()

        self.logger.info(f"Fade set to {fade}")

    def get_balance(self) -> int:
        """Get current balance setting."""
        with self._lock:
            return self._balance

    def get_fade(self) -> int:
        """Get current fade setting."""
        with self._lock:
            return self._fade

    # Master controls

    def set_master_volume(self, volume: int):
        """
        Set master volume for all channels.

        Args:
            volume: Master volume (0-100)
        """
        volume = max(0, min(100, volume))

        with self._lock:
            self._master_volume = volume
            if not self._muted:
                self._update_effective_volumes()

        self.logger.info(f"Master volume set to {volume}")

    def get_master_volume(self) -> int:
        """Get current master volume."""
        with self._lock:
            return self._master_volume

    def mute(self, muted: bool = True):
        """
        Mute or unmute all audio.

        Args:
            muted: True to mute, False to unmute
        """
        with self._lock:
            if muted and not self._muted:
                # Mute: save current volume and set to 0
                self._pre_mute_volume = self._master_volume
                self._muted = True
                self._apply_mute()
                self.logger.info("Audio muted")

            elif not muted and self._muted:
                # Unmute: restore previous volume
                self._muted = False
                self._master_volume = self._pre_mute_volume
                self._update_effective_volumes()
                self.logger.info("Audio unmuted")

    def is_muted(self) -> bool:
        """Check if audio is muted."""
        with self._lock:
            return self._muted

    def toggle_mute(self):
        """Toggle mute state."""
        self.mute(not self.is_muted())

    # Internal volume calculation

    def _update_effective_volumes(self):
        """
        Calculate effective volumes for all channels based on:
        - Individual channel volumes
        - Balance (left-right)
        - Fade (front-rear)
        - Master volume
        """
        # Calculate balance multipliers
        balance_left = 1.0
        balance_right = 1.0

        if self._balance < 0:
            # Reduce right channels
            balance_right = 1.0 + (self._balance / 50.0)  # -50 becomes 0.0
        elif self._balance > 0:
            # Reduce left channels
            balance_left = 1.0 - (self._balance / 50.0)  # +50 becomes 0.0

        # Calculate fade multipliers
        fade_front = 1.0
        fade_rear = 1.0
        fade_center = 1.0

        if self._fade < 0:
            # Reduce rear channels
            fade_rear = 1.0 + (self._fade / 50.0)  # -50 becomes 0.0
        elif self._fade > 0:
            # Reduce front channels (including center)
            fade_front = 1.0 - (self._fade / 50.0)  # +50 becomes 0.0
            fade_center = 1.0 - (self._fade / 50.0)

        # Calculate effective volumes (0.0 to 1.0)
        master_mult = self._master_volume / 100.0

        self._effective_volumes = {
            'front_left': (
                self._channel_volumes['front_left'] / 100.0 *
                balance_left * fade_front * master_mult
            ),
            'front_right': (
                self._channel_volumes['front_right'] / 100.0 *
                balance_right * fade_front * master_mult
            ),
            'center': (
                self._channel_volumes['center'] / 100.0 *
                fade_center * master_mult
            ),
            'subwoofer': (
                self._channel_volumes['subwoofer'] / 100.0 *
                master_mult  # Subwoofer not affected by balance/fade
            ),
            'rear_left': (
                self._channel_volumes['rear_left'] / 100.0 *
                balance_left * fade_rear * master_mult
            ),
            'rear_right': (
                self._channel_volumes['rear_right'] / 100.0 *
                balance_right * fade_rear * master_mult
            ),
        }

        # Apply to audio mixer if available
        if self.audio_mixer:
            # Update master volume in audio mixer
            self.audio_mixer.set_master_volume(master_mult)

        # Try to apply via ALSA
        self._apply_alsa_volumes()

    def _apply_mute(self):
        """Apply mute state (set all effective volumes to 0)."""
        self._effective_volumes = {channel: 0.0 for channel in self._channel_volumes.keys()}
        self._apply_alsa_volumes()

    def _apply_alsa_volumes(self):
        """
        Apply volume settings to ALSA mixer (hardware control fallback).
        Uses amixer command to control USB sound card channels.
        """
        try:
            for channel_name, volume in self._effective_volumes.items():
                # Convert to percentage (0-100)
                volume_percent = int(volume * 100)

                # Map channel names to ALSA control names
                # This may need adjustment based on specific USB sound card
                alsa_control = self._get_alsa_control_name(channel_name)

                if alsa_control:
                    # Use amixer to set volume
                    cmd = [
                        'amixer',
                        '-c', str(AUDIO_CARD_ID),
                        'sset',
                        alsa_control,
                        f'{volume_percent}%'
                    ]

                    # Run command (suppress output)
                    subprocess.run(
                        cmd,
                        stdout=subprocess.DEVNULL,
                        stderr=subprocess.DEVNULL,
                        timeout=1
                    )

        except (subprocess.SubprocessError, FileNotFoundError):
            # ALSA not available or command failed - not critical
            pass
        except Exception as e:
            self.logger.debug(f"ALSA volume control error: {e}")

    def _get_alsa_control_name(self, channel_name: str) -> Optional[str]:
        """
        Map internal channel names to ALSA control names.

        Args:
            channel_name: Internal channel name

        Returns:
            ALSA control name or None
        """
        # Common ALSA control names for 5.1 USB sound cards
        alsa_map = {
            'front_left': 'Front Left',
            'front_right': 'Front Right',
            'center': 'Center',
            'subwoofer': 'LFE',
            'rear_left': 'Surround Left',
            'rear_right': 'Surround Right',
        }
        return alsa_map.get(channel_name)

    # Preset configurations

    def preset_music(self):
        """
        Music preset: Balanced 5.1 for music playback.
        - All channels at 100%
        - Centered balance and fade
        - Slightly reduced subwoofer
        """
        with self._lock:
            self._channel_volumes = {
                'front_left': 100,
                'front_right': 100,
                'center': 100,
                'subwoofer': 80,  # Slightly reduced bass
                'rear_left': 100,
                'rear_right': 100,
            }
            self._balance = 0
            self._fade = 0
            self._update_effective_volumes()

        self.logger.info("Applied MUSIC preset")

    def preset_movies(self):
        """
        Movie preset: Enhanced center and subwoofer.
        - Boosted center channel for dialogue
        - Boosted subwoofer for effects
        - Slightly reduced rear channels
        """
        with self._lock:
            self._channel_volumes = {
                'front_left': 100,
                'front_right': 100,
                'center': 120,    # Boosted for dialogue
                'subwoofer': 120,  # Boosted for effects
                'rear_left': 90,
                'rear_right': 90,
            }
            self._balance = 0
            self._fade = 5  # Slightly more rear presence
            self._update_effective_volumes()

        self.logger.info("Applied MOVIES preset")

    def preset_party(self):
        """
        Party preset: All channels loud, boosted bass.
        - All channels at maximum
        - Heavy subwoofer boost
        - Centered and balanced
        """
        with self._lock:
            self._channel_volumes = {
                'front_left': 100,
                'front_right': 100,
                'center': 100,
                'subwoofer': 130,  # Heavy bass boost
                'rear_left': 100,
                'rear_right': 100,
            }
            self._balance = 0
            self._fade = 0
            self._update_effective_volumes()

        self.logger.info("Applied PARTY preset")

    def preset_eco(self):
        """
        Eco preset: Front speakers only for power saving.
        - Front left and right at 100%
        - All other channels muted
        - Centered balance
        """
        with self._lock:
            self._channel_volumes = {
                'front_left': 100,
                'front_right': 100,
                'center': 0,      # Muted
                'subwoofer': 0,   # Muted
                'rear_left': 0,   # Muted
                'rear_right': 0,  # Muted
            }
            self._balance = 0
            self._fade = -50  # Full front
            self._update_effective_volumes()

        self.logger.info("Applied ECO preset")

    def apply_preset(self, preset_name: str) -> bool:
        """
        Apply a named preset.

        Args:
            preset_name: Preset name ('music', 'movies', 'party', 'eco')

        Returns:
            True if successful, False if preset not found
        """
        presets = {
            'music': self.preset_music,
            'movies': self.preset_movies,
            'party': self.preset_party,
            'eco': self.preset_eco,
        }

        preset_func = presets.get(preset_name.lower())
        if preset_func:
            preset_func()
            return True
        else:
            self.logger.error(f"Unknown preset: {preset_name}")
            return False

    # Test functions

    def _generate_test_tone(
        self,
        frequency: float = TEST_TONE_FREQUENCY,
        duration: float = TEST_TONE_DURATION
    ) -> pygame.mixer.Sound:
        """
        Generate a test tone.

        Args:
            frequency: Tone frequency in Hz
            duration: Tone duration in seconds

        Returns:
            pygame.mixer.Sound object
        """
        # Generate sine wave
        sample_rate = self.TEST_TONE_SAMPLE_RATE
        num_samples = int(sample_rate * duration)

        # Create time array
        t = np.linspace(0, duration, num_samples, False)

        # Generate sine wave
        wave = np.sin(2 * np.pi * frequency * t)

        # Apply fade in/out to avoid clicks
        fade_samples = int(sample_rate * 0.01)  # 10ms fade
        fade_in = np.linspace(0, 1, fade_samples)
        fade_out = np.linspace(1, 0, fade_samples)

        wave[:fade_samples] *= fade_in
        wave[-fade_samples:] *= fade_out

        # Convert to 16-bit signed integer
        wave = (wave * 32767).astype(np.int16)

        # Create stereo sound (duplicate for both channels)
        stereo_wave = np.column_stack((wave, wave))

        # Convert to pygame Sound
        sound = pygame.sndarray.make_sound(stereo_wave)
        return sound

    def test_channel(self, channel_name: str):
        """
        Play a test tone on a specific channel.

        Args:
            channel_name: Channel name to test
        """
        if channel_name not in self.CHANNEL_MAP:
            self.logger.error(f"Invalid channel name: {channel_name}")
            return

        self.logger.info(f"Testing channel: {channel_name}")

        try:
            # Generate test tone
            tone = self._generate_test_tone()

            # Temporarily set only this channel to full volume
            saved_volumes = self._channel_volumes.copy()
            saved_balance = self._balance
            saved_fade = self._fade

            with self._lock:
                # Mute all channels except the one being tested
                for ch in self._channel_volumes:
                    self._channel_volumes[ch] = 100 if ch == channel_name else 0

                self._balance = 0
                self._fade = 0
                self._update_effective_volumes()

            # Play tone
            tone.play()
            time.sleep(self.TEST_TONE_DURATION + 0.1)

            # Restore original settings
            with self._lock:
                self._channel_volumes = saved_volumes
                self._balance = saved_balance
                self._fade = saved_fade
                self._update_effective_volumes()

        except Exception as e:
            self.logger.error(f"Error testing channel '{channel_name}': {e}")

    def test_all_channels(self):
        """Play a test tone through each channel sequentially."""
        self.logger.info("Testing all channels sequentially...")

        channels = [
            'front_left',
            'front_right',
            'center',
            'subwoofer',
            'rear_left',
            'rear_right'
        ]

        for channel in channels:
            print(f"Testing: {channel}")
            self.test_channel(channel)
            time.sleep(0.5)  # Pause between channels

        self.logger.info("All channels tested")

    def test_surround_sweep(self):
        """
        Play a sound that sweeps around all speakers in sequence.
        Creates a surround sound effect.
        """
        self.logger.info("Starting surround sweep test...")

        # Sweep order: FL -> FR -> RR -> RL -> back to FL
        sweep_sequence = [
            'front_left',
            'front_right',
            'rear_right',
            'rear_left',
        ]

        saved_volumes = self._channel_volumes.copy()
        saved_balance = self._balance
        saved_fade = self._fade

        try:
            tone = self._generate_test_tone(frequency=880, duration=0.5)

            for channel in sweep_sequence:
                with self._lock:
                    # Set only current channel
                    for ch in self._channel_volumes:
                        self._channel_volumes[ch] = 100 if ch == channel else 0

                    self._balance = 0
                    self._fade = 0
                    self._update_effective_volumes()

                print(f"Sweeping: {channel}")
                tone.play()
                time.sleep(0.6)

        finally:
            # Restore settings
            with self._lock:
                self._channel_volumes = saved_volumes
                self._balance = saved_balance
                self._fade = saved_fade
                self._update_effective_volumes()

        self.logger.info("Surround sweep test complete")

    # Status and diagnostics

    def get_status(self) -> Dict:
        """
        Get current surround controller status.

        Returns:
            Dictionary with all current settings
        """
        with self._lock:
            return {
                'channel_volumes': self._channel_volumes.copy(),
                'effective_volumes': {
                    k: round(v * 100, 2) for k, v in self._effective_volumes.items()
                },
                'balance': self._balance,
                'fade': self._fade,
                'master_volume': self._master_volume,
                'muted': self._muted,
            }

    def print_status(self):
        """Print current status to console (for debugging)."""
        status = self.get_status()

        print("\n=== 5.1 Surround Status ===")
        print(f"Master Volume: {status['master_volume']}")
        print(f"Muted: {status['muted']}")
        print(f"Balance: {status['balance']} (L/R)")
        print(f"Fade: {status['fade']} (F/R)")
        print("\nChannel Volumes (set / effective):")
        for channel in ['front_left', 'front_right', 'center', 'subwoofer', 'rear_left', 'rear_right']:
            set_vol = status['channel_volumes'][channel]
            eff_vol = status['effective_volumes'][channel]
            print(f"  {channel:12s}: {set_vol:3d} / {eff_vol:5.1f}")
        print("=" * 30 + "\n")


# Example usage
if __name__ == '__main__':
    # Setup logging
    logging.basicConfig(
        level=logging.DEBUG,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )

    # Initialize controller
    controller = SurroundController()

    try:
        # Show initial status
        controller.print_status()

        # Test presets
        print("\nApplying MUSIC preset...")
        controller.preset_music()
        controller.print_status()

        print("\nApplying PARTY preset...")
        controller.preset_party()
        controller.print_status()

        # Test balance and fade
        print("\nSetting balance to -30 (left bias)...")
        controller.set_balance(-30)
        controller.print_status()

        print("\nSetting fade to +20 (rear bias)...")
        controller.set_fade(20)
        controller.print_status()

        # Test individual channel
        print("\nTesting front left channel...")
        controller.test_channel('front_left')

    except KeyboardInterrupt:
        print("\nExiting...")
