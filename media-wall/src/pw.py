"""V1: one way to start headless Chromium for every script (the renders, the PDFs, the checks). Playwright's own browser first
(CI installs it); else $CHROMIUM; else the sandbox's preinstalled /opt/pw-browsers/chromium."""
import os, pathlib

GL = ["--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--enable-webgl", "--ignore-gpu-blocklist"]   # WebGL without a GPU


def launch(p, args=None):
    args = list(args or [])
    try:
        return p.chromium.launch(args=args)
    except Exception:
        for exe in (os.environ.get("CHROMIUM"), "/opt/pw-browsers/chromium"):
            if exe and pathlib.Path(exe).exists():
                return p.chromium.launch(args=args, executable_path=exe)
        raise


def shot(pg, path, ms=60000):
    """N691: a picture kept with a check for a person to look at; no check reads it. On a CI machine without a graphics card Chromium can
    wait minutes for one while the 3D redraws (28 Dec 2026: taps-1280 and site stopped there, on main too): said, and the check goes on"""
    try:
        pg.screenshot(path=path, timeout=ms)
    except Exception as e:
        if "Timeout" not in str(e): raise
        print(f"   (no picture of {pathlib.Path(path).name}: none came in {ms // 1000} s)")
