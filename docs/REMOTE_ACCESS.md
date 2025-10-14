# 📱 Remote Access Guide
## Control Your Golf Cart Audio from Any Device

Access and control your golf cart audio system from your phone, tablet, or computer over WiFi!

---

## 🌐 Quick Start

### 1. Find Your Pi's Address

The web interface is accessible at:
- **mDNS (easiest):** `http://raspberrypi.local:5000`
- **IP address:** `http://192.168.x.x:5000`

### 2. Find Your Pi's IP Address

**On the Pi (via SSH):**
```bash
hostname -I
```

**Or check your router's** DHCP client list for "raspberrypi" or "JBDEV"

### 3. Open on Any Device

Open your web browser and navigate to:
```
http://raspberrypi.local:5000
```

Or using the IP address:
```
http://192.168.1.100:5000
```
*(Replace with your Pi's actual IP)*

---

## 📱 Supported Devices

### ✅ Works On:
- **iPhone/iPad** (Safari, Chrome)
- **Android Phone/Tablet** (Chrome, Firefox)
- **Windows PC** (Chrome, Edge, Firefox)
- **Mac** (Safari, Chrome, Firefox)
- **Linux PC** (Any browser)
- **Chromebook**
- **Any device with a web browser on your network!**

---

## 🎮 Web Interface Features

### Control Panels:

#### 🎮 Mode Control
- Switch between ECO, SPORT, and PARTY modes
- Activate BOOST mode
- Real-time mode status

#### 🔊 Volume Control
- Master volume slider
- Individual music and SFX volume
- Real-time volume feedback

#### 🎵 Pitch Shifter (NEW!)
- Toggle pitch shifting on/off
- Adjust pitch from -12 to +12 semitones
- Quick presets (-12, -5, -2, 0, +2, +5)
- Real-time pitch adjustment

#### 🎵 Music Control
- Play/Stop music
- Play horn sound effect
- Test surround sound system

#### 🎧 Surround Control
- Balance control (Left/Right)
- Fade control (Front/Rear)
- Visual feedback

#### 📡 Connection Status
- Real-time connection indicator
- Green = Connected
- Red = Disconnected

---

## 🔧 Setup Instructions

### The Server is Already Configured!

Your Golf Cart Audio Controller is pre-configured to accept connections from other devices.

**No additional setup needed!** The server listens on `0.0.0.0:5000` which means it accepts connections from any device on your network.

### Network Requirements:

1. **Same WiFi Network**
   - Your Pi and control device must be on the same WiFi network
   - Works with home WiFi or mobile hotspot

2. **Port 5000 Open**
   - The Flask server runs on port 5000
   - This port should be open by default
   - If using a firewall, allow port 5000

---

## 📲 Mobile Access Tips

### iOS (iPhone/iPad)

#### Add to Home Screen:
1. Open `http://raspberrypi.local:5000` in Safari
2. Tap the **Share** button
3. Scroll down and tap **"Add to Home Screen"**
4. Name it "Golf Cart Audio"
5. Tap **Add**

Now you have a dedicated app icon! 📱

#### Enable Full Screen:
- The web app is configured with `apple-mobile-web-app-capable`
- When launched from home screen, it runs in full-screen mode
- No browser UI, just the controls!

### Android

#### Add to Home Screen:
1. Open `http://raspberrypi.local:5000` in Chrome
2. Tap the **⋮** menu (top right)
3. Tap **"Add to Home screen"**
4. Name it "Golf Cart Audio"
5. Tap **Add**

#### Chrome PWA Features:
- Runs like a native app
- Fast and responsive
- Works offline (for cached interface)

---

## 🔒 Security Considerations

### Current Setup: **Local Network Only**

The API is accessible to anyone on your local network. This is fine for:
- ✅ Home networks
- ✅ Private WiFi
- ✅ Mobile hotspots
- ✅ Trusted networks

### What's NOT Protected:
- ❌ No password/authentication
- ❌ No HTTPS encryption
- ❌ No rate limiting

### Recommendations:

#### For Home Use:
**Current setup is fine!** No changes needed.

#### For Public Networks:
**Don't use on public WiFi** - Anyone on the network can access your golf cart audio!

#### To Add Security (Optional):

**1. Enable Firewall (allow only specific devices):**
```bash
sudo apt-get install ufw
sudo ufw default deny incoming
sudo ufw allow 22/tcp  # SSH
sudo ufw allow from 192.168.1.0/24 to any port 5000  # Allow local network only
sudo ufw enable
```

**2. Add Basic Authentication:**

Edit `/src/config.py`:
```python
NETWORK = {
    'api_port': 5000,
    'api_host': '0.0.0.0',
    'require_auth': True,  # Add this
    'auth_username': 'admin',  # Add this
    'auth_password': 'your_secure_password'  # Add this
}
```

*(Note: Basic auth implementation not included by default - would require code changes)*

---

## 🌍 Access from Internet (Advanced)

### ⚠️ Not Recommended - Security Risk!

If you want to access from outside your network:

### Option 1: VPN (Recommended)
- Set up WireGuard or OpenVPN on your Pi
- Connect to VPN from anywhere
- Access as if on local network
- **Secure and private!**

### Option 2: Port Forwarding (Not Recommended)
- Forward port 5000 on your router to Pi
- Access via public IP: `http://your_public_ip:5000`
- **⚠️ Security Risk:** Anyone can find and access your system

### Option 3: Tailscale (Easy & Secure)
- Install Tailscale on Pi and your devices
- Access Pi as if on local network
- Works from anywhere
- **Free and secure!**

---

## 🐛 Troubleshooting

### Can't Connect from Phone/Tablet

**1. Check Same Network:**
```bash
# On Pi
hostname -I

# On phone, check WiFi settings
# Ensure connected to same network
```

**2. Try IP Address Instead of .local:**
- mDNS (`.local`) doesn't work on all networks
- Use IP address directly: `http://192.168.1.100:5000`

**3. Check Firewall:**
```bash
# On Pi
sudo ufw status

# If active and blocking, allow port 5000
sudo ufw allow 5000/tcp
```

**4. Restart Flask Server:**
```bash
# On Pi
sudo systemctl restart golfcart-audio

# Or manually:
cd ~/pi-golf-cart-controller
./start.sh
```

### Connection Keeps Dropping

**1. Check WiFi Signal:**
- Move closer to WiFi router
- Pi may be too far from router

**2. Disable Power Saving:**
```bash
# On Pi (if using WiFi)
sudo iw dev wlan0 set power_save off
```

**3. Use Ethernet Instead:**
- More stable than WiFi
- No interference
- Better latency

### Controls Not Working

**1. Check Browser Console:**
- Open browser dev tools (F12)
- Look for errors in console
- API calls should return 200 status

**2. Check Pi Logs:**
```bash
# On Pi
tail -f ~/pi-golf-cart-controller/logs/golfcart.log

# Or systemd logs:
sudo journalctl -u golfcart-audio -f
```

**3. Test API Directly:**
```bash
# From any device on network
curl http://raspberrypi.local:5000/api/health

# Should return:
# {"status": "healthy", "service": "Golf Cart Audio Controller API"}
```

### Slow Response

**1. Check Network Latency:**
```bash
# From your device
ping raspberrypi.local

# Should be <10ms on local network
```

**2. Check Pi CPU Usage:**
```bash
# On Pi
htop

# If CPU at 100%, audio processing may be overloaded
```

**3. Reduce Update Frequency:**
Edit `src/static/index.html` line 774:
```javascript
// Change from 2 seconds to 5 seconds
setInterval(updateStatus, 5000);  // Was 2000
```

---

## 📊 Network Performance

### Expected Performance:

| Metric | Local WiFi | Local Ethernet | Internet (VPN) |
|--------|------------|----------------|----------------|
| **Latency** | 5-20ms | 1-5ms | 50-200ms |
| **Load Time** | <500ms | <200ms | 1-3s |
| **Control Response** | Instant | Instant | Slight delay |
| **Reliability** | Good | Excellent | Variable |

### Bandwidth Usage:
- **Web interface:** ~500 KB initial load
- **Status updates:** ~1 KB every 2 seconds
- **Control commands:** ~200 bytes each
- **Total:** <1 MB per hour of usage

---

## 💡 Tips & Tricks

### Bookmark on Mobile

Save time by adding a bookmark or home screen icon for instant access!

### Use Landscape Mode

On phones, landscape orientation shows more controls side-by-side.

### Multiple Devices

Control from multiple devices simultaneously! Everyone in the golf cart can adjust settings.

### Voice Control (Advanced)

Use iOS Shortcuts or Android Tasker to create voice commands:
```
"Hey Siri, activate party mode"
→ HTTP POST to http://raspberrypi.local:5000/api/mode/party
```

### Create Custom Shortcuts

**iOS Shortcuts Example:**
1. Open Shortcuts app
2. Create new shortcut
3. Add "Get Contents of URL"
4. URL: `http://raspberrypi.local:5000/api/mode/party`
5. Method: POST
6. Name it "Party Mode"
7. Add to home screen

**Android Tasker Example:**
1. Create new task
2. Add HTTP Request action
3. URL: `http://192.168.1.100:5000/api/boost`
4. Method: POST
5. Create widget for home screen

---

## 🔗 API Quick Reference

### Mode Control:
```bash
# ECO mode
curl -X POST http://raspberrypi.local:5000/api/mode/eco

# SPORT mode
curl -X POST http://raspberrypi.local:5000/api/mode/sport

# PARTY mode
curl -X POST http://raspberrypi.local:5000/api/mode/party

# BOOST
curl -X POST http://raspberrypi.local:5000/api/boost
```

### Volume Control:
```bash
# Set master volume to 80%
curl -X POST http://raspberrypi.local:5000/api/audio/volume/master \
  -H "Content-Type: application/json" \
  -d '{"volume": 80}'
```

### Pitch Shifter:
```bash
# Enable pitch shift (+2 semitones)
curl -X POST http://raspberrypi.local:5000/api/pitch/enable \
  -H "Content-Type: application/json" \
  -d '{"semitones": 2}'

# Disable pitch shift
curl -X POST http://raspberrypi.local:5000/api/pitch/disable
```

See [API.md](../API.md) for full documentation.

---

## ✅ Checklist

Before you start:
- [x] Pi is running and connected to network
- [x] golfcart-audio service is running
- [x] Device is on same WiFi network
- [x] Know Pi's IP address or .local name
- [x] Browser is up to date

To test:
- [ ] Open http://raspberrypi.local:5000 in browser
- [ ] See connection status turn green
- [ ] Try changing volume
- [ ] Try switching modes
- [ ] Add to home screen (mobile)

---

## 🆘 Getting Help

If you're still having issues:

1. **Check logs:**
   ```bash
   sudo journalctl -u golfcart-audio -f
   ```

2. **Test locally first:**
   - SSH into Pi
   - Run `curl http://localhost:5000/api/health`
   - Should return JSON response

3. **Check network:**
   - Ensure devices can ping each other
   - Check router for DHCP/firewall issues

4. **Restart everything:**
   ```bash
   # On Pi
   sudo systemctl restart golfcart-audio
   sudo systemctl restart networking
   ```

---

## 🎉 Enjoy!

You can now control your golf cart audio system from anywhere in your home or golf cart!

**Features:**
- 📱 **Mobile-friendly** interface
- 🎵 **Pitch shifting** with presets
- 🔊 **Real-time** volume control
- 🎮 **Mode switching** (ECO/SPORT/PARTY/BOOST)
- 🎧 **Surround sound** balance/fade
- 📡 **Connection status** indicator

**Perfect for:**
- Passengers controlling audio
- Remote testing
- Party mode activation from a distance
- Quick volume adjustments

**Happy cruising! 🏌️🎵**
