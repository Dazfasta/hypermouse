"""Hypermouse – bindings saved in the mouse itself (on-board memory).

Two ways to reach a mouse:
  RazerMouse   Razer's own 90-byte messages over hidraw (button read 02:8c, write 02:0c)
  RatbagMouse  everything libratbag knows (Logitech, ASUS, SteelSeries, Glorious, Roccat …) via ratbagctl

Rules that keep people's mice safe:
  * nothing is written before every button has been read and a copy is on disk
  * only buttons that could be read are ever written
  * every write is read back; if one differs, everything is put back
"""
import fcntl, glob, json, os, re, shutil, subprocess, time
import hm_common as hm

COPIES = os.path.join(hm.CONF, "mouse-copies")
LOG = []            # what was said to and by the mouse, for "Report a problem"


def log(text):
    LOG.append(text)
    del LOG[:-200]


class MouseError(Exception):
    pass


# ---------------- keys: Linux name <-> USB number ----------------
_USB = {}
for _i, _c in enumerate("ABCDEFGHIJKLMNOPQRSTUVWXYZ"):
    _USB["KEY_" + _c] = 0x04 + _i
for _i, _c in enumerate("1234567890"):
    _USB["KEY_" + _c] = 0x1e + _i
for _i in range(12):
    _USB[f"KEY_F{_i + 1}"] = 0x3a + _i
    _USB[f"KEY_F{_i + 13}"] = 0x68 + _i
for _i, _c in enumerate("ENTER ESC BACKSPACE TAB SPACE MINUS EQUAL LEFTBRACE RIGHTBRACE BACKSLASH".split()):
    _USB["KEY_" + _c] = 0x28 + _i
for _i, _c in enumerate("SEMICOLON APOSTROPHE GRAVE COMMA DOT SLASH CAPSLOCK".split()):
    _USB["KEY_" + _c] = 0x33 + _i
for _i, _c in enumerate("SYSRQ SCROLLLOCK PAUSE INSERT HOME PAGEUP DELETE END PAGEDOWN RIGHT LEFT DOWN UP NUMLOCK KPSLASH "
                        "KPASTERISK KPMINUS KPPLUS KPENTER KP1 KP2 KP3 KP4 KP5 KP6 KP7 KP8 KP9 KP0 KPDOT 102ND COMPOSE".split()):
    _USB["KEY_" + _c] = 0x46 + _i
USB_KEY = {v: k for k, v in _USB.items()}
MODBIT = {"KEY_LEFTCTRL": 1, "KEY_LEFTSHIFT": 2, "KEY_LEFTALT": 4, "KEY_LEFTMETA": 8,
          "KEY_RIGHTCTRL": 16, "KEY_RIGHTSHIFT": 32, "KEY_RIGHTALT": 64, "KEY_RIGHTMETA": 128}
MEDIA = {"KEY_NEXTSONG": 0xb5, "KEY_PREVIOUSSONG": 0xb6, "KEY_PLAYPAUSE": 0xcd, "KEY_MUTE": 0xe2,
         "KEY_VOLUMEUP": 0xe9, "KEY_VOLUMEDOWN": 0xea}


def wanted(v):
    """A Hypermouse binding -> what a mouse can do by itself, or None:
    ("keys", [mods], key) | ("turbo", [mods], key, ms) | ("click", button, double) | ("off",)"""
    t = hm.btype(v)
    if t == "disable":
        return ("off",)
    if t == "click":
        c = v.get("click")
        return ("click", {"left": 1, "double": 1, "right": 2, "middle": 3}[c], c == "double") if c in hm.CLICK else None
    if t in ("key", "action"):
        keys = hm.simple_keys(v)
    elif t == "turbo":
        keys = hm.simple_keys(v.get("key"))
    else:
        return None         # macros, text, scripts, tap/hold … need the app
    if not keys or any(k not in MODBIT for k in keys[:-1]):
        return None
    if t == "turbo":
        return ("turbo", keys[:-1], keys[-1], max(1, round(1000 / max(1, int(v.get("rate", 10))))))
    if keys[-1].startswith("BTN_"):
        n = {"BTN_LEFT": 1, "BTN_RIGHT": 2, "BTN_MIDDLE": 3, "BTN_SIDE": 4, "BTN_EXTRA": 5}.get(keys[-1])
        return ("click", n, False) if n and len(keys) == 1 else None
    return ("keys", keys[:-1], keys[-1])


