#!/bin/sh
set -eu

ROOT_DIR="$(CDPATH= cd -- "$(dirname -- "$0")/.." && pwd)"
PYTHON_BIN="${PYTHON:-python3}"
USER_HOME="${HOME}"

echo "Installing KEYRINOS X desktop dependencies..."
sudo apt-get update
sudo apt-get install -y python3 python3-pygame python3-serial

mkdir -p "$USER_HOME/.config/autostart"
cat > "$USER_HOME/.config/autostart/keyrinos-x.desktop" <<EOF
[Desktop Entry]
Type=Application
Name=KEYRINOS X Desktop
Comment=Start the KEYRINOS X gaming desktop
Exec=$PYTHON_BIN $ROOT_DIR/keyrinos_desktop.py
Terminal=false
X-GNOME-Autostart-enabled=true
EOF

chmod 0644 "$USER_HOME/.config/autostart/keyrinos-x.desktop"

echo
echo "KEYRINOS X is installed."
echo "Start it now with: $PYTHON_BIN $ROOT_DIR/keyrinos_desktop.py"
echo "It will also start automatically after you sign in to Raspberry Pi OS."
