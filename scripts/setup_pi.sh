#!/bin/sh
set -eu

echo "Installing KEYRINOS X dependencies..."
sudo apt-get update
sudo apt-get install -y python3 python3-pygame python3-serial git

echo "Setup complete. Run the game with:"
echo "  python3 main.py"
