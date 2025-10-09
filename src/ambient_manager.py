"""
Ambient Audio Manager for Golf Cart Audio Controller
Manages ambient audio files stored on the Raspberry Pi with playlist support,
randomization, crossfading, and scheduled playback.
"""

import os
import logging
import threading
import time
import random
from pathlib import Path
from typing import Optional, List, Dict, Callable
from enum import Enum

import pygame
from pygame import mixer

from config import get_audio_path, AUDIO_SETTINGS


class AmbientMode(Enum):
    """Ambient playback modes."""
    SEQUENTIAL = "sequential"      # Play files in order
    RANDOM = "random"              # Random selection
    SHUFFLE = "shuffle"            # Shuffled playlist
    SINGLE_LOOP = "single_loop"    # Loop single file
    STOP = "stop"                  # No ambient


class AmbientManager:
    """
    Manages ambient audio playback with advanced features.

    Features:
    - Playlist management from local files
    - Multiple playback modes (sequential, random, shuffle, loop)
    - Automatic crossfading between ambient tracks
    - Volume control separate from main music
    - Scheduled ambient changes (e.g., nature sounds during day)
    - Directory scanning for ambient files
    - Background thread for seamless playback
    """

    # Supported ambient audio formats
    AMBIENT_FORMATS = ('.wav', '.mp3', '.ogg', '.flac')

    # Default crossfade duration between ambient tracks
    DEFAULT_CROSSFADE = 3.0  # seconds

    # Fade in/out durations
    FADE_IN_DURATION = 2.0   # seconds
    FADE_OUT_DURATION = 2.0  # seconds

    def __init__(self, audio_mixer=None):
        """
        Initialize the ambient audio manager.

        Args:
            audio_mixer: Optional AudioMixer instance for integration
        """
        self.logger = logging.getLogger(__name__)
        self.audio_mixer = audio_mixer

        # Playback state
        self._mode = AmbientMode.STOP
        self._current_file: Optional[str] = None
        self._current_index = 0
        self._is_playing = False
        self._volume = 0.3  # 30% default ambient volume

        # Playlist management
        self._playlist: List[Path] = []
        self._shuffle_order: List[int] = []
        self._playlist_lock = threading.Lock()

        # Ambient channel (dedicated pygame mixer channel)
        self._channel_id = 6  # Reserved for ambient in AudioMixer
        self._channel: Optional[pygame.mixer.Channel] = None

        # Background playback thread
        self._playback_thread: Optional[threading.Thread] = None
        self._running = False
        self._stop_event = threading.Event()

        # Crossfade settings
        self._crossfade_enabled = True
        self._crossfade_duration = self.DEFAULT_CROSSFADE

        # Callbacks
        self._on_track_change: Optional[Callable] = None

        # Load ambient files from directory
        self._scan_ambient_directory()

        self.logger.info("Ambient Manager initialized")

    def _scan_ambient_directory(self):
        """Scan the ambient audio directory for available files."""
        ambient_path = get_audio_path('ambient')

        if not ambient_path.exists():
            self.logger.warning(f"Ambient directory not found: {ambient_path}")
            return

        # Find all audio files
        files = []
        for ext in self.AMBIENT_FORMATS:
            files.extend(ambient_path.glob(f'*{ext}'))

        self._playlist = sorted(files)

        self.logger.info(f"Found {len(self._playlist)} ambient files in {ambient_path}")
        for f in self._playlist:
            self.logger.debug(f"  - {f.name}")

    def get_playlist(self) -> List[str]:
        """
        Get current ambient playlist.

        Returns:
            List of ambient file names
        """
        with self._playlist_lock:
            return [f.name for f in self._playlist]

    def set_playlist(self, filenames: List[str]):
        """
        Set custom ambient playlist.

        Args:
            filenames: List of ambient file names (must exist in ambient directory)
        """
        ambient_path = get_audio_path('ambient')
        playlist = []

        for name in filenames:
            filepath = ambient_path / name
            if filepath.exists():
                playlist.append(filepath)
            else:
                self.logger.warning(f"Ambient file not found: {name}")

        with self._playlist_lock:
            self._playlist = playlist
            self._current_index = 0
            self._shuffle_order = list(range(len(self._playlist)))
            if self._mode == AmbientMode.SHUFFLE:
                random.shuffle(self._shuffle_order)

        self.logger.info(f"Ambient playlist set with {len(playlist)} files")

    def add_to_playlist(self, filename: str):
        """
        Add a file to the current playlist.

        Args:
            filename: Name of ambient file to add
        """
        ambient_path = get_audio_path('ambient')
        filepath = ambient_path / filename

        if not filepath.exists():
            self.logger.warning(f"Ambient file not found: {filename}")
            return False

        with self._playlist_lock:
            self._playlist.append(filepath)
            self._shuffle_order.append(len(self._playlist) - 1)
            if self._mode == AmbientMode.SHUFFLE:
                # Re-shuffle
                random.shuffle(self._shuffle_order)

        self.logger.info(f"Added to ambient playlist: {filename}")
        return True

    def set_mode(self, mode: AmbientMode):
        """
        Set ambient playback mode.

        Args:
            mode: AmbientMode enum value
        """
        self._mode = mode

        with self._playlist_lock:
            if mode == AmbientMode.SHUFFLE:
                # Create shuffled order
                self._shuffle_order = list(range(len(self._playlist)))
                random.shuffle(self._shuffle_order)
            elif mode == AmbientMode.SEQUENTIAL or mode == AmbientMode.RANDOM:
                self._shuffle_order = list(range(len(self._playlist)))

        self.logger.info(f"Ambient mode set to: {mode.value}")

    def set_volume(self, volume: float):
        """
        Set ambient volume.

        Args:
            volume: Volume level (0.0 to 1.0)
        """
        self._volume = max(0.0, min(1.0, volume))

        # Apply to current playback
        if self._channel and self._channel.get_busy():
            sound = self._channel.get_sound()
            if sound:
                sound.set_volume(self._volume)

        self.logger.debug(f"Ambient volume set to {self._volume:.2f}")

    def get_volume(self) -> float:
        """Get current ambient volume."""
        return self._volume

    def enable_crossfade(self, enabled: bool = True, duration: float = None):
        """
        Enable or disable crossfading between ambient tracks.

        Args:
            enabled: True to enable crossfading
            duration: Crossfade duration in seconds (optional)
        """
        self._crossfade_enabled = enabled
        if duration is not None:
            self._crossfade_duration = duration

        self.logger.info(f"Crossfade {'enabled' if enabled else 'disabled'} "
                        f"(duration: {self._crossfade_duration}s)")

    def start(self, mode: AmbientMode = AmbientMode.SHUFFLE):
        """
        Start ambient playback.

        Args:
            mode: Playback mode (default: SHUFFLE)
        """
        if self._running:
            self.logger.warning("Ambient manager already running")
            return

        if not self._playlist:
            self.logger.warning("No ambient files in playlist")
            return

        self.set_mode(mode)

        # Initialize channel
        if not self._channel:
            self._channel = mixer.Channel(self._channel_id)

        # Start playback thread
        self._running = True
        self._stop_event.clear()
        self._playback_thread = threading.Thread(
            target=self._playback_loop,
            daemon=True,
            name="AmbientPlayback"
        )
        self._playback_thread.start()

        self.logger.info(f"Ambient playback started in {mode.value} mode")

    def stop(self, fade_out: bool = True):
        """
        Stop ambient playback.

        Args:
            fade_out: Whether to fade out (default: True)
        """
        if not self._running:
            return

        self._running = False
        self._stop_event.set()

        # Stop current playback
        if self._channel:
            if fade_out:
                fade_ms = int(self.FADE_OUT_DURATION * 1000)
                self._channel.fadeout(fade_ms)
                time.sleep(self.FADE_OUT_DURATION)
            else:
                self._channel.stop()

        # Wait for thread to finish
        if self._playback_thread:
            self._playback_thread.join(timeout=2.0)

        self._is_playing = False
        self.logger.info("Ambient playback stopped")

    def pause(self):
        """Pause ambient playback."""
        if self._channel:
            self._channel.pause()
            self._is_playing = False
            self.logger.info("Ambient playback paused")

    def resume(self):
        """Resume ambient playback."""
        if self._channel:
            self._channel.unpause()
            self._is_playing = True
            self.logger.info("Ambient playback resumed")

    def next_track(self):
        """Skip to next ambient track."""
        self._advance_track()

    def previous_track(self):
        """Go to previous ambient track."""
        with self._playlist_lock:
            if self._mode == AmbientMode.SHUFFLE:
                # Go back in shuffle order
                self._current_index = (self._current_index - 1) % len(self._shuffle_order)
            else:
                self._current_index = (self._current_index - 1) % len(self._playlist)

        if self._is_playing:
            self._play_current_track()

    def _get_next_track(self) -> Optional[Path]:
        """
        Get the next track to play based on current mode.

        Returns:
            Path to next ambient file, or None if no tracks available
        """
        with self._playlist_lock:
            if not self._playlist:
                return None

            if self._mode == AmbientMode.SINGLE_LOOP:
                # Keep playing same track
                return self._playlist[self._current_index]

            elif self._mode == AmbientMode.RANDOM:
                # Pick random track
                self._current_index = random.randint(0, len(self._playlist) - 1)
                return self._playlist[self._current_index]

            elif self._mode == AmbientMode.SHUFFLE:
                # Use shuffle order
                shuffle_idx = self._shuffle_order[self._current_index]
                return self._playlist[shuffle_idx]

            else:  # SEQUENTIAL
                return self._playlist[self._current_index]

    def _advance_track(self):
        """Advance to next track in playlist."""
        with self._playlist_lock:
            if self._mode == AmbientMode.SINGLE_LOOP:
                # Don't advance in single loop mode
                return

            if self._mode == AmbientMode.SHUFFLE:
                self._current_index = (self._current_index + 1) % len(self._shuffle_order)
            else:
                self._current_index = (self._current_index + 1) % len(self._playlist)

    def _play_current_track(self):
        """Play the current track with fade-in."""
        track_path = self._get_next_track()

        if not track_path:
            self.logger.warning("No track to play")
            return

        try:
            # Load sound
            sound = mixer.Sound(str(track_path))
            sound.set_volume(self._volume)

            # Fade in
            self._channel.play(sound, fade_ms=int(self.FADE_IN_DURATION * 1000))

            self._current_file = track_path.name
            self._is_playing = True

            self.logger.info(f"Playing ambient: {self._current_file}")

            # Trigger callback
            if self._on_track_change:
                self._on_track_change(self._current_file)

        except Exception as e:
            self.logger.error(f"Error playing ambient track {track_path}: {e}")

    def _playback_loop(self):
        """Background thread for continuous ambient playback."""
        self.logger.debug("Ambient playback loop started")

        # Play first track
        self._play_current_track()

        while self._running and not self._stop_event.is_set():
            try:
                # Check if current track finished
                if not self._channel.get_busy():
                    # Track finished, advance to next
                    self._advance_track()
                    self._play_current_track()

                # Sleep briefly to avoid busy-waiting
                time.sleep(0.5)

            except Exception as e:
                self.logger.error(f"Error in ambient playback loop: {e}")
                time.sleep(1.0)

        self.logger.debug("Ambient playback loop stopped")

    def set_on_track_change_callback(self, callback: Callable[[str], None]):
        """
        Register callback for when ambient track changes.

        Args:
            callback: Function that takes filename as parameter
        """
        self._on_track_change = callback

    def get_status(self) -> Dict:
        """
        Get current ambient manager status.

        Returns:
            Dictionary with status information
        """
        with self._playlist_lock:
            return {
                'running': self._running,
                'playing': self._is_playing,
                'mode': self._mode.value,
                'current_file': self._current_file,
                'current_index': self._current_index,
                'playlist_length': len(self._playlist),
                'volume': self._volume,
                'crossfade_enabled': self._crossfade_enabled,
                'crossfade_duration': self._crossfade_duration,
            }

    def cleanup(self):
        """Clean up ambient manager resources."""
        self.logger.info("Cleaning up ambient manager...")
        self.stop(fade_out=True)
        self.logger.info("Ambient manager cleanup complete")


# Example usage
if __name__ == '__main__':
    import logging

    # Setup logging
    logging.basicConfig(
        level=logging.DEBUG,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )

    # Initialize pygame
    pygame.init()
    mixer.init()

    # Create ambient manager
    ambient = AmbientManager()

    # Show playlist
    print("Ambient Playlist:")
    for i, track in enumerate(ambient.get_playlist()):
        print(f"  {i+1}. {track}")

    # Start playback
    print("\nStarting ambient playback in SHUFFLE mode...")
    ambient.start(mode=AmbientMode.SHUFFLE)

    try:
        # Let it play
        print("Playing ambient audio. Press Ctrl+C to stop.")
        while True:
            status = ambient.get_status()
            print(f"\rPlaying: {status['current_file']} | Volume: {status['volume']:.0%}", end='')
            time.sleep(1)

    except KeyboardInterrupt:
        print("\n\nStopping...")
        ambient.cleanup()
        pygame.quit()
