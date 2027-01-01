#!/usr/bin/env python3
"""WP-F1I-06, WP-F1I-07, WP-F1I-08 (AT-F1I-08 to AT-F1I-11) -- SVG drawings in windows: damaged and hostile files do no harm, text and pictures in them are where they belong, the icons are the same on GPU and processor and as sharp as they
can be at every scale, a part of a diagram is found where it is drawn, and a change of the theme parses, outlines and shapes nothing again."""

import base64
import concurrent.futures
import gzip
import math
import random
import re
import statistics
import struct
import subprocess
import sys
import time
import traceback
import zlib

import suite
from compilers import compiler
from tk26_windows import driver

program = suite.Program(suite.ROOT / "tests/vectors_player.npk")
LOAD, PIXELS, PART, ICONS, PACK = range(5)
HEAD = "<svg xmlns='http://www.w3.org/2000/svg' xmlns:xlink='http://www.w3.org/1999/xlink' "


def play(cases: list[tuple], gpu: str = "-", both: bool = False) -> list[tuple]:
    return program.batch(["play", gpu], cases, both=both)


def plan() -> bytes:
    """The diagram of the gallery"""
    return re.search(r'func:plan_of_library.*?pass "(.*?)";', (suite.ROOT / "src/app/gallery.npk").read_text(), re.S)[1].encode()


def png(width: int, height: int, colour: bytes) -> bytes:
    part = lambda kind, data: struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data))
    return b"\x89PNG\r\n\x1a\n" + part(b"IHDR", struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0)) + part(b"IDAT", zlib.compress(b"".join(b"\0" + colour * min(width, 64) for _ in range(min(height, 64))))) + part(b"IEND", b"")


def data_uri(kind: str, data: bytes) -> str:
    return f"data:{kind};base64,{base64.b64encode(data).decode()}"


# --- Files that are damaged, or that mean harm
def good_ones() -> list[bytes]:
    red = data_uri("image/png", png(2, 2, b"\xff\0\0"))
    inner = data_uri("image/svg+xml", (HEAD + "viewBox='0 0 4 4'><circle cx='2' cy='2' r='2' fill='lime'/></svg>").encode())
    words = HEAD + ("viewBox='0 0 200 100' font-family='Inter, sans-serif'><text x='10' y='40' font-size='30' letter-spacing='2' word-spacing='5' font-weight='700' font-style='italic'>Ab <tspan dy='4' fill='red' font-family='monospace'>cd"
                    "</tspan> \u05d0\u05d1 \u4e2d \U0001f600</text><path id='w' d='M0 80Q50 40 100 80T200 80' fill='none' stroke='var(--accent)'/></svg>")
    pictures = HEAD + f"viewBox='0 0 100 100'><image width='50' height='50' xlink:href='{red}'/><image x='50' width='50' height='50' href='{inner}'/><image y='50' width='50' height='50' href='/etc/passwd'/></svg>"
    return [plan(), words.encode(), pictures.encode(), gzip.compress(plan(), mtime=0), gzip.compress(words.encode(), mtime=0)]


def hostile_ones() -> list[bytes]:
    svg = lambda body, more="viewBox='0 0 100 100'": (HEAD + more + ">" + body + "</svg>").encode()
    return [
        gzip.compress(HEAD.encode() + b"viewBox='0 0 9 9'>" + b" " * 60_000_000 + b"</svg>", mtime=0), gzip.compress(plan(), mtime=0)[:-9], b"\x1f\x8b\x08" + bytes(40), b"", b"<", b"<svg/>",
        b"<!DOCTYPE svg [<!ENTITY a 'aaaaaaaaaa'><!ENTITY b '&a;&a;&a;&a;&a;&a;&a;&a;'>]>" + svg("<text y='9'>&b;</text>"), b"<!DOCTYPE svg [<!ENTITY x SYSTEM 'file:///etc/passwd'>]>" + svg("<text y='9'>&x;</text>"),
        svg("<g>" * 100_000 + "</g>" * 100_000), svg("<use id='a' href='#a'/>"), svg("<defs>" + "".join(f"<g id='g{i}'>" + f"<use href='#g{i + 1}'/>" * 10 + "</g>" for i in range(12)) + "<g id='g12'><path d='M0 0h9v9z'/></g></defs><use href='#g0'/>"),
        svg("<text y='50' font-size='1e9'>Wide</text>"), svg("<text y='50' font-size='1e-9' letter-spacing='1e9'>Thin</text>"), svg("<text y='50' font-size='2147483000' letter-spacing='-2147483000'>Both</text>"),
        svg("".join(f"<text y='9' font-size='{9 + i / 64}' font-family='f{i}'>m</text>" for i in range(4000))), svg("<text y='50'>" + "\u0e01\u0301" * 40_000 + "</text>"), svg("<text y='50' font-family='" + "x" * 300_000 + ", serif'>m</text>"),
        svg("".join(f"<path d='M{i % 100} 0v100' stroke='var(--v{i})'/>" for i in range(500))), svg(f"<image width='9' height='9' href='{data_uri('image/png', png(60_000, 60_000, bytes(3)))}'/>" * 20),
        svg(f"<image width='9' height='9' href='{data_uri('image/png', png(2, 2, bytes(3))[:50])}'/>"), svg("<image width='9' height='9' href='data:image/png;base64,####'/>"),
        svg("", "viewBox='0 0 1e-30 1e30' width='1e30' height='1e-30'"), svg("<rect width='9' height='9'/>", "width='1000000' height='1' viewBox='0 0 1000000 1'"), svg("<path stroke='red' stroke-dasharray='.000001' d='M0 0H100'/>")]


