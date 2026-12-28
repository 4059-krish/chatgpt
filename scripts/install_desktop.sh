#!/bin/sh
set -eu

ROOT_DIR="$(CDPATH= cd -- "$(dirname -- "$0")/.." && pwd)"
PYTHON_BIN="${PYTHON:-python3}"
USER_HOME="${HOME}"

echo "Installing KEYRINOS X desktop dependencies..."
sudo apt-get update
sudo apt-get install -y python3 python3-pygame python3-serial

mkdir -p "$USER_HOME/.config/autostart" "$USER_HOME/.config/keyrinos-x"
cat > "$USER_HOME/.config/autostart/keyrinos-x.desktop" <<EOF
[Desktop Entry]
Type=Application
Name=KEYRINOS X Desktop
Comment=Start the fixed KEYRINOS X gaming desktop
Exec=$PYTHON_BIN $ROOT_DIR/keyrinos_desktop.py
Terminal=false
X-GNOME-Autostart-enabled=true
EOF
chmod 0644 "$USER_HOME/.config/autostart/keyrinos-x.desktop"

echo
echo "KEYRINOS X is installed for this desktop user."
echo "Wallpaper choices are saved in ~/.config/keyrinos-x/wallpaper.txt"
echo "The toolbar stays fixed; wallpaper choices can be changed in the Wallpaper dock item."
echo "Sign out and sign back in to start KEYRINOS X."
echo "To return to Raspberry Pi OS now, choose POWER and confirm with ENTER."
echo "To disable automatic startup: ./scripts/disable_desktop.sh"
