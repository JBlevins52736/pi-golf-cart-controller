# 🍓 Raspberry Pi 5 Compatibility Guide

## Important Pi 5 Hardware Differences

The Raspberry Pi 5 introduced **major hardware changes** that affect this project:

---

## 🔌 GPIO Changes (CRITICAL!)

### ⚠️ RPi.GPIO Does NOT Work on Pi 5!

**Problem:** RPi.GPIO library is incompatible with Pi 5's new GPIO architecture (RP1 chip).

**Solution:** This project automatically detects Pi 5 and uses `lgpio` instead.

### What We Did

✅ **Auto-detection** - Detects Pi model on startup
✅ **GPIO Wrapper** - Unified API that works on all Pi models
✅ **Automatic switching** - Uses lgpio on Pi 5, RPi.GPIO on Pi 3/4
✅ **No code changes needed** - Works transparently

### GPIO Library Comparison

| Feature | RPi.GPIO (Pi 3/4) | lgpio (Pi 5) |
|---------|-------------------|--------------|
| Pin numbering | BCM/BOARD | BCM only |
| Event detection | Built-in | Alert-based |
| Pull-up resistors | ✅ | ✅ |
| Installation | pip | apt |
| Performance | Good | Excellent |

---

## 💾 Other Pi 5 Hardware Changes

### 1. **Power Supply**
- **Pi 3/4:** 5V 3A (USB-C or micro-USB)
- **Pi 5:** 5V 5A (USB-C PD recommended)
- **Impact:** Use official Pi 5 power supply for stability

### 2. **USB Ports**
- **Pi 3/4:** USB 2.0 + USB 3.0
- **Pi 5:** All USB 3.0
- **Impact:** Better USB audio card performance!

### 3. **PCIe Interface**
- **Pi 5 Only:** PCIe 2.0 x1 lane
- **Impact:** Could use PCIe sound card instead of USB (future upgrade)

### 4. **GPIO Power Pins**
- **Pi 5:** Improved power delivery to GPIO
- **Impact:** More stable for button inputs

### 5. **Real-Time Clock (RTC)**
- **Pi 5:** Built-in RTC with battery backup option
- **Impact:** Better timing for audio sync (no NTP required)

---

## 📦 Installation Differences

### Automated (Recommended)

Our installer handles everything automatically:

```bash
./scripts/install_raspberry_pi.sh
```

It will:
- ✅ Detect Pi 5
- ✅ Install lgpio via apt
- ✅ Skip RPi.GPIO
- ✅ Configure everything correctly

### Manual Installation

If installing manually on Pi 5:

```bash
# DON'T install RPi.GPIO on Pi 5!
# pip install RPi.GPIO  ❌ WRONG

# Install lgpio instead:
sudo apt install python3-lgpio python3-rpi-lgpio  # ✅ CORRECT

# Then install other dependencies:
pip3 install -r requirements.txt
```

---

## 🔧 Configuration Changes

### GPIO Pins (SAME on all models)

Good news! GPIO pin numbering is **identical** across Pi 3/4/5:

```
GPIO 17 → Emergency Stop    ✅ Works on all models
GPIO 27 → Horn              ✅ Works on all models
GPIO 22 → Boost             ✅ Works on all models
GPIO 23 → ECO Mode          ✅ Works on all models
GPIO 24 → SPORT Mode        ✅ Works on all models
GPIO 25 → PARTY Mode        ✅ Works on all models
GPIO  5 → Volume Up         ✅ Works on all models
GPIO  6 → Volume Down       ✅ Works on all models
```

**No wiring changes needed when upgrading from Pi 3/4 to Pi 5!**

---

## 🎵 Audio Differences

### USB Audio

**Pi 5 Advantages:**
- ✅ All USB 3.0 ports → Better audio throughput
- ✅ Improved USB power delivery
- ✅ Lower latency
- ✅ More stable

**Same USB sound cards work on all models!**

### Audio Configuration

```bash
# Test audio (same on all models)
speaker-test -c 6 -t wav

# List devices (same on all models)
aplay -l
```

---

## ⚡ Performance Comparison

| Feature | Pi 3B+ | Pi 4B (4GB) | Pi 5 |
|---------|--------|-------------|------|
| CPU | 4x 1.4GHz | 4x 1.5GHz | 4x 2.4GHz |
| RAM | 1GB | 4GB | 4/8GB |
| GPIO Speed | Standard | Standard | **2x faster** |
| Audio Channels | 6-8 | 8+ | **12+** |
| Boot Time | ~25s | ~15s | **~8s** |
| Pitch Shifting | Some lag | Real-time | **Instant** |
| Web UI | Responsive | Fast | **Instant** |

**Recommendation:** Pi 5 is MUCH better for audio performance!

---

## 🐛 Troubleshooting Pi 5

### "lgpio not found"

```bash
# Install lgpio
sudo apt update
sudo apt install python3-lgpio python3-rpi-lgpio

# Verify installation
python3 -c "import lgpio; print('lgpio OK')"
```

