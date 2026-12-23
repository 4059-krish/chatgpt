# KYREINOS GAMING OS — Bootable SD setup package (Build 03)

This package turns a compatible Raspberry Pi OS installation into the KYREINOS console experience. It is an installer/source package, **not a raw `.img` disk image**.

## Hardware
- Raspberry Pi 1 Model B+ (ARMv6, 512 MB)
- 32 GB microSD card
- HDMI display and keyboard for first setup
- Ethernet cable to mini Wi-Fi router
- ESP32 DevKit V1 and data-capable USB cable

## Step A — Flash the base OS
Use Raspberry Pi Imager on a computer:
1. Select Raspberry Pi 1 Model B+ if asked.
2. Select Raspberry Pi OS (other).
3. Select Raspberry Pi OS (Legacy, 32-bit) Lite.
4. Select the 32 GB microSD card and write it. This erases the card.
5. Put the card in the Pi and boot it.
6. Complete first-boot setup and create your Linux user.

Official compatibility and image list:
https://www.raspberrypi.com/software/operating-systems/
Imager:
https://www.raspberrypi.com/software/

## Step B — Copy KYREINOS
Copy/extract this folder onto the Pi, preferably in your home directory:
`~/kyreinos_gaming_os`

If the extracted folder has another name, rename it to `kyreinos_gaming_os`.

## Step C — Install
```bash
cd ~/kyreinos_gaming_os
chmod +x install.sh
./install.sh
```

## Step D — Test before auto-start
```bash
startx /usr/bin/python3 "$HOME/kyreinos_gaming_os/main.py"
```
The dashboard should appear on HDMI. Press Escape to exit.

## Step E — Enable automatic dashboard startup (optional)
Only after Step D works:
```bash
sh "$HOME/kyreinos_gaming_os/enable_autostart.sh"
sudo raspi-config
```
In raspi-config choose:
`System Options -> Boot / Auto Login -> Console Autologin`
Then reboot:
```bash
sudo reboot
```
The dashboard will start on the local HDMI screen. Physical access to the Pi will bypass the normal login prompt, so use this only on a device you control.

To disable the KYREINOS startup hook:
```bash
sh "$HOME/kyreinos_gaming_os/disable_autostart.sh"
```
Then change the boot setting back to normal console login in raspi-config.

## KYREINOS Connect
1. Pi Ethernet -> mini router LAN port.
2. Laptop -> same router's Wi-Fi.
3. On Pi, run `hostname -I` to find its local IP.
4. On laptop, open `http://PI-IP:8080/`.

Example only: if `hostname -I` prints `192.168.1.105`, browse to `http://192.168.1.105:8080/`.

The mirror is a low-frame-rate local screenshot mirror (about 2 frames per second), not full-motion video. The simple mirror server has no password; use only on a trusted private network and do not expose port 8080 to the internet. The included `system/network_check.py` is a separate command-line Ethernet diagnostic; this build does not show a NETWORK tile in the dashboard.

## ESP32 controller
Upload `esp32/kyreinos_controller.ino` using Arduino IDE to ESP32 DevKit V1. Each momentary button connects its GPIO pin to GND. Connect ESP32 to Pi USB with a data cable. If needed:
```bash
sudo usermod -aG dialout "$USER"
```
Log out/in or reboot after changing group membership.

## Known limits
- Build 03 is a custom console environment on top of Raspberry Pi OS, not a newly compiled Linux distribution/kernel.
- Pi 1 B+ is very limited. Keep the dashboard and mirror lightweight.
- Emulator launching and game library integration are not included yet.
- No ROMs are bundled. Use only games you have permission to use.
