#!/usr/bin/env python3
"""Hypermouse turbo: presses a key again and again while a mouse button is held.

  hm-turbo.py start <id> <source button> <combo> <presses per second>
  hm-turbo.py stop <id>
  hm-turbo.py toggle <id> <combo>      (press = hold the key down, press again = let go)
  hm-turbo.py macro <id> <json>        (plays a macro; with "repeat" until the button is pressed again)
  hm-turbo.py release-all              (lets go of every held key, stops every turbo)

Started by xremap (modmap press/release). Stops when the button is released, even if
xremap never sees the release (e.g. focus changed), and after 5 minutes at the latest."""
import json, os, signal, socket, subprocess, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import evdev
import evdev.ecodes as ec
from hm_common import CONFIG, RUN, MICE, SOCKET, combo_for_ipc, read_lines, xremap_bin

XREMAP = xremap_bin() or "xremap"

PIDS = os.path.join(RUN, "hypermouse-turbo")
MAX_S = 300


def pidfile(tid):
    return os.path.join(PIDS, tid.replace("/", "_") + ".pid")


def alive(pid):
    try:
        os.kill(pid, 0)
        return True
    except OSError:
        return False


def stop(tid):
    try:
        with open(pidfile(tid)) as f:
            pid = int(f.read().strip())
        if pid != os.getpid():
            os.kill(pid, signal.SIGTERM)
    except (OSError, ValueError):
        pass
    try:
        os.unlink(pidfile(tid))
    except OSError:
        pass


def send(combo, cmd="key"):
    subprocess.run([XREMAP, "--socket", SOCKET, cmd, combo], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def heldfile(tid):
    return os.path.join(PIDS, tid.replace("/", "_") + ".held")


def toggle(tid, combo):
    f = heldfile(tid)
    if os.path.exists(f):
        send(combo, "keyup")
        os.unlink(f)
    else:
        send(combo, "keydown")
        with open(f, "w") as fh:
            fh.write(combo)


class Line:
    """One open line to xremap, so a macro does not start a program for every key."""

    def __init__(self):
        self.s = socket.socket(socket.AF_UNIX)
        self.s.settimeout(3)
        self.s.connect(SOCKET)

    def send(self, cmd, combo):
        self.s.sendall(json.dumps({"command": cmd, "combos": [combo]}).encode() + b"\n")
        if not self.s.recv(4096):
            raise OSError("xremap closed the line")


def running(tid):
    try:
        with open(pidfile(tid)) as f:
            return alive(int(f.read().strip()))
    except (OSError, ValueError):
        return False


def mtime():
    try:
        return os.stat(CONFIG).st_mtime_ns
    except OSError:
        return 0


def macro(tid, m):
    """steps, delay/delays (between), hold (each press, ms), repeat + gap (between rounds, ms)"""
    rep = bool(m.get("repeat"))
    if rep and running(tid):
        stop(tid)
        return
    ms = lambda v: min(max(int(v), 0), 5000) / 1000
    steps, delays = [combo_for_ipc(x) for x in m["steps"]], m.get("delays") or []
    hold = max(ms(m.get("hold", 0)), 0.01)
    signal.signal(signal.SIGTERM, lambda *_: sys.exit(0))
    if rep:
        with open(pidfile(tid), "w") as f:
            f.write(str(os.getpid()))
    down, line, conf = None, None, mtime()
    try:
        line = Line()
        while True:
            for j, st in enumerate(steps):
                if j:
                    time.sleep(ms(delays[j - 1] if j - 1 < len(delays) else m.get("delay", 0)))
                down = st
                line.send("keydown", st)
                time.sleep(hold)
                line.send("keyup", st)
                down = None
            if not rep or mtime() != conf:   # the buttons were changed in the app: stop
                break
            time.sleep(max(ms(m.get("gap", 0)), 0.01))
    except OSError:
        pass                                 # Hypermouse was switched off
    finally:
        signal.signal(signal.SIGTERM, signal.SIG_IGN)
        if down and line:
            try:
                line.s.close()
                Line().send("keyup", down)   # a new line: the old one may be waiting for an answer
            except OSError:
                pass
        if rep:
            try:
                with open(pidfile(tid)) as f:
                    if int(f.read().strip()) == os.getpid():
                        os.unlink(pidfile(tid))
            except (OSError, ValueError):
                pass


def release_all():
    for name in os.listdir(PIDS):
        path = os.path.join(PIDS, name)
        if name.endswith(".held"):
            try:
                with open(path) as fh:
                    send(fh.read().strip(), "keyup")
            except OSError:
                pass
            os.unlink(path)
        elif name.endswith(".pid"):
            stop(name[:-4])


def main():
    os.makedirs(PIDS, exist_ok=True)
    if len(sys.argv) >= 3 and sys.argv[1] == "stop":
        stop(sys.argv[2])
        return
    if len(sys.argv) >= 4 and sys.argv[1] == "toggle":
        toggle(sys.argv[2], sys.argv[3])
        return
    if len(sys.argv) >= 4 and sys.argv[1] == "macro":
        macro(sys.argv[2], json.loads(sys.argv[3]))
        return
    if len(sys.argv) >= 2 and sys.argv[1] == "release-all":
        release_all()
        return
    if len(sys.argv) < 6 or sys.argv[1] != "start":
        sys.exit(__doc__)
    tid, src, combo = sys.argv[2], sys.argv[3], sys.argv[4]
    rate = max(1.0, min(30.0, float(sys.argv[5])))
    try:
        with open(pidfile(tid)) as f:
            if alive(int(f.read().strip())):
                return  # already running for this button
    except (OSError, ValueError):
        pass
    with open(pidfile(tid), "w") as f:
        f.write(str(os.getpid()))
    signal.signal(signal.SIGTERM, lambda *_: sys.exit(0))
    code = getattr(ec, src, None)
    send(combo)  # first press right away
    t_next = time.monotonic() + 1.0 / rate
    names = set(os.environ["HM_MICE"].split("|")) if os.environ.get("HM_MICE") else read_lines(MICE)
    devs = []
    for ev in os.listdir("/sys/class/input"):  # names from sysfs (fast); open only the chosen mice
        if not ev.startswith("event"):
            continue
        try:
            with open(f"/sys/class/input/{ev}/device/name") as f:
                if f.read().strip() in names:
                    devs.append(evdev.InputDevice(f"/dev/input/{ev}"))
        except OSError:
            pass

    def held():
        if code is None or not devs:
            return True  # cannot tell – rely on xremap's stop
        for d in devs:
            try:
                if code in d.active_keys():
                    return True
            except OSError:
                pass
        return False
    end = time.monotonic() + MAX_S
    try:
        while time.monotonic() < end:
            time.sleep(max(0.0, t_next - time.monotonic()))
            if not held():
                break
            send(combo)
            t_next += 1.0 / rate
    finally:
        try:
            with open(pidfile(tid)) as f:
                if int(f.read().strip()) == os.getpid():
                    os.unlink(pidfile(tid))
        except (OSError, ValueError):
            pass


if __name__ == "__main__":
    main()
