#!/bin/sh
set -eu

TARGET_DIR="$1"

echo "keyrinos-x" > "$TARGET_DIR/etc/hostname"
cat > "$TARGET_DIR/etc/issue" <<'EOF'
KEYRINOS X
Standalone gaming console OS
Raspberry Pi 1 Model B+ / ARMv6

EOF

cat > "$TARGET_DIR/etc/motd" <<'EOF'
Welcome to KEYRINOS X.
Network is optional: the console boots offline.
Run keyrinos-network to open network settings.
EOF

mkdir -p "$TARGET_DIR/etc/wpa_supplicant"
cat > "$TARGET_DIR/etc/wpa_supplicant/wpa_supplicant.conf.example" <<'EOF'
# Wi-Fi credentials are entered on the device with keyrinos-network.
ctrl_interface=/var/run/wpa_supplicant
update_config=1
country=IN
EOF
chmod 0644 "$TARGET_DIR/etc/wpa_supplicant/wpa_supplicant.conf.example"

# Install an asynchronous network service. No DHCP server is required at boot.
mkdir -p "$TARGET_DIR/etc/init.d" "$TARGET_DIR/usr/bin"
cp board/keyrinos-x/S41keyrinos-network "$TARGET_DIR/etc/init.d/S41keyrinos-network"
cp board/keyrinos-x/keyrinos-network "$TARGET_DIR/usr/bin/keyrinos-network"
chmod 0755 "$TARGET_DIR/etc/init.d/S41keyrinos-network"
chmod 0755 "$TARGET_DIR/usr/bin/keyrinos-network"
