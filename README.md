# KEYRINOS X

A lightweight DIY gaming console project.

## Hardware
- Raspberry Pi 1 Model B+ (ARMv6)
- ESP32 DevKit V1 controller
- Analog joystick, A/B/START/SELECT buttons and 0.96-inch OLED
- Pygame display

## Current game: NEON CATCH

Catch blue energy orbs and avoid red hazards. The game supports keyboard, mouse and the ESP32 joystick/buttons.

### Controls

| Input | Action |
|---|---|
| Keyboard Left / A | Move left |
| Keyboard Right / D | Move right |
| Mouse movement | Move paddle |
| Mouse click | Restart after game over |
| Joystick left/right | Move paddle |
| ESP32 A button | Move left |
| ESP32 B button | Move right |
| START / joystick press | Pause or resume |
| SELECT | Restart |
| R | Restart |
| ESC | Quit |

## Run on Raspberry Pi

Install dependencies if needed:

```bash
sudo apt update
sudo apt install -y python3-pygame python3-serial
```

Then run:

```bash
cd ~/chatgpt
python3 main.py
```

The ESP32 should send serial CSV at 115200 baud in this order:

```text
x,y,joy,a,b,start,select
```
