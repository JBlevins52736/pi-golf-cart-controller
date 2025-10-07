"""
Golf Cart Audio Controller - Main Application
Integrates GPIO button control with multi-channel audio system
"""

import sys
import os
import logging
import signal
import time
from pathlib import Path
from typing import Optional

import pygame

# Add src directory to path
sys.path.insert(0, str(Path(__file__).parent))

# Import configuration
from config import (
    GPIO_PINS,
    MODES,
    MODE_SETTINGS,
    VOLUME_STEP,
    VOLUME_MIN,
    VOLUME_MAX,
    LOGGING,
    DEV_MODE,
    NETWORK
)

# Import components
from gpio_controller import GPIOController
from audio_mixer import AudioMixer
from surround_controller import SurroundController
from api_server import start_api_server, APIServer


class GolfCartController:
    """
    Main golf cart audio controller application.

    Integrates:
    - GPIO button input handling
    - Multi-channel audio playback
    - 5.1 surround sound control
    - Mode switching and boost activation
    """

    # Target frame rate for main loop
    TARGET_FPS = 60

    def __init__(self):
        """Initialize the golf cart controller."""
        self.logger = logging.getLogger(__name__)
        self.running = False

        # Components
        self.gpio: Optional[GPIOController] = None
        self.audio: Optional[AudioMixer] = None
        self.surround: Optional[SurroundController] = None
        self.api_server: Optional[APIServer] = None

        # State
        self.current_mode = 'eco'
        self.master_volume = 70  # Percentage (0-100)
        self.boost_active = False
        self.boost_timer_start: Optional[float] = None
        self.emergency_stopped = False

        # Pygame
        self.clock: Optional[pygame.time.Clock] = None

        self.logger.info("Golf Cart Controller initialized")

    def initialize(self):
        """Initialize all subsystems."""
        print("\n" + "="*60)
        print("🏌️  Golf Cart Audio System Starting...")
        print("="*60 + "\n")

        self.logger.info("Initializing subsystems...")

        try:
            # Initialize pygame
            self._init_pygame()

            # Initialize audio systems
            self._init_audio()

            # Initialize GPIO
            self._init_gpio()

            # Start API server
            self._init_api_server()

            # Setup signal handlers for graceful shutdown
            self._setup_signal_handlers()

            # Play startup sound if available
            self._play_startup_sound()

            # Load initial mode
            self._apply_mode('eco')

            self.logger.info("All subsystems initialized successfully")

            print("="*60)
            print("✅ System Ready - Press buttons or use API")
            print(f"   API: http://localhost:{NETWORK['api_port']}/api/status")
            print("="*60 + "\n")

        except Exception as e:
            self.logger.error(f"Failed to initialize: {e}")
            raise

    def _init_pygame(self):
        """Initialize pygame and create clock."""
        self.logger.info("Initializing pygame...")
        pygame.init()
        self.clock = pygame.time.Clock()
        self.logger.info("Pygame initialized")

    def _init_audio(self):
        """Initialize audio mixer and surround controller."""
        self.logger.info("Initializing audio systems...")

        # Create audio mixer
        self.audio = AudioMixer()

        # Create surround controller
        self.surround = SurroundController(audio_mixer=self.audio)

        # Set initial volume
        self.audio.set_master_volume(self.master_volume / 100.0)

        self.logger.info("Audio systems initialized")

    def _init_gpio(self):
        """Initialize GPIO controller and register button callbacks."""
        self.logger.info("Initializing GPIO...")

        # Create GPIO controller
        self.gpio = GPIOController()

        # Setup button pins
        self.gpio.setup_buttons()

        # Register button callbacks
        self.gpio.register_callback('emergency_stop', self._on_emergency_stop)
        self.gpio.register_callback('horn', self._on_horn)
        self.gpio.register_callback('boost', self._on_boost)
        self.gpio.register_callback('mode_eco', self._on_mode_eco)
        self.gpio.register_callback('mode_sport', self._on_mode_sport)
        self.gpio.register_callback('mode_party', self._on_mode_party)
        self.gpio.register_callback('volume_up', self._on_volume_up)
        self.gpio.register_callback('volume_down', self._on_volume_down)

        self.logger.info("GPIO initialized with button callbacks")

    def _init_api_server(self):
        """Initialize and start Flask API server in background thread."""
        self.logger.info("Starting API server...")

        self.api_server = start_api_server(self)

        self.logger.info(f"API server running on port {NETWORK['api_port']}")

    def _play_startup_sound(self):
        """Play startup sound if available."""
        try:
            self.audio.play_sfx('startup.wav', volume=0.8)
            time.sleep(0.5)  # Let startup sound play
            self.logger.info("Startup sound played")
        except Exception as e:
            # Startup sound is optional
            self.logger.debug(f"Startup sound not available: {e}")

    def _setup_signal_handlers(self):
        """Setup signal handlers for graceful shutdown."""
        signal.signal(signal.SIGINT, self._signal_handler)
        signal.signal(signal.SIGTERM, self._signal_handler)

    def _signal_handler(self, signum, frame):
        """Handle shutdown signals."""
        self.logger.info(f"Received signal {signum}, shutting down...")
        self.stop()

    # Button callback handlers

    def _on_emergency_stop(self):
        """Handle emergency stop button press."""
        self.logger.critical("🛑 EMERGENCY STOP ACTIVATED!")
        print("\n" + "="*50)
        print("🛑 EMERGENCY STOP")
        print("="*50 + "\n")

        # Stop all audio immediately
        self.audio.stop_music(fade_out=0)
        self.audio.stop_ambient(fade_out=0)
        pygame.mixer.stop()  # Stop all channels

        # Set emergency state
        self.emergency_stopped = True
        self.boost_active = False

        # Log event
        self.logger.critical("All audio stopped due to emergency stop")

    def _on_horn(self):
        """Handle horn button press."""
        if self.emergency_stopped:
            return

        self.logger.info("🎺 Horn pressed")
        print("🎺 Horn pressed")

        # Play horn sound effect
        self.audio.play_sfx('horn.wav', volume=1.0)

    def _on_boost(self):
        """Handle boost button press."""
        if self.emergency_stopped:
            return

        self.logger.info("⚡ BOOST ACTIVATED!")
        print("\n" + "="*50)
        print("⚡ BOOST ACTIVATED")
        print("="*50 + "\n")

        # Activate boost mode
        self.boost_active = True
        self.boost_timer_start = time.time()

        # Play boost activation sound
        self.audio.play_sfx('boost_activate.wav', volume=1.0)

        # Wait a moment for SFX to play, then switch music
        time.sleep(0.3)

        # Play boost theme music
        self.audio.crossfade_music('boost_theme.mp3', duration=1.0)

        # Apply party preset for maximum impact
        self.surround.preset_party()

        self.logger.info(f"Boost will last {MODE_SETTINGS['boost_duration']} seconds")

    def _on_mode_eco(self):
        """Handle eco mode button press."""
        if self.emergency_stopped:
            return

        self._apply_mode('eco')

    def _on_mode_sport(self):
        """Handle sport mode button press."""
        if self.emergency_stopped:
            return

        self._apply_mode('sport')

    def _on_mode_party(self):
        """Handle party mode button press."""
        if self.emergency_stopped:
            return

        self._apply_mode('party')

    def _apply_mode(self, mode: str):
        """
        Apply a driving mode.

        Args:
            mode: Mode name ('eco', 'sport', 'party')
        """
        if mode not in MODES:
            self.logger.error(f"Invalid mode: {mode}")
            return

        self.current_mode = mode
        mode_upper = mode.upper()

        self.logger.info(f"🎮 {mode_upper} MODE activated")
        print("\n" + "="*50)
        print(f"🎮 {mode_upper} MODE")
        print("="*50 + "\n")

        # Apply surround preset
        if mode == 'eco':
            self.surround.preset_eco()
            # Play eco music
            self.audio.crossfade_music('eco_mode.mp3', duration=2.0)
            # Play nature ambient
            self.audio.play_ambient('nature.wav', loop=True)

        elif mode == 'sport':
            self.surround.preset_music()  # Balanced preset
            # Play sport music
            self.audio.crossfade_music('sport_mode.mp3', duration=2.0)
            # Play engine ambient
            self.audio.play_ambient('engine_idle.wav', loop=True)

        elif mode == 'party':
            self.surround.preset_party()
            # Play party music
            self.audio.crossfade_music('party_mode.mp3', duration=2.0)
            # Stop ambient for party mode
            self.audio.stop_ambient(fade_out=1000)

    def _on_volume_up(self):
        """Handle volume up button press."""
        if self.emergency_stopped:
            return

        # Increase volume
        self.master_volume = min(VOLUME_MAX, self.master_volume + VOLUME_STEP)

        # Apply to audio mixer
        self.audio.set_master_volume(self.master_volume / 100.0)

        # Apply to surround controller
        self.surround.set_master_volume(self.master_volume)

        self.logger.info(f"🔊 Volume UP: {self.master_volume}%")
        print(f"🔊 Volume: {self.master_volume}%")

    def _on_volume_down(self):
        """Handle volume down button press."""
        if self.emergency_stopped:
            return

        # Decrease volume
        self.master_volume = max(VOLUME_MIN, self.master_volume - VOLUME_STEP)

        # Apply to audio mixer
        self.audio.set_master_volume(self.master_volume / 100.0)

        # Apply to surround controller
        self.surround.set_master_volume(self.master_volume)

        self.logger.info(f"🔉 Volume DOWN: {self.master_volume}%")
        print(f"🔉 Volume: {self.master_volume}%")

    # Main loop

    def run(self):
        """
        Run the main application loop.

        Handles:
        - Boost timer updates
        - Pygame event processing
        - Audio transitions
        """
        self.logger.info("Starting main loop...")
        self.running = True

        print("\n" + "="*50)
        print("🏌️ Golf Cart Audio Controller Running")
        print("="*50)
        print(f"Mode: {self.current_mode.upper()}")
        print(f"Volume: {self.master_volume}%")
        print("="*50 + "\n")

        try:
            while self.running:
                # Maintain target frame rate
                delta_time = self.clock.tick(self.TARGET_FPS) / 1000.0

                # Process pygame events
                self._process_events()

                # Update boost timer
                self._update_boost_timer(delta_time)

                # Update audio transitions (if any)
                self._update_audio()

        except KeyboardInterrupt:
            self.logger.info("Interrupted by user")
        except Exception as e:
            self.logger.error(f"Error in main loop: {e}", exc_info=True)
        finally:
            self.logger.info("Main loop stopped")

    def _process_events(self):
        """Process pygame events."""
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.logger.info("Quit event received")
                self.stop()

            # Handle music end event (for playlist advancement)
            elif event.type == pygame.USEREVENT:
                # Music track ended
                pass

    def _update_boost_timer(self, delta_time: float):
        """
        Update boost mode timer.

        Args:
            delta_time: Time elapsed since last frame (seconds)
        """
        if self.boost_active and self.boost_timer_start is not None:
            elapsed = time.time() - self.boost_timer_start

            if elapsed >= MODE_SETTINGS['boost_duration']:
                # Boost expired
                self._deactivate_boost()

    def _deactivate_boost(self):
        """Deactivate boost mode and return to normal mode."""
        self.logger.info("⚡ Boost deactivated")
        print("\n⚡ Boost ended - returning to normal mode\n")

        self.boost_active = False
        self.boost_timer_start = None

        # Return to current mode music and settings
        self._apply_mode(self.current_mode)

    def _update_audio(self):
        """Update audio system (for time-based transitions, etc.)."""
        # Placeholder for any time-based audio updates
        # Currently audio transitions are handled by pygame.mixer
        pass

    def stop(self):
        """Stop the application and cleanup resources."""
        self.logger.info("Stopping application...")
        self.running = False

    def cleanup(self):
        """Clean up all resources with graceful shutdown sequence."""
        print("\n" + "="*60)
        print("🛑 Shutting down...")
        print("="*60 + "\n")

        self.logger.info("Starting shutdown sequence...")

        try:
            # Fade out all audio
            self.logger.info("Fading out audio...")
            if self.audio:
                self.audio.stop_music(fade_out=2000)
                self.audio.stop_ambient(fade_out=2000)

            # Wait for fade to complete
            time.sleep(2.0)

            # Play shutdown sound if available
            try:
                self.audio.play_sfx('shutdown.wav', volume=0.8)
                time.sleep(1.0)  # Let shutdown sound play
                self.logger.info("Shutdown sound played")
            except Exception:
                # Shutdown sound is optional
                pass

            # Stop API server
            if self.api_server:
                self.api_server.stop()
                self.logger.info("API server stopped")

            # Cleanup GPIO
            if self.gpio:
                self.gpio.cleanup()
                self.logger.info("GPIO cleaned up")

            # Cleanup audio
            if self.audio:
                self.audio.cleanup()
                self.logger.info("Audio cleaned up")

            # Quit pygame
            if pygame.get_init():
                pygame.quit()
                self.logger.info("Pygame quit")

        except Exception as e:
            self.logger.error(f"Error during cleanup: {e}")

        print("="*60)
        print("✅ Shutdown complete")
        print("="*60 + "\n")

        self.logger.info("Cleanup complete")

    def __enter__(self):
        """Context manager entry."""
        self.initialize()
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit."""
        self.cleanup()


def setup_logging():
    """Setup logging configuration."""
    log_file = LOGGING['file']
    log_level = getattr(logging, LOGGING['level'])

    # Create logs directory if needed
    log_file.parent.mkdir(parents=True, exist_ok=True)

    # Setup rotating file handler
    from logging.handlers import RotatingFileHandler

    # File handler
    file_handler = RotatingFileHandler(
        log_file,
        maxBytes=LOGGING['max_bytes'],
        backupCount=LOGGING['backup_count']
    )
    file_handler.setLevel(log_level)
    file_handler.setFormatter(logging.Formatter(
        LOGGING['format'],
        datefmt=LOGGING['date_format']
    ))

    # Console handler
    console_handler = logging.StreamHandler()
    console_handler.setLevel(logging.INFO)
    console_handler.setFormatter(logging.Formatter(
        '%(levelname)s - %(message)s'
    ))

    # Setup root logger
    root_logger = logging.getLogger()
    root_logger.setLevel(log_level)
    root_logger.addHandler(file_handler)
    root_logger.addHandler(console_handler)


def main():
    """Main entry point."""
    # Setup logging
    setup_logging()
    logger = logging.getLogger(__name__)

    logger.info("="*60)
    logger.info("Golf Cart Audio Controller Starting")
    logger.info("="*60)

    if DEV_MODE:
        logger.warning("⚠️  Running in DEVELOPMENT MODE (mock GPIO)")
        print("\n⚠️  DEVELOPMENT MODE - Using mock GPIO\n")

    try:
        # Create and run controller
        with GolfCartController() as controller:
            controller.run()

    except Exception as e:
        logger.error(f"Fatal error: {e}", exc_info=True)
        return 1

    logger.info("Golf Cart Audio Controller stopped normally")
    return 0


if __name__ == '__main__':
    sys.exit(main())
