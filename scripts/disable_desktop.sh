#!/bin/sh
set -eu
ENTRY="${HOME}/.config/autostart/keyrinos-x.desktop"
if [ -f "$ENTRY" ]; then
    rm "$ENTRY"
    echo "KEYRINOS X autostart disabled. Sign out or restart to use the normal Raspberry Pi OS desktop."
else
    echo "KEYRINOS X autostart is already disabled."
fi
