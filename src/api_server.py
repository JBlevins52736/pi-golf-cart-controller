"""
Flask REST API Server for Golf Cart Audio Controller
Runs in background thread to provide HTTP control interface
"""

import logging
import threading
from typing import Optional, TYPE_CHECKING
from pathlib import Path
from flask import Flask, jsonify, request, send_from_directory
from flask_cors import CORS

if TYPE_CHECKING:
    from main import GolfCartController

from config import NETWORK

# Create Flask app
app = Flask(__name__)
CORS(app)  # Enable CORS for web interface access

# Global reference to controller (set by start_api_server)
controller: Optional['GolfCartController'] = None

logger = logging.getLogger(__name__)


# Root endpoint - serve the GUI
@app.route('/')
def index():
    """Serve the web GUI control panel."""
    static_dir = Path(__file__).parent / 'static'
    return send_from_directory(static_dir, 'index.html')


# API documentation endpoint
@app.route('/api')
def api_docs():
    """API documentation."""
    return '''
    <!DOCTYPE html>
    <html>
    <head>
        <title>Golf Cart Audio Controller API</title>
        <style>
            body { font-family: Arial, sans-serif; max-width: 800px; margin: 50px auto; padding: 20px; }
            h1 { color: #2c3e50; }
            h2 { color: #34495e; margin-top: 30px; }
            .endpoint { background: #ecf0f1; padding: 10px; margin: 10px 0; border-radius: 5px; }
            .method { color: #e74c3c; font-weight: bold; }
            .get { color: #27ae60; }
            .post { color: #3498db; }
            code { background: #34495e; color: #ecf0f1; padding: 2px 6px; border-radius: 3px; }
        </style>
    </head>
    <body>
        <h1>🏌️ Golf Cart Audio Controller API</h1>
        <p>Welcome to the Golf Cart Audio Controller REST API!</p>

        <h2>Status Endpoints</h2>
        <div class="endpoint">
            <span class="method get">GET</span> <code>/api/status</code><br>
            Get current system status (mode, volumes, music playing, etc.)
        </div>
        <div class="endpoint">
            <span class="method get">GET</span> <code>/api/health</code><br>
            Health check endpoint
        </div>

        <h2>Music Control</h2>
        <div class="endpoint">
            <span class="method post">POST</span> <code>/api/audio/music/play</code><br>
            Play music - Body: <code>{"file": "filename.mp3"}</code> (optional)
        </div>
        <div class="endpoint">
            <span class="method post">POST</span> <code>/api/audio/music/stop</code><br>
            Stop music playback
        </div>

        <h2>Sound Effects</h2>
        <div class="endpoint">
            <span class="method post">POST</span> <code>/api/audio/sfx/play</code><br>
            Play sound effect - Body: <code>{"file": "sound.wav"}</code>
        </div>

        <h2>Volume Control</h2>
        <div class="endpoint">
            <span class="method post">POST</span> <code>/api/audio/volume/master</code><br>
            Set master volume - Body: <code>{"volume": 50}</code> (0-100)
        </div>
        <div class="endpoint">
            <span class="method post">POST</span> <code>/api/audio/volume/music</code><br>
            Set music volume - Body: <code>{"volume": 50}</code> (0-100)
        </div>
        <div class="endpoint">
            <span class="method post">POST</span> <code>/api/audio/volume/sfx</code><br>
            Set SFX volume - Body: <code>{"volume": 50}</code> (0-100)
        </div>

        <h2>Surround Control</h2>
        <div class="endpoint">
            <span class="method post">POST</span> <code>/api/audio/balance</code><br>
            Set balance - Body: <code>{"balance": -10}</code> (-50 to +50)
        </div>
        <div class="endpoint">
            <span class="method post">POST</span> <code>/api/audio/fade</code><br>
            Set fade - Body: <code>{"fade": -10}</code> (-50 to +50)
        </div>
        <div class="endpoint">
            <span class="method post">POST</span> <code>/api/surround/test_all</code><br>
            Test all surround speakers
        </div>

        <h2>Mode Control</h2>
        <div class="endpoint">
            <span class="method post">POST</span> <code>/api/mode/eco</code><br>
            Switch to ECO mode
        </div>
        <div class="endpoint">
            <span class="method post">POST</span> <code>/api/mode/sport</code><br>
            Switch to SPORT mode
        </div>
        <div class="endpoint">
            <span class="method post">POST</span> <code>/api/mode/party</code><br>
            Switch to PARTY mode
        </div>
        <div class="endpoint">
            <span class="method post">POST</span> <code>/api/boost</code><br>
            Toggle boost mode
        </div>

        <p style="margin-top: 40px; color: #7f8c8d;">
            <strong>Quick Test:</strong> Try <a href="/api/status">/api/status</a> to see current system status
        </p>
    </body>
    </html>
    '''


