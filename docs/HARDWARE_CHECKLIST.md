# 🔧 Hardware Checklist & Shopping List
## Golf Cart Audio Controller

Complete parts list for building your golf cart audio system.

---

## 🛒 Shopping List

### Core Components (Required)

| Item | Qty | Estimated Price | Notes |
|------|-----|----------------|-------|
| **Raspberry Pi 5 / 4B / 3B+** | 1 | $35-75 | Pi 4B (4GB) or Pi 5 recommended |
| **MicroSD Card (32GB Class 10)** | 1 | $10-15 | SanDisk or Samsung recommended |
| **USB 5.1 Sound Card** | 1 | $20-40 | Sabrent USB-SBCV recommended |
| **Power Supply (5V 3A)** | 1 | $10-15 | Official Raspberry Pi PSU recommended |
| **Momentary Push Buttons** | 8 | $10 | Arcade-style buttons work great |
| **Jumper Wires (Female-Female)** | 20 | $5 | For GPIO connections |
| **Breadboard (Optional)** | 1 | $5 | For prototyping |

**Core Total**: ~$90-165

### Audio System

#### Option A: 5.1 Surround (Full Experience)

| Item | Qty | Price Range | Notes |
|------|-----|-------------|-------|
| **Car Speakers (Full Range)** | 4 | $40-100 | Front & Rear pairs |
| **Center Channel Speaker** | 1 | $20-40 | Voice/dialog |
| **Subwoofer (8" or 10")** | 1 | $50-150 | Bass/engine sounds |
| **6-Channel Amplifier** | 1 | $80-200 | Powers all 6 channels |
| **Speaker Wire (16-18 AWG)** | 100ft | $20-30 | Connect speakers to amp |

**5.1 Surround Total**: ~$210-520

#### Option B: Stereo (Budget Friendly)

| Item | Qty | Price Range | Notes |
|------|-----|-------------|-------|
| **Car Speakers (Full Range)** | 2 | $30-60 | Stereo pair |
| **2-Channel Amplifier** | 1 | $30-80 | Powers speakers |
| **Speaker Wire** | 50ft | $10-15 | Connect to amp |

**Stereo Total**: ~$70-155

### Enclosure & Mounting

| Item | Qty | Price Range | Notes |
|------|-----|-------------|-------|
| **Waterproof Project Box** | 1 | $15-30 | For Raspberry Pi |
| **Panel Mount Buttons** | 8 | included | If using panel mount style |
| **Cable Glands/Grommets** | 10 | $10 | Waterproof cable entry |
| **Velcro Strips** | 1 | $5 | Mounting electronics |
| **Zip Ties** | 1 pack | $5 | Cable management |

**Mounting Total**: ~$35-50

### Optional Upgrades

| Item | Price | Purpose |
|------|-------|---------|
| **Bluetooth USB Dongle** | $10-15 | If Pi 3B+ BT is weak |
| **RGB LED Strip** | $15-30 | Visual effects |
| **LED Indicators** | $10 | Button status lights |
| **Voltage Regulator (12V→5V)** | $15 | Power from cart battery |
| **Emergency Stop Button** | $10 | Large red mushroom button |
| **Cooling Fan** | $10 | For Pi in hot environments |

---

## 🔌 Wiring Components Needed

### Electrical Supplies

- [ ] Soldering iron & solder
- [ ] Wire strippers
- [ ] Crimping tool (if using crimp connectors)
- [ ] Heat shrink tubing
- [ ] Electrical tape
- [ ] Multimeter (for testing)
- [ ] Fuse holder & fuses (10A recommended)

### Connectors

- [ ] Spade connectors (for speakers)
- [ ] Butt connectors (for wire joins)
- [ ] Crimp terminals
- [ ] RCA cables (if using RCA amp inputs)
- [ ] 3.5mm to RCA adapter (for USB sound card)

---

## 📦 Recommended Vendors

