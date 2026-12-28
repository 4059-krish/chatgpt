# KEYRINOS X — standalone OS foundation

KEYRINOS X is a dedicated Buildroot-based Linux image for the Raspberry Pi 1 Model B+ (ARMv6), independent of Raspberry Pi OS. The Linux kernel is the hardware foundation; the userspace and services are assembled specifically for KEYRINOS X.

## Hardware target

- Raspberry Pi 1 Model B+ (BCM2835 / ARM1176JZF-S, 32-bit ARMv6), 512 MB RAM
- HDMI display, USB keyboard and mouse
- Built-in 10/100 Ethernet through the LAN9512 USB controller
- USB Wi-Fi adapters only when their chipset driver and firmware are included
- ESP32 controller over USB serial (common CP210x, CH34x and FTDI bridges)

## Build

GitHub Actions builds the image using `.github/workflows/build-keyrinos-os.yml`. The expected output is `output/images/sdcard.img`.

## Networking and offline boot

- **Boot does not depend on a network.** No LAN cable, Wi-Fi access point, or DHCP server is required to reach the console.
- Ethernet on `eth0` is brought up by `S41keyrinos-network`. DHCP runs with BusyBox `udhcpc -b`, which backgrounds when no lease is available instead of holding up startup.
- The Raspberry Pi 1 B+ onboard LAN9512 Ethernet controller is enabled in the kernel fragment.
- Run `keyrinos-network` as root from the console for a simple network settings menu: status, Wi-Fi setup, and Ethernet DHCP restart.
- Wi-Fi uses `wpa_supplicant`; the adapter still needs a matching kernel driver and firmware. The exact USB Wi-Fi chipset has not yet been identified, so compatibility cannot be guaranteed for every dongle.
- Wi-Fi credentials are entered on the device and are not stored in GitHub.
- Dropbear SSH server is included. Set a secure root password locally before enabling remote root login; never put passwords in the repository.

The current network settings are a text-based setup utility, not yet a graphical Raspberry Pi OS-style desktop panel. The graphical dashboard settings page is a later UI milestone.

## Input

The kernel enables USB HID keyboard/mouse and common USB serial drivers for the ESP32 controller. OLED and controller integration will be added after the base system is confirmed booting.

## Current stage

This is the bootable OS foundation, not the finished console dashboard. The next milestone is to validate offline boot, Ethernet, and the network settings utility on the actual Pi 1 B+.

## Safety

Writing an image to an SD card erases its existing contents. Verify the selected card before flashing.
