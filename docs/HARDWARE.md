# KEYRINOS X hardware wiring

## Assumed modules
- ESP32 DevKit V1
- SSD1306 128x64 I2C OLED (address commonly 0x3C)
- Analog joystick module
- Four momentary push buttons

## Connections

| Part | Signal | ESP32 pin |
|---|---|---:|
| OLED | VCC | 3V3 |
| OLED | GND | GND |
| OLED | SDA | GPIO 21 |
| OLED | SCL | GPIO 22 |
| Joystick | VRx | GPIO 34 |
| Joystick | VRy | GPIO 35 |
| Joystick | SW | GPIO 32 |
| Joystick | VCC | 3V3 |
| Joystick | GND | GND |
| Button A | one side | GPIO 25 |
| Button B | one side | GPIO 26 |
| START | one side | GPIO 27 |
| SELECT | one side | GPIO 14 |

Connect the other side of each button to GND. Firmware enables the ESP32 internal pull-ups.

## Important
- Disconnect power before changing wiring.
- Check the labels and pinout of your exact modules before connecting them.
- Keep ESP32 GPIO signals at 3.3V; never feed 5V into an ESP32 GPIO.
- GPIO 34 and 35 are input-only and are used for joystick analog outputs.
- The OLED and joystick must share ground with the ESP32.
- Some OLED modules use address 0x3D; adjust the firmware if needed.
