"""
Golf Cart Audio System Configuration
Configuration file for Raspberry Pi-based golf cart audio controller
"""

import os
from pathlib import Path

# =============================================================================
# GPIO PIN ASSIGNMENTS
# =============================================================================

# Button GPIO pin mappings (BCM numbering)
GPIO_PINS = {
    'emergency_stop': 17,  # Emergency stop button - highest priority
    'horn': 27,            # Horn button
    'boost': 22,           # Boost mode activation
    'mode_eco': 23,        # Switch to eco mode
    'mode_sport': 24,      # Switch to sport mode
    'mode_party': 25,      # Switch to party mode
    'volume_up': 5,        # Increase volume
    'volume_down': 6,      # Decrease volume
}

# =============================================================================
# AUDIO HARDWARE SETTINGS
# =============================================================================

# USB audio card configuration
AUDIO_CARD_ID = 1  # USB 5.1 sound card ID

# Audio processing settings
AUDIO_SETTINGS = {
    'sample_rate': 48000,      # Sample rate in Hz
    'buffer_size': 1024,       # Audio buffer size in samples
    'channels': 8,             # Number of mixer channels for simultaneous sounds
}

# Default volume levels (0-100)
VOLUME_DEFAULTS = {
    'master': 70,   # Master output volume
    'music': 30,    # Background music volume
    'sfx': 50,      # Sound effects volume
    'ambient': 40,  # Ambient sounds volume
}

# Volume adjustment settings
VOLUME_STEP = 5         # Volume change per button press
VOLUME_MIN = 0          # Minimum volume level
VOLUME_MAX = 100        # Maximum volume level

# =============================================================================
# MODE CONFIGURATION
# =============================================================================

# Available driving modes
MODES = ['eco', 'sport', 'party']
DEFAULT_MODE = 'eco'

# Mode-specific settings
MODE_SETTINGS = {
    'boost_duration': 5,        # Boost mode duration in seconds
    'ambient_interval': 30,     # Time between ambient sounds in seconds
}

# =============================================================================
# NETWORK SETTINGS
# =============================================================================

NETWORK = {
    'hostname': 'golfcart-dev',  # System hostname
    'api_port': 5000,            # API server port
}

# =============================================================================
# SYSTEM PATHS
# =============================================================================

# Base directory (project root)
# Auto-detect based on this file's location
BASE_DIR = Path(__file__).parent.parent

# Audio files directory structure
AUDIO_DIR = BASE_DIR / 'audio'
AUDIO_SUBDIRS = {
    'music': AUDIO_DIR / 'music',      # Background music files
    'sfx': AUDIO_DIR / 'sfx',          # Sound effects
    'ambient': AUDIO_DIR / 'ambient',  # Ambient sounds
    'voice': AUDIO_DIR / 'voice',      # Voice prompts/announcements
}

# System directories
LOGS_DIR = BASE_DIR / 'logs'
DATA_DIR = BASE_DIR / 'data'

# Ensure directories exist
for directory in [AUDIO_DIR, LOGS_DIR, DATA_DIR] + list(AUDIO_SUBDIRS.values()):
    directory.mkdir(parents=True, exist_ok=True)

# =============================================================================
# DEVELOPMENT SETTINGS
# =============================================================================

# Development mode - set to True to use mock GPIO (for testing on non-Pi systems)
DEV_MODE = os.getenv('DEV_MODE', 'False').lower() in ('true', '1', 'yes')

# =============================================================================
# LOGGING CONFIGURATION
# =============================================================================

LOGGING = {
    'level': 'INFO',                          # Logging level: DEBUG, INFO, WARNING, ERROR, CRITICAL
    'file': LOGS_DIR / 'golfcart.log',       # Log file path
    'format': '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    'date_format': '%Y-%m-%d %H:%M:%S',
    'max_bytes': 10 * 1024 * 1024,           # Max log file size: 10MB
    'backup_count': 5,                        # Number of backup log files to keep
}

# =============================================================================
# HELPER FUNCTIONS
# =============================================================================

def get_audio_path(category: str, filename: str = None) -> Path:
    """
    Get the full path to an audio file or directory.

    Args:
        category: Audio category ('music', 'sfx', 'ambient', 'voice')
        filename: Optional filename within the category

    Returns:
        Path object for the audio file or directory
    """
    base_path = AUDIO_SUBDIRS.get(category, AUDIO_DIR)
    if filename:
        return base_path / filename
    return base_path


def get_mode_config(mode: str) -> dict:
    """
    Get configuration for a specific mode.

    Args:
        mode: Mode name ('eco', 'sport', 'party')

    Returns:
        Dictionary with mode-specific settings
    """
    if mode not in MODES:
        raise ValueError(f"Invalid mode: {mode}. Must be one of {MODES}")

    # Return base mode settings (can be extended with mode-specific configs)
    return {
        'name': mode,
        'boost_duration': MODE_SETTINGS['boost_duration'],
        'ambient_interval': MODE_SETTINGS['ambient_interval'],
    }


def validate_config():
    """
    Validate the configuration settings.
    Raises exceptions if configuration is invalid.
    """
    # Validate GPIO pins are unique
    pins = list(GPIO_PINS.values())
    if len(pins) != len(set(pins)):
        raise ValueError("GPIO pins must be unique")

    # Validate volume defaults
    for vol_type, vol_value in VOLUME_DEFAULTS.items():
        if not (VOLUME_MIN <= vol_value <= VOLUME_MAX):
            raise ValueError(f"Volume {vol_type} must be between {VOLUME_MIN} and {VOLUME_MAX}")

    # Validate audio settings
    if AUDIO_SETTINGS['sample_rate'] <= 0:
        raise ValueError("Sample rate must be positive")

    if AUDIO_SETTINGS['buffer_size'] <= 0:
        raise ValueError("Buffer size must be positive")

    if AUDIO_SETTINGS['channels'] <= 0:
        raise ValueError("Number of channels must be positive")

    # Validate default mode exists
    if DEFAULT_MODE not in MODES:
        raise ValueError(f"Default mode {DEFAULT_MODE} not in available modes {MODES}")

    print("Configuration validation passed ✓")


# Validate configuration on import
if __name__ == '__main__':
    validate_config()
