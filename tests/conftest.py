"""
Pytest Configuration and Shared Fixtures
Provides common test fixtures and mocking setup for all test modules
"""

import pytest
import sys
from pathlib import Path
from unittest.mock import MagicMock, Mock

# Add src to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent / 'src'))


@pytest.fixture
def mock_rpi_gpio(monkeypatch):
    """
    Mock RPi.GPIO module for testing without hardware.

    Returns:
        MagicMock: Mocked GPIO module with common attributes
    """
    # Create mock GPIO module
    mock_gpio = MagicMock()

    # GPIO constants
    mock_gpio.BCM = 11
    mock_gpio.BOARD = 10
    mock_gpio.IN = 1
    mock_gpio.OUT = 0
    mock_gpio.HIGH = 1
    mock_gpio.LOW = 0
    mock_gpio.PUD_UP = 22
    mock_gpio.PUD_DOWN = 21
    mock_gpio.FALLING = 32
    mock_gpio.RISING = 31
    mock_gpio.BOTH = 33

    # Mock functions
    mock_gpio.setmode = MagicMock()
    mock_gpio.setup = MagicMock()
    mock_gpio.cleanup = MagicMock()
    mock_gpio.input = MagicMock(return_value=1)
    mock_gpio.output = MagicMock()
    mock_gpio.add_event_detect = MagicMock()
    mock_gpio.remove_event_detect = MagicMock()
    mock_gpio.setwarnings = MagicMock()

    # Install mock
    sys.modules['RPi'] = MagicMock()
    sys.modules['RPi.GPIO'] = mock_gpio

    return mock_gpio


@pytest.fixture
def mock_pygame(monkeypatch):
    """
    Mock pygame module for testing without audio hardware.

    Returns:
        MagicMock: Mocked pygame module
    """
    # Create mock pygame
    mock_pg = MagicMock()

    # Mock mixer
    mock_mixer = MagicMock()
    mock_mixer.init = MagicMock()
    mock_mixer.quit = MagicMock()
    mock_mixer.get_init = MagicMock(return_value=(48000, -16, 6))
    mock_mixer.set_num_channels = MagicMock()
    mock_mixer.stop = MagicMock()

    # Mock music
    mock_music = MagicMock()
    mock_music.load = MagicMock()
    mock_music.play = MagicMock()
    mock_music.stop = MagicMock()
    mock_music.fadeout = MagicMock()
    mock_music.set_volume = MagicMock()
    mock_music.get_busy = MagicMock(return_value=False)
    mock_music.set_endevent = MagicMock()

    # Mock Sound
    mock_sound = MagicMock()
    mock_sound.play = MagicMock()
    mock_sound.stop = MagicMock()
    mock_sound.set_volume = MagicMock()
    mock_sound.get_length = MagicMock(return_value=1.0)

    # Mock Channel
    mock_channel = MagicMock()
    mock_channel.play = MagicMock()
    mock_channel.stop = MagicMock()
    mock_channel.fadeout = MagicMock()
    mock_channel.set_volume = MagicMock()
    mock_channel.get_busy = MagicMock(return_value=False)
    mock_channel.get_sound = MagicMock(return_value=mock_sound)

    mock_mixer.Channel = MagicMock(return_value=mock_channel)
    mock_mixer.Sound = MagicMock(return_value=mock_sound)
    mock_mixer.music = mock_music

    mock_pg.mixer = mock_mixer
    mock_pg.init = MagicMock()
    mock_pg.quit = MagicMock()
    mock_pg.get_init = MagicMock(return_value=True)
    mock_pg.QUIT = 256
    mock_pg.USEREVENT = 24

    # Install mock
    sys.modules['pygame'] = mock_pg
    sys.modules['pygame.mixer'] = mock_mixer

    return mock_pg


