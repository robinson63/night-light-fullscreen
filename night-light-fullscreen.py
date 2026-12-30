#!/usr/bin/python3
"""Pause KDE Night Light while a fullscreen app or borderless game is active.

KWin drops the pause by itself if this program exits or crashes, because the
pause belongs to this program's D-Bus connection.
"""
import configparser
import json
import os
import signal
import sys
import time

from gi.repository import Gio, GLib

BUSNAME = "local.NightLightFullscreen"
SCRIPT = "night-light-fullscreen"
HERE = os.path.dirname(os.path.abspath(__file__))
SETTLE_MS = 400  # ignore brief focus flickers
GAME_ENV = (b"SteamAppId", b"SteamGameId", b"LUTRIS_GAME_UUID",
            b"HEROIC_APP_NAME", b"WINEPREFIX")
IGNORED = {"org.kde.spectacle", "spectacle"}  # screenshot overlay
LAUNCHERS = {"steam", "steamwebhelper", "lutris", "net.lutris.lutris", "heroic"}

XML = """<node><interface name="local.NightLightFullscreen">
<method name="Window"><arg type="s" direction="in"/></method>
<method name="CausedPopup"><arg type="b" direction="out"/></method></interface></node>"""


def word_list(name):
    """Window classes from games.txt / ignore.txt, one per line."""
    try:
        with open(os.path.join(HERE, name)) as f:
            return {l.strip().lower() for l in f if l.strip() and l[0] != "#"}
    except OSError:
        return set()


def has_game_env(pid):
    try:
        with open(f"/proc/{int(pid)}/environ", "rb") as f:
            env = dict(v.split(b"=", 1) for v in f.read().split(b"\0") if b"=" in v)
    except (OSError, ValueError, TypeError):
        return False
    return any(env.get(k, b"0") not in (b"", b"0") for k in GAME_ENV)


def is_game_app(desktop):
    """True if the app's menu entry is in the Games category."""
    if not desktop or "/" in desktop:
        return False
    for d in [GLib.get_user_data_dir(), *GLib.get_system_data_dirs()]:
        cp = configparser.ConfigParser(interpolation=None, strict=False)
        try:
            if cp.read(os.path.join(d, "applications", desktop + ".desktop")):
                return "Game" in cp.get("Desktop Entry", "Categories", fallback="").split(";")
        except (configparser.Error, UnicodeDecodeError):
            pass
    return False


def is_game(info):
    cls = info.get("cls", "").lower()
    if cls in LAUNCHERS:
        return False
    return (cls in word_list("games.txt") or cls.startswith("steam_app_")
            or cls.endswith(".exe") or cls == "gamescope"
            or has_game_env(info.get("pid")) or is_game_app(info.get("desktop")))


def should_pause(info):
    """Any true fullscreen window counts; a borderless one must be a game."""
    cls = info.get("cls", "").lower()
    if cls in IGNORED or cls in word_list("ignore.txt"):
        return False
    return bool(info.get("full") or (info.get("fills") and is_game(info)))