def damaged(rng: random.Random, good: bytes) -> bytes:
    b = bytearray(good)
    if rng.random() < 0.4:                  # only other numbers: these are drawn, whatever they say
        for _ in range(rng.randrange(1, 9)):
            at = rng.choice([i for i, c in enumerate(b) if 48 <= c < 58])
            b[at:at + 1] = rng.choice((b"%d" % rng.randrange(10), b"-7", b"9e9", b"1e-9", b"00000000000000000000099999999999", b".", b"12345.678901234567890"))
        return bytes(b)
    for _ in range(rng.choice((1, 1, 2, 5, 20))):
        if not b:
            break
        at, how = rng.randrange(len(b)), rng.randrange(6)
        if how == 0:
            b[at] = rng.randrange(256)
        elif how == 1:
            del b[at:at + rng.randrange(1, 30)]
        elif how == 2:
            b[at:at] = b[(k := rng.randrange(len(b))):k + rng.randrange(1, 60)]
        elif how == 3:
            b[at:at + 1] = rng.choice((b"-", b"9" * 20, b"e9", b"'", b"<", b">", b"&#x10ffff;", b"url(#tip)", b"NaN", b"\xff\xfe", b"1e-9"))
        elif how == 4:
            del b[at:len(b) if rng.random() < 0.3 else at + 1]
        else:
            b[at] ^= 1 << rng.randrange(8)
    return bytes(b)


def spoil(seed: int) -> tuple[int, int, float]:
    """Each is loaded, drawn and forgotten, all by one program that goes on living"""
    rng = random.Random(seed)
    files = [damaged(rng, rng.choice(good_ones())) for _ in range(suite.count(300))]
    answers = play([(LOAD, rng.choice((1, 40, 200)), rng.choice((1, 50, 160)), rng.choice((120, 150, 240)), rng.randrange(2), 0, f) for f in files] + [(LOAD, 50, 50, 120, 0, 0, plan())])
    assert answers[-1][0] == 1, "after all of that a good one isn't drawn"
    return len(files), sum(a[0] for a in answers[:-1]), max(a[3] for a in answers) / 1e9


def files(pool) -> str:
    bad = hostile_ones()
    jobs = [pool.submit(play, [(LOAD, 60, 60, 120, 0, 0, f) for f in bad[k::3]]) for k in range(3)] + [pool.submit(play, [(PIXELS, 60, 60, 120, 0, 0, f) for f in good_ones()], both=True)]
    done = [pool.submit(spoil, seed) for seed in range(4)]
    worst, answers = [], {}
    for k, j in enumerate(jobs[:3]):
        for i, a in enumerate(j.result()):
            answers[3 * i + k] = a
            worst.append(a[3] / 1e9)
    assert all(a[0] == 1 for a in jobs[3].result()), "one of the good files isn't read"
    # Nothing comes of a bomb, a file that is cut off, no XML, and entities; and no file is opened
    assert not any(answers[i][0] for i in range(5)) and not answers[6][0] and not answers[7][0] and not answers[8][0], answers
    done = [j.result() for j in done]
    worst.append(max(d[2] for d in done))
    assert max(worst) < 8, worst            # seconds, on a machine that has other things to do as well
    return f"of {sum(d[0] for d in done)} damaged files {sum(d[1] for d in done)} are still drawings, and the slowest of these and of {len(bad)} hostile ones took {max(worst):.1f} s"


