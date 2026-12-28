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
Base OS milestone: bootable ARMv6 console system.
EOF

mkdir -p "$TARGET_DIR/etc/wpa_supplicant"
cat > "$TARGET_DIR/etc/wpa_supplicant/wpa_supplicant.conf.example" <<'EOF'
# Copy to wpa_supplicant.conf on the device and add your own network.
# Do not commit Wi-Fi passwords to GitHub.
ctrl_interface=/var/run/wpa_supplicant
update_config=1
country=IN
EOF

# Ensure the example is readable but does not contain credentials.
chmod 0644 "$TARGET_DIR/etc/wpa_supplicant/wpa_supplicant.conf.example"