class Addon:
    def __init__(self, bus):
        self.bus = bus
        self.cookie = None
        self.want = False
        self.timer = 0
        self.toggled = -10.0
        self.why = ""

    def call(self, dest, path, iface, method, args=None):
        return self.bus.call_sync(dest, path, iface, method, args, None, 0, 5000, None).unpack()

    def night(self, method, args=None):
        return self.call("org.kde.KWin.NightLight", "/org/kde/KWin/NightLight",
                         "org.kde.KWin.NightLight", method, args)

    def scripting(self, method, *args):
        return self.call("org.kde.KWin", "/Scripting", "org.kde.kwin.Scripting", method,
                         GLib.Variant("(" + "s" * len(args) + ")", args))

    def tinted(self):
        """True if Night Light is warming the screen now, or would be if not paused."""
        p = self.call("org.kde.KWin.NightLight", "/org/kde/KWin/NightLight",
                      "org.freedesktop.DBus.Properties", "GetAll",
                      GLib.Variant("(s)", ("org.kde.KWin.NightLight",)))[0]
        if not p["enabled"]:
            return False
        # The tint fades out for a while after the day has started.
        fade_end = p["previousTransitionDateTime"] + p["previousTransitionDuration"] / 1000
        return not p["daylight"] or time.time() < fade_end

    def night_changed(self, conn, sender, path, iface, signal_name, params):
        if {"daylight", "enabled"} & set(params.unpack()[1]):
            self.schedule()

    def schedule(self):
        if self.timer:
            GLib.source_remove(self.timer)
        self.timer = GLib.timeout_add(SETTLE_MS, self.apply)

    def on_call(self, conn, sender, path, iface, method, params, inv):
        if method == "CausedPopup":
            ours = time.monotonic() - self.toggled < 0.7
            inv.return_value(GLib.Variant("(b)", (ours,)))
            return
        try:
            info = json.loads(params.unpack()[0])
            self.want = should_pause(info)
            self.why = info.get("cls", "")
        except (ValueError, AttributeError):
            self.want = False
        inv.return_value(None)
        self.schedule()

    def apply(self):
        self.timer = 0
        try:
            pause = self.want and self.tinted()
            if pause and self.cookie is None:
                self.toggled = time.monotonic()
                self.cookie = self.night("inhibit")[0]
                print("paused for", self.why, flush=True)
            elif not pause and self.cookie is not None:
                self.toggled = time.monotonic()
                cookie, self.cookie = self.cookie, None
                self.night("uninhibit", GLib.Variant("(u)", (cookie,)))
                print("resumed", flush=True)
        except GLib.Error as e:
            # Leaving drops any pause; systemd then starts a clean copy.
            sys.exit(f"Night Light call failed: {e.message}")
        return False

    def kwin_up(self, *_):
        """KWin started (or restarted): load the window watcher into it."""
        self.cookie, self.want = None, False
        try:
            self.scripting("unloadScript", SCRIPT)
            with open(os.path.join(HERE, "watch.js")) as f:
                code = f.read().replace("@BUSNAME@", BUSNAME)
            path = os.path.join(GLib.get_user_runtime_dir(), "night-light-fullscreen.js")
            with open(path, "w") as f:
                f.write(code)
            n = self.scripting("loadScript", path, SCRIPT)[0]
            if n < 0:
                sys.exit("KWin refused the script")
            self.call("org.kde.KWin", f"/Scripting/Script{n}", "org.kde.kwin.Script", "run")
            print("watching windows", flush=True)
        except GLib.Error as e:
            sys.exit(f"could not load the KWin script: {e.message}")

    def kwin_down(self, *_):
        self.cookie, self.want = None, False

    def stop(self):
        try:
            self.scripting("unloadScript", SCRIPT)
        except GLib.Error:
            pass
        loop.quit()
        return False


bus = Gio.bus_get_sync(Gio.BusType.SESSION)
addon = Addon(bus)
bus.register_object("/", Gio.DBusNodeInfo.new_for_xml(XML).interfaces[0], addon.on_call, None, None)
owned = bus.call_sync("org.freedesktop.DBus", "/org/freedesktop/DBus", "org.freedesktop.DBus",
                      "RequestName", GLib.Variant("(su)", (BUSNAME, 4)), None, 0, 5000, None).unpack()[0]
if owned != 1:
    sys.exit("already running")
loop = GLib.MainLoop()
bus.signal_subscribe("org.kde.KWin.NightLight", "org.freedesktop.DBus.Properties",
                     "PropertiesChanged", "/org/kde/KWin/NightLight", None, 0, addon.night_changed)
Gio.bus_watch_name_on_connection(bus, "org.kde.KWin.NightLight", 0, addon.kwin_up, addon.kwin_down)
for s in (signal.SIGTERM, signal.SIGINT):
    GLib.unix_signal_add(GLib.PRIORITY_DEFAULT, s, addon.stop)
loop.run()
