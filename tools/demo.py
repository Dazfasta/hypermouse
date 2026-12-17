#!/usr/bin/env python3
"""Record the README demo GIF of the real Linux app, without showing a window on your screen
and without touching your own profiles (it uses a throw-away config folder):
    dbus-run-session -- tools/headless.sh python3 tools/demo.py   (a private, invisible GNOME screen)
Needs ffmpeg and Pillow. Writes docs/demo.gif."""
import json, os, shutil, subprocess, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__))
CONF = tempfile.mkdtemp(prefix="hypermouse-demo-")
os.environ["XDG_CONFIG_HOME"] = CONF
os.makedirs(os.path.join(CONF, "hypermouse"))
PROFILES = [
    {"name": "Final Fantasy XIV", "apps": ["ffxiv_dx11.exe"], "binds": {
        "BTN_SIDE": "S-KEY_B", "BTN_EXTRA": {"type": "macro", "steps": ["KEY_1", "KEY_2", "KEY_3"], "delay": 50},
        "XUpScroll": {"type": "action", "id": "copy"}, "BTN_MIDDLE": {"type": "turbo", "key": "KEY_F", "rate": 12},
        "KEY_1": "KEY_F1", "KEY_2": "KEY_F2", "KEY_3": "C-KEY_S"}},
    {"name": "World of Warcraft", "apps": ["wow.exe"], "binds": {"BTN_SIDE": "KEY_TAB"}},
    {"name": "Firefox", "apps": ["firefox"], "binds": {"BTN_SIDE": "A-KEY_LEFT", "BTN_EXTRA": "A-KEY_RIGHT"}}]
with open(os.path.join(CONF, "hypermouse", "profiles.json"), "w") as f:
    json.dump({"profiles": PROFILES, "settings": {"setup_done": True, "language": "en", "theme": "dark"}}, f)
with open(os.path.join(CONF, "hypermouse", "seen-buttons.txt"), "w") as f:
    f.write("BTN_SIDE\nBTN_EXTRA\nBTN_MIDDLE\nKEY_1\nKEY_2\nKEY_3\n")
sys.path.insert(0, os.path.join(HERE, "..", "src"))
sys.argv = [sys.argv[0]]
import hypermouse as hmapp  # noqa: E402
from gi.repository import Adw, Gdk, Gio, GLib, Graphene, Gtk  # noqa: E402
from PIL import Image  # noqa: E402

OUT = os.path.join(HERE, "..", "docs", "demo.gif")
FPS, W, H = 12, 1000, 700
frames = tempfile.mkdtemp(prefix="hypermouse-frames-")
n = {"i": 0}


def grab(win):
    snap = Gtk.Snapshot()
    bg = Gdk.RGBA()
    bg.parse("#222226")
    snap.append_color(bg, Graphene.Rect().init(0, 0, W, H))
    Gtk.WidgetPaintable(widget=win).snapshot(snap, W, H)
    tex = win.get_renderer().render_texture(snap.to_node(), Graphene.Rect().init(0, 0, W, H))
    f = os.path.join(frames, f"{n['i']:04d}.png")
    tex.save_to_png(f)
    if Image.open(f).convert("L").getextrema()[1] < 80:   # empty snapshot between two draws
        if n["i"] == 0:
            return True
        shutil.copy(os.path.join(frames, f"{n['i'] - 1:04d}.png"), f)
    n["i"] += 1
    return True


def find(w, test):
    if test(w):
        return w
    c = w.get_first_child()
    while c:
        r = find(c, test)
        if r:
            return r
        c = c.get_next_sibling()
    return None


def run(a):
    Adw.StyleManager.get_default().set_color_scheme(Adw.ColorScheme.FORCE_DARK)
    win = hmapp.Win(a)
    win.set_default_size(W, H)
    win.present()
    side = find(win, lambda w: isinstance(w, Gtk.ListBox) and w.get_row_at_index(3) is not None
                and w.get_row_at_index(6) is None)
    tab = lambda i: side.select_row(side.get_row_at_index(i))
    press = lambda s: win.highlight(s)
    plan = [(1.2, lambda: press("BTN_SIDE")), (2.0, lambda: press("BTN_EXTRA")), (2.8, lambda: press("XUpScroll")),
            (3.4, lambda: press("KEY_1")), (3.8, lambda: press("KEY_2")), (4.2, lambda: press("KEY_3")),
            (5.0, lambda: press("BTN_MIDDLE")),
            (6.5, lambda: tab(1)), (9.5, lambda: tab(3))]
    for t, fn in plan:
        GLib.timeout_add(int(t * 1000), lambda f=fn: (f(), False)[1])
    GLib.timeout_add(500, lambda: GLib.timeout_add(1000 // FPS, grab, win) and False)
    GLib.timeout_add(13000, lambda: a.quit() or False)


a = Adw.Application(application_id="io.github.dazfasta.HypermouseDemo", flags=Gio.ApplicationFlags.NON_UNIQUE)
a.connect("activate", run)
a.run([sys.argv[0]])
vf = (f"fps={FPS},scale=800:-1:flags=lanczos,split[a][b];[a]palettegen=max_colors=128:stats_mode=diff[p];"
      "[b][p]paletteuse=dither=bayer:bayer_scale=4:diff_mode=rectangle")
subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-framerate", str(FPS), "-i", os.path.join(frames, "%04d.png"),
                "-vf", vf, "-loop", "0", OUT], check=True)
shutil.rmtree(frames)
shutil.rmtree(CONF)
print("saved", OUT, os.path.getsize(OUT) // 1024, "KB")