# Status endpoints

@app.route('/api/status', methods=['GET'])
def get_status():
    """
    Get current system status.

    Returns:
        JSON with mode, boost status, volumes, current music, etc.
    """
    try:
        if not controller:
            return jsonify({'error': 'Controller not initialized'}), 500

        # Gather status from all components
        status = {
            'mode': controller.current_mode,
            'boost_active': controller.boost_active,
            'emergency_stopped': controller.emergency_stopped,
            'volumes': {
                'master': controller.master_volume,
                **{k: int(v * 100) for k, v in controller.audio.get_all_volumes().items()}
            },
            'current_music': controller.audio.get_current_music(),
            'music_playing': controller.audio.is_music_playing(),
            'surround': controller.surround.get_status(),
        }

        return jsonify(status), 200

    except Exception as e:
        logger.error(f"Error getting status: {e}")
        return jsonify({'error': str(e)}), 500


# Music control endpoints

@app.route('/api/audio/music/play', methods=['POST'])
def play_music():
    """
    Play a music track.

    Request body:
        {
            "track": "track_name.mp3",
            "volume": 0.5  # Optional, 0.0-1.0
        }
    """
    try:
        if controller.emergency_stopped:
            return jsonify({'error': 'Emergency stop active'}), 403

        data = request.get_json()
        if not data or 'track' not in data:
            return jsonify({'error': 'Missing track parameter'}), 400

        track = data['track']
        volume = data.get('volume')

        # Set volume if specified
        if volume is not None:
            controller.audio.set_music_volume(float(volume))

        # Play music
        controller.audio.play_music(track, loop=True, fade_in=1.0)

        return jsonify({
            'success': True,
            'track': track,
            'message': f'Playing {track}'
        }), 200

    except Exception as e:
        logger.error(f"Error playing music: {e}")
        return jsonify({'error': str(e)}), 500


@app.route('/api/audio/music/stop', methods=['POST'])
def stop_music():
    """
    Stop music playback.

    Request body:
        {
            "fade_out": 1000  # Optional, milliseconds
        }
    """
    try:
        data = request.get_json() or {}
        fade_out = data.get('fade_out', 1000)

        controller.audio.stop_music(fade_out=int(fade_out))

        return jsonify({
            'success': True,
            'message': 'Music stopped'
        }), 200

    except Exception as e:
        logger.error(f"Error stopping music: {e}")
        return jsonify({'error': str(e)}), 500


# Sound effects endpoints

@app.route('/api/audio/sfx/play', methods=['POST'])
def play_sfx():
    """
    Play a sound effect.

    Request body:
        {
            "sound": "horn.wav",
            "volume": 1.0  # Optional, 0.0-1.0
        }
    """
    try:
        if controller.emergency_stopped:
            return jsonify({'error': 'Emergency stop active'}), 403

        data = request.get_json()
        if not data or 'sound' not in data:
            return jsonify({'error': 'Missing sound parameter'}), 400

        sound = data['sound']
        volume = data.get('volume', 1.0)

        controller.audio.play_sfx(sound, volume=float(volume))

        return jsonify({
            'success': True,
            'sound': sound,
            'message': f'Playing {sound}'
        }), 200

    except Exception as e:
        logger.error(f"Error playing SFX: {e}")
        return jsonify({'error': str(e)}), 500


# Volume control endpoints

@app.route('/api/audio/volume/master', methods=['POST'])
def set_master_volume():
    """
    Set master volume.

    Request body:
        {
            "volume": 70  # 0-100
        }
    """
    try:
        data = request.get_json()
        if not data or 'volume' not in data:
            return jsonify({'error': 'Missing volume parameter'}), 400

        volume = int(data['volume'])
        if not (0 <= volume <= 100):
            return jsonify({'error': 'Volume must be 0-100'}), 400

        controller.master_volume = volume
        controller.audio.set_master_volume(volume / 100.0)
        controller.surround.set_master_volume(volume)

        return jsonify({
            'success': True,
            'volume': volume,
            'message': f'Master volume set to {volume}%'
        }), 200

    except Exception as e:
        logger.error(f"Error setting master volume: {e}")
        return jsonify({'error': str(e)}), 500


@app.route('/api/audio/volume/music', methods=['POST'])
def set_music_volume():
    """
    Set music volume.

    Request body:
        {
            "volume": 50  # 0-100
        }
    """
    try:
        data = request.get_json()
        if not data or 'volume' not in data:
            return jsonify({'error': 'Missing volume parameter'}), 400

        volume = int(data['volume'])
        if not (0 <= volume <= 100):
            return jsonify({'error': 'Volume must be 0-100'}), 400

        controller.audio.set_music_volume(volume / 100.0)

        return jsonify({
            'success': True,
            'volume': volume,
            'message': f'Music volume set to {volume}%'
        }), 200

    except Exception as e:
        logger.error(f"Error setting music volume: {e}")
        return jsonify({'error': str(e)}), 500


