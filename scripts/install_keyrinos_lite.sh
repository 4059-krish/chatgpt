#!/usr/bin/env bash
set -euo pipefail

PROJECT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
PYTHON_BIN="/usr/bin/python3"

if [[ ! -f "$PROJECT_DIR/keyrinos_desktop.py" ]]; then
  echo "Could not find keyrinos_desktop.py beside the scripts directory."
  exit 1
fi

echo "Installing the lightweight KEYRINOS X runtime..."
sudo apt-get update
sudo apt-get install -y --no-install-recommends \
  git python3 python3-pygame python3-serial \
  xserver-xorg xinit openbox

mkdir -p "$HOME/.config/keyrinos-x"
cat > "$HOME/.xinitrc" <<EOF
#!/bin/sh
exec openbox -- \
  & 
exec $PYTHON_BIN "$PROJECT_DIR/keyrinos_desktop.py"
EOF
chmod 700 "$HOME/.xinitrc"

cat > "$HOME/start-keyrinos-x" <<EOF
#!/usr/bin/env bash
cd "$PROJECT_DIR"
exec startx
EOF
chmod 700 "$HOME/start-keyrinos-x"

echo
echo "Installation complete."
echo "Start KEYRINOS X manually with: ~/start-keyrinos-x"
echo "No automatic boot or login configuration was changed."
