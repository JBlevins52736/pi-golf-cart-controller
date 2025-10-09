# 🖥️➡️💻 Desktop to Headless Migration Guide

## Raspberry Pi OS: Desktop First, Then Headless for Production

Perfect workflow for testing with GUI, then converting to lightweight headless system.

---

## 🎯 Why This Approach?

### Start with Desktop OS

✅ **Visual testing** - See what's happening
✅ **Easy debugging** - GUI tools available
✅ **Web browser** - Test web interface locally
✅ **File management** - Easy to add audio files
✅ **Configuration** - Visual tools like raspi-config

### Convert to Headless for Production

✅ **Better performance** - More RAM/CPU for audio
✅ **Faster boot** - ~8s vs ~30s
✅ **More stable** - Fewer background processes
✅ **Lower power** - Important for battery carts
✅ **Professional** - Production-ready system

---

## 📋 Phase 1: Desktop OS Setup

### 1. Flash Desktop OS

Use [scripts/clean_sd_card_quick.cmd](../scripts/clean_sd_card_quick.cmd) to prepare card.

Then in **Raspberry Pi Imager**:

```
OS: Raspberry Pi OS (64-bit) with Desktop
Version: Latest (Debian 12 Bookworm)
```

**Configure (⚙️ gear icon):**
- Hostname: `golfcart`
- Enable SSH: ✅
- Username: `pi`
- Password: (your choice)
- WiFi: (your network)
- Timezone: (your timezone)
- Keyboard: (your layout)

### 2. Boot and Test

```bash
# SSH into Pi
ssh pi@golfcart.local

# Or connect monitor/keyboard and use GUI
```

### 3. Install Golf Cart Audio

```bash
cd ~
git clone https://github.com/YOUR_USERNAME/pi-golf-cart-controller.git
cd pi-golf-cart-controller
chmod +x scripts/install_raspberry_pi.sh
./scripts/install_raspberry_pi.sh
```

### 4. Test Everything with GUI

**Open Terminal and run:**
```bash
python3 src/main.py
```

**Test in GUI browser:**
- Open Chromium browser
- Go to: http://localhost:5000
- Test all buttons and controls
- Verify audio plays through speakers
- Check volume controls
- Test mode switching

**Test GPIO (if wired):**
- Press physical buttons
- Verify responses in terminal

### 5. Add Your Audio Files

**Use GUI file manager:**
- Open File Manager
- Navigate to `~/pi-golf-cart-controller/audio/`
- Copy your music/sfx files into subdirectories
- Or use USB stick and copy files over

### 6. Fine-Tune Settings

**Edit config.py in GUI:**
```bash
# Open text editor
mousepad ~/pi-golf-cart-controller/src/config.py

# Or use nano via terminal
nano ~/pi-golf-cart-controller/src/config.py
```

Adjust:
- Volume levels
- GPIO pins (if different)
- Audio buffer size
- Network settings

### 7. Test Thoroughly

Run full test suite:
```bash
cd ~/pi-golf-cart-controller
python3 test_system.py
```

Make sure EVERYTHING works before converting to headless!

---

## 🔄 Phase 2: Backup Your Working Setup

**CRITICAL: Backup before converting!**

### Option A: Clone SD Card (Recommended)

**On Windows:**

