"""
Pitch Shifting and Audio Effects for Golf Cart Audio Controller
Handles real-time and pre-processed pitch shifting for cart sounds, ambient audio, and SFX.
Mario Kart-style speed-based audio effects.
"""

import os
import logging
import numpy as np
from pathlib import Path
from typing import Optional, Dict, Tuple
import threading
from dataclasses import dataclass

try:
    import librosa
    import soundfile as sf
    LIBROSA_AVAILABLE = True
except ImportError:
    LIBROSA_AVAILABLE = False
    logging.warning("librosa/soundfile not available - pitch shifting disabled")

from scipy import signal
import pygame
from pygame import mixer


@dataclass
class PitchShiftPreset:
    """Preset configurations for pitch shifting."""
    name: str
    semitones: float
    tempo_factor: float
    description: str


class PitchShifter:
    """
    Audio pitch shifting and tempo adjustment.

    Features:
    - Pitch shifting without tempo change (librosa)
    - Tempo adjustment without pitch change
    - Combined pitch + tempo effects
    - Pre-processing for cart sounds
    - Real-time simple pitch shift (speed-based)
    - Mario Kart-style speed effects
    """

    # Preset configurations
    PRESETS = {
        'normal': PitchShiftPreset('normal', 0.0, 1.0, 'Normal speed/pitch'),
        'boost': PitchShiftPreset('boost', 2.0, 1.15, 'Boost mode: higher pitch, faster'),
        'slow': PitchShiftPreset('slow', -2.0, 0.85, 'Eco mode: lower pitch, slower'),
        'turbo': PitchShiftPreset('turbo', 4.0, 1.25, 'Maximum speed effect'),
        'reverse': PitchShiftPreset('reverse', -4.0, 0.75, 'Reverse/backwards effect'),
    }

    # Sample rate for processing
    DEFAULT_SAMPLE_RATE = 48000

    def __init__(self, sample_rate: int = DEFAULT_SAMPLE_RATE):
        """
        Initialize pitch shifter.

        Args:
            sample_rate: Audio sample rate (default: 48000 Hz)
        """
        self.logger = logging.getLogger(__name__)
        self.sample_rate = sample_rate
        self._cache: Dict[str, np.ndarray] = {}
        self._cache_lock = threading.Lock()

        if not LIBROSA_AVAILABLE:
            self.logger.warning("Pitch shifting requires librosa and soundfile")

        self.logger.info(f"Pitch Shifter initialized (sample_rate={sample_rate}Hz)")

    def pitch_shift_file(
        self,
        input_path: Path,
        output_path: Path,
        semitones: float = 0.0,
        tempo_factor: float = 1.0
    ) -> bool:
        """
        Pitch shift an audio file (pre-processing).

        Args:
            input_path: Input audio file
            output_path: Output audio file
            semitones: Pitch shift in semitones (12 = 1 octave up)
            tempo_factor: Tempo multiplier (1.0 = no change, 1.5 = 50% faster)

        Returns:
            True if successful
        """
        if not LIBROSA_AVAILABLE:
            self.logger.error("librosa not available for pitch shifting")
            return False

        try:
            self.logger.info(f"Processing {input_path.name}: "
                           f"pitch={semitones:+.1f} semitones, tempo={tempo_factor:.2f}x")

            # Load audio
            y, sr = librosa.load(str(input_path), sr=self.sample_rate)

            # Apply pitch shift (if needed)
            if semitones != 0.0:
                y = librosa.effects.pitch_shift(y, sr=sr, n_steps=semitones)
                self.logger.debug(f"Applied pitch shift: {semitones:+.1f} semitones")

            # Apply tempo change (if needed)
            if tempo_factor != 1.0:
                y = librosa.effects.time_stretch(y, rate=tempo_factor)
                self.logger.debug(f"Applied tempo change: {tempo_factor:.2f}x")

            # Save processed audio
            sf.write(str(output_path), y, sr)
            self.logger.info(f"Saved to {output_path.name}")

            return True

        except Exception as e:
            self.logger.error(f"Error pitch shifting {input_path}: {e}")
            return False

    def pitch_shift_array(
        self,
        audio_array: np.ndarray,
        semitones: float = 0.0,
        tempo_factor: float = 1.0
    ) -> np.ndarray:
        """
        Pitch shift an audio array (for runtime processing).

        Args:
            audio_array: Audio data as numpy array
            semitones: Pitch shift in semitones
            tempo_factor: Tempo multiplier

        Returns:
            Processed audio array
        """
        if not LIBROSA_AVAILABLE:
            self.logger.error("librosa not available")
            return audio_array

        try:
            # Apply pitch shift
            if semitones != 0.0:
                audio_array = librosa.effects.pitch_shift(
                    audio_array,
                    sr=self.sample_rate,
                    n_steps=semitones
                )

            # Apply tempo change
            if tempo_factor != 1.0:
                audio_array = librosa.effects.time_stretch(
                    audio_array,
                    rate=tempo_factor
                )

            return audio_array

        except Exception as e:
            self.logger.error(f"Error pitch shifting array: {e}")
            return audio_array

    def simple_pitch_shift(self, audio_array: np.ndarray, factor: float) -> np.ndarray:
        """
        Simple pitch shift by resampling (changes tempo too - chipmunk effect).
        Fast but not as high quality as librosa.

        Args:
            audio_array: Audio data
            factor: Pitch factor (1.0 = normal, 2.0 = octave up, 0.5 = octave down)

        Returns:
            Pitch-shifted audio
        """
        try:
            # Resample using scipy
            new_length = int(len(audio_array) / factor)
            resampled = signal.resample(audio_array, new_length)
            return resampled.astype(audio_array.dtype)

        except Exception as e:
            self.logger.error(f"Error in simple pitch shift: {e}")
            return audio_array

    def create_speed_variation(
        self,
        base_file: Path,
        output_dir: Path,
        speed_levels: Dict[str, float]
    ) -> Dict[str, Path]:
        """
        Create multiple speed variations of a sound (e.g., engine at different RPMs).

        Args:
            base_file: Base sound file
            output_dir: Output directory for variations
            speed_levels: Dict of {name: pitch_factor}
                         e.g., {'idle': 1.0, 'slow': 1.2, 'fast': 1.5, 'boost': 1.8}

        Returns:
            Dict of {name: output_path}
        """
        if not LIBROSA_AVAILABLE:
            return {}

        output_dir.mkdir(parents=True, exist_ok=True)
        results = {}

        try:
            # Load base sound
            y, sr = librosa.load(str(base_file), sr=self.sample_rate)
            base_name = base_file.stem

            for name, factor in speed_levels.items():
                # Calculate semitones from factor
                # factor 1.5 = ~7 semitones (perfect fifth)
                semitones = 12 * np.log2(factor)

                # Process
                y_shifted = librosa.effects.pitch_shift(y, sr=sr, n_steps=semitones)

                # Save
                output_path = output_dir / f"{base_name}_{name}.wav"
                sf.write(str(output_path), y_shifted, sr)

                results[name] = output_path
                self.logger.info(f"Created {name} variation: {output_path.name} "
                               f"(pitch={semitones:+.1f} semitones)")

            return results

        except Exception as e:
            self.logger.error(f"Error creating speed variations: {e}")
            return {}

    def apply_preset(
        self,
        input_path: Path,
        output_path: Path,
        preset_name: str
    ) -> bool:
        """
        Apply a named preset to an audio file.

        Args:
            input_path: Input file
            output_path: Output file
            preset_name: Preset name ('normal', 'boost', 'slow', 'turbo', 'reverse')

        Returns:
            True if successful
        """
        if preset_name not in self.PRESETS:
            self.logger.error(f"Unknown preset: {preset_name}")
            return False

        preset = self.PRESETS[preset_name]
        self.logger.info(f"Applying preset '{preset.name}': {preset.description}")

        return self.pitch_shift_file(
            input_path,
            output_path,
            semitones=preset.semitones,
            tempo_factor=preset.tempo_factor
        )

    def batch_process_directory(
        self,
        input_dir: Path,
        output_dir: Path,
        semitones: float = 0.0,
        tempo_factor: float = 1.0,
        file_pattern: str = "*.wav"
    ) -> int:
        """
        Batch process all files in a directory.

        Args:
            input_dir: Input directory
            output_dir: Output directory
            semitones: Pitch shift
            tempo_factor: Tempo change
            file_pattern: File pattern to match

        Returns:
            Number of files processed
        """
        if not input_dir.exists():
            self.logger.error(f"Input directory not found: {input_dir}")
            return 0

        output_dir.mkdir(parents=True, exist_ok=True)

        files = list(input_dir.glob(file_pattern))
        processed = 0

        for input_file in files:
            output_file = output_dir / input_file.name
            if self.pitch_shift_file(input_file, output_file, semitones, tempo_factor):
                processed += 1

        self.logger.info(f"Batch processed {processed}/{len(files)} files")
        return processed