# ---------------- Razer ----------------
class Hidraw:
    def __init__(self, path):
        self.fd = os.open(path, os.O_RDWR | os.O_CLOEXEC)

    def ask(self, report):
        fcntl.ioctl(self.fd, (3 << 30) | (91 << 16) | (ord("H") << 8) | 6, bytearray(b"\0" + report))
        time.sleep(0.03)
        b = bytearray(91)
        fcntl.ioctl(self.fd, (3 << 30) | (91 << 16) | (ord("H") << 8) | 7, b)
        return bytes(b[1:])

    def close(self):
        os.close(self.fd)


class RazerMouse:
    brand = "Razer"
    TESTED = {0x00a8}       # Naga V2 Pro. Product ids where saving is confirmed on a real mouse
    SIDE = 0x40             # first side button; 12 in a row
    PLACE = {"BTN_MIDDLE": 3, "BTN_SIDE": 4, "BTN_EXTRA": 5, "XUpScroll": 9, "XDownScroll": 10,
             "XLeftScroll": 0x34, "XRightScroll": 0x35}

    def __init__(self, path, pid, name, port=None):
        self.path, self.pid, self.name, self._port = path, pid, name, port
        self.key = f"razer-{pid:04x}"
        self.tested = pid in self.TESTED
        self.tid = None

    def _cmd(self, port, cid, size, args, cls=2, echo=0, tid=None, tries=10):
        tid = self.tid if tid is None else tid
        r = bytearray(90)
        r[1], r[5], r[6], r[7] = tid, size, cls, cid
        r[8:8 + len(args)] = bytes(args)
        for b in r[2:88]:
            r[88] ^= b
        st = None
        for _n in range(tries):
            a = port.ask(bytes(r))
            # other programs talk to the mouse too (openrazer): only take an answer to exactly this question
            if a[6] == cls and a[7] == cid and a[8:8 + echo] == bytes(args[:echo]):
                st = a[0]
                if st == 2:
                    return a[8:88]
                if st in (3, 5):
                    break
            time.sleep(0.05)
        log(f"{cls:02x}:{cid:02x} {bytes(args).hex(' ')} -> {'no answer' if st is None else 'status %d' % st}")
        return None

    def _open(self):
        return self._port or Hidraw(self.path)

    def _close(self, port):
        if port is not self._port:
            port.close()

    def _read(self, port, b):
        ask = (self.slot, b, 0)
        a = self._cmd(port, 0x8c, 10, ask, echo=3, tries=4)
        if a is None:
            # some buttons answer with another layer than the one asked for (Naga V2 Pro: wheel left): never touch those
            a = self._cmd(port, 0x8c, 10, ask, echo=2)
            return "unknown " + a[2:10].hex() if a else None
        return a[3:10].hex() if a[4] <= 5 else "unknown " + a[2:10].hex()

    def read(self, progress=lambda f: None):
        """-> {button id: raw action}"""
        port = self._open()
        try:
            for tid in ([self.tid] if self.tid is not None else [0x1f, 0x3f, 0xff]):
                a = self._cmd(port, 0x84, 80, (), tid=tid, tries=8 if tid == 0x1f else 4)
                if a and 3 <= a[0] <= 60:
                    self.tid = tid
                    break
            else:
                raise MouseError("no button list")
            ids = [x for x in a[1:1 + a[0]] if x]
            p = self._cmd(port, 0x84, 1, (), cls=5)
            if not p or not 1 <= p[0] <= 8:
                raise MouseError("no active profile")
            self.slot = p[0]
            out = {}
            for n, b in enumerate(ids):
                raw = self._read(port, b)
                log(f"button {b:02x} = {raw}")
                if raw:
                    out[f"{b:02x}"] = raw
                progress((n + 1) / len(ids))
            if len(out) < len(ids):
                raise MouseError(f"{len(ids) - len(out)} of {len(ids)} buttons could not be read")
            return {"slot": self.slot, "buttons": out}
        finally:
            self._close(port)

    def sends(self, raw):
        """raw action -> the key/button Hypermouse sees, or None"""
        if raw.startswith("unknown"):
            return None
        b = bytes.fromhex(raw)
        if b[0] == 2 and not b[2]:
            return USB_KEY.get(b[3])
        if b[0] == 1:
            return {3: "BTN_MIDDLE", 4: "BTN_SIDE", 5: "BTN_EXTRA", 9: "XUpScroll", 10: "XDownScroll",
                    0x68: "XLeftScroll", 0x69: "XRightScroll"}.get(b[2])
        return None

    def place(self, src):
        if src in hm.SOURCES:
            return f"{self.SIDE + hm.SOURCES.index(src):02x}"
        return f"{self.PLACE[src]:02x}" if src in self.PLACE else None

    def encode(self, w):
        pad = lambda *x: bytes(x).ljust(7, b"\0").hex()
        if w[0] == "off":
            return pad(0, 0)
        if w[0] == "click":
            return pad(0x0b if w[2] else 1, 1, w[1])
        mods = 0
        for m in w[1]:
            mods |= MODBIT[m]
        if w[0] == "turbo":
            return pad(0x0d, 4, mods, _USB[w[2]], w[3] >> 8, w[3] & 255) if w[2] in _USB else None
        if w[2] in MEDIA and not mods:
            return pad(0x0a, 2, 0, MEDIA[w[2]])
        if w[2] in MODBIT:
            return pad(2, 2, mods | MODBIT[w[2]], 0)
        return pad(2, 2, mods, _USB[w[2]]) if w[2] in _USB else None

    def write(self, slot, changes, progress=lambda f: None):
        """changes {button id: raw} -> list of button ids that did not take it"""
        port, bad = self._open(), []
        self.slot = slot
        try:
            for n, (b, raw) in enumerate(changes.items()):
                i, act = int(b, 16), bytes.fromhex(raw)
                self._cmd(port, 0x0c, 10, (slot, i, 0) + tuple(act), echo=2)
                got = self._read(port, i)
                size = 2 + act[1]
                if got is None or got.startswith("unknown") or bytes.fromhex(got)[:size] != act[:size]:
                    log(f"button {b}: wrote {raw}, mouse says {got}")
                    bad.append(b)
                progress((n + 1) / len(changes))
            return bad
        finally:
            self._close(port)


    # ---- light ----
    LIGHTS = (1, 4, 5)      # wheel, logo, buttons (on a mouse mat: the edge)

    def save_color(self, rgb, progress=lambda f: None):
        """Stores one still colour in the device. -> number of lights that took it"""
        port, done = self._open(), 0
        try:
            for tid in (0x1f, 0x3f):
                self.tid, found = tid, []
                for led in self.LIGHTS:
                    a = self._cmd(port, 0x82, 12, (1, led), cls=0x0f, tries=5)
                    if a and a[1] == led:
                        found.append(led)
                if found:
                    break
            for n, led in enumerate(found):
                want = (1, 0, 0, 1) + tuple(rgb)
                self._cmd(port, 0x02, 9, (1, led) + want, cls=0x0f)
                a = self._cmd(port, 0x82, 12, (1, led), cls=0x0f)
                log(f"light {led}: {a[:9].hex(' ') if a else None}")
                done += bool(a) and a[1] == led and a[2] == 1 and tuple(a[6:9]) == tuple(rgb)
                progress((n + 1) / len(found))
            if not found or done < len(found):
                raise MouseError(f"colour saved in {done} of {len(found)} lights")
            return done
        finally:
            self._close(port)


