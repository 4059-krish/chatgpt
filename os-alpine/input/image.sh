#!/bin/sh
set -eu

# Add the network tools needed for the first KEYRINOS X network-settings stage.
chroot_exec apk add --no-cache wpa_supplicant iw wireless-tools

# Install an Ethernet service that returns immediately even when no cable is
# connected. udhcpc -b retries in the background instead of blocking boot.
install -D -m 0755 "$INPUT_PATH/keyrinos-ethernet" \
  "$ROOTFS_PATH/etc/init.d/keyrinos-ethernet"

chroot_exec rc-update add keyrinos-ethernet default

# Keep the console local for this first bring-up; SSH is deliberately disabled.
