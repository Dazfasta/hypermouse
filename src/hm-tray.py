#!/usr/bin/env python3
"""Hypermouse tray + guard.
 * tray icon (if the desktop supports it): active profile, bindings on/off, notices, open the app
 * notice when a profile becomes active (can be turned off)
 * when you leave a profile's program: stops turbo and resets hypershift."""
import os, subprocess, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gi
gi.require_version("Gtk", "3.0")
from gi.repository import GLib, Gtk
import json
import hm_common as hm
from hm_i18n import _, set_language
set_language((hm.read_store().get("settings") or {}).get("language"))

try:
    gi.require_version("AyatanaAppIndicator3", "0.1")
    from gi.repository import AyatanaAppIndicator3 as AI
except (ValueError, ImportError):
    try:
        gi.require_version("AppIndicator3", "0.1")
        from gi.repository import AppIndicator3 as AI
    except (ValueError, ImportError):
        AI = None

cache = {"mtime": None, "data": {}}
st = {"last": None, "notified": None, "left_at": 0.0}


def store():
    try:
        m = os.path.getmtime(hm.STORE)
        if m != cache["mtime"]:
            cache["data"] = hm.read_store()
            cache["mtime"] = m
    except OSError:
        pass
    return cache["data"]


def settings():
    return {**hm.SETTINGS, **(store().get("settings") or {})}


def write_setting(key, val):
    data = hm.read_store()
    data.setdefault("settings", {})[key] = val
    with open(hm.STORE + ".tmp", "w") as f:
        json.dump(data, f, ensure_ascii=False, indent=1)
    os.replace(hm.STORE + ".tmp", hm.STORE)


ind = None
if AI:
    ind = AI.Indicator.new("hypermouse", hm.APP_ID, AI.IndicatorCategory.APPLICATION_STATUS)
    ind.set_title("Hypermouse")
    ind.set_status(AI.IndicatorStatus.ACTIVE)
    menu = Gtk.Menu()
    i_prof = Gtk.MenuItem(label=_("No profile active"))
    i_prof.set_sensitive(False)
    i_on = Gtk.CheckMenuItem(label=_("Mouse bindings on"))
    i_notify = Gtk.CheckMenuItem(label=_("Profile notices"))
    i_open = Gtk.MenuItem(label=_("Open Hypermouse"))
    busy = {"v": False}

    def toggled_on(item):
        if not busy["v"] and item.get_active() != hm.service_active():
            hm.toggle()

    def toggled_notify(item):
        if not busy["v"]:
            write_setting("notify", item.get_active())

    i_on.connect("toggled", toggled_on)
    i_notify.connect("toggled", toggled_notify)
    i_open.connect("activate", lambda *_: subprocess.Popen(["gtk-launch", hm.APP_ID]))
    for w in (i_prof, Gtk.SeparatorMenuItem(), i_on, i_notify, Gtk.SeparatorMenuItem(), i_open):
        menu.append(w)
    menu.show_all()
    ind.set_menu(menu)


def sync_tray(cur, on):
    if not ind:
        return
    s = settings()
    want = AI.IndicatorStatus.ACTIVE if s.get("tray", True) else AI.IndicatorStatus.PASSIVE
    if ind.get_status() != want:
        ind.set_status(want)
    busy["v"] = True
    i_on.set_active(on)
    i_notify.set_active(s.get("notify", True))
    busy["v"] = False
    i_prof.set_label(_("Active: {}").format(cur) if on and cur else (_("Mouse bindings are OFF") if not on else _("No profile active")))
    ind.set_icon_full(hm.APP_ID if on else "action-unavailable-symbolic",
                      "Hypermouse on" if on else "Hypermouse off")


dpi_state = {"ours": False, "devs": None}


def apply_dpi(p, on):
    """DPI per profile: set it in a profile that has one; put the normal DPI back afterwards.
    Never touches the DPI if no profile uses it (so other tools keep working)."""
    want = int((p or {}).get("dpi") or 0) if on else 0
    if not want and not dpi_state["ours"]:
        return
    if dpi_state["devs"] is None:
        dpi_state["devs"] = hm.dpi_devices()
    devs = dpi_state["devs"]
    if not devs:
        return
    if want:
        if not dpi_state["ours"] and not settings().get("dpi_normal"):
            normal = hm.get_dpi(devs[0])
            if normal:
                write_setting("dpi_normal", normal)
        for d in devs:
            hm.set_dpi(d, want)
        dpi_state["ours"] = True
    else:
        normal = int(settings().get("dpi_normal") or 0)
        if normal:
            for d in devs:
                hm.set_dpi(d, normal)
        dpi_state["ours"] = False


rgb_state = {"saved": None, "devs": None}


def apply_rgb(p, on):
    """RGB per profile (only if switched on in Settings): the profile's colour while the
    program is active, then exactly the lighting you had before."""
    want = (p or {}).get("rgb") if on and settings().get("rgb") else None
    if not want and rgb_state["saved"] is None:
        return
    if rgb_state["devs"] is None:
        rgb_state["devs"] = hm.rgb_devices()
    devs = rgb_state["devs"]
    if want:
        if rgb_state["saved"] is None:
            rgb_state["saved"] = {d: hm.get_rgb(d) for d in devs}
        for d in devs:
            hm.set_rgb(d, want)
    else:
        for d, state in rgb_state["saved"].items():
            hm.restore_rgb(d, state)
        rgb_state["saved"] = None


def tick():
    on = hm.service_active()
    p = hm.profile_for(hm.active_window(), store().get("profiles") or [])
    cur = p["name"] if p else None
    if cur != st["last"]:
        if st["last"] and not cur:
            st["left_at"] = time.monotonic()
        if st["last"]:
            # left a profile: nothing may keep running
            subprocess.run([sys.executable, "-I", hm.TURBO, "release-all"], stderr=subprocess.DEVNULL)
            if os.path.exists(hm.SOCKET):
                subprocess.run(["xremap", "--socket", hm.SOCKET, "set-mode", "default"],
                               stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        if cur and on and not p.get("everywhere") and settings().get("notify", True):
            if cur != st["notified"] or time.monotonic() - st["left_at"] > 120:
                hm.notify(_("{} profile active").format(cur), _("Your mouse bindings for this program are on."), 2500)
                st["notified"] = cur
        st["last"] = cur
        apply_dpi(p, on)
        apply_rgb(p, on)
    sync_tray(cur, on)
    return True


tick()
GLib.timeout_add(500, tick)
Gtk.main()