1. Download [Win32 Disk Imager](https://sourceforge.net/projects/win32diskimager/)

2. **Read** from SD card:
   ```
   Device: E:\ (your SD card)
   Image File: C:\Backups\golfcart-desktop-working.img
   Click: Read
   Wait: 10-20 minutes
   ```

3. **Compress** (optional):
   ```
   7-Zip → Right-click .img → Compress
   Result: ~2GB instead of 32GB
   ```

### Option B: Backup Important Files Only

```bash
# On the Pi, backup config and audio
cd ~
tar -czf golfcart-backup.tar.gz \
    pi-golf-cart-controller/audio \
    pi-golf-cart-controller/src/config.py \
    pi-golf-cart-controller/logs

# Copy to USB or download via SCP
scp golfcart-backup.tar.gz user@your-pc:~/Downloads/
```

---

## 🚀 Phase 3: Convert to Headless

### Method 1: Clean Flash (Recommended)

**Most reliable, starts fresh:**

1. **Shutdown Pi:**
   ```bash
   sudo shutdown -h now
   ```

2. **Remove SD card**

3. **Run quick cleaner:**
   ```bash
   scripts\clean_sd_card_quick.cmd
   ```

4. **Flash Headless OS in Raspberry Pi Imager:**
   ```
   OS: Raspberry Pi OS Lite (64-bit)
   ```

   **Configure (⚙️):**
   - Same hostname: `golfcart`
   - Same username: `pi`
   - Same password
   - Same WiFi
   - **IMPORTANT:** ✅ Enable SSH!

5. **Boot Pi with new image**

6. **SSH in:**
   ```bash
   ssh pi@golfcart.local
   ```

7. **Reinstall golf cart audio:**
   ```bash
   cd ~
   git clone https://github.com/YOUR_USERNAME/pi-golf-cart-controller.git
   cd pi-golf-cart-controller
   chmod +x scripts/install_raspberry_pi.sh
   ./scripts/install_raspberry_pi.sh
   ```

8. **Restore your audio files:**
   ```bash
   # Copy from backup
   scp -r /path/to/backup/audio/* pi@golfcart:~/pi-golf-cart-controller/audio/

   # Or re-copy from USB stick
   ```

9. **Copy your config.py:**
   ```bash
   scp config.py pi@golfcart:~/pi-golf-cart-controller/src/
   ```

10. **Setup auto-start:**
    ```bash
    cd ~/pi-golf-cart-controller
    chmod +x scripts/setup_systemd.sh
    ./scripts/setup_systemd.sh
    ```

11. **Reboot and test:**
    ```bash
    sudo reboot

    # After reboot, check status
    sudo systemctl status golfcart-audio.service
    ```

### Method 2: Convert In-Place (Advanced)

**Converts Desktop to Lite without reflashing:**

```bash
# Remove desktop packages
sudo apt remove --purge raspberrypi-ui-mods \
    lxplug-* \
    scratch* \
    libreoffice* \
    minecraft-pi \
    sonic-pi \
    chromium-browser \
    smartsim \
    mu-editor

sudo apt autoremove --purge
sudo apt clean

# Disable GUI boot
sudo systemctl set-default multi-user.target

# Reboot
sudo reboot
```

**This saves ~2GB space but is less clean than reflashing.**

---

## 📊 Performance Comparison

### Desktop OS
| Metric | Value |
|--------|-------|
| RAM Usage (idle) | ~400 MB |
| Boot Time | ~30 seconds |
| CPU Usage (idle) | ~15-25% |
| Disk Space Used | ~4 GB |
| Background Services | ~40 |

### Headless OS (Lite)
| Metric | Value |
|--------|-------|
| RAM Usage (idle) | ~100 MB |
| Boot Time | ~8 seconds |
| CPU Usage (idle) | <5% |
| Disk Space Used | ~1.5 GB |
| Background Services | ~20 |

### Audio Performance Impact
| Feature | Desktop | Headless |
|---------|---------|----------|
| Simultaneous Sounds | 8 | 12+ |
| Web UI Response | Good | Excellent |
| Pitch Shifting | Some lag | Real-time |
| Overall Stability | Good | Excellent |

---

## ✅ Post-Migration Checklist

After converting to headless, verify:

- [ ] Can SSH into Pi: `ssh pi@golfcart.local`
- [ ] Service auto-starts: `sudo systemctl status golfcart-audio`
- [ ] Web interface accessible: `http://golfcart.local:5000`
- [ ] Audio plays correctly
- [ ] All audio files present
- [ ] GPIO buttons work (if wired)
- [ ] Volume controls work
- [ ] Mode switching works
- [ ] System stable for 30+ minutes

---

## 🔧 Accessing Headless Pi

### SSH
```bash
ssh pi@golfcart.local
```

### Web Interface
```
http://golfcart.local:5000
```

### Copy Files to Pi
```bash
# Single file
scp file.mp3 pi@golfcart:~/pi-golf-cart-controller/audio/music/

# Directory
scp -r audio_folder/* pi@golfcart:~/pi-golf-cart-controller/audio/music/
```

### Edit Files
```bash
# SSH in first
ssh pi@golfcart.local

# Then edit
nano ~/pi-golf-cart-controller/src/config.py
```

### View Logs
```bash
# Real-time logs
sudo journalctl -u golfcart-audio -f

# Recent logs
sudo journalctl -u golfcart-audio -n 100

# Application logs
tail -f ~/pi-golf-cart-controller/logs/golfcart.log
```

---

## 💡 Pro Tips

### During Desktop Phase
1. **Document your changes** - Keep notes of what you modified
2. **Test exhaustively** - Easier to debug with GUI
3. **Take screenshots** - Of working web interface
4. **Backup often** - Before major changes

### For Headless Phase
1. **Setup static IP** - Easier than mDNS/hostname
2. **Enable watchdog** - Auto-reboot if system hangs
3. **Setup monitoring** - Check system health remotely
4. **Create backup script** - Auto-backup config weekly

### Best Practices
1. **Always backup** before major changes
2. **Test after conversion** - Verify everything works
3. **Keep Desktop image** - For troubleshooting
4. **Document your setup** - For future reference

---

## 🆘 Troubleshooting

### Can't SSH After Conversion
```bash
# Make sure SSH was enabled in Pi Imager
# Try IP address instead of hostname
ssh pi@192.168.1.xxx

# Check if Pi is on network
ping golfcart.local
```

### Audio Not Working
```bash
# Check USB sound card
aplay -l

# Test audio
speaker-test -c 2 -t wav

# Check volume
alsamixer
```

### Service Won't Start
```bash
# Check status
sudo systemctl status golfcart-audio

# View errors
sudo journalctl -u golfcart-audio -n 50

# Test manually
cd ~/pi-golf-cart-controller
python3 src/main.py
```

### Web Interface Not Accessible
```bash
# Check if running
sudo systemctl status golfcart-audio

# Check port
sudo netstat -tlnp | grep 5000

# Check firewall
sudo ufw status
```

---

## 🎉 You're Production Ready!

Your golf cart audio system is now:
- ✅ Tested and verified on Desktop
- ✅ Converted to lightweight Headless
- ✅ Auto-starting on boot
- ✅ Production ready!

Enjoy your optimized Mario Kart-style golf cart! 🏎️🎵

---

**Workflow Summary:**
```
Desktop OS (Testing)
     ↓
Test Everything
     ↓
Backup Working Setup
     ↓
Convert to Headless (Production)
     ↓
Deploy & Enjoy!
```
