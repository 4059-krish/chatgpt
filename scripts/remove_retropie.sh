#!/bin/bash
set -euo pipefail
PORT_ENTRY="${HOME}/RetroPie/roms/ports/KEYRINOS X.sh"
if [ -f "$PORT_ENTRY" ]; then
  rm -- "$PORT_ENTRY"
  echo "Removed KEYRINOS X from the RetroPie Ports menu."
else
  echo "KEYRINOS X Ports entry was not found."
fi
echo "Your RetroPie installation and games were not changed."
