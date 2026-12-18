#!/usr/bin/env python3
"""Jobs for the tray helper (helper/hypermouse-helper.c). Each one starts, does its work and is gone again.

  info                   menu texts, settings and which windows belong to which profile
  switch OLD NEW on|off  the active profile and/or the service changed (names, "" = none)
  active                 window class of the focused window (sway, niri)
  open | toggle | notify on|off | quit      the menu"""
import json, os, subprocess, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import hm_common as hm
from hm_i18n import _, set_language

STATE = os.path.join(hm.RUN, "hypermouse-tray.json")     # only for this login


def write_json(path, data, **kw):
    with open(path + ".tmp", "w") as f:
        json.dump(data, f, ensure_ascii=False, **kw)
    os.replace(path + ".tmp", path)


def write_setting(key, val):
    data = hm.read_store()
    data.setdefault("settings", {})[key] = val
    write_json(hm.STORE, data, indent=1)


def state():
    try:
        with open(STATE) as f:
            return json.load(f)
    except (OSError, ValueError):
        return {}


def info(data, s):
    clean = lambda t: str(t).replace("\t", " ").replace("\n", " ")
    row = lambda *a: print("\t".join(clean(x) for x in a))
    for t in ("No profile active", "Mouse bindings are OFF", "Active: {}", "Mouse bindings on", "Profile notices", "Open", "Quit"):
        row("L", _(t))
    used = hm.rgb_mode(s) != "off" or os.path.exists(hm.RGB_SAVED) or state().get("dpi_ours")
    row("S", int(bool(s.get("tray", True))), int(bool(s.get("notify", True))), int(bool(used)), hm.desktop())
    profiles = data.get("profiles") or []
    for p in [p for p in profiles if not p.get("everywhere")] + [p for p in profiles if p.get("everywhere")]:
        row("P", int(bool(p.get("everywhere"))), p.get("name") or "", *([] if p.get("everywhere") else hm.app_classes(p.get("apps"))))


def apply_dpi(p, on, s, st):
    """DPI per profile: set it in a profile that has one; put the normal DPI back afterwards.
    Never touches the DPI if no profile uses it (so other tools keep working)."""
    want = int((p or {}).get("dpi") or 0) if on else 0
    if not want and not st.get("dpi_ours"):
        return
    devs = hm.dpi_devices()
    if not devs:
        return
    if want:
        if not st.get("dpi_ours") and not s.get("dpi_normal"):
            normal = hm.get_dpi(devs[0])
            if normal:
                write_setting("dpi_normal", normal)
        for d in devs:
            hm.set_dpi(d, want)
        st["dpi_ours"] = True
    else:
        normal = int(s.get("dpi_normal") or 0)
        if normal:
            for d in devs:
                hm.set_dpi(d, normal)
        st["dpi_ours"] = False


def apply_rgb(p, on, s, st):
    """One colour for the whole computer, or a colour per profile. Your own lighting is saved
    first (also across restarts) and put back exactly when Hypermouse stops colouring."""
    mode = hm.rgb_mode(s)
    want = (s.get("rgb_all") or "#00aaff") if mode == "all" else (p or {}).get("rgb") if mode == "program" and on else None
    saved_file = os.path.exists(hm.RGB_SAVED)
    if not want and not saved_file or want and saved_file and want == st.get("rgb"):
        return
    devs = hm.rgb_devices()
    if want:
        if not saved_file:
            saved = {}
            for d in devs:
                g = hm.get_rgb(d)
                if g:
                    saved[str(d[1])] = [g[0], g[1].hex()]
            write_json(hm.RGB_SAVED, saved)
        for d in devs:
            hm.set_rgb(d, want)
    else:
        try:
            with open(hm.RGB_SAVED) as f:
                saved = json.load(f)
        except (OSError, ValueError):
            saved = {}
        for d in devs:
            if str(d[1]) in saved:
                eff, hx = saved[str(d[1])]
                hm.restore_rgb(d, (eff, bytes.fromhex(hx)))
        try:
            os.remove(hm.RGB_SAVED)
        except OSError:
            pass
    st["rgb"] = want


def switch(data, s, old, new, on):
    st = state()
    if old != new:
        if old and not new:
            st["left_at"] = time.monotonic()
        if old:                              # left a profile: nothing may keep running
            subprocess.run(hm.runner("release-all"), stderr=subprocess.DEVNULL)
            if os.path.exists(hm.SOCKET):
                subprocess.run([hm.xremap_bin() or "xremap", "--socket", hm.SOCKET, "set-mode", "default"],
                               stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    p = next((p for p in data.get("profiles") or [] if (p.get("name") or "") == new), None) if new else None
    if old != new and p and on and not p.get("everywhere") and s.get("notify", True):
        if new != st.get("notified") or time.monotonic() - st.get("left_at", 0) > 120:
            hm.notify(_("{} profile active").format(new), _("Your mouse bindings for this program are on."), 2500)
            st["notified"] = new
    try:
        apply_dpi(p, on, s, st)
        apply_rgb(p, on, s, st)
    finally:
        write_json(STATE, st)


def open_app():
    # In a scope of its own, so the window stays when the tray restarts.
    app = ["/usr/bin/python3", "-I", os.path.join(hm.HERE, "hypermouse.py")]
    os.execvp("systemd-run", ["systemd-run", "--user", "--scope", "--collect", "--quiet", *app])


def quit_all():
    # Bindings and tray stop until the next login or until Hypermouse is opened again.
    if hm.service_active():
        subprocess.run(hm.runner("release-all"), stderr=subprocess.DEVNULL)  # let go of held keys first
        hm.systemctl("stop", hm.SERVICE)
    subprocess.run(["pkill", "-f", "hm-turbo.py"], stderr=subprocess.DEVNULL)
    write_setting("quit", True)  # opening Hypermouse again turns the bindings back on
    from gi.repository import Gio, GLib
    try:  # close the Hypermouse window too, if it is open (it would start the tray again)
        Gio.bus_get_sync(Gio.BusType.SESSION).call_sync(
            hm.APP_ID, "/" + hm.APP_ID.replace(".", "/"), "org.freedesktop.Application", "ActivateAction",
            GLib.Variant("(sava{sv})", ("quit", [], {})), None, Gio.DBusCallFlags.NO_AUTO_START, 2000, None)
    except GLib.Error:
        pass


def main():
    what, args = sys.argv[1], sys.argv[2:]
    if what == "active":
        print(hm.active_window() or "")
        return
    if what == "open":
        return open_app()
    data = hm.read_store()
    s = {**hm.SETTINGS, **(data.get("settings") or {})}
    set_language(s.get("language"))
    if what == "info":
        info(data, s)
    elif what == "switch":
        switch(data, s, args[0], args[1], args[2] == "on")
    elif what == "toggle":
        hm.toggle()
    elif what == "notify":
        write_setting("notify", args[0] == "on")
    elif what == "quit":
        quit_all()


main()
