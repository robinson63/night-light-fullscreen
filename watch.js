// Loaded into KWin by night-light-fullscreen.py. Reports the active window and
// whether it fills its screen (true fullscreen or borderless).
const NAME = "@BUSNAME@";
let current = null;

function fillsScreen(w) {
    if (w.fullScreen) return true;
    const g = w.frameGeometry, s = w.output ? w.output.geometry : null;
    return !!s && g.x <= s.x + 2 && g.y <= s.y + 2 &&
        g.x + g.width >= s.x + s.width - 2 && g.y + g.height >= s.y + s.height - 2;
}

function report() {
    const w = current;
    const info = w ? { full: w.fullScreen && !w.desktopWindow, fills: fillsScreen(w), cls: String(w.resourceClass), pid: w.pid,
                       desktop: String(w.desktopFileName) } : { fills: false };
    callDBus(NAME, "/", "local.NightLightFullscreen", "Window", JSON.stringify(info));
}

const SIGNALS = ["fullScreenChanged", "frameGeometryChanged", "outputChanged",
                 "windowClassChanged", "desktopFileNameChanged"];

function activated(w) {
    if (current) for (const s of SIGNALS) {
        try { current[s].disconnect(report); } catch (e) { }
    }
    current = w || null;
    if (current) for (const s of SIGNALS) {
        try { current[s].connect(report); } catch (e) { }
    }
    report();
}

workspace.windowActivated.connect(activated);
workspace.windowRemoved.connect(w => { if (w === current) { current = null; report(); } });
workspace.screensChanged.connect(report);
activated(workspace.activeWindow);
