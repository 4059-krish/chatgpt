# KEYRINOS X

A lightweight DIY gaming console built around a Raspberry Pi 1 Model B+ and an ESP32 controller.

## Hardware

- Raspberry Pi 1 Model B+ (ARMv6)
- USB Wi-Fi dongle supported by the Pi's Linux driver
- ESP32 DevKit V1 (30-pin)
- Analog joystick module with X, Y and SW pins
- Five momentary push buttons
- 0.96-inch I2C OLED (SSD1306, 128x64)

## Current game: NEON CATCH

Catch blue energy orbs and avoid red hazards. The game runs on the Pi and can be viewed on a laptop browser over the same Wi-Fi network.

## ESP32 wiring

| Part | ESP32 GPIO |
|---|---:|
| Joystick VRx | 34 |
| Joystick VRy | 35 |
| Joystick SW | 32 |
| OLED SDA | 21 |
| OLED SCL | 22 |
| Button A | 25 |
| Button B | 26 |
| Button START | 27 |
| Button SELECT | 14 |
| Button AUX (pause shortcut) | 13 |

Connect each push button between its GPIO and GND. The sketch uses INPUT_PULLUP, so external button pull-up resistors are not required. Connect joystick and OLED grounds to ESP32 GND. Use 3.3V for the joystick module and check the OLED module's voltage requirements.

The ESP32 sketch is in controller/esp32_controller.ino. Install Adafruit GFX Library and Adafruit SSD1306 in Arduino IDE, select the ESP32 Dev Module board, then upload it.

## Controller serial format

The ESP32 sends one CSV line at 115200 baud:

    x,y,joy,a,b,start,select,aux

The first seven fields preserve the original controller protocol; the eighth field is AUX. The Pi accepts both seven- and eight-field versions.

## Install on Raspberry Pi

Connect the Pi to the same Wi-Fi network as the laptop. The USB Wi-Fi adapter must have a Linux driver compatible with the Pi's ARMv6 system.

    sudo apt update
    sudo apt install -y python3-pygame python3-serial python3-pil

Clone and run:

    git clone https://github.com/4059-krish/chatgpt.git
    cd chatgpt
    python3 main.py

If you already cloned the project, run cd ~/chatgpt followed by git pull.

## View the game wirelessly on a laptop

Find the Pi's Wi-Fi address:

    hostname -I

On the Windows 10 or Windows 11 laptop, connect to the same Wi-Fi network and open this address in Edge, Chrome, or Firefox:

    http://PI-IP-ADDRESS:8080

Replace PI-IP-ADDRESS with the address printed by hostname -I. The browser view is read-only; use the ESP32 controller or a keyboard connected to the Pi to play.

The browser mirror is optional. If Pillow is unavailable, the game still runs locally; install python3-pil to enable the browser view.

## Controls

| Input | Action |
|---|---|
| Joystick left/right | Move paddle |
| ESP32 A button | Move left |
| ESP32 B button | Move right |
| START / joystick press / AUX | Pause or resume |
| SELECT | Restart |
| Keyboard Left / A | Move left |
| Keyboard Right / D | Move right |
| Space / P | Pause or resume |
| R | Restart |
| ESC | Quit |

## Notes

- Start with the ESP32 connected to the Pi using a USB data cable.
- A charge-only USB cable will not carry controller data.
- If the controller is not detected, check /dev/ttyUSB* and /dev/ttyACM* and ensure your user has serial-port permissions.
- The browser stream uses a small JPEG refreshed several times per second to keep the Pi 1 B+ workload modest.
