#!/usr/bin/env python3
"""KYREINOS wired network diagnostic for Raspberry Pi OS."""
import os
import subprocess
import socket

def run(args):
    try:
        return subprocess.check_output(args, stderr=subprocess.STDOUT,
                                       universal_newlines=True).strip()
    except Exception as exc:
        return "Unavailable: {}".format(exc)

iface = "eth0"
print("KYREINOS NETWORK DIAGNOSTIC")
print("===========================")
try:
    with open("/sys/class/net/{}/operstate".format(iface)) as f:
        print("Ethernet link:", f.read().strip())
except Exception:
    print("Ethernet link: interface not found")

print("\nIPv4 address:")
print(run(["ip", "-4", "addr", "show", "dev", iface]))
print("\nDefault route / router:")
print(run(["ip", "route", "show", "default"]))
print("\nDNS configuration:")
print(run(["cat", "/etc/resolv.conf"]))
try:
    s = socket.create_connection(("1.1.1.1", 53), timeout=2)
    s.close()
    print("\nInternet test: reachable")
except OSError as e:
    print("\nInternet test: unavailable or filtered ({})".format(e))
