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

// KDE shows "Night Light Suspended/Resumed" in the middle of the screen on every
// pause. Hide that message when this add-on caused it; show all others as usual.
function popup(w) {
    if (!w.onScreenDisplay) return;
    w.opacity = 0;
    const show = () => { try { w.opacity = 1; } catch (e) { } };
    const fallback = new QTimer();  // in case the add-on does not answer
    fallback.singleShot = true;
    fallback.interval = 150;
    fallback.timeout.connect(show);
    fallback.start();
    callDBus(NAME, "/", "local.NightLightFullscreen", "CausedPopup", ours => {
        fallback.stop();
        if (!ours) show();
    });
}

workspace.windowAdded.connect(popup);
workspace.windowActivated.connect(activated);
workspace.windowRemoved.connect(w => { if (w === current) { current = null; report(); } });
workspace.screensChanged.connect(report);
activated(workspace.activeWindow);
