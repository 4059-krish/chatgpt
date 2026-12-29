# KEYRINOS X — Network and Wireless Display Plan

This document tracks the network features for the Raspberry Pi 1 Model B+ build.

## USB Wi-Fi adapter

The Pi 1 Model B+ does not have built-in Wi-Fi. KEYRINOS X will use a USB Wi-Fi adapter supported by the Linux kernel and the selected operating system.

Before choosing an adapter, record its exact model and USB chipset. Compatibility depends on the chipset and the available ARMv6 driver, not only the brand.

Acceptance checks:
- The adapter appears in `lsusb`.
- A wireless interface appears in `ip link` (often `wlan0`).
- The operating system can scan for nearby networks.
- The user can connect using the operating system's network manager.
- The connection reconnects after reboot when the network is available.

Do not assume every USB Wi-Fi adapter works on the Pi 1. Avoid installing random driver scripts; verify the chipset and a compatible package first.

## Wireless display

Wireless display is a planned feature, separate from Wi-Fi internet access. A Wi-Fi adapter alone does not make the Pi a wireless-display transmitter.

The implementation must be selected after confirming the receiver/TV capabilities and the operating system. Possible approaches include a lightweight network video stream to a compatible receiver or a supported casting protocol. Miracast support must not be promised until tested.

Acceptance checks:
- The Pi and receiver can communicate on the same network.
- The selected sender and receiver software support the Pi's ARMv6 architecture and OS.
- A low-resolution test stream is stable enough on the Pi 1's limited CPU and memory.
- KEYRINOS X remains responsive while streaming.
- HDMI remains available as the reliable fallback.

## Hardware information to collect

- USB Wi-Fi adapter brand/model:
- Chipset (if known):
- TV/receiver brand/model:
- Receiver casting support (Miracast, Chromecast, DLNA, browser, or other):
- Operating system and version:

## Development status

- [ ] Identify the exact USB Wi-Fi adapter and verify its Linux/ARMv6 support.
- [ ] Test Wi-Fi scanning, connection, and reconnect on the Pi.
- [ ] Identify the wireless-display receiver protocol.
- [ ] Test a low-resolution stream on the Pi 1.
- [ ] Add network and display status to the KEYRINOS X interface.
- [ ] Add a wireless-display launch/control screen only after the transport is proven.

No wireless-display capability is considered complete until it has been tested on the actual Raspberry Pi 1 Model B+ hardware.