class CartSoundManager:
    """
    Manages Mario Kart-style cart sounds with pitch shifting based on speed.

    Features:
    - Engine sounds that pitch up with speed
    - Coin collection sounds
    - Item pickup sounds
    - Drift sounds
    - Speed-based ambient variation
    """

    def __init__(self, pitch_shifter: PitchShifter):
        """
        Initialize cart sound manager.

        Args:
            pitch_shifter: PitchShifter instance
        """
        self.logger = logging.getLogger(__name__)
        self.pitch_shifter = pitch_shifter

        # Speed state (0.0 to 1.0, where 1.0 = max speed)
        self._current_speed = 0.0
        self._speed_lock = threading.Lock()

        # Engine sound variations (pre-generated)
        self._engine_sounds: Dict[str, pygame.mixer.Sound] = {}
        self._current_engine_level = 'idle'

        # Sound effects
        self._coin_sound: Optional[pygame.mixer.Sound] = None
        self._horn_sound: Optional[pygame.mixer.Sound] = None
        self._boost_sound: Optional[pygame.mixer.Sound] = None
        self._drift_sound: Optional[pygame.mixer.Sound] = None

        # Engine channel (dedicated)
        self._engine_channel_id = 6  # Ambient channel
        self._engine_channel: Optional[pygame.mixer.Channel] = None

        self.logger.info("Cart Sound Manager initialized")

    def load_engine_sounds(self, base_engine_file: Path, output_dir: Path):
        """
        Generate and load engine sound variations at different speeds.

        Args:
            base_engine_file: Base engine idle sound
            output_dir: Directory to save variations
        """
        # Define speed levels and their pitch multipliers
        speed_levels = {
            'idle': 1.0,      # Idle (0-20% speed)
            'slow': 1.15,     # Slow (20-40% speed)
            'medium': 1.30,   # Medium (40-60% speed)
            'fast': 1.50,     # Fast (60-80% speed)
            'boost': 1.75,    # Boost (80-100% speed)
            'turbo': 2.0,     # Max turbo (boost mode)
        }

        self.logger.info("Generating engine sound variations...")

        # Create variations
        variations = self.pitch_shifter.create_speed_variation(
            base_engine_file,
            output_dir,
            speed_levels
        )

        # Load into pygame
        for name, path in variations.items():
            try:
                self._engine_sounds[name] = mixer.Sound(str(path))
                self.logger.info(f"Loaded engine sound: {name}")
            except Exception as e:
                self.logger.error(f"Error loading {name}: {e}")

    def load_sfx(self, sfx_dir: Path):
        """
        Load Mario Kart-style sound effects.

        Args:
            sfx_dir: Directory containing SFX files
        """
        # Expected files:
        # - coin.wav
        # - horn.wav
        # - boost_activate.wav
        # - drift.wav

        sfx_files = {
            'coin': 'coin.wav',
            'horn': 'horn.wav',
            'boost': 'boost_activate.wav',
            'drift': 'drift.wav',
        }

        for name, filename in sfx_files.items():
            filepath = sfx_dir / filename
            if filepath.exists():
                try:
                    sound = mixer.Sound(str(filepath))
                    setattr(self, f'_{name}_sound', sound)
                    self.logger.info(f"Loaded SFX: {name}")
                except Exception as e:
                    self.logger.error(f"Error loading {name}: {e}")
            else:
                self.logger.warning(f"SFX not found: {filename}")

    def set_speed(self, speed: float):
        """
        Set current cart speed and update engine sound accordingly.

        Args:
            speed: Speed value (0.0 to 1.0)
        """
        with self._speed_lock:
            self._current_speed = max(0.0, min(1.0, speed))

        # Determine engine sound level
        if self._current_speed < 0.2:
            level = 'idle'
        elif self._current_speed < 0.4:
            level = 'slow'
        elif self._current_speed < 0.6:
            level = 'medium'
        elif self._current_speed < 0.8:
            level = 'fast'
        elif self._current_speed < 1.0:
            level = 'boost'
        else:
            level = 'turbo'

        # Switch engine sound if level changed
        if level != self._current_engine_level:
            self._switch_engine_sound(level)

    def _switch_engine_sound(self, level: str):
        """
        Switch to a different engine sound level.

        Args:
            level: Engine sound level name
        """
        if level not in self._engine_sounds:
            return

        # Get new engine sound
        new_sound = self._engine_sounds[level]

        # Initialize channel if needed
        if not self._engine_channel:
            self._engine_channel = mixer.Channel(self._engine_channel_id)

        # Crossfade to new engine sound
        if self._engine_channel.get_busy():
            # Fade out current
            self._engine_channel.fadeout(300)  # 300ms fade
            pygame.time.wait(300)

        # Play new engine sound (looping)
        self._engine_channel.play(new_sound, loops=-1, fade_ms=300)

        self._current_engine_level = level
        self.logger.debug(f"Engine sound: {level} (speed={self._current_speed:.2f})")

    def play_coin(self):
        """Play coin collection sound."""
        if self._coin_sound:
            self._coin_sound.play()
            self.logger.debug("Coin sound played")

    def play_horn(self):
        """Play horn sound."""
        if self._horn_sound:
            self._horn_sound.play()
            self.logger.debug("Horn sound played")

    def play_boost(self):
        """Play boost activation sound."""
        if self._boost_sound:
            self._boost_sound.play()
            self.logger.debug("Boost sound played")

    def play_drift(self):
        """Play drift sound."""
        if self._drift_sound:
            self._drift_sound.play()
            self.logger.debug("Drift sound played")

    def stop_engine(self, fade_out: int = 1000):
        """
        Stop engine sound.

        Args:
            fade_out: Fade out duration in ms
        """
        if self._engine_channel:
            self._engine_channel.fadeout(fade_out)
            self.logger.info("Engine sound stopped")

    def get_current_speed(self) -> float:
        """Get current speed value."""
        with self._speed_lock:
            return self._current_speed


