#!/bin/bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "$0")/.." && pwd)"
PORTS_DIR="${HOME}/RetroPie/roms/ports"
CONFIG_DIR="${HOME}/.config/keyrinos-x"

echo "Installing KEYRINOS X for RetroPie..."
sudo apt-get update
sudo apt-get install -y python3 python3-pygame python3-serial

mkdir -p "$PORTS_DIR" "$CONFIG_DIR"
cat > "$PORTS_DIR/KEYRINOS X.sh" <<EOF
#!/bin/bash
cd "$ROOT_DIR"
export SDL_AUDIODRIVER=alsa
exec python3 "$ROOT_DIR/keyrinos_desktop.py"
EOF
chmod +x "$PORTS_DIR/KEYRINOS X.sh"

echo
echo "KEYRINOS X has been added to RetroPie's Ports menu."
echo "Restart EmulationStation, then open Ports > KEYRINOS X."
echo "This installer does not replace EmulationStation or change boot settings."