@app.route('/api/audio/volume/sfx', methods=['POST'])
def set_sfx_volume():
    """
    Set sound effects volume.

    Request body:
        {
            "volume": 80  # 0-100
        }
    """
    try:
        data = request.get_json()
        if not data or 'volume' not in data:
            return jsonify({'error': 'Missing volume parameter'}), 400

        volume = int(data['volume'])
        if not (0 <= volume <= 100):
            return jsonify({'error': 'Volume must be 0-100'}), 400

        controller.audio.set_sfx_volume(volume / 100.0)

        return jsonify({
            'success': True,
            'volume': volume,
            'message': f'SFX volume set to {volume}%'
        }), 200

    except Exception as e:
        logger.error(f"Error setting SFX volume: {e}")
        return jsonify({'error': str(e)}), 500


# Surround control endpoints

@app.route('/api/audio/balance', methods=['POST'])
def set_balance():
    """
    Set left-right balance.

    Request body:
        {
            "balance": -20  # -50 to +50
        }
    """
    try:
        data = request.get_json()
        if not data or 'balance' not in data:
            return jsonify({'error': 'Missing balance parameter'}), 400

        balance = int(data['balance'])
        if not (-50 <= balance <= 50):
            return jsonify({'error': 'Balance must be -50 to +50'}), 400

        controller.surround.set_balance(balance)

        return jsonify({
            'success': True,
            'balance': balance,
            'message': f'Balance set to {balance}'
        }), 200

    except Exception as e:
        logger.error(f"Error setting balance: {e}")
        return jsonify({'error': str(e)}), 500


@app.route('/api/audio/fade', methods=['POST'])
def set_fade():
    """
    Set front-rear fade.

    Request body:
        {
            "fade": 10  # -50 to +50
        }
    """
    try:
        data = request.get_json()
        if not data or 'fade' not in data:
            return jsonify({'error': 'Missing fade parameter'}), 400

        fade = int(data['fade'])
        if not (-50 <= fade <= 50):
            return jsonify({'error': 'Fade must be -50 to +50'}), 400

        controller.surround.set_fade(fade)

        return jsonify({
            'success': True,
            'fade': fade,
            'message': f'Fade set to {fade}'
        }), 200

    except Exception as e:
        logger.error(f"Error setting fade: {e}")
        return jsonify({'error': str(e)}), 500


@app.route('/api/surround/test_all', methods=['POST'])
def test_all_channels():
    """Test all surround channels sequentially."""
    try:
        # Run test in background thread (takes several seconds)
        def run_test():
            controller.surround.test_all_channels()

        test_thread = threading.Thread(target=run_test, daemon=True)
        test_thread.start()

        return jsonify({
            'success': True,
            'message': 'Testing all surround channels...'
        }), 200

    except Exception as e:
        logger.error(f"Error testing channels: {e}")
        return jsonify({'error': str(e)}), 500


# Mode control endpoints

@app.route('/api/mode/<mode>', methods=['POST'])
def set_mode(mode: str):
    """
    Set driving mode.

    Args:
        mode: 'eco', 'sport', or 'party'
    """
    try:
        if controller.emergency_stopped:
            return jsonify({'error': 'Emergency stop active'}), 403

        mode = mode.lower()
        if mode not in ['eco', 'sport', 'party']:
            return jsonify({'error': 'Invalid mode. Use eco, sport, or party'}), 400

        # Apply mode using controller method
        controller._apply_mode(mode)

        return jsonify({
            'success': True,
            'mode': mode,
            'message': f'{mode.upper()} mode activated'
        }), 200

    except Exception as e:
        logger.error(f"Error setting mode: {e}")
        return jsonify({'error': str(e)}), 500


# Boost control endpoint

@app.route('/api/boost', methods=['POST'])
def activate_boost():
    """Activate boost mode."""
    try:
        if controller.emergency_stopped:
            return jsonify({'error': 'Emergency stop active'}), 403

        # Trigger boost via callback
        controller._on_boost()

        return jsonify({
            'success': True,
            'message': 'Boost activated',
            'duration': controller.boost_timer_start
        }), 200

    except Exception as e:
        logger.error(f"Error activating boost: {e}")
        return jsonify({'error': str(e)}), 500


# Pitch Shifter endpoints

@app.route('/api/pitch/enable', methods=['POST'])
def enable_pitch_shift():
    """Enable pitch shifting."""
    try:
        data = request.get_json() or {}
        semitones = data.get('semitones', 0)

        if controller.audio_mixer and hasattr(controller.audio_mixer, 'enable_pitch_shift'):
            controller.audio_mixer.enable_pitch_shift(semitones=semitones)
            return jsonify({
                'success': True,
                'enabled': True,
                'semitones': semitones,
                'message': f'Pitch shift enabled ({semitones:+.1f} semitones)'
            }), 200
        else:
            return jsonify({'error': 'Pitch shift not available'}), 400

    except Exception as e:
        logger.error(f"Error enabling pitch shift: {e}")
        return jsonify({'error': str(e)}), 500


