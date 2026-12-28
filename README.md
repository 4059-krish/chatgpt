# KEYRINOS X

A custom, lightweight gaming desktop interface running on Raspberry Pi OS, designed for the Raspberry Pi 1 Model B+ (ARMv6).

## Interface

- KEYRINOS X fullscreen home screen with a fixed bottom toolbar
- Toolbar shortcuts: Files, Network, Wallpaper, Home, Power and Exit
- Toolbar layout is locked: it cannot be dragged, rearranged or removed
- Four built-in wallpaper styles; choose one from the Wallpaper toolbar item
- Wallpaper selection is saved for the next login
- Raspberry Pi OS remains underneath for its Linux kernel, drivers and network support
- Power/Exit returns to the normal Raspberry Pi OS desktop; it does not shut the Pi down

## Games and controls

- Snake, Pong and Star Dodge
- Keyboard, mouse and ESP32 USB controller input
- ESP32 serial protocol at 115200 baud:

```text
x,y,joy,a,b,start,select
```

| Input | Desktop | Games |
|---|---|---|
| Arrow keys / WASD | Navigate | Move player |
| Enter / Space | Open selected item | Game action |
| Mouse click | Select cards and wallpaper | Aim/move where supported |
| Mouse movement | Hover over cards | Pong and Star Dodge movement |
| Joystick X/Y | Navigate | Move player |
| ESP32 A / joystick press | Select / open | Game-specific |
| ESP32 B | Back | Return to library |
| ESP32 START | Home | Pause/resume |
| ESP32 SELECT | Open game library | Restart |
| Escape / Backspace | Back | Return to library |

## Install on Raspberry Pi OS

Use a 32-bit Raspberry Pi OS release that supports the Pi 1 Model B+ (ARMv6). On the Pi:

```bash
git clone --branch keyrinos-pios-desktop https://github.com/4059-krish/chatgpt.git
cd chatgpt
chmod +x scripts/install_desktop.sh
./scripts/install_desktop.sh
```

Sign out and sign back in. KEYRINOS X starts automatically after the normal desktop login. You can test it manually with:

```bash
python3 keyrinos_desktop.py
```

To test in a window:

```bash
python3 keyrinos_desktop.py --windowed
```

To disable autostart and return to the normal Raspberry Pi OS interface:

```bash
./scripts/disable_desktop.sh
```

The installer does not erase the SD card, replace Raspberry Pi OS, modify boot firmware, or remove the normal desktop. KEYRINOS X runs fullscreen over it. If KEYRINOS X closes or crashes, the Raspberry Pi OS desktop remains underneath.

## Hardware notes

- Target: Raspberry Pi 1 Model B+ (ARMv6, 512 MB RAM)
- Controller: ESP32 DevKit V1 over USB serial
- Controller devices are detected at /dev/ttyUSB* or /dev/ttyACM*
- If serial access fails, check that the desktop user belongs to the dialout group, then sign in again
- The SSD1306 OLED firmware is still separate; this desktop version does not yet send OLED status messages
- GitHub checks validate Python syntax and a headless startup only. Actual Pi hardware testing is still required