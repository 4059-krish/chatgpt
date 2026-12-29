# KEYRINOS X — wireless connectivity notes

Target hardware: Raspberry Pi 1 Model B+ (ARMv6), running the RetroPie 4.8 Pi 1/Zero image.

## 1. USB Wi-Fi adapter

The Pi 1 Model B+ has no onboard Wi-Fi. A USB Wi-Fi adapter is required for wireless LAN access.

Compatibility must be checked using the adapter's actual USB chipset ID and the Linux driver/firmware available in the installed RetroPie kernel. The retail brand or a generic “802.11n” label is not enough to confirm support.

On the Pi, connect the adapter and collect:

```bash
lsusb
ip link
dmesg | tail -n 60
```

Interpretation:
- `lsusb` should show the adapter's vendor/product ID.
- `ip link` should show a wireless network interface if the driver bound successfully.
- `dmesg` may show whether firmware loaded or a driver failed.

Do not install a random driver package based only on the brand. First identify the chipset and the kernel version, then select a driver that supports the Pi's ARMv6 system and the installed kernel. Ethernet is the fallback if the adapter is unsupported.

## 2. Wireless display

Wireless display is separate from Wi-Fi connectivity. The adapter connects the Pi to a network; screen casting additionally needs:
- a sender/streaming program that can run on the Pi 1 B+,
- a receiver or TV that supports the same protocol,
- sufficient network throughput and CPU performance.

Miracast/Wi-Fi Direct support is not assumed. Network-based remote display may be more realistic but can have noticeable delay, especially for games. HDMI remains the primary display until a compatible method is tested.

## 3. Information needed for validation

Record the adapter brand/model and the output of `lsusb` from the Pi. Also record the TV/display model and its supported casting protocol. Only then choose a driver and a streaming method.

## Status

- USB Wi-Fi support: planned; exact adapter not yet identified or tested.
- Wireless display: planned; protocol and receiver not yet selected or tested.
- HDMI: primary display path.