@app.route('/api/pitch/disable', methods=['POST'])
def disable_pitch_shift():
    """Disable pitch shifting."""
    try:
        if controller.audio_mixer and hasattr(controller.audio_mixer, 'disable_pitch_shift'):
            controller.audio_mixer.disable_pitch_shift()
            return jsonify({
                'success': True,
                'enabled': False,
                'message': 'Pitch shift disabled'
            }), 200
        else:
            return jsonify({'error': 'Pitch shift not available'}), 400

    except Exception as e:
        logger.error(f"Error disabling pitch shift: {e}")
        return jsonify({'error': str(e)}), 500


@app.route('/api/pitch/set', methods=['POST'])
def set_pitch():
    """Set pitch shift amount in semitones."""
    try:
        data = request.get_json()
        if not data or 'semitones' not in data:
            return jsonify({'error': 'Missing semitones parameter'}), 400

        semitones = float(data['semitones'])

        # Limit range to reasonable values
        if semitones < -12 or semitones > 12:
            return jsonify({'error': 'Semitones must be between -12 and +12'}), 400

        if controller.audio_mixer and hasattr(controller.audio_mixer, 'set_pitch_shift'):
            controller.audio_mixer.set_pitch_shift(semitones)
            return jsonify({
                'success': True,
                'semitones': semitones,
                'message': f'Pitch set to {semitones:+.1f} semitones'
            }), 200
        else:
            return jsonify({'error': 'Pitch shift not available'}), 400

    except ValueError:
        return jsonify({'error': 'Invalid semitones value'}), 400
    except Exception as e:
        logger.error(f"Error setting pitch: {e}")
        return jsonify({'error': str(e)}), 500


# Health check endpoint

@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check endpoint."""
    return jsonify({
        'status': 'healthy',
        'service': 'Golf Cart Audio Controller API'
    }), 200


# API Server control

class APIServer:
    """Flask API server runner."""

    def __init__(self, golf_cart_controller: 'GolfCartController'):
        """
        Initialize API server.

        Args:
            golf_cart_controller: Main controller instance
        """
        global controller
        controller = golf_cart_controller

        self.logger = logging.getLogger(__name__)
        self.server_thread: Optional[threading.Thread] = None
        self.running = False

    def start(self):
        """Start API server in background thread."""
        if self.running:
            self.logger.warning("API server already running")
            return

        self.running = True

        # Run Flask in background thread
        self.server_thread = threading.Thread(
            target=self._run_server,
            name="APIServer",
            daemon=True
        )
        self.server_thread.start()

        self.logger.info(
            f"API server started on http://{NETWORK['hostname']}:{NETWORK['api_port']}"
        )

    def _run_server(self):
        """Run Flask server (called in background thread)."""
        try:
            # Disable Flask development server warning
            import os
            os.environ['FLASK_ENV'] = 'production'

            # Run server
            app.run(
                host='0.0.0.0',  # Listen on all interfaces
                port=NETWORK['api_port'],
                debug=False,
                use_reloader=False,
                threaded=True
            )
        except Exception as e:
            self.logger.error(f"API server error: {e}")

    def stop(self):
        """Stop API server."""
        if not self.running:
            return

        self.running = False
        self.logger.info("API server stopped")


def start_api_server(golf_cart_controller: 'GolfCartController') -> APIServer:
    """
    Start the API server.

    Args:
        golf_cart_controller: Main controller instance

    Returns:
        APIServer instance
    """
    server = APIServer(golf_cart_controller)
    server.start()
    return server


# Example usage
if __name__ == '__main__':
    # Setup logging
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )

    print("Starting API server in standalone mode...")
    print(f"Server will run on http://localhost:{NETWORK['api_port']}")
    print("\nAvailable endpoints:")
    print("  GET  /api/status")
    print("  POST /api/audio/music/play")
    print("  POST /api/audio/music/stop")
    print("  POST /api/audio/sfx/play")
    print("  POST /api/audio/volume/master")
    print("  POST /api/audio/volume/music")
    print("  POST /api/audio/volume/sfx")
    print("  POST /api/audio/balance")
    print("  POST /api/audio/fade")
    print("  POST /api/surround/test_all")
    print("  POST /api/mode/{eco|sport|party}")
    print("  POST /api/boost")
    print("\nPress Ctrl+C to stop\n")

    # Note: Standalone mode requires a controller instance
    print("Warning: Standalone mode requires controller integration")
    print("Run from main.py instead")