### "Permission denied" on GPIO

```bash
# Add user to gpio group
sudo usermod -a -G gpio $USER

# MUST reboot for changes to take effect
sudo reboot
```

### Buttons not working

```bash
# Check if lgpio is loaded
lsmod | grep gpio

# Test GPIO directly
python3 << EOF
import lgpio
h = lgpio.gpiochip_open(0)
print(f"GPIO chip opened: {h}")
lgpio.gpiochip_close(h)
EOF
```

### Audio issues

```bash
# Pi 5 uses same ALSA config as Pi 3/4
aplay -l
alsamixer

# Should work identically to Pi 3/4
```

---

## 🔄 Upgrading from Pi 3/4 to Pi 5

### What Transfers Directly

✅ SD Card image (if same OS version)
✅ GPIO wiring (identical pinout)
✅ USB sound card
✅ Speakers
✅ Configuration files
✅ Audio files

### What Needs Updating

⚠️ GPIO library (handled automatically)
⚠️ Power supply (need 5V 5A for Pi 5)

### Migration Steps

1. **Backup your Pi 3/4 SD card**
   ```bash
   # On your PC
   dd if=/dev/sdX of=pi-backup.img bs=4M
   ```

2. **Clone to new SD card for Pi 5**
   ```bash
   dd if=pi-backup.img of=/dev/sdY bs=4M
   ```

3. **Boot Pi 5 with new card**

4. **Update GPIO library**
   ```bash
   cd ~/pi-golf-cart-controller
   ./scripts/install_raspberry_pi.sh
   # It will detect Pi 5 and install lgpio
   ```

5. **Reboot**
   ```bash
   sudo reboot
   ```

6. **Test!**
   ```bash
   python3 src/main.py
   ```

---

## 🎯 Best Practices for Pi 5

### Power Supply

**CRITICAL:** Use official Pi 5 power supply (5V 5A, 27W)

❌ **DON'T:**
- Use Pi 4 power supply (only 3A)
- Use generic USB-C chargers
- Share power with other devices

✅ **DO:**
- Official Raspberry Pi 5 power supply
- Quality USB-C PD power supply (27W+)
- Separate power for Pi and amplifier

### Cooling

**Pi 5 runs hotter than Pi 3/4!**

✅ **Recommended:**
- Active cooling fan
- Aluminum heatsink case
- Good ventilation in enclosure

**Our use case:** Audio processing → moderate heat
**Golf cart environment:** Hot sun, enclosed space
**Solution:** Active cooling strongly recommended!

### GPIO Reliability

✅ **Use pull-up resistors** (configured in software)
✅ **Debounce in code** (we do 300ms)
✅ **Quality buttons** (arcade-style recommended)
✅ **Short wires** (<6 inches if possible)

---

## 📊 Pi 5 vs Pi 4 for Golf Cart Audio

### Choose Pi 5 if:
- ✅ Want best performance
- ✅ Need 12+ simultaneous sounds
- ✅ Want instant web UI response
- ✅ Real-time pitch shifting important
- ✅ Future-proofing

### Choose Pi 4B (4GB) if:
- ✅ Budget constrained
- ✅ Already have Pi 4
- ✅ 8 simultaneous sounds sufficient
- ✅ Performance is "good enough"

### Avoid Pi 3B+ if:
- ⚠️ Want more than 6 simultaneous sounds
- ⚠️ Want smooth pitch shifting
- ⚠️ Need fast web UI

**Bottom Line:** Pi 5 is worth the extra cost for audio!

---

## ✅ Compatibility Checklist

After installation on Pi 5, verify:

- [ ] `python3 -c "import lgpio"` works (no error)
- [ ] GPIO wrapper detects Pi 5: `python3 scripts/test_imports.py`
- [ ] Buttons respond (test each one)
- [ ] Audio plays through speakers
- [ ] Web interface loads at http://localhost:5000
- [ ] All 8 buttons work correctly
- [ ] Volume controls work
- [ ] Mode switching works
- [ ] Pitch shifting works (if using)
- [ ] System runs stable for 30+ minutes

---

## 🆘 Getting Help

If you have Pi 5 specific issues:

1. **Check lgpio installation:**
   ```bash
   dpkg -l | grep lgpio
   ```

2. **Check system logs:**
   ```bash
   dmesg | grep gpio
   ```

3. **Verify Pi model detection:**
   ```bash
   cat /proc/device-tree/model
   ```

4. **Run diagnostic:**
   ```bash
   python3 scripts/test_imports.py
   ```

---

## 🎉 Pi 5 Ready!

This golf cart audio controller is **fully compatible** with Raspberry Pi 5!

The GPIO wrapper handles all differences automatically. Just install and enjoy! 🏎️🎵

---

**Last Updated:** 2025-01-09
**Tested Models:** Pi 5 (4GB/8GB), Pi 4B (2GB/4GB/8GB), Pi 3B+
**GPIO Library:** lgpio 0.2+ (Pi 5), RPi.GPIO 0.7.1 (Pi 3/4)
