#!/bin/sh
# Installs into your home folder and switches the add-on on. No password needed.
set -e
cd "$(dirname "$0")"
D="$HOME/.local/share/night-light-games"
U="$HOME/.config/systemd/user"
mkdir -p "$D" "$U"
cp night-light-games.py watch.js remove.sh "$D/"
cp README.md "$D/README.txt"
cp night-light-games.service "$U/"
systemctl --user daemon-reload
systemctl --user enable night-light-games.service
systemctl --user restart night-light-games.service
echo "Installed and running."
