# KEYRINOS X — Raspberry Pi OS Lite

This branch is the Raspberry Pi OS Lite direction for KEYRINOS X. It is separate from the RetroPie branch.

## Target hardware

- Raspberry Pi 1 Model B+ (ARMv6, 512 MB RAM)
- 32 GB microSD card
- Keyboard and mouse
- ESP32 USB controller and OLED project hardware

## OS image

Use a **32-bit Raspberry Pi OS Legacy Lite image only if Raspberry Pi Imager lists it as compatible with Raspberry Pi 1**. Raspberry Pi 1 needs an ARMv6-compatible legacy image; do not choose a current 64-bit image. Confirm the exact model compatibility in Raspberry Pi Imager before writing the card.

## Install

1. Boot Raspberry Pi OS Lite and complete its first-run setup.
2. Connect Ethernet or a supported USB Wi-Fi adapter.
3. Clone this branch:

   ```bash
   git clone -b keyrinos-lite https://github.com/4059-krish/chatgpt.git
   cd chatgpt
   ```

4. Install the lightweight runtime:

   ```bash
   bash scripts/install_keyrinos_lite.sh
   ```

5. Start the interface manually:

   ```bash
   ~/start-keyrinos-x
   ```

The installer adds Xorg, Xinit and Openbox as a minimal graphics session for the Pygame interface. It does not install a full desktop environment.

## Safety and rollback

- The installer does not edit boot configuration, enable automatic login, or configure automatic startup.
- It does not change network settings or install Wi-Fi drivers.
- To leave KEYRINOS X, use its Exit control. Press Ctrl+Alt+F2 to switch to a text console if needed.
- To remove the launcher and X session config, run:

  ```bash
  rm -f ~/start-keyrinos-x ~/.xinitrc
  ```

  The installed packages can be removed separately with apt if desired.

## Planned features and hardware validation

The existing interface includes changeable wallpapers, a fixed toolbar, keyboard/mouse navigation, lightweight games, and ESP32 serial-controller support. Test each feature on the Pi 1 before treating it as hardware-verified.

Wi-Fi dongle compatibility depends on its chipset, kernel driver and firmware. A Frontech brand name alone is not enough to identify compatibility.

Windows-to-Pi wireless display is a separate feature. Windows Miracast receiver support, Wi-Fi Direct and Pi 1 performance have not been confirmed. Do not treat ordinary Wi-Fi networking as screen mirroring. HDMI remains the dependable display path until wireless receiving is proven on the hardware.
