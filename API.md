# Golf Cart Audio Controller - REST API Documentation

Base URL: `http://localhost:5000/api`

## Table of Contents
- [Status Endpoints](#status-endpoints)
- [Music Control](#music-control)
- [Sound Effects](#sound-effects)
- [Volume Control](#volume-control)
- [Surround Control](#surround-control)
- [Mode Control](#mode-control)
- [Error Responses](#error-responses)

---

## Status Endpoints

### Get System Status
Get current system state including mode, volumes, and playback status.

**Endpoint:** `GET /api/status`

**Response:**
```json
{
  "mode": "eco",
  "boost_active": false,
  "emergency_stopped": false,
  "volumes": {
    "master": 70,
    "music": 30,
    "sfx": 50,
    "ambient": 40,
    "voice": 100
  },
  "current_music": "eco_mode.mp3",
  "music_playing": true,
  "surround": {
    "channel_volumes": {
      "front_left": 100,
      "front_right": 100,
      "center": 0,
      "subwoofer": 0,
      "rear_left": 0,
      "rear_right": 0
    },
    "effective_volumes": {
      "front_left": 70.0,
      "front_right": 70.0,
      "center": 0.0,
      "subwoofer": 0.0,
      "rear_left": 0.0,
      "rear_right": 0.0
    },
    "balance": 0,
    "fade": -50,
    "master_volume": 70,
    "muted": false
  }
}
```

**Example:**
```bash
curl http://localhost:5000/api/status
```

---

### Health Check
Simple health check endpoint.

**Endpoint:** `GET /api/health`

**Response:**
```json
{
  "status": "healthy",
  "service": "Golf Cart Audio Controller API"
}
```

**Example:**
```bash
curl http://localhost:5000/api/health
```

---

## Music Control

### Play Music
Play a music track with optional volume control.

**Endpoint:** `POST /api/audio/music/play`

**Request Body:**
```json
{
  "track": "party_mode.mp3",
  "volume": 0.8
}
```

**Parameters:**
- `track` (string, required): Filename of the music track
- `volume` (float, optional): Volume level 0.0-1.0

**Response:**
```json
{
  "success": true,
  "track": "party_mode.mp3",
  "message": "Playing party_mode.mp3"
}
```

**Example:**
```bash
curl -X POST http://localhost:5000/api/audio/music/play \
  -H "Content-Type: application/json" \
  -d '{"track": "party_mode.mp3", "volume": 0.8}'
```

---

### Stop Music
Stop music playback with optional fade-out.

**Endpoint:** `POST /api/audio/music/stop`

**Request Body:**
```json
{
  "fade_out": 2000
}
```

**Parameters:**
- `fade_out` (integer, optional): Fade-out duration in milliseconds (default: 1000)

**Response:**
```json
{
  "success": true,
  "message": "Music stopped"
}
```

**Example:**
```bash
curl -X POST http://localhost:5000/api/audio/music/stop \
  -H "Content-Type: application/json" \
  -d '{"fade_out": 2000}'
```

---

## Sound Effects

### Play Sound Effect
Play a sound effect with optional volume.

**Endpoint:** `POST /api/audio/sfx/play`

**Request Body:**
```json
{
  "sound": "horn.wav",
  "volume": 1.0
}
```

**Parameters:**
- `sound` (string, required): Filename of the sound effect
- `volume` (float, optional): Volume level 0.0-1.0 (default: 1.0)

**Response:**
```json
{
  "success": true,
  "sound": "horn.wav",
  "message": "Playing horn.wav"
}
```

**Example:**
```bash
curl -X POST http://localhost:5000/api/audio/sfx/play \
  -H "Content-Type: application/json" \
  -d '{"sound": "horn.wav", "volume": 1.0}'
```

---

## Volume Control

### Set Master Volume
Set the master volume for all audio.

**Endpoint:** `POST /api/audio/volume/master`

**Request Body:**
```json
{
  "volume": 75
}
```

**Parameters:**
- `volume` (integer, required): Volume level 0-100

**Response:**
```json
{
  "success": true,
  "volume": 75,
  "message": "Master volume set to 75%"
}
```

**Example:**
```bash
curl -X POST http://localhost:5000/api/audio/volume/master \
  -H "Content-Type: application/json" \
  -d '{"volume": 75}'
```

---

### Set Music Volume
Set the music volume level.

**Endpoint:** `POST /api/audio/volume/music`

**Request Body:**
```json
{
  "volume": 50
}
```

**Parameters:**
- `volume` (integer, required): Volume level 0-100

**Response:**
```json
{
  "success": true,
  "volume": 50,
  "message": "Music volume set to 50%"
}
```

**Example:**
```bash
curl -X POST http://localhost:5000/api/audio/volume/music \
  -H "Content-Type: application/json" \
  -d '{"volume": 50}'
```

---

### Set SFX Volume
Set the sound effects volume level.

**Endpoint:** `POST /api/audio/volume/sfx`

**Request Body:**
```json
{
  "volume": 80
}
```

**Parameters:**
- `volume` (integer, required): Volume level 0-100

**Response:**
```json
{
  "success": true,
  "volume": 80,
  "message": "SFX volume set to 80%"
}
```

**Example:**
```bash
curl -X POST http://localhost:5000/api/audio/volume/sfx \
  -H "Content-Type: application/json" \
  -d '{"volume": 80}'
```

---

## Surround Control

### Set Balance
Set left-right audio balance.

**Endpoint:** `POST /api/audio/balance`

**Request Body:**
```json
{
  "balance": -20
}
```

**Parameters:**
- `balance` (integer, required): Balance value -50 to +50
  - -50: Full left (right channels reduced)
  - 0: Centered
  - +50: Full right (left channels reduced)

**Response:**
```json
{
  "success": true,
  "balance": -20,
  "message": "Balance set to -20"
}
```

**Example:**
```bash
curl -X POST http://localhost:5000/api/audio/balance \
  -H "Content-Type: application/json" \
  -d '{"balance": -20}'
```

---

### Set Fade
Set front-rear audio fade.

**Endpoint:** `POST /api/audio/fade`

**Request Body:**
```json
{
  "fade": 10
}
```

**Parameters:**
- `fade` (integer, required): Fade value -50 to +50
  - -50: Full front (rear channels reduced)
  - 0: Centered
  - +50: Full rear (front and center reduced)

**Response:**
```json
{
  "success": true,
  "fade": 10,
  "message": "Fade set to 10"
}
```

**Example:**
```bash
curl -X POST http://localhost:5000/api/audio/fade \
  -H "Content-Type: application/json" \
  -d '{"fade": 10}'
```

---

### Test All Channels
Play a test tone through all surround channels sequentially.

**Endpoint:** `POST /api/surround/test_all`

**Response:**
```json
{
  "success": true,
  "message": "Testing all surround channels..."
}
```

**Note:** This runs asynchronously. Test tones will play in sequence:
1. Front Left
2. Front Right
3. Center
4. Subwoofer
5. Rear Left
6. Rear Right

**Example:**
```bash
curl -X POST http://localhost:5000/api/surround/test_all
```

---

## Mode Control

### Set Mode
Switch to a different driving mode.

**Endpoint:** `POST /api/mode/{mode}`

**Parameters:**
- `mode` (string, required): One of: `eco`, `sport`, `party`

**Modes:**
- **eco**: Front speakers only, nature ambient, power saving
- **sport**: Balanced 5.1, engine sounds, dynamic audio
- **party**: Full volume, bass boost, party music

**Response:**
```json
{
  "success": true,
  "mode": "party",
  "message": "PARTY mode activated"
}
```

**Examples:**
```bash
# Eco mode
curl -X POST http://localhost:5000/api/mode/eco

# Sport mode
curl -X POST http://localhost:5000/api/mode/sport

# Party mode
curl -X POST http://localhost:5000/api/mode/party
```

---

### Activate Boost
Activate temporary boost mode (5 seconds).

**Endpoint:** `POST /api/boost`

**Response:**
```json
{
  "success": true,
  "message": "Boost activated",
  "duration": 1234567890.123
}
```

**Note:**
- Boost lasts 5 seconds
- Applies party preset temporarily
- Plays boost theme music
- Automatically returns to current mode after timeout

**Example:**
```bash
curl -X POST http://localhost:5000/api/boost
```

---

## Error Responses

### 400 Bad Request
Invalid request parameters.

```json
{
  "error": "Missing volume parameter"
}
```

### 403 Forbidden
Emergency stop is active.

```json
{
  "error": "Emergency stop active"
}
```

### 404 Not Found
Endpoint does not exist.

```json
{
  "error": "Not found"
}
```

### 500 Internal Server Error
Server-side error occurred.

```json
{
  "error": "Controller not initialized"
}
```

---

## Usage Examples

### Python
```python
import requests

BASE_URL = "http://localhost:5000/api"

# Get status
status = requests.get(f"{BASE_URL}/status").json()
print(f"Current mode: {status['mode']}")

# Play music
requests.post(
    f"{BASE_URL}/audio/music/play",
    json={"track": "party_mode.mp3", "volume": 0.8}
)

# Set volume
requests.post(
    f"{BASE_URL}/audio/volume/master",
    json={"volume": 80}
)

# Switch mode
requests.post(f"{BASE_URL}/mode/party")
```

### JavaScript
```javascript
const BASE_URL = "http://localhost:5000/api";

// Get status
fetch(`${BASE_URL}/status`)
  .then(res => res.json())
  .then(data => console.log(`Current mode: ${data.mode}`));

// Play music
fetch(`${BASE_URL}/audio/music/play`, {
  method: 'POST',
  headers: {'Content-Type': 'application/json'},
  body: JSON.stringify({track: 'party_mode.mp3', volume: 0.8})
});

// Set volume
fetch(`${BASE_URL}/audio/volume/master`, {
  method: 'POST',
  headers: {'Content-Type': 'application/json'},
  body: JSON.stringify({volume: 80})
});

// Switch mode
fetch(`${BASE_URL}/mode/party`, {method: 'POST'});
```

### Shell Script
```bash
#!/bin/bash

API="http://localhost:5000/api"

# Get current status
curl "$API/status" | jq .

# Morning routine
curl -X POST "$API/mode/eco"
curl -X POST "$API/audio/volume/master" -d '{"volume": 60}'
curl -X POST "$API/audio/music/play" -d '{"track": "eco_mode.mp3"}'

# Party time!
curl -X POST "$API/mode/party"
curl -X POST "$API/audio/volume/master" -d '{"volume": 90}'
curl -X POST "$API/boost"
```

---

## Rate Limiting
Currently no rate limiting is implemented. The API is designed for LAN-only access.

## CORS
CORS is enabled for all origins. The API can be accessed from web browsers.

## Authentication
Currently no authentication is required. Deploy on a trusted network only.

---

**API Version:** 1.0
**Last Updated:** 2025-10-06
