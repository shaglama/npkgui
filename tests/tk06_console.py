"""WP-TK-06 (AT-TK-08) -- keyboards, mice, touchpads and touch screens as the kernel writes them, next to a model that reads the same events; and nonsense, which does no harm. On a real kernel it is tests/vm_console.py."""

import random
import struct

import suite

program = suite.Program(suite.ROOT / "tests/evdev_player.npk")
KINDS = ["None", "Move", "Down", "Up", "Wheel", "WheelEnd", "KeyDown", "KeyUp", "FingerDown", "FingerMove", "FingerUp", "Gone", "FocusIn", "FocusOut", "Text", "Paste", "Leave", "Wake", "Preedit", "Dropped"]
KEYS, MOUSE, TOUCH, PAD, PLACE = 1, 2, 4, 8, 16
SYN, KEY, REL, ABS = range(4)
W, H = 1000, 800


def packed(events) -> bytes:
    return b"".join(struct.pack("<qqHHi", 0, 0, *e) for e in events)


def heard(jobs: list[tuple[int, list, tuple[int, int, int]]]) -> list[list[tuple]]:
    """For each (what the device has, events, greatest x, greatest y, units in a millimetre): what came of them"""
    answers = program.batch([], [(has, *most, W, H, packed(events)) for has, events, most in jobs], both=True)
    out = []
    for n, file, _, _, data in answers:
        assert file == -1, "a device that is gone stays open"
        v, got = struct.unpack(f"<{len(data) // 8}q", data), []
        at = 0
        for _ in range(n):
            kind, x, y, dx, dy, button, key, mods, flags, size = v[at:at + 10]
            got.append((KINDS[kind], x / 64, y / 64, dx / 64, dy / 64, button, key, mods, flags, bytes(v[at + 10:at + 10 + size]).decode()))
            at += 10 + size
        out.append([g for g in got if g[0] != "FocusIn"])
    return out


def mice():
    rng, jobs, wants = random.Random(1), [], []
    buttons = {272: 1, 273: 3, 274: 2, 275: 8, 276: 9, 277: 9, 278: 8}
    for turn in range(200):
        x, y, events, want, down, fine = W / 2, H / 2, [], [], set(), turn % 2
        for _ in range(rng.randint(1, 60)):
            dx, dy, wheel, moved = 0, 0, 0, False
            for _ in range(rng.randint(1, 4)):
                what = rng.random()
                if what < 0.5:
                    a = rng.randrange(2)
                    v = rng.choice([1, -1, rng.randint(-40, 40), rng.randint(-3000, 3000)])
                    events.append((REL, a, v))
                    dx, dy = dx + v * (a == 0), dy + v * (a == 1)
                elif what < 0.7:
                    v = rng.choice([1, -1, 2])
                    if fine:
                        events.append((REL, 11, 120 * v))
                    events.append((REL, 8, v))
                    wheel += v
                else:
                    if dx or dy or wheel:                   # everything before a button counts before it
                        if dx or dy:
                            x, y = min(max(x + dx, 0), W - 1 / 64), min(max(y + dy, 0), H - 1 / 64)
                            want.append(("Move", x, y, 0, 0, 0))
                            if wheel:
                                want.append(("Wheel", x, y, 0, 54 * wheel, 0))
                                wheel = 0
                            dx = dy = 0
                    b = rng.choice(list(buttons))
                    down ^= {b}
                    events.append((KEY, b, int(b in down)))
                    want.append(("Down" if b in down else "Up", x, y, 0, 0, buttons[b]))
            events.append((SYN, 0, 0))
            if dx or dy:
                x, y = min(max(x + dx, 0), W - 1 / 64), min(max(y + dy, 0), H - 1 / 64)
                want.append(("Move", x, y, 0, 0, 0))
            if wheel:
                want.append(("Wheel", x, y, 0, 54 * wheel, 0))
        # A device that is pulled out holds nothing down
        want += [("Let", x, y, 0, 0, buttons[b]) for b in down]
        jobs.append((MOUSE, events, (0, 0, 0)))
        wants.append(want)
    for (_, events, _), got, want in zip(jobs, heard(jobs), wants):
        # In which order the buttons of a device that is gone are let go is of no interest
        n, got = len(want) - len([b for b in want if b[0] == "Let"]), [g[:6] for g in got]
        want = [("Up", *w[1:]) if w[0] == "Let" else w for w in want]
        assert got[:n] == want[:n] and sorted(got[n:]) == sorted(want[n:]), (events, got, want)
    print("WP-TK-06 mice")


def keys():
    text = [(30, 1), (30, 0), (42, 1), (30, 1), (30, 0), (42, 0), (58, 1), (58, 0), (30, 1), (30, 0), (2, 1), (2, 0), (58, 1), (58, 0), (30, 1), (30, 2), (30, 2), (30, 0), (29, 1), (46, 1), (46, 0), (29, 0)]
    (got, lost), = [heard([(KEYS, [e for c, v in text for e in ((KEY, c, v), (SYN, 0, 0))], (0, 0, 0)), (KEYS, [(KEY, 30, 1), (SYN, 3, 0), (KEY, 48, 1), (SYN, 0, 0), (KEY, 46, 1), (SYN, 0, 0)], (0, 0, 0))])]
    downs = [g for g in got if g[0] == "KeyDown"]
    assert "".join(g[9] for g in downs) == "aAA1a" and len(downs) == 10 and downs[-1][6:8] == (ord("c"), 4), downs
    # What came between a loss and the next whole event is not believed
    assert [g[9] for g in lost if g[0] == "KeyDown"] == ["a", "c"], lost
    print("WP-TK-06 keys")


