# KEYRINOS X for RetroPie

This branch adapts the KEYRINOS X fullscreen interface and its original mini-games for a RetroPie installation, with Raspberry Pi 1 Model B+ (ARMv6) as the target.

## Important design choice

RetroPie normally boots into EmulationStation and does not provide a conventional desktop session. Therefore this first integration adds KEYRINOS X as a launchable item under **Ports**. It does not replace EmulationStation, alter boot services, or risk making the console difficult to recover.

After hardware testing, a later step can make KEYRINOS X the preferred startup interface with a documented recovery path.

## Install

Clone this branch on the Pi:

```bash
git clone --branch keyrinos-retropie https://github.com/4059-krish/chatgpt.git
cd chatgpt
chmod +x scripts/install_retropie.sh scripts/remove_retropie.sh
./scripts/install_retropie.sh
```

Restart EmulationStation. Open **Ports > KEYRINOS X**.

## Controls

- Keyboard: arrows / WASD, Enter / Space, Escape / Backspace
- Mouse: click menus; move to control supported games
- ESP32 serial: 115200 baud CSV: `x,y,joy,a,b,start,select`
- ESP32 A / joystick press: select
- ESP32 B: back
- ESP32 START: home / pause
- ESP32 SELECT: game library / restart

## Current interface features

- Four selectable built-in wallpapers, saved between launches
- Fixed bottom toolbar
- Games: Snake, Pong, Star Dodge
- Controller status display
- Read-only Network page showing detected interfaces, IP addresses, and Wi-Fi SSID when the required system utilities are available; it never reads or displays Wi-Fi passwords
- Files and Network shortcuts attempt to open available Linux applications; RetroPie may not include those desktop applications

## Wireless networking and display

### USB Wi-Fi dongle

The Raspberry Pi 1 Model B+ has no built-in Wi-Fi, so wireless networking requires a USB Wi-Fi adapter. Adapter support is **hardware- and driver-dependent**: the chipset must have a Linux driver and firmware compatible with the kernel included in the installed RetroPie image. A USB plug shape or brand name alone does not establish compatibility.

The adapter has not yet been validated because its exact model/chipset is not recorded. Before adding a driver or firmware package, identify it on the Pi with `lsusb`, then check `ip link` and `dmesg` for the device and driver messages. Do not assume every Realtek/MediaTek adapter works on this ARMv6 system. Ethernet remains the fallback for network access.

### Wireless display

The goal is to stream the KEYRINOS X screen from the Raspberry Pi to a compatible wireless TV or display over the local network. This is **not implemented yet**. The Wi-Fi dongle provides network connectivity; it does not itself provide screen casting. A separate streaming protocol and receiver compatibility are required. We must test lightweight options on the Pi 1 B+ before choosing a method; Miracast compatibility and smooth performance are not guaranteed. A stable wired HDMI display remains the primary supported display.

## Remove

```bash
./scripts/remove_retropie.sh
```

This removes only the KEYRINOS X menu entry. It does not delete the source folder, ROMs, emulators, or RetroPie settings.

## Hardware validation

GitHub checks are not a substitute for testing on the actual Pi 1 B+. The first launch may require adjusting display/SDL settings or installing a package if the RetroPie image does not provide it. No firmware, bootloader, or system startup files are modified by this installer.
