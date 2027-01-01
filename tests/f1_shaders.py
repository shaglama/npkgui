#!/usr/bin/env python3
"""WP-F1I-04, WP-F1I-05 (AT-F1I-06, AT-F1I-07) -- what shaders draw: a colour picker, rings, a line of measurements, placeholders and a canvas. What somebody picks is the colour that was there, by another way of counting; GPU and
processor draw the same; and when the GPU is killed while the picker is pulled there is no picture without it."""

import colorsys
import concurrent.futures
import math
import os
from pathlib import Path
import random
import signal
import subprocess
import sys
import tempfile
import time
import traceback

import suite
from tk19_use import Tree, program as still
from tk26_windows import decoded, driver, over, program, shown_rows, start
from wayland_mock import Mock

PAGE = 'click "Instruments"\n'
WIDE, HIGH, SHADOW = 900, 640, 24


def play(script: str, scale: int = 120, size: str = "1000 640") -> tuple[list[Tree], list[bytes]]:
    """Without a window. Each line `tree` or `shot` gives a tree or a picture"""
    with tempfile.TemporaryDirectory(prefix="npkgui-") as folder:
        found, lines = {"tree": [], "shot": []}, [f"size {size} {scale}"]
        for line in script.strip().splitlines():
            if line in found:
                found[line].append(Path(folder, f"{line}{len(found[line])}"))
                line = f"{line} {found[line][-1]}"
            lines.append(line)
        Path(folder, "script").write_text("\n".join(lines) + "\n")
        still.run("gallery", Path(folder, "script"), level="O2")
        return [Tree(f.read_text()) for f in found["tree"]], [f.read_bytes() for f in found["shot"]]


