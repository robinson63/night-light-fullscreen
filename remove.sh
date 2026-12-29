#!/bin/sh
# Switches the add-on off and deletes it. Night Light itself is not changed.
systemctl --user disable --now night-light-fullscreen.service
rm -f "$HOME/.config/systemd/user/night-light-fullscreen.service"
systemctl --user daemon-reload
rm -rf "$HOME/.local/share/night-light-fullscreen"
echo "Removed."
