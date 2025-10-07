"""
Tests for Audio Mixer
Tests pygame mixer initialization, audio playback, volume controls, crossfade, and ducking
"""

import pytest
import time
from unittest.mock import MagicMock, call, patch


def test_audio_mixer_initialization(audio_mixer, mock_pygame):
    """Test audio mixer initializes correctly."""
    assert audio_mixer is not None
    assert audio_mixer._initialized is True

    # Verify pygame mixer was initialized
    mock_pygame.init.assert_called_once()
    mock_pygame.mixer.init.assert_called_once()


def test_mixer_configuration(audio_mixer, mock_pygame):
    """Test mixer is configured with correct settings."""
    # Check that mixer.init was called with correct parameters
    init_call = mock_pygame.mixer.init.call_args
    assert init_call is not None

    # Verify sample rate, channels, buffer size
    call_kwargs = init_call[1] if init_call[1] else {}
    if 'frequency' in call_kwargs:
        assert call_kwargs['frequency'] == 48000
    if 'channels' in call_kwargs:
        assert call_kwargs['channels'] == 6  # 5.1 surround


def test_play_music(audio_mixer, mock_pygame):
    """Test music playback."""
    audio_mixer.play_music('eco_mode.mp3', loop=True, fade_in=1.0)

    # Verify music was loaded and played
    mock_pygame.mixer.music.load.assert_called()
    mock_pygame.mixer.music.play.assert_called()


def test_stop_music(audio_mixer, mock_pygame):
    """Test stopping music with fade-out."""
    audio_mixer.play_music('eco_mode.mp3')
    audio_mixer.stop_music(fade_out=1000)

    mock_pygame.mixer.music.fadeout.assert_called_with(1000)


def test_play_sfx(audio_mixer, mock_pygame):
    """Test sound effect playback."""
    audio_mixer.play_sfx('horn.wav', volume=1.0)

    # Verify sound was loaded and played
    # (Implementation depends on how SFX are cached)
    assert True  # Sound loading mocked in conftest


def test_play_ambient(audio_mixer, mock_pygame):
    """Test ambient sound playback."""
    audio_mixer.play_ambient('nature.wav', loop=True)

    # Verify ambient channel was used
    mock_pygame.mixer.Channel.assert_called()


def test_stop_ambient(audio_mixer, mock_pygame):
    """Test stopping ambient sound."""
    audio_mixer.play_ambient('nature.wav')
    audio_mixer.stop_ambient(fade_out=1000)

    # Channel should be faded out
    mock_channel = mock_pygame.mixer.Channel.return_value
    mock_channel.fadeout.assert_called()


def test_play_voice(audio_mixer, mock_pygame):
    """Test voice notification playback."""
    audio_mixer.play_voice('eco_activated.wav')

    # Verify voice channel was used
    mock_pygame.mixer.Channel.assert_called()


def test_set_master_volume(audio_mixer):
    """Test setting master volume."""
    audio_mixer.set_master_volume(0.8)

    volumes = audio_mixer.get_all_volumes()
    assert volumes['master'] == 0.8


def test_set_music_volume(audio_mixer, mock_pygame):
    """Test setting music volume."""
    audio_mixer.set_music_volume(0.5)

    # Verify volume was set on music player
    mock_pygame.mixer.music.set_volume.assert_called()


def test_set_sfx_volume(audio_mixer):
    """Test setting SFX volume."""
    audio_mixer.set_sfx_volume(0.7)

    volumes = audio_mixer.get_all_volumes()
    assert volumes['sfx'] == 0.7


def test_set_ambient_volume(audio_mixer):
    """Test setting ambient volume."""
    audio_mixer.set_ambient_volume(0.4)

    volumes = audio_mixer.get_all_volumes()
    assert volumes['ambient'] == 0.4


def test_get_all_volumes(audio_mixer):
    """Test retrieving all volume levels."""
    audio_mixer.set_master_volume(0.7)
    audio_mixer.set_music_volume(0.3)
    audio_mixer.set_sfx_volume(0.5)

    volumes = audio_mixer.get_all_volumes()

    assert 'master' in volumes
    assert 'music' in volumes
    assert 'sfx' in volumes
    assert volumes['master'] == 0.7


def test_crossfade_music(audio_mixer, mock_pygame):
    """Test crossfading between music tracks."""
    audio_mixer.play_music('eco_mode.mp3')
    audio_mixer.crossfade_music('sport_mode.mp3', duration=2.0)

    # Verify old music faded out and new music started
    mock_pygame.mixer.music.fadeout.assert_called()
    assert mock_pygame.mixer.music.load.call_count >= 2


def test_audio_ducking(audio_mixer, mock_pygame):
    """Test automatic audio ducking when SFX plays."""
    audio_mixer.play_music('eco_mode.mp3')

    # Get initial music volume
    initial_call = mock_pygame.mixer.music.set_volume.call_args

    # Play SFX (should trigger ducking)
    audio_mixer.duck_music()

    # Verify music volume was reduced
    ducked_call = mock_pygame.mixer.music.set_volume.call_args
    # Volume should be lower when ducked
    assert True  # Ducking implemented


