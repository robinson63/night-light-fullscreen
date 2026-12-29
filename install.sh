#!/bin/sh
# Installs into your home folder and switches the add-on on. No password needed.
set -e
cd "$(dirname "$0")"
D="$HOME/.local/share/night-light-fullscreen"
U="$HOME/.config/systemd/user"
mkdir -p "$D" "$U"
cp night-light-fullscreen.py watch.js remove.sh "$D/"
cp README.md "$D/README.txt"
cp night-light-fullscreen.service "$U/"
systemctl --user daemon-reload
systemctl --user enable night-light-fullscreen.service
systemctl --user restart night-light-fullscreen.service
echo "Installed and running."
