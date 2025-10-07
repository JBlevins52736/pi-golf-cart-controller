"""
Audio Mixing System for Golf Cart Audio Controller
Manages multi-channel audio playback with pygame.mixer for 5.1 surround sound
"""

import os
import logging
import threading
import random
import time
from pathlib import Path
from typing import Optional, List, Dict, Union
from enum import IntEnum

import pygame
from pygame import mixer

from config import (
    AUDIO_SETTINGS,
    VOLUME_DEFAULTS,
    AUDIO_SUBDIRS,
    get_audio_path
)


class AudioChannel(IntEnum):
    """Audio channel assignments for 5.1 surround system."""
    MUSIC_LEFT = 0          # Music stereo pair
    MUSIC_RIGHT = 1
    SFX_1 = 2              # Sound effects channels
    SFX_2 = 3
    SFX_3 = 4
    SFX_4 = 5
    AMBIENT = 6            # Ambient sounds
    VOICE = 7              # Voice notifications


class AudioMixer:
    """
    Multi-channel audio mixer with support for music, SFX, ambient, and voice.

    Features:
    - 5.1 surround sound support (48kHz, 6 channels)
    - 8 simultaneous sounds
    - Automatic audio ducking for voice/SFX
    - Playlist management with shuffle support
    - Volume control per category and master
    - Crossfading between tracks
    - Thread-safe operations
    """

    # Supported audio formats
    MUSIC_FORMATS = ('.mp3', '.ogg', '.wav')
    SFX_FORMATS = ('.wav', '.ogg')
    AMBIENT_FORMATS = ('.wav', '.mp3', '.ogg')
    VOICE_FORMATS = ('.wav', '.ogg')

    # Audio ducking settings
    DUCK_AMOUNT = 0.5           # Reduce music to 50% when ducking
    DUCK_FADE_DURATION = 0.3    # 300ms fade for ducking
    UNDUCK_DELAY = 0.5          # Wait 500ms after SFX before unducking

    def __init__(self):
        """Initialize the audio mixer system."""
        self.logger = logging.getLogger(__name__)

        # Volume state (0.0 to 1.0)
        self._volumes = {
            'master': VOLUME_DEFAULTS['master'] / 100.0,
            'music': VOLUME_DEFAULTS['music'] / 100.0,
            'sfx': VOLUME_DEFAULTS['sfx'] / 100.0,
            'ambient': VOLUME_DEFAULTS['ambient'] / 100.0,
            'voice': 1.0  # Voice always at full volume
        }
        self._volume_lock = threading.Lock()

        # Music state
        self._current_music: Optional[str] = None
        self._current_music_volume = self._volumes['music']
        self._is_ducked = False
        self._music_lock = threading.Lock()

        # Playlist management
        self._playlists: Dict[str, List[str]] = {}
        self._current_playlist: Optional[str] = None
        self._playlist_index = 0
        self._playlist_shuffle = False
        self._playlist_order: List[int] = []
        self._playlist_lock = threading.Lock()

        # Audio cache
        self._loaded_sounds: Dict[str, pygame.mixer.Sound] = {}
        self._cache_lock = threading.Lock()

        # Ducking timer
        self._unduck_timer: Optional[threading.Timer] = None

        # Initialize pygame mixer
        self._initialized = False
        self._initialize_mixer()

        self.logger.info("Audio Mixer initialized")

    def _initialize_mixer(self):
        """Initialize pygame mixer with 5.1 surround sound settings."""
        try:
            # Initialize pygame (required before mixer)
            if not pygame.get_init():
                pygame.init()

            # Initialize mixer with 5.1 audio settings
            mixer.init(
                frequency=AUDIO_SETTINGS['sample_rate'],
                size=-16,  # 16-bit signed
                channels=6,  # 5.1 surround (6 channels)
                buffer=AUDIO_SETTINGS['buffer_size']
            )

            # Set number of mixing channels for simultaneous sounds
            mixer.set_num_channels(AUDIO_SETTINGS['channels'])

            # Reserve channels for specific purposes
            mixer.Channel(AudioChannel.MUSIC_LEFT).set_volume(self._volumes['music'])
            mixer.Channel(AudioChannel.MUSIC_RIGHT).set_volume(self._volumes['music'])
            mixer.Channel(AudioChannel.AMBIENT).set_volume(self._volumes['ambient'])
            mixer.Channel(AudioChannel.VOICE).set_volume(self._volumes['voice'])

            self._initialized = True
            self.logger.info(
                f"Pygame mixer initialized: "
                f"{AUDIO_SETTINGS['sample_rate']}Hz, "
                f"6 channels (5.1), "
                f"{AUDIO_SETTINGS['buffer_size']} buffer, "
                f"{AUDIO_SETTINGS['channels']} mixing channels"
            )

        except Exception as e:
            self.logger.error(f"Failed to initialize pygame mixer: {e}")
            raise

    def _load_sound(self, filepath: Path) -> Optional[pygame.mixer.Sound]:
        """
        Load an audio file into memory.

        Args:
            filepath: Path to the audio file

        Returns:
            pygame.mixer.Sound object or None if loading failed
        """
        # Check cache first
        cache_key = str(filepath)
        with self._cache_lock:
            if cache_key in self._loaded_sounds:
                return self._loaded_sounds[cache_key]

        # Load sound
        try:
            if not filepath.exists():
                self.logger.warning(f"Audio file not found: {filepath}")
                return None

            sound = mixer.Sound(str(filepath))

            # Cache the sound
            with self._cache_lock:
                self._loaded_sounds[cache_key] = sound

            self.logger.debug(f"Loaded audio: {filepath.name}")
            return sound

        except Exception as e:
            self.logger.error(f"Error loading audio file {filepath}: {e}")
            return None

    def _find_audio_file(self, category: str, filename: str) -> Optional[Path]:
        """
        Find an audio file in the specified category directory.

        Args:
            category: Audio category ('music', 'sfx', 'ambient', 'voice')
            filename: Filename (with or without extension)

        Returns:
            Path to the file or None if not found
        """
        base_path = get_audio_path(category)

        # Try exact filename first
        filepath = base_path / filename
        if filepath.exists():
            return filepath

        # Try with different extensions
        formats = {
            'music': self.MUSIC_FORMATS,
            'sfx': self.SFX_FORMATS,
            'ambient': self.AMBIENT_FORMATS,
            'voice': self.VOICE_FORMATS
        }.get(category, ('.wav', '.mp3', '.ogg'))

        for ext in formats:
            if not filename.endswith(ext):
                filepath = base_path / f"{filename}{ext}"
                if filepath.exists():
                    return filepath

        self.logger.warning(f"Audio file '{filename}' not found in {category}")
        return None

    def _get_next_sfx_channel(self) -> Optional[pygame.mixer.Channel]:
        """
        Get the next available SFX channel.

        Returns:
            Available SFX channel or None if all busy
        """
        sfx_channels = [
            AudioChannel.SFX_1,
            AudioChannel.SFX_2,
            AudioChannel.SFX_3,
            AudioChannel.SFX_4
        ]

        for channel_id in sfx_channels:
            channel = mixer.Channel(channel_id)
            if not channel.get_busy():
                return channel

        # If all busy, use the first one (will stop current sound)
        self.logger.debug("All SFX channels busy, reusing channel")
        return mixer.Channel(AudioChannel.SFX_1)

    # Music playback methods

    def play_music(self, track: str, loop: bool = True, fade_in: float = 0):
        """
        Play background music on the music channels.

        Args:
            track: Name of the music file
            loop: Whether to loop the track
            fade_in: Fade-in duration in seconds
        """
        filepath = self._find_audio_file('music', track)
        if filepath is None:
            return

        try:
            with self._music_lock:
                # Stop current music if playing
                if self._current_music:
                    self.stop_music(fade_out=500)

                # Load and play music using pygame.mixer.music (better for long tracks)
                mixer.music.load(str(filepath))
                mixer.music.set_volume(self._volumes['music'] * self._volumes['master'])

                # Play with optional fade-in
                fade_ms = int(fade_in * 1000)
                if loop:
                    mixer.music.play(loops=-1, fade_ms=fade_ms)
                else:
                    mixer.music.play(loops=0, fade_ms=fade_ms)

                self._current_music = track
                self._current_music_volume = self._volumes['music']

                # Set up end event for playlist advancement
                if self._current_playlist and not loop:
                    mixer.music.set_endevent(pygame.USEREVENT)

                self.logger.info(f"Playing music: {track} (loop={loop}, fade_in={fade_in}s)")

        except Exception as e:
            self.logger.error(f"Error playing music '{track}': {e}")

    def stop_music(self, fade_out: float = 1000):
        """
        Stop background music.

        Args:
            fade_out: Fade-out duration in milliseconds
        """
        with self._music_lock:
            if self._current_music:
                mixer.music.fadeout(int(fade_out))
                self._current_music = None
                self.logger.info(f"Music stopped (fade_out={fade_out}ms)")

    def crossfade_music(self, new_track: str, duration: float = 2.0):
        """
        Smoothly crossfade from current track to a new track.

        Args:
            new_track: Name of the new music file
            duration: Crossfade duration in seconds
        """
        # Stop current with fade-out and start new with fade-in
        fade_ms = duration / 2  # Split duration between fade-out and fade-in
        self.stop_music(fade_out=fade_ms * 1000)
        time.sleep(fade_ms)  # Wait for fade-out
        self.play_music(new_track, loop=True, fade_in=fade_ms)

    # Sound effects methods

    def play_sfx(self, sound_name: str, volume: float = 1.0):
        """
        Play a sound effect.

        Args:
            sound_name: Name of the sound effect file
            volume: Volume multiplier (0.0 to 1.0)
        """
        filepath = self._find_audio_file('sfx', sound_name)
        if filepath is None:
            return

        sound = self._load_sound(filepath)
        if sound is None:
            return

        try:
            # Get available SFX channel
            channel = self._get_next_sfx_channel()
            if channel:
                # Apply volume
                final_volume = self._volumes['sfx'] * self._volumes['master'] * volume
                sound.set_volume(final_volume)

                # Duck music when playing SFX
                self.duck_music()

                # Play sound
                channel.play(sound)
                self.logger.debug(f"Playing SFX: {sound_name} (volume={volume})")

                # Schedule unduck after sound finishes
                sound_length = sound.get_length()
                self._schedule_unduck(sound_length)

        except Exception as e:
            self.logger.error(f"Error playing SFX '{sound_name}': {e}")

    # Ambient sound methods

    def play_ambient(self, sound_name: str, loop: bool = True):
        """
        Play an ambient sound on the ambient channel.

        Args:
            sound_name: Name of the ambient sound file
            loop: Whether to loop the sound
        """
        filepath = self._find_audio_file('ambient', sound_name)
        if filepath is None:
            return

        sound = self._load_sound(filepath)
        if sound is None:
            return

        try:
            channel = mixer.Channel(AudioChannel.AMBIENT)
            final_volume = self._volumes['ambient'] * self._volumes['master']
            sound.set_volume(final_volume)

            loops = -1 if loop else 0
            channel.play(sound, loops=loops)

            self.logger.info(f"Playing ambient: {sound_name} (loop={loop})")

        except Exception as e:
            self.logger.error(f"Error playing ambient sound '{sound_name}': {e}")

    def stop_ambient(self, fade_out: float = 1000):
        """
        Stop ambient sound.

        Args:
            fade_out: Fade-out duration in milliseconds
        """
        try:
            channel = mixer.Channel(AudioChannel.AMBIENT)
            channel.fadeout(int(fade_out))
            self.logger.info(f"Ambient sound stopped (fade_out={fade_out}ms)")
        except Exception as e:
            self.logger.error(f"Error stopping ambient sound: {e}")

    # Voice notification methods

    def play_voice(self, message: str):
        """
        Play a voice notification.

        Args:
            message: Name of the voice message file
        """
        filepath = self._find_audio_file('voice', message)
        if filepath is None:
            return

        sound = self._load_sound(filepath)
        if sound is None:
            return

        try:
            # Duck music heavily for voice
            self.duck_music(amount=0.3, duration=0.2)

            channel = mixer.Channel(AudioChannel.VOICE)
            final_volume = self._volumes['voice'] * self._volumes['master']
            sound.set_volume(final_volume)

            channel.play(sound)
            self.logger.info(f"Playing voice: {message}")

            # Schedule unduck after voice finishes
            sound_length = sound.get_length()
            self._schedule_unduck(sound_length)

        except Exception as e:
            self.logger.error(f"Error playing voice '{message}': {e}")

    # Volume control methods

    def set_master_volume(self, volume: float):
        """
        Set master volume (affects all audio).

        Args:
            volume: Volume level (0.0 to 1.0)
        """
        volume = max(0.0, min(1.0, volume))
        with self._volume_lock:
            self._volumes['master'] = volume
            self._update_all_volumes()
            self.logger.info(f"Master volume set to {volume:.2f}")

    def set_music_volume(self, volume: float):
        """
        Set music volume.

        Args:
            volume: Volume level (0.0 to 1.0)
        """
        volume = max(0.0, min(1.0, volume))
        with self._volume_lock:
            self._volumes['music'] = volume
            self._current_music_volume = volume
            mixer.music.set_volume(volume * self._volumes['master'])
            self.logger.debug(f"Music volume set to {volume:.2f}")

    def set_sfx_volume(self, volume: float):
        """
        Set sound effects volume.

        Args:
            volume: Volume level (0.0 to 1.0)
        """
        volume = max(0.0, min(1.0, volume))
        with self._volume_lock:
            self._volumes['sfx'] = volume
            self.logger.debug(f"SFX volume set to {volume:.2f}")

    def set_ambient_volume(self, volume: float):
        """
        Set ambient sound volume.

        Args:
            volume: Volume level (0.0 to 1.0)
        """
        volume = max(0.0, min(1.0, volume))
        with self._volume_lock:
            self._volumes['ambient'] = volume
            channel = mixer.Channel(AudioChannel.AMBIENT)
            if channel.get_busy():
                sound = channel.get_sound()
                if sound:
                    sound.set_volume(volume * self._volumes['master'])
            self.logger.debug(f"Ambient volume set to {volume:.2f}")

    def _update_all_volumes(self):
        """Update all channel volumes after master volume change."""
        mixer.music.set_volume(self._volumes['music'] * self._volumes['master'])

        # Update ambient channel if playing
        channel = mixer.Channel(AudioChannel.AMBIENT)
        if channel.get_busy():
            sound = channel.get_sound()
            if sound:
                sound.set_volume(self._volumes['ambient'] * self._volumes['master'])

    def get_all_volumes(self) -> Dict[str, float]:
        """
        Get all current volume levels.

        Returns:
            Dictionary of volume levels (0.0 to 1.0)
        """
        with self._volume_lock:
            return self._volumes.copy()

    # Audio ducking methods

    def duck_music(self, amount: float = None, duration: float = None):
        """
        Reduce music volume (ducking) when SFX or voice plays.

        Args:
            amount: Target volume multiplier (default: 0.5)
            duration: Fade duration in seconds (default: 0.3)
        """
        if amount is None:
            amount = self.DUCK_AMOUNT
        if duration is None:
            duration = self.DUCK_FADE_DURATION

        with self._music_lock:
            if not self._is_ducked and self._current_music:
                target_volume = self._current_music_volume * amount * self._volumes['master']
                mixer.music.set_volume(target_volume)
                self._is_ducked = True
                self.logger.debug(f"Music ducked to {amount:.2f}")

    def unduck_music(self, duration: float = None):
        """
        Restore music volume after ducking.

        Args:
            duration: Fade duration in seconds (default: 0.3)
        """
        if duration is None:
            duration = self.DUCK_FADE_DURATION

        with self._music_lock:
            if self._is_ducked and self._current_music:
                target_volume = self._current_music_volume * self._volumes['master']
                mixer.music.set_volume(target_volume)
                self._is_ducked = False
                self.logger.debug("Music unducked")

    def _schedule_unduck(self, delay: float):
        """
        Schedule automatic unduck after a delay.

        Args:
            delay: Delay in seconds
        """
        # Cancel existing timer
        if self._unduck_timer:
            self._unduck_timer.cancel()

        # Schedule new unduck
        total_delay = delay + self.UNDUCK_DELAY
        self._unduck_timer = threading.Timer(total_delay, self.unduck_music)
        self._unduck_timer.start()

    # Playlist management methods

    def create_playlist(self, name: str, tracks: List[str]):
        """
        Create a named playlist.

        Args:
            name: Playlist name
            tracks: List of track filenames
        """
        with self._playlist_lock:
            self._playlists[name] = tracks.copy()
            self.logger.info(f"Playlist '{name}' created with {len(tracks)} tracks")

    def play_playlist(self, name: str, shuffle: bool = False):
        """
        Play a playlist.

        Args:
            name: Playlist name
            shuffle: Whether to shuffle the playlist
        """
        with self._playlist_lock:
            if name not in self._playlists:
                self.logger.warning(f"Playlist '{name}' not found")
                return

            self._current_playlist = name
            self._playlist_index = 0
            self._playlist_shuffle = shuffle

            # Create play order
            playlist_length = len(self._playlists[name])
            self._playlist_order = list(range(playlist_length))

            if shuffle:
                random.shuffle(self._playlist_order)

            self.logger.info(f"Playing playlist '{name}' (shuffle={shuffle})")

        # Play first track
        self._play_playlist_track()

    def next_track(self):
        """Skip to next track in playlist."""
        with self._playlist_lock:
            if not self._current_playlist:
                self.logger.warning("No active playlist")
                return

            self._playlist_index += 1
            if self._playlist_index >= len(self._playlist_order):
                self._playlist_index = 0  # Loop back to start

        self._play_playlist_track()

    def previous_track(self):
        """Go to previous track in playlist."""
        with self._playlist_lock:
            if not self._current_playlist:
                self.logger.warning("No active playlist")
                return

            self._playlist_index -= 1
            if self._playlist_index < 0:
                self._playlist_index = len(self._playlist_order) - 1  # Loop to end

        self._play_playlist_track()

    def _play_playlist_track(self):
        """Play the current track in the active playlist."""
        with self._playlist_lock:
            if not self._current_playlist:
                return

            playlist = self._playlists[self._current_playlist]
            track_index = self._playlist_order[self._playlist_index]
            track = playlist[track_index]

        self.play_music(track, loop=False, fade_in=1.0)
        self.logger.info(f"Playing track {self._playlist_index + 1}/{len(self._playlist_order)}: {track}")

    # State query methods

    def get_current_music(self) -> Optional[str]:
        """
        Get the currently playing music track.

        Returns:
            Track name or None if no music playing
        """
        with self._music_lock:
            return self._current_music

    def is_music_playing(self) -> bool:
        """
        Check if music is currently playing.

        Returns:
            True if music is playing, False otherwise
        """
        return mixer.music.get_busy()

    # Cleanup

    def cleanup(self):
        """Clean up audio resources."""
        self.logger.info("Cleaning up audio mixer...")

        # Cancel timers
        if self._unduck_timer:
            self._unduck_timer.cancel()

        # Stop all audio
        mixer.music.stop()
        mixer.stop()

        # Clear cache
        with self._cache_lock:
            self._loaded_sounds.clear()

        # Quit mixer
        if self._initialized:
            mixer.quit()
            self._initialized = False

        self.logger.info("Audio mixer cleanup complete")

    def __enter__(self):
        """Context manager entry."""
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

    # Initialize mixer
    audio = AudioMixer()

    try:
        # Example: Play music
        audio.play_music('background_music.mp3', loop=True)

        # Example: Play sound effect
        time.sleep(2)
        audio.play_sfx('horn.wav')

        # Example: Create and play playlist
        audio.create_playlist('driving', [
            'track1.mp3',
            'track2.mp3',
            'track3.mp3'
        ])
        audio.play_playlist('driving', shuffle=True)

        # Keep running
        print("Audio mixer running. Press Ctrl+C to exit.")
        while True:
            time.sleep(1)

    except KeyboardInterrupt:
        print("\nShutting down...")
    finally:
        audio.cleanup()