@pytest.fixture
def mock_audio_files(tmp_path):
    """
    Create temporary mock audio files for testing.

    Args:
        tmp_path: Pytest temporary directory fixture

    Returns:
        dict: Paths to mock audio files
    """
    # Create audio directory structure
    audio_dir = tmp_path / "audio"
    music_dir = audio_dir / "music"
    sfx_dir = audio_dir / "sfx"
    ambient_dir = audio_dir / "ambient"
    voice_dir = audio_dir / "voice"

    for dir_path in [music_dir, sfx_dir, ambient_dir, voice_dir]:
        dir_path.mkdir(parents=True)

    # Create mock audio files (empty files for testing)
    files = {
        'music': {
            'eco_mode.mp3': music_dir / 'eco_mode.mp3',
            'sport_mode.mp3': music_dir / 'sport_mode.mp3',
            'party_mode.mp3': music_dir / 'party_mode.mp3',
            'boost_theme.mp3': music_dir / 'boost_theme.mp3',
        },
        'sfx': {
            'horn.wav': sfx_dir / 'horn.wav',
            'boost_activate.wav': sfx_dir / 'boost_activate.wav',
            'startup.wav': sfx_dir / 'startup.wav',
        },
        'ambient': {
            'nature.wav': ambient_dir / 'nature.wav',
            'engine_idle.wav': ambient_dir / 'engine_idle.wav',
        },
        'voice': {
            'eco_activated.wav': voice_dir / 'eco_activated.wav',
        }
    }

    # Create empty files
    for category in files.values():
        for file_path in category.values():
            file_path.touch()

    return {
        'base': audio_dir,
        'files': files
    }


@pytest.fixture
def mock_config(monkeypatch, tmp_path):
    """
    Mock configuration values for testing.

    Args:
        monkeypatch: Pytest monkeypatch fixture
        tmp_path: Pytest temporary directory fixture
    """
    # Mock paths
    base_dir = tmp_path / "pi-golf-cart-controller"
    base_dir.mkdir()

    audio_dir = base_dir / "audio"
    logs_dir = base_dir / "logs"
    data_dir = base_dir / "data"

    for dir_path in [audio_dir, logs_dir, data_dir]:
        dir_path.mkdir()

    # Mock config values
    config_values = {
        'GPIO_PINS': {
            'emergency_stop': 17,
            'horn': 27,
            'boost': 22,
            'mode_eco': 23,
            'mode_sport': 24,
            'mode_party': 25,
            'volume_up': 5,
            'volume_down': 6,
        },
        'AUDIO_SETTINGS': {
            'sample_rate': 48000,
            'buffer_size': 1024,
            'channels': 8,
        },
        'VOLUME_DEFAULTS': {
            'master': 70,
            'music': 30,
            'sfx': 50,
            'ambient': 40,
        },
        'MODE_SETTINGS': {
            'boost_duration': 5,
            'ambient_interval': 30,
        },
        'MODES': ['eco', 'sport', 'party'],
        'BASE_DIR': base_dir,
        'AUDIO_DIR': audio_dir,
        'LOGS_DIR': logs_dir,
        'DATA_DIR': data_dir,
    }

    return config_values


@pytest.fixture
def gpio_controller(mock_rpi_gpio):
    """
    Create GPIOController instance with mocked GPIO.

    Args:
        mock_rpi_gpio: Mocked RPi.GPIO module

    Returns:
        GPIOController: Controller instance for testing
    """
    from gpio_controller import GPIOController
    controller = GPIOController()
    return controller


@pytest.fixture
def audio_mixer(mock_pygame, mock_audio_files, monkeypatch):
    """
    Create AudioMixer instance with mocked pygame.

    Args:
        mock_pygame: Mocked pygame module
        mock_audio_files: Mock audio file paths
        monkeypatch: Pytest monkeypatch fixture

    Returns:
        AudioMixer: Mixer instance for testing
    """
    # Patch config paths to use temporary directory
    import config
    monkeypatch.setattr(config, 'AUDIO_DIR', mock_audio_files['base'])
    monkeypatch.setattr(config, 'AUDIO_SUBDIRS', {
        'music': mock_audio_files['base'] / 'music',
        'sfx': mock_audio_files['base'] / 'sfx',
        'ambient': mock_audio_files['base'] / 'ambient',
        'voice': mock_audio_files['base'] / 'voice',
    })

    from audio_mixer import AudioMixer
    mixer = AudioMixer()
    return mixer


@pytest.fixture
def surround_controller(mock_pygame):
    """
    Create SurroundController instance with mocked pygame.

    Args:
        mock_pygame: Mocked pygame module

    Returns:
        SurroundController: Controller instance for testing
    """
    from surround_controller import SurroundController
    controller = SurroundController()
    return controller


@pytest.fixture(autouse=True)
def reset_modules():
    """
    Auto-use fixture to clean up module imports between tests.
    Removes imported modules to prevent state leakage.
    """
    yield

    # Clean up imported modules
    modules_to_remove = []
    for module_name in sys.modules:
        if module_name.startswith(('gpio_controller', 'audio_mixer', 'surround_controller')):
            modules_to_remove.append(module_name)

    for module_name in modules_to_remove:
        del sys.modules[module_name]