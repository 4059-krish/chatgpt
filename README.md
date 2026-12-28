# KEYRINOS X

A lightweight gaming desktop for Raspberry Pi OS, designed for Raspberry Pi 1 Model B+ (ARMv6).

## What is included

- KEYRINOS X desktop home screen and game launcher
- Snake, Pong and Star Dodge mini-games
- Keyboard, mouse and ESP32 controller input
- Controller status page
- Automatic start after signing in to the Raspberry Pi OS desktop
- Designed for a small display and low-resource Raspberry Pi hardware

This project uses Raspberry Pi OS as its operating-system base. KEYRINOS X is the custom desktop shell and game environment that runs on top of it; it is not a separate Linux distribution.

## Hardware target

- Raspberry Pi 1 Model B+ (ARMv6, 512 MB RAM)
- ESP32 DevKit V1 controller over USB serial
- Existing joystick, A/B/START/SELECT buttons and SSD1306 OLED

The desktop reads ESP32 serial lines in this format at 115200 baud:

```text
x,y,joy,a,b,start,select
```

## Controls

| Input | Desktop | Games |
|---|---|---|
| Arrow keys / WASD | Move selection | Move player |
| Enter / Space | Open selected item | Game action |
| Mouse click | Open cards and games | Aim/move where supported |
| Mouse movement | Hover over cards | Pong and Star Dodge movement |
| Joystick X/Y | Navigate menus | Move player |
| ESP32 A / joystick press | Select / open | Game-specific |
| ESP32 B | Back | Return to game library |
| ESP32 START | Home | Pause/resume |
| ESP32 SELECT | Open game library | Restart |
| Escape / Backspace | Back | Return to game library |

## Install on Raspberry Pi OS

Use a 32-bit Raspberry Pi OS release that supports the Pi 1 Model B+ (ARMv6). On the Pi, clone this branch and run:

```bash
git clone --branch keyrinos-pios-desktop https://github.com/4059-krish/chatgpt.git
cd chatgpt
chmod +x scripts/install_desktop.sh
./scripts/install_desktop.sh
```

Sign out and sign back in, or restart, to start the KEYRINOS X desktop automatically. To test it manually:

```bash
python3 keyrinos_desktop.py
```

To run in a window for testing:

```bash
python3 keyrinos_desktop.py --windowed
```

The installer does not replace Raspberry Pi OS, change boot firmware, or erase the SD card. It adds an autostart entry for the current desktop user. Remove `~/.config/autostart/keyrinos-x.desktop` to disable automatic startup.

## Notes

- The ESP32 must be connected over USB. The current controller code scans `/dev/ttyUSB*` and `/dev/ttyACM*`.
- If the controller does not connect, check that the user belongs to the `dialout` group and sign in again.
- The OLED firmware remains a separate ESP32 project; this desktop version does not yet configure OLED status messages.
- This is the first desktop foundation. Test it on the actual Pi before treating all hardware behavior as verified.
