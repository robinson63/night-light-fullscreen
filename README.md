# night-light-games

Pauses KDE Night Light while a game that fills the screen (fullscreen or
borderless) is the active window. Night Light returns when you switch away,
close the game, or if the game or this add-on crashes.

Made for KDE Plasma 6 on Wayland (built on Plasma 6.6). Needs `python3` and
`python3-gi`.

## Use

- Install: `sh install.sh`
- Off: `systemctl --user disable --now night-light-games`
- On: `systemctl --user enable --now night-light-games`
- Log: `journalctl --user -u night-light-games`
- Remove: `sh ~/.local/share/night-light-games/remove.sh`

## Which windows count as games

Steam, Proton, Wine, Lutris and Heroic games, gamescope, and apps whose menu
entry is in the Games category. Fullscreen videos keep the tint.

To add a missed game, put its window class on its own line in
`~/.local/share/night-light-games/games.txt`. To exclude something, use
`not-games.txt` in the same folder.

Night Light pauses on all monitors at once.