def razer_mice(mats=False):
    out = []
    for p in sorted(glob.glob("/sys/class/hidraw/hidraw*")):
        try:
            with open(p + "/device/uevent") as f:
                ev = dict(l.strip().split("=", 1) for l in f if "=" in l)
            _bus, vid, pid = (int(x, 16) for x in ev["HID_ID"].split(":"))
            if vid != 0x1532 or pid >> 8 not in ((0, 0x0c) if mats else (0,)):     # 00xx mice, 0cxx mats
                continue
            with open(p + "/device/report_descriptor", "rb") as f:
                d = f.read()
            if b"\x95\x5a" in d and b"\xb1" in d:     # the 90-byte control channel
                out.append(RazerMouse("/dev/" + os.path.basename(p), pid, ev.get("HID_NAME", "Razer mouse")))
        except (OSError, ValueError, KeyError):
            continue
    return out


# ---------------- libratbag ----------------
class RatbagMouse:
    tested = False
    NUM = {"BTN_LEFT": 1, "BTN_RIGHT": 2, "BTN_MIDDLE": 3, "BTN_SIDE": 4, "BTN_EXTRA": 5}
    TILT = {"XLeftScroll": "wheel-left", "XRightScroll": "wheel-right", "XUpScroll": "wheel-up", "XDownScroll": "wheel-down"}

    def __init__(self, rid, name):
        self.rid, self.name = rid, name
        self.brand = name.split()[0]
        self.key = "ratbag-" + re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")

    def _ctl(self, *args):
        try:
            r = subprocess.run(["ratbagctl", self.rid, *map(str, args)], capture_output=True, text=True, timeout=20)
        except (OSError, subprocess.TimeoutExpired) as e:
            log(f"{' '.join(map(str, args))} -> {type(e).__name__}")
            return None
        out = r.stdout.strip()
        log(f"{' '.join(map(str, args))} -> {out or r.stderr.strip()[-200:] or r.returncode}")
        return out if r.returncode == 0 else None

    def _read(self, b):
        get = ("profile", self.slot, "button", b, "get")
        out = self._ctl(*get) or self._ctl(*get)
        m = re.search(r"is mapped to (.+)$", out or "")
        if not m:
            return None
        t = m[1].strip()
        if (x := re.fullmatch(r"'button (\d+)'", t)):
            return "button " + x[1]
        if t == "none":
            return "none"
        if "unknown" in t.lower() or "macro 'None'" in t:
            return "unknown " + t
        if (x := re.fullmatch(r"macro '(.*)'", t)):
            return "macro " + x[1]
        if (x := re.fullmatch(r"(?:key )?'([^']+)'", t)):
            return ("key " if t.startswith("key") or x[1].startswith("KEY_") else "special ") + x[1]
        return "unknown " + t

    def read(self, progress=lambda f: None):
        slot, count = self._ctl("profile", "active", "get"), self._ctl("button", "count")
        if not (slot or "").isdigit() or not (count or "").isdigit() or not int(count):
            raise MouseError("no buttons")
        self.slot, out = int(slot), {}
        for b in range(int(count)):
            raw = self._read(b)
            if raw is None:
                raise MouseError(f"button {b} could not be read")
            out[str(b)] = raw
            progress((b + 1) / int(count))
        return {"slot": self.slot, "buttons": out}

    def sends(self, raw):
        kind, _s, val = raw.partition(" ")
        if kind == "button":
            return {"3": "BTN_MIDDLE", "4": "BTN_SIDE", "5": "BTN_EXTRA"}.get(val)
        if kind == "key":
            return val
        if kind == "special":
            return {v: k for k, v in self.TILT.items()}.get(val)
        return None

    def place(self, src):
        return None         # the order differs per model: only buttons recognised by what they send

    def encode(self, w):
        if w[0] == "off":
            return "none"
        if w[0] == "click":
            return "special doubleclick" if w[2] else f"button {w[1]}"
        if w[0] == "turbo":
            return None
        if not w[1]:
            return "key " + w[2]
        return "macro " + " ".join(["+" + m for m in w[1]] + [w[2]] + ["-" + m for m in reversed(w[1])])

    @staticmethod
    def _steps(text):
        """a macro in either notation -> [(key, down)], pauses as (ms, None)"""
        out = []
        for s in text.replace("↕", " ").replace("↓", " +").replace("↑", " -").split():
            k = s.lstrip("+-").upper()
            if (t := re.fullmatch(r"T?(\d+)(MS)?", k)):
                out.append((int(t[1]), None))       # a pause
                continue
            k = k if k.startswith("KEY_") else "KEY_" + k
            out += [(k, True)] if s[0] == "+" else [(k, False)] if s[0] == "-" else [(k, True), (k, False)]
        return out

    def same(self, a, b):
        if a == b:
            return True
        return bool(a and b and a.startswith("macro ") and b.startswith("macro ") and
                    self._steps(a[6:]) == self._steps(b[6:]) != [])

    def write(self, slot, changes, progress=lambda f: None):
        self.slot, bad = slot, []
        for n, (b, raw) in enumerate(changes.items()):
            kind, _s, val = raw.partition(" ")
            args = {"none": ["disabled"], "macro": ["macro", *[f"t{k}" if d is None else ("+" if d else "-") + k
                                        for k, d in self._steps(val)]]
                    }.get(kind, [kind, val])
            self._ctl("profile", slot, "button", b, "action", "set", *args)
            got = self._read(b)
            if not self.same(raw, got):
                log(f"button {b}: wrote {raw}, mouse says {got}")
                bad.append(b)
            progress((n + 1) / len(changes))
        return bad