def fingers():
    """Ten fingers on a screen, and one that came and went in between"""
    rng, jobs, wants = random.Random(3), [], []
    for _ in range(200):
        there, slot, events, want, number = {}, 0, [], [], 1
        for _ in range(rng.randint(1, 40)):
            changed = {}
            for f in rng.sample(range(10), rng.randint(1, 3)):
                if slot != f:
                    events.append((ABS, 47, f))
                    slot = f
                if f not in there:
                    there[f] = [rng.randint(0, 4095), rng.randint(0, 2047)]
                    events += [(ABS, 57, number), (ABS, 53, there[f][0]), (ABS, 54, there[f][1])]
                    number += 1
                    changed[f] = "FingerDown"
                elif rng.random() < 0.3:
                    events.append((ABS, 57, -1))
                    changed[f] = "FingerUp"
                else:
                    a = rng.randrange(2)
                    there[f][a] = rng.randint(0, [4095, 2047][a])
                    events.append((ABS, 53 + a, there[f][a]))
                    changed[f] = "FingerMove"
            events.append((SYN, 0, 0))
            for f in sorted(changed):
                x, y = there[f][0] * 64 * W // 4096 / 64, there[f][1] * 64 * H // 2048 / 64
                want.append((changed[f], x, y, f))
                if changed[f] == "FingerUp":
                    del there[f]
        if there:
            want.append("Gone")
        jobs.append((TOUCH, events, (4095, 2047, 0)))
        wants.append(want)
    jobs.append((TOUCH, [(ABS, 57, 1), (ABS, 53, 100), (ABS, 54, 100), (ABS, 57, -1), (SYN, 0, 0)], (999, 799, 0)))
    wants.append([("FingerDown", 100, 100, 0), ("FingerUp", 100, 100, 0)])
    # An older screen, which knows only one finger
    jobs.append((TOUCH, [(ABS, 0, 50), (ABS, 1, 60), (KEY, 330, 1), (SYN, 0, 0), (ABS, 0, 70), (SYN, 0, 0), (KEY, 330, 0), (SYN, 0, 0)], (999, 799, 0)))
    wants.append([("FingerDown", 50, 60, 0), ("FingerMove", 70, 60, 0), ("FingerUp", 70, 60, 0)])
    for got, want in zip(heard(jobs), wants):
        got = ["Gone" if g[0] == "Gone" else (g[0], g[1], g[2], g[5]) for g in got]
        assert got == want, [p for p in zip(got, want) if p[0] != p[1]][:3]
    print("WP-TK-06 fingers")


def pads():
    """One finger moves, two scroll, and a press with two is the other button"""
    a = lambda s, x, y: [(ABS, 47, s), (ABS, 53, x), (ABS, 54, y)]
    down = lambda s, x, y: [(ABS, 47, s), (ABS, 57, 5 + s), (ABS, 53, x), (ABS, 54, y)]
    end = [(SYN, 0, 0)]
    one, two, click, tablet = heard([
        (PAD, down(0, 1000, 1000) + end + a(0, 1040, 980) + end + a(0, 1041, 980) + end + [(ABS, 57, -1)] + end + down(0, 3000, 200) + end + a(0, 3010, 200) + end, (4000, 2000, 40)),
        (PAD, down(0, 1000, 1000) + down(1, 1400, 1000) + end + a(0, 1000, 1040) + a(1, 1400, 1040) + end + [(ABS, 47, 1), (ABS, 57, -1)] + end + a(0, 1000, 1080) + end + a(0, 1000, 1120) + end, (4000, 2000, 40)),
        (PAD, down(0, 1000, 1000) + down(1, 1400, 1000) + end + [(KEY, 272, 1)] + end + [(KEY, 272, 0)] + end, (4000, 2000, 40)),
        (PLACE, [(ABS, 0, 0), (ABS, 1, 32767)] + end + [(ABS, 0, 16384), (KEY, 272, 1)] + end, (32767, 32767, 0))])
    assert [(g[0], g[1], g[2]) for g in one] == [("Move", 512, 394), ("Move", 512.296875, 394), ("Move", 515.296875, 394)], one
    assert [(g[0], g[3], g[4], g[8]) for g in two] == [("Wheel", 0, 12, 1), ("WheelEnd", 0, 0, 0), ("Move", 0, 0, 0), ("Move", 0, 0, 0)], two
    assert [(g[0], g[5]) for g in click] == [("Down", 3), ("Up", 3)], click
    assert [(g[0], g[1], g[2]) for g in tablet][:3] == [("Move", 0, H - 1 / 32), ("Move", 500, H - 1 / 32), ("Down", 500, H - 1 / 32)], tablet
    print("WP-TK-06 touchpads and tablets")


def nonsense():
    rng, jobs = random.Random(7), []
    for _ in range(suite.count(2000)):
        events = [(rng.choice([0, 1, 1, 2, 3, 3, 4, 17, 65535]), rng.choice([rng.randrange(64), rng.randrange(350), rng.randrange(65536)]), rng.choice([0, 1, -1, 2, 2**31 - 1, -2**31, rng.randint(-5000, 5000)])) for _ in range(rng.randint(1, 60))]
        jobs.append((rng.randrange(1, 32), events, (rng.choice([0, 1, 4095, 2**31 - 1]), rng.choice([0, 1, 4095, 2**31 - 1]), rng.choice([0, 1, 40, 2**31 - 1]))))
    for got in heard(jobs):
        for g in got:
            assert 0 <= g[1] < W and 0 <= g[2] < H or g[0] in ("KeyDown", "KeyUp", "FocusOut"), g
    print(f"WP-TK-06 PASS: {len(jobs)} devices that say nonsense do no harm")


if __name__ == "__main__":
    mice()
    keys()
    fingers()
    pads()
    nonsense()
