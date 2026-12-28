# KEYRINOS X — Alpine-based OS

This branch replaces Buildroot with Alpine Linux as the base distribution and the
raspi-alpine image builder to assemble a Raspberry Pi SD-card image.

## Target

- Raspberry Pi 1 Model B+ (ARMv6 with hardware floating point), 512 MB RAM
- HDMI display, USB keyboard and mouse
- Built-in Ethernet
- ESP32 USB-serial controller
- Wi-Fi adapters only when their chipset driver and firmware are available

Alpine's current download documentation lists Raspberry Pi first-generation
boards under its armhf image. The image builder's board table also lists Pi 1
under ARCH=armhf.

## Build

GitHub Actions workflow: `.github/workflows/build-keyrinos-alpine.yml`

It uses the Alpine-based `ghcr.io/raspi-alpine/builder` image with
`ARCH=armhf` and Alpine branch `v3.25`. The output artifact is
`keyrinos-x-alpine-rpi1-armv6`, containing a compressed full SD-card image
and its SHA-256 file.

## Boot and networking

- Ethernet DHCP is started in the background; missing LAN must not block boot.
- Wi-Fi packages are included, but a USB Wi-Fi adapter still needs a supported
  chipset/driver/firmware.
- The first build is a lightweight OS foundation. The KEYRINOS X dashboard,
  graphical network settings, OLED support, and game launcher are later stages.
- Dropbear SSH is disabled in this first image.

## First boot

The image builder currently sets the local root password to `alpine` for the
initial test image. Change it immediately on the Pi before connecting it to
any network. Do not reuse this password for other accounts or services.

## Flashing

Writing the image erases the selected microSD card. The downloaded artifact is
a gzip-compressed full SD-card image. Extract `sdcard.img.gz` first, then write
the resulting `sdcard.img` with Win32 Disk Imager.