# --- What is in a drawing
def ink(px: bytes, width: int, height: int, back: bytes) -> tuple[int, int, int, int, int]:
    """The box of all pixels that aren't the background, and how many they are"""
    xs, ys, n = [], [], 0
    for y in range(height):
        row = px[4 * width * y:4 * width * (y + 1)]
        found = [x for x in range(width) if abs(row[4 * x] - back[0]) + abs(row[4 * x + 1] - back[1]) + abs(row[4 * x + 2] - back[2]) > 90]
        if found:
            xs += found[0], found[-1]
            ys.append(y)
            n += len(found)
    return (min(xs), ys[0], max(xs) + 1, ys[-1] + 1, n) if ys else (0, 0, 0, 0, 0)


def content(pool) -> str:
    """Text has its anchor, its spaces, its family and its weight, in either direction, and begins where the one before ends; pictures in the file are there, and those elsewhere aren't"""
    text = lambda more, words="Hamburg", x=200: (HEAD + f"viewBox='0 0 400 80' font-family='Inter' font-size='40' fill='#fff'><text y='50' x='{x}' {more}>{words}</text></svg>").encode()
    red = data_uri("image/png", png(2, 2, b"\xff\0\0"))
    lime = data_uri("image/svg+xml", (HEAD + "viewBox='0 0 4 4'><rect width='4' height='4' fill='lime'/></svg>").encode())
    cases = [text(""), text("text-anchor='middle'"), text("text-anchor='end'"), text("direction='rtl'"), text("letter-spacing='5'"), text("font-weight='800'"), text("font-family='monospace'", "iiii"), text("font-family='monospace'", "MMMM"),
             text("", "Ham<tspan>burg</tspan>"), text("", "Ham burg"), text("", "Ham <tspan>burg</tspan>"), text("word-spacing='20'", "Ham burg"), text("font-style='italic'"), text("font-size='20'"), text("", "", 0),
             (HEAD + f"viewBox='0 0 400 80'><image x='40' width='40' height='40' href='{red}'/><image x='120' width='40' height='40' href='{lime}'/><image x='200' width='40' height='40' href='file:///etc/hostname'/></svg>").encode(),
             (HEAD + "viewBox='0 0 400 80'><rect x='0' width='80' height='80' fill='var(--accent)'/><rect x='80' width='80' height='80' fill='var(--nobody, #123456)'/><rect x='160' width='80' height='80' fill='currentColor'/><rect x='240' width='80' height='80' fill='var(--code-string)'/></svg>").encode()]
    dark = play([(PIXELS, 400, 80, 120, 0, 0, c) for c in cases], both=True)
    light = play([(PIXELS, 400, 80, 120, 1, 0, cases[-1])])[0][4]
    assert all(a[0] == 1 and len(a[4]) == 400 * 80 * 4 for a in dark)
    assert dark[0][1:3] == (100 * 64, 100 * 64) or dark[0][1] / dark[0][2] == 5, dark[0][1:3]
    back = dark[14][4][:4]
    box = [ink(a[4], 400, 80, back) for a in dark[:15]]
    plain, middle, end, rtl, spaced, bold, thin, wide, two, gap, gap_two, far, slanted, small, none = box
    long = plain[2] - plain[0]
    near = lambda a, b, by=2: abs(a - b) <= by
    assert 200 <= plain[0] <= 206 and 130 < long < 200 and plain[1] > 15 and 50 < plain[3] < 64, plain
    assert near(middle[0] + middle[2], 400, 5) and 194 <= end[2] <= 200 and end == rtl, (middle, end, rtl)
    assert near(spaced[2] - spaced[0], long + 30) and bold[4] > 1.3 * plain[4], (spaced, plain, bold)
    assert near(wide[2] - wide[0], thin[2] - thin[0], 16) and wide[4] > 1.5 * thin[4], (thin, wide)
    assert near(two[2], plain[2]) and near(gap[2], gap_two[2]) and gap[2] > plain[2] + 6 and near(far[2], gap[2] + 20), (two, plain, gap, gap_two, far)
    assert near(small[2] - small[0], long / 2, 6) and slanted != plain and none[4] == 0, (small, slanted, none)
    at = lambda px, x, y: tuple(px[4 * (400 * y + x):][:3][::-1])
    pictures, colours = dark[15][4], dark[16][4]
    assert at(pictures, 60, 20) == (255, 0, 0) and at(pictures, 140, 20) == (0, 255, 0) and at(pictures, 220, 20) == tuple(back[2::-1]), [at(pictures, x, 20) for x in (60, 140, 220)]
    theme = (suite.ROOT / "src/ui/theme.npk").read_text()
    for px, name in (colours, "dark_theme"), (light, "light_theme"):
        body = re.search(rf"func:{name}.*?\n}};", theme, re.S)[0]
        rgb = lambda v: (v >> 16 & 255, v >> 8 & 255, v & 255)
        named = lambda n: rgb(int(re.search(rf"\b{n}: raw rgb\((\d+)u32\)", body)[1]))
        code = [int(v) for v in re.findall(r"raw rgb\((\d+)u32\)", re.search(r"code: \[(.*?)\]", body)[1])]
        assert [at(px, x, 40) for x in (40, 120, 200, 280)] == [named("accent"), (0x12, 0x34, 0x56), named("text"), rgb(code[3])], name
    return f"{len(cases)} drawings with text, pictures and colours of both themes"


