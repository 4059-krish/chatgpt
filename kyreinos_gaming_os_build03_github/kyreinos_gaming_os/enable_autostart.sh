#!/bin/sh
set -eu

PROJECT_DIR="$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)"
PROFILE="$HOME/.bash_profile"
MARKER="# KYREINOS_AUTO_START"

if [ ! -f "$PROFILE" ]; then
  touch "$PROFILE"
fi

if grep -q "$MARKER" "$PROFILE"; then
  echo "KYREINOS auto-start is already configured in $PROFILE"
  exit 0
fi

cat >> "$PROFILE" <<EOF

$MARKER
# Start KYREINOS only on the first local text console (tty1).
if [ -z "\$DISPLAY" ] && [ "\$(tty 2>/dev/null || true)" = "/dev/tty1" ]; then
  exec startx /usr/bin/python3 "$PROJECT_DIR/main.py" -- :0
fi
EOF

echo "Auto-start hook added to $PROFILE."
echo "To start automatically after power-on, enable console auto-login for your user:"
echo "  sudo raspi-config"
echo "  System Options -> Boot / Auto Login -> Console Autologin"
echo "Then reboot. Physical access to the Pi will open the console without a login password."
echo "To disable, remove the KYREINOS_AUTO_START block from $PROFILE."
