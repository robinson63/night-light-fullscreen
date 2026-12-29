#!/bin/sh
# Switches the add-on off and deletes it. Night Light itself is not changed.
systemctl --user disable --now night-light-games.service
rm -f "$HOME/.config/systemd/user/night-light-games.service"
systemctl --user daemon-reload
rm -rf "$HOME/.local/share/night-light-games"
echo "Removed."