# --- What the picker has to say, counted with floating point
def place_in(box, x: float, y: float) -> tuple:
    """("ring", hue) or ("square", across, up) for a place in logical pixels"""
    left, top, side, _ = box
    ring = min(max(side // 9, 8), 40)
    x, y = x - left - side / 2, top + side / 2 - y
    inner = side / 2 - 1 - ring
    half = inner * math.sqrt(0.5) - 6
    if math.hypot(x, y) > inner - 1:
        return "ring", math.degrees(math.atan2(y, x)) % 360
    return "square", min(max(x / half / 2 + 0.5, 0), 1), min(max(y / half / 2 + 0.5, 0), 1)


def colour(hue: float, across: float, up: float, even: bool) -> tuple[list[float], bool]:
    """Red, green and blue from 0 to 255, and whether there is such a colour"""
    if not even:
        return [255 * v for v in colorsys.hsv_to_rgb(hue / 360, across, up)], True
    c, a = 0.325 * across, math.radians(hue)
    if c > up:                              # the shader's square ends there, too
        c = up
    a, b = c * math.cos(a), c * math.sin(a)
    l, m, s = (v ** 3 for v in (up + 0.3963377774 * a + 0.2158037573 * b, up - 0.1055613458 * a - 0.0638541728 * b, up - 0.0894841775 * a - 1.2914855480 * b))
    light = 4.0767416621 * l - 3.3077115913 * m + 0.2309699292 * s, -1.2684380046 * l + 2.6097574011 * m - 0.3413193965 * s, -0.0041960863 * l - 0.7034186147 * m + 1.7076147010 * s
    there = all(-0.001 * up ** 3 <= v <= 1.001 for v in light)          # the darker, the nearer to nothing
    light = [min(max(v, 0), 1) for v in light]
    return [255 * (12.92 * v if v <= 0.0031308 else 1.055 * v ** (1 / 2.4) - 0.055) for v in light], there


def said(t: Tree) -> list[int]:
    v = t.find("slider", "A colour")["value"]
    return [int(v[i:i + 2], 16) for i in (1, 3, 5)]


def far(a, b) -> float:
    return max(abs(p - q) for p, q in zip(a, b))


def at(rows: list[bytes], x: float, y: float, scale: int) -> list[int]:
    x, y = int(x * scale / 120), int(y * scale / 120)
    return list(rows[y][3 * x:3 * x + 3][::-1])


def circle(case: tuple) -> int:
    """Somebody presses sixty places of one picker. How many colours they saw there before"""
    scale, even = case
    rng, points = random.Random(f"{case}"), 0
    box = play(PAGE + "tree", scale=scale)[0][0].find("slider", "A colour")["box"]
    side, script, asked = box[2], PAGE + ('click "Evenly bright"\n' if even else ""), []
    for i in range(60):
        if i % 3 == 0:
            a, r = rng.uniform(0, 2 * math.pi), side / 2 - 1 - side // 9 / 2 + rng.uniform(-7, 7)
            x, y = box[0] + side / 2 + r * math.cos(a), box[1] + side / 2 + r * math.sin(a)
        else:
            x, y = box[0] + side / 2 + rng.uniform(-43, 43), box[1] + side / 2 + rng.uniform(-43, 43)
        asked.append((int(x), int(y)))
        # The pointer is taken away before the picture: what is under it is looked at
        script += f"click {int(x)} {int(y)}\nmove 1 1\ntree\n" + ("shot\n" if i % 6 == 0 else "")
    trees, shots = play(script, scale=scale, size="1000 360")
    hue, across, up = 210.0, 42598 / 65536, 58982 / 65536
    before = None                       # what was there, and where its cursors were
    for i, ((x, y), t) in enumerate(zip(asked, trees)):
        # At other scales the box begins at a whole pixel of the screen, which isn't one of these: it is a colour from around there
        reach, around = 0.05 if scale == 120 else 0.7, []
        for dx, dy in (0, 0), (-reach, -reach), (-reach, reach), (reach, -reach), (reach, reach):
            what, *v = place_in(box, x + dx, y + dy)
            around.append(colour(*(v[0], across, up) if what == "ring" else (hue, *v), even))
        what, *v = place_in(box, x, y)
        if what == "ring":
            hue, = v
        else:
            across, up = v
        got, there = said(t), all(a for _, a in around)
        if there:
            assert all(min(c[k] for c, _ in around) - 2.5 <= got[k] <= max(c[k] for c, _ in around) + 2.5 for k in range(3)), (scale, even, x, y, hue, across, up, got, around)
        # One pixel of the square is as much as 255 / 92 of a colour
        if before and there and what == "square" and before[1] == hue:
            seen = at(before[0], x, y, scale)
            # The shader fades out where a screen has no more such colours
            near = all(colour(hue, across + p / 90, up + q / 90, even)[1] for p in (-2, 0, 2) for q in (-2, 0, 2))
            if near and min(math.hypot(x - box[0] - side / 2 - q, y - box[1] - side / 2 - p) for q, p in before[2]) > 9:
                points += 1
                assert far(seen, got) < 9, (scale, even, x, y, seen, got)
        if i % 6 == 0:
            half, r = (side / 2 - 1 - side // 9) * math.sqrt(0.5) - 6, side / 2 - 1 - side // 9 / 2
            marks = [((across - 0.5) * 2 * half, (0.5 - up) * 2 * half), (r * math.cos(math.radians(hue)), -r * math.sin(math.radians(hue)))]
            before = decoded(shots[i // 6], (box[1] + side) * scale // 120)[2], hue, marks
    return points


def picks() -> str:
    """Whoever presses a place gets the colour that they saw there, from both circles and at every scale"""
    points = sum(suite.spread(circle, [(120, False), (180, False), (120, True), (200, True)]))
    assert points > 30, points
    return f"{points} colours are those that were seen"


def keys() -> str:
    """The keys change it, too, and pulling goes on outside, to the nearest colour"""
    box = play(PAGE + "tree")[0][0].find("slider", "A colour")["box"]
    middle = box[0] + box[2] // 2, box[1] + box[3] // 2
    script = PAGE + f"move {middle[0]} {middle[1]}\ndown 1\nmove {middle[0] + 700} {middle[1] - 700}\ntree\nmove {middle[0] - 700} {middle[1] - 700}\ntree\nmove {middle[0] - 700} {middle[1] + 700}\ntree\nup 1\n"
    script += f"click {middle[0] + 84} {middle[1]}\ntree\nclick {middle[0]} {middle[1]}\n"
    for k in "Right", "Left", "Up", "Down", "PageUp", "PageDown", "Shift+Up", "Shift+Down":
        script += f"key {k}\ntree\n"
    script += f"key Tab\nkey Right\ntree\n"
    trees, _ = play(script)
    assert said(trees[0]) == [round(v) for v in colour(210, 1, 1, False)[0]] and said(trees[1]) == [255] * 3 and said(trees[2]) == [0] * 3, [said(t) for t in trees[:3]]
    half = (box[2] / 2 - 1 - box[2] // 9) * math.sqrt(0.5) - 6
    assert far(said(trees[3]), [0, 0, 0]) == 0, "a black one stays black when its hue is another one"
    a = b = 0.5
    for t, (da, db, hue) in zip(trees[4:], [(.01, 0, 0), (0, 0, 0), (0, .01, 0), (0, 0, 0), (0, 0, 15), (0, 0, 0), (0, 0, 1), (0, 0, 0), (0, 0, 0)]):
        assert far(said(t), colour(hue, a + da, b + db, False)[0]) < 2, (said(t), da, db, hue)
    assert trees[-1].focused() != "A colour"
    return "keys"


def canvas() -> str:
    """Its ground is pulled, things on it are, and what is under the keys + and - stays in the middle"""
    t, = play(PAGE + "tree")[0]
    x, y, w, h = t.find("canvas", "A canvas")["box"]
    gx, gy = x + w - 60, y + h - 30
    place = lambda t, name: t.find("text", name)["box"][:2] if t.has("text", name) else next(r["box"][:2] for r in t.rows if name in (r["name"], r["value"]))
    one, two = place(t, "The canvas"), place(t, "A card")
    script = PAGE + f"move {gx} {gy}\ndown 1\nmove {gx - 30} {gy + 12}\ntree\nup 1\nmove {two[0] + 70} {two[1] + 50}\ndown 1\nmove {two[0] + 100} {two[1] + 30}\ntree\nup 1\n"
    script += f"click {gx} {gy}\ntype +\ntree\ntype -\ntree\nkey Right\ntree\ntype 0\ntree\n" + "type -\n" * 30 + "tree\n" + "type +\n" * 60 + "tree\nshot\n"
    trees, _ = play(script)
    moved = lambda t, was: tuple(p - q for p, q in zip(place(t, "The canvas"), was))
    assert moved(trees[0], one) == (-30, 12), moved(trees[0], one)
    assert tuple(p - q for p, q in zip(place(trees[1], "A card"), two)) == (0, -8), (place(trees[1], "A card"), two)
    assert moved(trees[1], one) == (-30, 12)
    big = trees[2]
    assert any("125" in (r["name"] or "") or "125" in (r["value"] or "") for r in big.rows) or any("124" in (r["name"] or "") for r in big.rows), [r["name"] for r in big.rows][-8:]
    assert far(moved(trees[3], one), (-30, 12)) <= 1, moved(trees[3], one)
    assert far(moved(trees[4], one), (-30 - 48, 12)) <= 1, moved(trees[4], one)
    assert moved(trees[5], one) == (0, 0)
    return "a canvas"


# --- In a window, by the GPU and by the processor
def psnr(a: list[bytes], b: list[bytes]) -> float:
    n = sum(map(len, a))
    wrong = sum((p - q) ** 2 for r, s in zip(a, b) if r != s for p, q in zip(r, s)) / n
    return 99.0 if wrong == 0 else 10 * math.log10(255 ** 2 / wrong)


def part(rows: list[bytes], box, scale: int) -> list[bytes]:
    x, y, w, h = (round(v * scale / 120) for v in box)
    return [r[3 * x:3 * (x + w)] for r in rows[y:y + h]]


def same() -> str:
    """The five of them at four scales, light and dark, as the GPU and as the processor draw them"""
    worst = {}

    def shown(kind: str, scale: int, dark: int) -> list[list[bytes]]:
        env = {"NPKGUI_TEST_DESK": "1", "NPKGUI_RENDERER": kind, "LP_NUM_THREADS": "2"} | ({"NPKGUI_DRIVER": str(driver())} if kind == "gpu" else {})
        out = []
        with Mock() as w:
            s = start(w, f"{program.prefix}.O2", env)
            w.send(s.fraction, "preferred_scale", scale)
            w.say(f"look {dark} 0 0 1")     # nothing moves, so that both are at the same moment
            over(w, s, 100 + SHADOW, 262 + SHADOW)
            w.until(lambda: w.buffers[s.buffer]["width"] == ((WIDE + 2 * SHADOW) * scale + 60) // 120, what="for that scale")
            edge = SHADOW * scale // 120
            for even in False, True:
                if even:
                    over(w, s, boxes["check box"][0] + 9 + SHADOW, boxes["check box"][1] + boxes["check box"][3] / 2 + SHADOW)
                    over(w, s, 400, 100, click=False)
                # The GPU is there after a while, and has drawn it all when nothing comes any more
                w.until(seconds=3.0 if kind == "gpu" and not even else 0.7)
                out.append(shown_rows(w, s, edge, edge, WIDE * scale // 120, HIGH * scale // 120))
        return out

    t, = play(PAGE + "tree", size=f"{WIDE} {HIGH}")[0]
    boxes = {"a colour picker": t.find("slider", "A colour")["box"], "a ring": t.find("progress bar", "Volume")["box"], "a ring that goes round": t.find("progress bar", "Nobody knows how long")["box"],
             "a line": t.find("meter", "Times of frames")["box"], "placeholders": t.find("status", "Loading")["box"], "check box": t.find("check box", "Evenly bright")["box"]}
    x, y, w, h = t.find("canvas", "A canvas")["box"]
    boxes["a canvas"] = x + 4, y + 180, w - 8, h - 184
    jobs = [(scale, dark) for scale, dark in ((120, 1), (150, 2), (180, 1), (240, 2))]
    with concurrent.futures.ThreadPoolExecutor(2) as pool:
        for scale, dark in jobs:
            gpu, cpu = pool.map(lambda kind: shown(kind, scale, dark), ("gpu", "processor"))
            assert gpu[0] != cpu[0], "the GPU hasn't drawn this"
            for even in 0, 1:
                for name, box in boxes.items():
                    if name == "check box":
                        continue
                    a, b = part(gpu[even], box, scale), part(cpu[even], box, scale)
                    assert len(set(b)) > 2 or name == "placeholders", f"there is no {name}"
                    db = psnr(a, b)
                    worst[name] = min(worst.get(name, 99.0), db)
                    assert db >= 46, f"{name} at {scale}{', the even one' * even}: {db:.1f} dB"
    return "both draw the same, " + ", ".join(f"{k} {v:.0f} dB" for k, v in worst.items())


class Watching(Mock):
    """Looks at each picture of the window in the moment in which it is given away"""
    look = None

    def on_surface(self, s, name, v):
        commits = s.commits
        super().on_surface(s, name, v)
        if self.look and s.commits > commits and s in self.windows:
            self.look(s)


def goes() -> str:
    """The GPU is killed again and again while somebody pulls the hue round. No picture is without the picker, or without its last place"""
    t, = play(PAGE + "tree", size=f"{WIDE} {HIGH}")[0]
    x, y, side, _ = t.find("slider", "A colour")["box"]
    ring, half = side / 2 - 1 - side // 9 / 2, (side / 2 - 1 - side // 9) * math.sqrt(0.5) - 6
    env = {"NPKGUI_TEST_DESK": "1", "NPKGUI_DRIVER": str(driver()), "NPKGUI_RENDERER": "gpu", "LP_NUM_THREADS": "2"}
    hands = os.access("/dev/udmabuf", os.W_OK)
    rng, kills, looked, by_gpu, hues = random.Random(3), 0, 0, 0, [210.0]

    def look(s):
        nonlocal looked, by_gpu
        looked += 1
        by_gpu += bool(w.buffers[s.buffer].get("handed"))
        seen = lambda dx, dy: list(w.pixel(s, int(x + side / 2 + dx) + SHADOW, int(y + side / 2 - dy) + SHADOW)[2::-1])
        marks = 0
        for k in range(24):
            a = math.radians(15 * k + 7)
            marks += far(seen(ring * math.cos(a), ring * math.sin(a)), colour(15 * k + 7, 1, 1, False)[0]) > 14
        assert marks <= 4, f"picture {looked}: {marks} of 24 places of the ring are wrong"      # the cursor covers up to three
        white, black, full = seen(3 - half, half - 3), seen(half - 3, 3 - half), seen(half - 2, half - 2)
        assert min(white) > 230 and max(black) < 25, f"picture {looked}: {white} and {black} in the square"
        # Its hue is one that was asked for lately
        assert any(far(full, colour(h, 1, 1, False)[0]) < 16 for h in hues[-4:]), f"picture {looked}: {full} isn't of {hues[-4:]}"

    with Watching(versions={"zwp_linux_dmabuf_v1": 3} if hands else None) as w:
        s = start(w, f"{program.prefix}.O2", env)
        w.say("look 1 0 0 1")
        over(w, s, 100 + SHADOW, 262 + SHADOW)
        w.until(seconds=0.6)
        p = w.first("wl_pointer")
        stamp = lambda: int(time.monotonic() * 1000) & 0xFFFFFFFF
        place = lambda h: (x + side / 2 + SHADOW + ring * math.cos(math.radians(h)), y + side / 2 + SHADOW - ring * math.sin(math.radians(h)))
        w.look = look
        w.send(p, "enter", w.next(), s.number, *place(210))
        w.send(p, "frame")
        w.send(p, "button", w.next(), stamp(), 0x110, 1)
        w.send(p, "frame")
        w.round()
        hue = 210.0
        end = time.monotonic() + 24
        turn = 0
        while time.monotonic() < end:
            turn += 1
            hue = (hue + rng.uniform(4, 30)) % 360
            hues.append(hue)
            commits = s.commits
            kill = turn % 25 == 24
            children = subprocess.run(["pgrep", "-P", str(w.player.pid)], stdout=subprocess.PIPE, text=True).stdout.split() if kill else []
            first = rng.random() < 0.5
            for when in (True, False):
                if when == first:
                    w.send(p, "motion", stamp(), *place(hue))
                    w.send(p, "frame")
                elif children:
                    time.sleep(rng.uniform(0, 0.004))
                    for c in children:
                        os.kill(int(c), signal.SIGKILL)
                        kills += 1
            w.until(lambda: s.commits > commits, what="for a picture with another hue", seconds=6)
            w.until(seconds=0.02)
        w.until(seconds=0.6)
        # It is where it was left
        hues[:] = hues[-1:]
        look(s)
        w.send(p, "button", w.next(), stamp(), 0x110, 0)
        w.send(p, "frame")
        w.round()
        w.look = None
    assert kills >= 2, f"the GPU was there only {kills} times"
    assert not hands or 0 < by_gpu < looked, f"{by_gpu} of {looked} by the GPU"
    return f"{kills} times without a GPU in the middle of it, none of {looked} pictures was without the picker"


PARTS = [picks, keys, canvas, same, goes]


def main():
    parts = [p for p in PARTS if not sys.argv[1:] or p.__name__ in sys.argv[1:]]
    bad, good = [], []
    if picks in parts:                      # which works in processes of its own, and those begin before any thread does
        parts.remove(picks)
        good.append(picks())
    with concurrent.futures.ThreadPoolExecutor(3) as pool:
        jobs = [(part, pool.submit(part)) for part in parts]
        for part, job in jobs:
            try:
                good.append(job.result())
            except Exception as e:
                traceback.print_exception(e)
                bad.append(part.__name__)
    assert not bad, bad
    print(f"WP-F1I-05 PASS: {'; '.join(good)}")


if __name__ == "__main__":
    main()
