# KYREINOS Network Connect

## Recommended school setup
Connect the mini router's Ethernet/LAN port to the Pi's Ethernet port. The mini router must be configured in a supported mode such as **Wi-Fi client**, **WISP**, **repeater with Ethernet**, or **wireless bridge** to join the school network. The exact mode and port behavior depend on the router model.

If the router has only one Ethernet port, check its manual:
- In client/bridge mode, the port may become LAN output for the Pi.
- In WISP/router mode, the port may be WAN input instead; it might not provide wired output to the Pi.
- Some travel routers can repeat Wi-Fi and share it over their LAN port; others cannot.

Only connect to school Wi-Fi with permission and use the school's approved onboarding process. Do not bypass login pages, access controls, or network restrictions. If the school requires a browser sign-in, ask the network administrator whether a personal travel router is allowed.

## First test
1. Configure the travel router while following its own manual and school rules.
2. Connect router Ethernet/LAN to Pi Ethernet with a standard network cable.
3. Power the Pi and router.
4. Wait up to a minute for DHCP to assign an address.
5. On the Pi run:
   ```bash
   ip link show eth0
   ip -4 addr show eth0
   ip route
   ```
6. Run the KYREINOS diagnostic:
   ```bash
   python3 system/network_check.py
   ```

## Understanding results
- `eth0` state `UP` means the wired link is active.
- An address such as `192.168.x.x` or `10.x.x.x` means the Pi received a local IPv4 address.
- `default via ...` shows the router/gateway.
- A failed public internet test does not always mean the cable is broken; school firewalls may block that test or require sign-in.

## Dashboard
The KYREINOS home screen now includes a NETWORK tile and a footer Ethernet status. Network information refreshes about every 15 seconds. The dashboard reports link/IP/router information; it does not change router settings or store Wi-Fi passwords.