# Example usage
if __name__ == '__main__':
    import logging
    from pathlib import Path

    # Setup logging
    logging.basicConfig(
        level=logging.DEBUG,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )

    # Create pitch shifter
    shifter = PitchShifter()

    # Example: Pre-process boost theme
    print("\n=== Pitch Shifting Example ===\n")

    # Simulate processing a file
    input_file = Path("audio/music/boost_theme.mp3")
    output_file = Path("audio/music/boost_theme_pitched.wav")

    if input_file.exists() and LIBROSA_AVAILABLE:
        print(f"Processing: {input_file}")
        shifter.apply_preset(input_file, output_file, 'boost')
        print(f"Output: {output_file}")
    else:
        print("Demo mode - librosa not available or file not found")

    # Example: Create engine sound variations
    print("\n=== Engine Sound Variations ===\n")

    base_engine = Path("audio/ambient/engine_idle.wav")
    output_dir = Path("audio/ambient/engine_variations")

    if base_engine.exists() and LIBROSA_AVAILABLE:
        speed_levels = {
            'idle': 1.0,
            'slow': 1.15,
            'fast': 1.5,
            'boost': 1.75,
        }
        variations = shifter.create_speed_variation(base_engine, output_dir, speed_levels)
        print(f"Created {len(variations)} engine variations")
    else:
        print("Demo mode - skipping engine variations")
