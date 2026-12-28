# KEYRINOS X — standalone OS foundation

KEYRINOS X is a dedicated, Buildroot-based Linux image for the Raspberry Pi 1 Model B+ (ARMv6). It is independent of Raspberry Pi OS. The Linux kernel is the hardware foundation; the userspace, boot configuration, services, and future console interface are assembled specifically for KEYRINOS X.

## Hardware target

- Raspberry Pi 1 Model B+ (BCM2835 / ARM1176JZF-S, 32-bit ARMv6)
- 512 MB RAM
- HDMI display
- Built-in 10/100 Ethernet
- USB keyboard and mouse (standard USB HID)
- USB Wi-Fi adapters when their chipset driver and firmware are included
- ESP32 controller over USB serial (CP210x, CH34x, FTDI and common USB-serial drivers)
- SSD1306 OLED on I2C (driver/application integration is a later stage)

## Build

The reproducible build is run by GitHub Actions in `.github/workflows/build-keyrinos-os.yml`. It downloads the pinned Buildroot release, copies the KEYRINOS X board files into it, applies `keyrinos_x_defconfig`, and builds the SD-card image.

You can also build on a Linux x86_64 machine with the dependencies listed in the Buildroot manual:

```sh
wget https://buildroot.org/downloads/buildroot-2026.11.tar.xz
tar -xf buildroot-2026.11.tar.xz
cd buildroot-2026.11
cp ../chatgpt/os/configs/keyrinos_x_defconfig configs/
cp -a ../chatgpt/os/board/keyrinos-x board/
make keyrinos_x_defconfig
make
```

The expected image is `output/images/sdcard.img`.

## Networking

- Ethernet uses DHCP on `eth0`.
- Wi-Fi support includes wpa_supplicant and iw. A USB Wi-Fi adapter works only if its kernel driver and any required firmware are available in the image. The exact dongle chipset is not yet known, so universal compatibility cannot be promised.
- Wi-Fi credentials are intentionally not baked into the image. Configure them on the device after first boot.

## Input

The Linux kernel provides standard USB HID keyboard/mouse input. USB serial drivers are enabled for common ESP32 USB-UART bridges. The custom console interface and controller mapping will be added after the base image boots.

## Current stage

This is the OS build foundation, not a finished console yet. The first milestone is a bootable image with Ethernet, USB input, and a usable shell. Then we add Wi-Fi chipset support, ESP32 integration, OLED support, and the graphical KEYRINOS X dashboard.

## Safety and recovery

Do not flash an image until the CI build completes and the artifact is checked. Writing an image to an SD card erases its existing contents. Keep your OneDrive backup and verify the target SD card before flashing.