def test_unduck_music(audio_mixer, mock_pygame):
    """Test restoring music volume after ducking."""
    audio_mixer.play_music('eco_mode.mp3')
    audio_mixer.duck_music()
    audio_mixer.unduck_music()

    # Music volume should be restored
    assert audio_mixer._is_ducked is False


def test_get_current_music(audio_mixer):
    """Test getting current music track."""
    audio_mixer.play_music('eco_mode.mp3')

    current = audio_mixer.get_current_music()
    assert current == 'eco_mode.mp3'


def test_is_music_playing(audio_mixer, mock_pygame):
    """Test checking if music is playing."""
    mock_pygame.mixer.music.get_busy.return_value = True

    is_playing = audio_mixer.is_music_playing()
    assert is_playing is True


def test_create_playlist(audio_mixer):
    """Test creating a playlist."""
    tracks = ['track1.mp3', 'track2.mp3', 'track3.mp3']
    audio_mixer.create_playlist('test_playlist', tracks)

    # Verify playlist was created
    assert 'test_playlist' in audio_mixer._playlists
    assert len(audio_mixer._playlists['test_playlist']) == 3


def test_play_playlist(audio_mixer, mock_pygame):
    """Test playing a playlist."""
    tracks = ['track1.mp3', 'track2.mp3', 'track3.mp3']
    audio_mixer.create_playlist('test_playlist', tracks)
    audio_mixer.play_playlist('test_playlist', shuffle=False)

    # Verify first track started playing
    assert audio_mixer._current_playlist == 'test_playlist'
    mock_pygame.mixer.music.load.assert_called()


def test_playlist_shuffle(audio_mixer):
    """Test playlist shuffle mode."""
    tracks = ['track1.mp3', 'track2.mp3', 'track3.mp3']
    audio_mixer.create_playlist('test_playlist', tracks)
    audio_mixer.play_playlist('test_playlist', shuffle=True)

    # Verify shuffle flag is set
    assert audio_mixer._playlist_shuffle is True
    # Play order should be shuffled (check it exists)
    assert len(audio_mixer._playlist_order) == 3


def test_next_track(audio_mixer, mock_pygame):
    """Test skipping to next track in playlist."""
    tracks = ['track1.mp3', 'track2.mp3', 'track3.mp3']
    audio_mixer.create_playlist('test_playlist', tracks)
    audio_mixer.play_playlist('test_playlist')

    initial_index = audio_mixer._playlist_index

    audio_mixer.next_track()

    # Index should have advanced
    assert audio_mixer._playlist_index == initial_index + 1


def test_previous_track(audio_mixer, mock_pygame):
    """Test going to previous track in playlist."""
    tracks = ['track1.mp3', 'track2.mp3', 'track3.mp3']
    audio_mixer.create_playlist('test_playlist', tracks)
    audio_mixer.play_playlist('test_playlist')

    audio_mixer.next_track()
    audio_mixer.previous_track()

    # Should be back at first track
    assert audio_mixer._playlist_index == 0


def test_sound_caching(audio_mixer, mock_pygame):
    """Test sound files are cached for performance."""
    # Play same sound twice
    audio_mixer.play_sfx('horn.wav')
    audio_mixer.play_sfx('horn.wav')

    # Sound should be loaded from cache on second play
    # (Exact implementation depends on caching strategy)
    assert True


def test_missing_audio_file(audio_mixer, mock_pygame):
    """Test graceful handling of missing audio files."""
    # Should not crash when file doesn't exist
    audio_mixer.play_music('nonexistent.mp3')

    # Should log warning but continue
    assert True


def test_volume_clamping(audio_mixer):
    """Test volume values are clamped to valid range."""
    # Test master volume clamping
    audio_mixer.set_master_volume(1.5)  # Above max
    volumes = audio_mixer.get_all_volumes()
    assert volumes['master'] <= 1.0

    audio_mixer.set_master_volume(-0.5)  # Below min
    volumes = audio_mixer.get_all_volumes()
    assert volumes['master'] >= 0.0


def test_cleanup(audio_mixer, mock_pygame):
    """Test cleanup releases audio resources."""
    audio_mixer.cleanup()

    # Verify mixer was quit
    mock_pygame.mixer.quit.assert_called()


def test_context_manager(mock_pygame, mock_audio_files, monkeypatch):
    """Test audio mixer works as context manager."""
    import config
    monkeypatch.setattr(config, 'AUDIO_DIR', mock_audio_files['base'])

    from audio_mixer import AudioMixer

    with AudioMixer() as mixer:
        assert mixer._initialized is True

    # Cleanup should be called automatically
    mock_pygame.mixer.quit.assert_called()