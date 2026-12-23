#!/bin/sh
set -eu
PROJECT_DIR="$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)"

echo "Installing KYREINOS GAMING OS dependencies..."
sudo apt update
sudo apt install -y python3 python3-pygame python3-serial python3-pil xserver-xorg xinit openbox

echo
echo "KYREINOS files installed at: $PROJECT_DIR"
echo "To test the dashboard now, run:"
echo "  startx /usr/bin/python3 \"$PROJECT_DIR/main.py\""
echo
echo "After testing, optionally enable boot-to-dashboard:"
echo "  sh \"$PROJECT_DIR/enable_autostart.sh\""
