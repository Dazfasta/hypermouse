"""Saving to the mouse, against a pretend Razer mouse. Run: python3 tests/test_onboard.py"""
import os, sys, tempfile
os.environ["XDG_CONFIG_HOME"] = tempfile.mkdtemp()
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src"))
import hm_onboard as ob
ob.time.sleep = lambda s: None


class FakeRazer:
    """Answers like a Naga V2 Pro. fail: buttons that ignore writes; noise: another program's answers mixed in."""
    def __init__(self, fail=(), noise=False, deaf=False, stop_after=None):
        self.mem = {b: bytes([1, 1, b, 0, 0, 0, 0]) for b in (1, 2, 3, 4, 5, 9, 10)}
        self.mem |= {0x40 + i: bytes([2, 2, 0, 0x1e + i, 0, 0, 0]) for i in range(12)}
        self.mem |= {0x50 + i: bytes([2, 2, 0, 0x1e + i, 0, 0, 0]) for i in range(6)}   # the 6-button plate
        self.mem[0x34] = bytes([0x0e, 3, 4, 1, 0x4d, 0, 0])
        self.fail, self.noise, self.deaf, self.stop_after, self.n, self.writes = fail, noise, deaf, stop_after, 0, 0

    def ask(self, r):
        assert len(r) == 90
        x = 0
        for b in r[2:88]:
            x ^= b
        assert x == r[88], "checksum"
        self.n += 1
        if self.deaf or r[1] != 0x1f:
            return bytes(90)
        if self.noise and self.n % 3:
            return bytes([2, 0x1f, 0, 0, 0, 2, 0x0f, 0x82]) + bytes(82)
        out, a = bytearray(r), r[8:]
        out[0] = 2
        if r[6:8] == b"\x02\x84":
            ids = list(self.mem)
            out[8:9 + len(ids)] = bytes([len(ids), *ids])
        elif r[6:8] == b"\x05\x84":
            out[8] = 1
        elif r[6:8] == b"\x02\x8c":
            out[8:18] = a[:2] + (b"\x01" if a[1] == 0x34 else b"\0") + self.mem[a[1]]   # as the real one: wheel left says layer 1
        elif r[6:8] == b"\x02\x0c":
            self.writes += 1
            if self.stop_after is not None and self.writes > self.stop_after:
                pass
            elif a[1] not in self.fail:
                self.mem[a[1]] = bytes(a[3:10])
        else:
            out[0] = 5
        return bytes(out)


def mouse(**kw):
    f = FakeRazer(**kw)
    m = ob.RazerMouse("", 0x00a8, "Pretend Naga", f)
    if os.path.exists(ob.copy_path(m)):
        os.unlink(ob.copy_path(m))
    return m, f


P = {"binds": {"KEY_1": "C-KEY_C", "KEY_2": {"type": "turbo", "key": "KEY_F", "rate": 10}, "KEY_3": {"type": "disable"},
               "BTN_SIDE": {"type": "action", "id": "volup"}, "BTN_EXTRA": {"type": "click", "click": "double"},
               "KEY_5": {"type": "macro", "steps": ["KEY_A"]}, "KEY_6": "KEY_F14", "XLeftScroll": "KEY_A"}}      # wheel left can't be read safely: left alone

m, f = mouse(noise=True)
before = dict(f.mem)
seen = []
ok, skip = ob.save_to_mouse(m, P, seen.append)
assert skip == ["KEY_5", "XLeftScroll"] and len(ok) == 6, (ok, skip)
assert f.mem[0x40].hex() == "02020106000000" == f.mem[0x50].hex()
assert f.mem[0x41].hex() == "0d040009006400" and f.mem[0x42][0] == 0 and f.mem[0x04].hex() == "0a0200e9000000"
assert f.mem[0x05].hex() == "0b010100000000" and f.mem[0x45].hex() == "02020069000000" and f.mem[0x44] == before[0x44]
assert f.mem[0x34] == before[0x34] and f.mem[1] == before[1]
assert seen == sorted(seen) and seen[-1] == 1
# same again: nothing to write. Changing one binding puts the dropped button back
n = f.writes
ob.save_to_mouse(m, P)
assert f.writes == n
ob.save_to_mouse(m, {"binds": {"KEY_1": "KEY_B"}})
assert f.mem[0x40].hex() == "02020005000000" and f.mem[0x41] == before[0x41]
ob.restore(m)
assert f.mem == before
print("save, save again, change, restore: ok")


def fails(m, f, text, same=True):
    was = dict(f.mem)
    try:
        ob.save_to_mouse(m, P)
    except ob.MouseError as e:
        assert text in str(e), e
        assert not same or f.mem == was
        return
    raise AssertionError("no error")


fails(*mouse(fail=(0x41,)), "put back")
print("a button refuses -> everything put back: ok")
m, f = mouse(deaf=True)
fails(m, f, "no button list")
assert not os.path.exists(ob.copy_path(m)) and f.writes == 0
print("silent mouse -> nothing written: ok")
m, f = mouse(stop_after=3)
fails(m, f, "NOT put back", same=False)
f.stop_after = None
ob.restore(m)
assert f.mem == FakeRazer().mem
print("mouse lost halfway -> said so, Restore fixes it: ok")
m, f = mouse()
try:
    ob.save_to_mouse(m, {"binds": {"KEY_5": {"type": "macro", "steps": ["KEY_A"]}}})
    raise AssertionError
except ob.MouseError as e:
    assert "nothing" in str(e) and f.writes == 0
assert "Pretend Naga" in ob.report(m, "x")
print("all ok")