### Electronics
- **Raspberry Pi**: [Adafruit](https://www.adafruit.com), [SparkFun](https://www.sparkfun.com), [Amazon](https://www.amazon.com)
- **Buttons**: [Adafruit](https://www.adafruit.com/category/235), [Amazon](https://www.amazon.com)
- **USB Sound Cards**: [Amazon](https://www.amazon.com), [Newegg](https://www.newegg.com)

### Car Audio
- **Speakers & Amps**: [Crutchfield](https://www.crutchfield.com), [Sonic Electronix](https://www.sonicelectronix.com), Amazon
- **Wiring Kits**: [Crutchfield](https://www.crutchfield.com), Parts Express

---

## 🎯 Specific Product Recommendations

### USB Sound Cards (5.1 Output)

✅ **Sabrent AU-EMCA** ($25)
- True 5.1 output
- Good Linux support
- Compact size

✅ **UGREEN USB Audio Adapter** ($20)
- Reliable performance
- Works well with Raspberry Pi

### Buttons

✅ **Arcade Buttons (30mm)** ($1-3 each)
- Durable
- Satisfying click
- Easy to mount
- Available in many colors

✅ **Waterproof Push Buttons** ($2-4 each)
- IP67 rated
- Great for outdoor use
- Built-in LED options

### Amplifiers

✅ **Boss Audio R1004 (4-channel)** ($40-60)
- Budget-friendly
- Good for stereo or 4-speaker setup

✅ **Rockford Fosgate Punch P300X6 (6-channel)** ($150-200)
- Professional grade
- Perfect for 5.1 system
- Clean power

✅ **Lepy LP-2020A (Mini Amp)** ($20-30)
- Perfect for testing/prototyping
- Stereo only
- Very compact

---

## 🧪 Testing Equipment

### Minimum Required
- [ ] Multimeter
- [ ] 3.5mm audio cable (for testing)
- [ ] USB keyboard/mouse (for Pi setup)
- [ ] HDMI cable & monitor (for initial setup)

### Recommended
- [ ] Test speaker (small 4Ω speaker)
- [ ] USB card reader (for flashing SD cards)
- [ ] Spare microSD cards (for backups)

---

## 💡 Installation Tips

### Speaker Placement for Golf Cart

**5.1 Surround Layout:**
```
         FRONT
    [FL]     [FR]
      \       /
       \     /
        [C]
         |
    [Driver Seat]
       /     \
      /       \
    [RL]     [RR]
        [SUB]
         REAR
```

**Stereo Layout:**
```
         FRONT
    [LEFT] [RIGHT]
        \   /
         \ /
    [Driver Seat]
         REAR
```

### Power Considerations

**Option 1: Cart Battery (12V)**
- Use DC-DC converter (12V → 5V)
- Add fuse protection
- More permanent installation

**Option 2: Separate USB Battery**
- Portable power bank (20000mAh+)
- Easier to remove/charge
- Good for testing

**Option 3: AC Power (for testing)**
- Regular wall adapter
- Only works where AC available
- Great for workshop testing

---

## ✅ Pre-Installation Checklist

Before starting installation:

- [ ] All parts purchased and received
- [ ] SD card flashed with Raspberry Pi OS
- [ ] Buttons tested with multimeter
- [ ] Speakers tested with test amp
- [ ] USB sound card tested on computer
- [ ] All tools gathered
- [ ] Installation location decided
- [ ] Wiring route planned
- [ ] Power source identified

---

## 📋 Installation Order

Recommended installation sequence:

1. ✅ Test all components on workbench
2. ✅ Install Raspberry Pi software (see RASPBERRY_PI_SETUP.md)
3. ✅ Wire buttons to GPIO
4. ✅ Test buttons with software
5. ✅ Mount Pi in enclosure
6. ✅ Install amplifier
7. ✅ Install speakers
8. ✅ Connect USB sound card to amp
9. ✅ Test audio output
10. ✅ Cable management & final mounting
11. ✅ Complete system test

---

## 🔊 Speaker Impedance Guide

**Important**: Match speaker impedance to amplifier!

- Most car speakers: 4Ω
- Home speakers: 8Ω
- Check amp specs for supported impedance

**Parallel vs Series:**
- Parallel: Lower impedance (2Ω from two 4Ω speakers)
- Series: Higher impedance (8Ω from two 4Ω speakers)

---

## 💰 Budget Options

### Minimal Setup (~$150)
- Raspberry Pi 3B+ ($35)
- Basic USB sound card ($15)
- 2 car speakers ($30)
- Small 2-channel amp ($25)
- 8 buttons ($10)
- Basic wiring ($15)
- SD card & power supply ($20)

### Mid-Range Setup (~$350)
- Raspberry Pi 4B 4GB ($55)
- Good USB 5.1 sound card ($30)
- 4 car speakers + center ($100)
- 6-channel amp ($150)
- Quality buttons & wiring ($40)
- Enclosure & mounting ($25)

### Premium Setup (~$600)
- Raspberry Pi 5 ($75)
- Premium USB sound card ($40)
- High-quality speakers ($200)
- Premium 6-channel amp ($200)
- Subwoofer ($75)
- Professional enclosure ($50)
- RGB LEDs & extras ($60)

---

## 🎉 Ready to Build!

Use this checklist while shopping and building your system. Check off items as you acquire them!

For installation instructions, see [RASPBERRY_PI_SETUP.md](RASPBERRY_PI_SETUP.md)

Happy building! 🏌️⛳