def ratbag_mice():
    if not shutil.which("ratbagctl"):
        return []
    try:
        r = subprocess.run(["ratbagctl", "list"], capture_output=True, text=True, timeout=10)
    except (OSError, subprocess.TimeoutExpired):
        return []
    return [RatbagMouse(*(x.strip() for x in l.split(":", 1))) for l in r.stdout.splitlines()
            if ":" in l and r.returncode == 0]


def mice():
    return razer_mice() + ratbag_mice()


# ---------------- plan, save, put back ----------------
def plan(mouse, state, profile):
    """-> (changes {button id: raw}, saved [src], left out [src])"""
    changes, ok, skip = {}, [], []
    hs = profile.get("shift_btn")
    for src, v in (profile.get("binds") or {}).items():
        if not v:
            continue
        w = wanted(v) if src != hs else None
        raw = mouse.encode(w) if w else None
        ids = [b for b, r in state["buttons"].items() if mouse.sends(r) == src]
        if not ids and mouse.place(src) in state["buttons"]:
            ids = [mouse.place(src)]
        ids = [b for b in ids if not state["buttons"][b].startswith("unknown")]     # could not be put back
        if raw is None or not ids:
            skip.append(src)
            continue
        ok.append(src)
        changes.update(dict.fromkeys(ids, raw))
    if hs or any((profile.get("binds_shift") or {}).values()):
        skip.append("hypershift")
    return changes, ok, skip


