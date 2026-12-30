# night-light-fullscreen

Pauses KDE Night Light while a fullscreen app (such as a video or game) or a
borderless game is the active window. Night Light returns when you switch
away, leave fullscreen, or if the app or this add-on crashes.

Made for KDE Plasma 6 on Wayland (built on Plasma 6.6). Needs `python3` and
`python3-gi`.

## Use

- Install: `sh install.sh`
- Off: `systemctl --user disable --now night-light-fullscreen`
- On: `systemctl --user enable --now night-light-fullscreen`
- Log: `journalctl --user -u night-light-fullscreen`
- Remove: `sh ~/.local/share/night-light-fullscreen/remove.sh`

## What counts

- Any app in true fullscreen, including browser videos and F11.
- Borderless games that fill the screen: Steam, Proton, Wine, Lutris and
  Heroic games, gamescope, and apps in the Games menu category.

Maximized windows don't count. To add a missed borderless game, put its window
class on its own line in `~/.local/share/night-light-fullscreen/games.txt`. To
exclude any app, use `ignore.txt` in the same folder.

Night Light pauses on all monitors at once. Nothing happens during the day,
when Night Light isn't tinting the screen. KDE's "Night Light Suspended" and
"Resumed" messages are hidden when this add-on causes them.