# --- The icons
def grey(px: bytes, width: int) -> list[bytes]:
    return [px[4 * width * y + 1:4 * width * (y + 1):4] for y in range(len(px) // (4 * width))]


def psnr(a: list[bytes], b: list[bytes]) -> float:
    wrong = sum((p - q) ** 2 for r, s in zip(a, b) if r != s for p, q in zip(r, s)) / sum(map(len, a))
    return 99.0 if wrong == 0 else 10 * math.log10(255 ** 2 / wrong)


def icons_at(scale: int, light: int) -> tuple[float, float]:
    """All icons, as the GPU and the processor draw them; and how near they are to what they would be if each pixel were cut into sixteen: nothing is blurred, and nothing is beside its place"""
    wide, high = 424, 200
    (by_hand, large), (by_gpu,) = play([(ICONS, wide, high, scale, light, 0, b""), (ICONS, wide, high, 4 * scale, light, 0, b"")]), play([(ICONS, wide, high, scale, light, 1, b"")], gpu=str(driver()))
    assert by_hand[0] == large[0] == 1 and by_gpu[0] == 1, "the GPU hasn't drawn this"
    w, h = wide * scale // 120, high * scale // 120
    one, fine, other = grey(by_hand[4], w), grey(large[4], 4 * w), grey(by_gpu[4], w)
    assert len(one) == len(other) == h and len(fine) == 4 * h and len(set(b"".join(one))) > 50
    small = [bytes((sum(t) + 8) >> 4 for t in zip(*[fine[4 * y + j][i::4] for j in range(4) for i in range(4)])) for y in range(h)]
    # Each cell has something in it, and its edge has nothing
    for k in range(76):
        x, y, d = (8 + k % 13 * 32) * scale // 120, (8 + k // 13 * 32) * scale // 120, 24 * scale // 120
        assert len({b for r in one[y:y + d] for b in r[x:x + d]}) > 1, f"icon {k} at {scale}"
        assert len({b for r in one[y - 1:y + d + 1] for b in (r[x - 1], r[x + d])}) == 1, f"icon {k} at {scale} leaves its place"
    return psnr(one, other), psnr(one, small)


def icons(pool) -> str:
    found = [j.result() for j in [pool.submit(icons_at, *c) for c in ((120, 0), (150, 1), (180, 0), (240, 1))]]
    gpu, sharp = (min(f[k] for f in found) for k in (0, 1))
    assert gpu >= 40 and sharp >= 40, found
    return f"76 icons at four scales: GPU and processor {gpu:.0f} dB from each other, and {sharp:.0f} dB from sixteen times as many pixels"


def packs(pool) -> str:
    """One that npksvgc makes is taken as a whole, a damaged one not at all"""
    out = program.folder / "icons.pack"
    out.unlink(missing_ok=True)
    subprocess.run([compiler("npksvgc"), *sorted((suite.ROOT / "assets/icons").glob("*.svg")), "-o", out, "--max-render-extent", "512"], check=True)
    whole, rng = out.read_bytes(), random.Random(5)
    broken = []
    for i in range(60):
        b = bytearray(whole)
        b[rng.randrange(len(b)) if i % 2 else rng.randrange(64)] ^= 1 << rng.randrange(8)
        broken.append(bytes(b) if i % 5 else whole[:rng.randrange(len(whole)) & ~3])
    good, again, *rest = play([(PACK, 0, 0, 120, 0, 0, f) for f in [whole, whole, *broken]])
    assert good[:2] == (76, 76) and again[:2] == (76, 76), (good, again)
    assert all(a[0] == 0 for a in rest), [a[0] for a in rest]
    return f"a pack of 76 icons is there after {min(good[3], again[3]) / 1e6:.1f} ms"


# --- Diagrams
def hits(pool) -> str:
    """Which part is under the pointer, at every size and scale"""
    svg = plan()
    boxes = {m[1]: tuple(map(int, m.group(2, 3, 4, 5))) for m in re.finditer(r"<g id='(\w+)'><rect x='(\d+)' y='(\d+)' width='(\d+)' height='(\d+)'", svg.decode())}
    assert len(boxes) == 6
    other = (HEAD + "viewBox='0 0 100 100'><defs><clipPath id='c'><path d='M0 0h50v100H0z'/></clipPath></defs><circle id='under' cx='50' cy='50' r='40'/><g id='ring' fill='none' stroke='red' stroke-width='6'><circle cx='50' cy='50' r='20'/></g>"
             "<rect id='cut' clip-path='url(#c)' x='30' y='80' width='40' height='20'/><path d='M0 0h9v9H0z'/></svg>").encode()

    def in_other(x, y):
        """What is there, and how far it is to the next edge"""
        r, edges = math.hypot(x - 50, y - 50), []
        cut = min(x - 30, 50 - x, y - 80, 100 - y)
        edges += abs(cut), abs(r - 23), abs(r - 17), abs(r - 40)
        return ("cut" if cut > 0 else "ring" if 17 < r < 23 else "under" if r < 40 else ""), min(edges)

    rng, cases, want = random.Random(8), [], []
    while len(cases) < suite.count(2400):
        scale, flip = rng.choice((120, 150, 180, 240, 300)), rng.random() < 0.4
        if flip:
            w = h = rng.randrange(60, 400)
            k, x, y = w / 100, rng.uniform(0, 100), rng.uniform(0, 100)
            name, edge = in_other(x, y)
        else:
            w = rng.randrange(200, 900)
            k = w / 660
            h = round(214 * k)
            k = min(k, h / 214)             # the drawing keeps its sides, and lies in the middle
            x, y = rng.uniform(0, 660), rng.uniform(0, 214)
            name, edge = "", 99
            for n, (bx, by, bw, bh) in boxes.items():
                d = min(x - bx, bx + bw - x, y - by, by + bh - y)
                name, edge = (n, min(edge, d)) if d > 0 else (name, min(edge, -d))
                if d > 0 and max(abs(x - bx - bw / 2) - bw / 2, abs(y - by - bh / 2) - bh / 2) > -8 and min(x - bx, bx + bw - x) < 8 and min(y - by, by + bh - y) < 8:
                    edge = 0                # a round corner
        if edge * k < 1.5:                  # what lies on an edge depends on how the box goes to whole pixels
            continue
        left, top = (0, 0) if flip else ((w - 660 * k) / 2, (h - 214 * k) / 2)
        cases.append((PART, w, h, scale, int((left + x * k) * 64), int((top + y * k) * 64), other if flip else svg))
        want.append(name)
    answers = [a for j in [pool.submit(play, cases[k::4]) for k in range(4)] for a in j.result()]
    wanted = [w for k in range(4) for w in want[k::4]]
    wrong = [(c[1:6], w, a[4]) for c, w, a in zip([c for k in range(4) for c in cases[k::4]], wanted, answers) if a[4].decode() != w]
    # The lines between the boxes belong to none of them
    assert not wrong, (len(wrong), wrong[:5])
    return f"{len(cases)} places of two diagrams"


def themes() -> str:
    """Another theme for a window with all icons, a diagram and text: nothing is parsed, outlined or shaped for it"""
    file = program.folder / "plan.svg"
    file.write_bytes(plan())
    best = []
    for _ in range(3):
        rows = [tuple(map(int, l.split())) for l in program.run("themes", file).decode().splitlines()]
        assert len(rows) == 200 and all(shaped == 0 for _, shaped, _ in rows) and len({n for *_, n in rows}) == 1, rows[:3]
        best.append(statistics.median(r[0] for r in rows) / 1e6)
        if best[-1] < 0.3:
            break
        time.sleep(1)
    assert min(best) < 0.3, best
    return f"with another theme there is another scene after {min(best):.2f} ms"


PARTS = [files, content, icons, packs, hits]


def main():
    wanted = sys.argv[1:]
    bad, good = [], []
    with concurrent.futures.ThreadPoolExecutor(6) as pool, concurrent.futures.ThreadPoolExecutor(6) as parts:
        for part, job in [(p, parts.submit(p, pool)) for p in PARTS if not wanted or p.__name__ in wanted]:
            try:
                good.append(job.result())
            except Exception as e:
                traceback.print_exception(e)
                bad.append(part.__name__)
    if not wanted or "themes" in wanted:    # alone, for it is measured
        good.append(themes())
    assert not bad, bad
    print(f"WP-F1I-08 PASS: {'; '.join(good)}")


if __name__ == "__main__":
    main()