def copy_path(mouse):
    return os.path.join(COPIES, mouse.key + ".json")


def load_copy(mouse):
    try:
        with open(copy_path(mouse)) as f:
            return json.load(f)
    except (OSError, ValueError):
        return None


def original(mouse, progress=lambda f: None):
    """The mouse as it was before Hypermouse touched it; read and stored the first time."""
    c = load_copy(mouse)
    if c:
        return c
    state = mouse.read(progress)
    os.makedirs(COPIES, exist_ok=True)
    tmp = copy_path(mouse) + ".tmp"
    with open(tmp, "w") as f:
        json.dump({"name": mouse.name, **state}, f, indent=1)
        f.flush()
        os.fsync(f.fileno())
    os.replace(tmp, copy_path(mouse))
    return load_copy(mouse)


def save_to_mouse(mouse, profile, progress=lambda f: None):
    """-> (saved, left out). Raises MouseError; the mouse then has what it had before."""
    orig = original(mouse, lambda f: progress(f * 0.4))
    now = mouse.read(lambda f: progress(0.4 + f * 0.3))
    if now["slot"] != orig["slot"] or set(now["buttons"]) != set(orig["buttons"]):
        raise MouseError("the mouse is on another profile than the saved copy")
    changes, ok, skip = plan(mouse, orig, profile)
    if not changes:
        raise MouseError("nothing to save")
    for b in changes:
        if orig["buttons"][b].startswith("unknown") or now["buttons"][b].startswith("unknown"):
            raise MouseError(f"button {b} has something that could not be put back")
    target = {**orig["buttons"], **changes}     # buttons without a binding go back to the original
    todo = {b: r for b, r in target.items() if r != now["buttons"][b] and not r.startswith("unknown")}
    bad = mouse.write(now["slot"], todo, lambda f: progress(0.7 + f * 0.3)) if todo else []
    if bad:
        still = mouse.write(now["slot"], {b: now["buttons"][b] for b in todo})
        raise MouseError("not saved: " + ", ".join(bad) + ("; NOT put back: " + ", ".join(still) if still else "; put back"))
    return ok, skip


def restore(mouse, progress=lambda f: None):
    """Puts back every button that differs from the copy."""
    orig = load_copy(mouse)
    if not orig:
        raise MouseError("no copy")
    now = mouse.read(lambda f: progress(f * 0.5))
    if now["slot"] != orig["slot"]:
        raise MouseError("the mouse is on another profile than the saved copy")
    todo = {b: r for b, r in orig["buttons"].items() if now["buttons"].get(b) != r and not r.startswith("unknown")}
    bad = mouse.write(orig["slot"], todo, lambda f: progress(0.5 + f * 0.5)) if todo else []
    if bad:
        raise MouseError("not put back: " + ", ".join(bad))
    return len(todo)


def report(mouse, error):
    """Text for a GitHub issue: the mouse and what it answered. No names, programs or serial numbers."""
    try:
        with open("/etc/os-release") as f:
            distro = next(l.split("=", 1)[1].strip().strip('"') for l in f if l.startswith("PRETTY_NAME="))
    except (OSError, StopIteration):
        distro = "?"
    return (f"**Mouse:** {mouse.name} ({mouse.key})\n**Hypermouse:** {hm.VERSION}, {distro}, Linux {os.uname().release}\n"
            f"**Problem:** {error}\n\n```\n" + "\n".join(LOG)[-3500:] + "\n```\n")
