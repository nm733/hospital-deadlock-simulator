# Smart Safe – ESP32 + Blynk

A keypad-controlled safe built with ESP32, controlled and monitored via the Blynk IoT platform.

## Features
- 4×4 keypad password entry
- Servo-actuated lock
- Red/blue LEDs for feedback
- Buzzer alarm on wrong password
- Blynk app controls: lockdown mode, change password, buzzer on/off, durations
- Wrong-password push notifications via Blynk events

## Hardware
| Component | ESP32 Pin |
|-----------|-----------|
| LCD SDA | Default I2C SDA |
| LCD SCL | Default I2C SCL |
| Keypad rows | 13, 12, 14, 27 |
| Keypad cols | 26, 25, 33, 32 |
| Servo | 17 |
| Red LED | 18 |
| Blue LED | 19 |
| Buzzer | 4 |

## Setup

### 1. Clone the repo
```bash
git clone https://github.com/YOUR_USERNAME/smart-safe.git
cd smart-safe
```

### 2. Add your credentials
```bash
cp secrets_template.h secrets.h
```
Open `secrets.h` and fill in:
- Your Blynk Template ID, Template Name, and Auth Token
- Your WiFi SSID and password
- Your default safe password

> ⚠️ `secrets.h` is listed in `.gitignore` and will **never** be committed.

### 3. Install libraries (Arduino IDE)
- `LiquidCrystal_I2C`
- `Keypad`
- `ESP32Servo`
- `Blynk` (ESP32)

### 4. Flash
Open `smart_safe.ino` in Arduino IDE, select your ESP32 board, and upload.

## Blynk Virtual Pins
| Pin | Function |
|-----|----------|
| V1 | Lockdown switch (on/off) |
| V2 | Change password (text input) |
| V3 | Lockdown duration (minutes) |
| V4 | Buzzer enable/disable |
| V5 | Buzzer duration (5–120 min) |

## License
MIT
