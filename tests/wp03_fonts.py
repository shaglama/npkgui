#!/usr/bin/env python3
"""WP-03, WP-04, WP-25 (AT-GUI-04, AT-GUI-05, AT-GUI-22): which font a text gets.

- Of families made for the test, with faces of any weight, width and slope, each wish gets the one that CSS Fonts 4 says (5.2), as a second program in Python reads it.
- Characters that a font doesn't have come from another one, all of a grapheme from the same: a letter with its marks, a picture with its skin. Those of a script come from a font for it.
- Font files of every kind are taken, and damaged ones are not, or do no harm.
- Without any font file there is still text."""

import io
import os
from pathlib import Path
import random
import struct
import subprocess
import tempfile

import suite
from fontTools.fontBuilder import FontBuilder
from fontTools.ttLib import TTCollection, TTFont
from fontTools.ttLib.tables._g_l_y_f import Glyph

from assets import ASSETS, asset
from suite import ROOT

program = suite.Program(Path(__file__).with_suffix(".npk"))
OURS = {"NPKGUI_DATA_DIR": str(ROOT / "assets")}
WIDTHS = [500, 625, 750, 875, 1000, 1125, 1250, 1500, 2000]
UPRIGHT, ITALIC, OBLIQUE = range(3)
tag = lambda t: int.from_bytes(t.encode(), "big")


def ask(cases: list[tuple], environment: dict = OURS, system: bool = False, level: str = "O2") -> list[tuple]:
    """Each answer: instance, what is made up, [weight, width, slant, optical size], row, the family and the file"""
    with tempfile.NamedTemporaryFile(dir=program.folder) as file:
        for *numbers, data in cases:
            file.write(struct.pack("<7q", len(data), *numbers, *[0] * (6 - len(numbers))) + data)
        file.flush()
        r = subprocess.run([f"{program.prefix}.{level}", str(int(system)), file.name], env=environment, capture_output=True)
    assert r.returncode == 0, (r.returncode, r.stderr[-300:])
    out, at, answers = r.stdout, 0, []
    while at < len(out):
        size, a, b, c, d = struct.unpack_from("<5q", out, at)
        name, _, path = out[at + 40:at + 40 + size].decode().partition("\n")
        answers.append((a, b, [c & 0xFFFF, c >> 16 & 0xFFFF, c >> 32 & 0xFF, c >> 40 & 0xFFFF], d, name, path))
        at += 40 + size
    assert len(answers) == len(cases)
    return answers


def wish(families: str, text: str = "", weight: int = 400, width: int = 1000, slope: int = UPRIGHT, size: int = 16, script: str = "Zyyy") -> tuple:
    return 1, weight, width, slope, size * 64, tag(script), families.encode() + b"\0" + text.encode()


def font(family: str, weight: int = 400, width: int = 1000, slope: int = UPRIGHT, characters: str = "A", mono: bool = False) -> TTFont:
    """A small one whose letters are all empty"""
    names = [".notdef", *(f"u{ord(c):04X}" for c in characters)]
    b = FontBuilder(1000, isTTF=True)
    b.setupGlyphOrder(names)
    b.setupCharacterMap({ord(c): n for c, n in zip(characters, names[1:])})
    b.setupGlyf({n: Glyph() for n in names})
    b.setupHorizontalMetrics({n: (600, 0) for n in names})
    b.setupHorizontalHeader(ascent=800, descent=-200)
    b.setupNameTable({"familyName": family, "styleName": "Regular"})
    b.setupOS2(usWeightClass=weight, usWidthClass=WIDTHS.index(width) + 1, fsSelection=(slope == ITALIC) | (slope == OBLIQUE) << 9, version=4)
    b.setupPost(isFixedPitch=int(mono))
    b.font["head"].macStyle = 2 * (slope == ITALIC)
    return b.font


def saved(f: TTFont, flavor: str | None = None) -> bytes:
    f.flavor, out = flavor, io.BytesIO()
    f.save(out)
    return out.getvalue()


# --- The rules, once more: what is left after each step
def best(faces: list[tuple[int, int, int]], weight: int, width: int, slope: int) -> tuple[int, int, int]:
    widths = sorted({w for _, w, _ in faces})
    order = [w for w in reversed(widths) if w <= width] + [w for w in widths if w > width] if width <= 1000 else [w for w in widths if w >= width] + [w for w in reversed(widths) if w < width]
    faces = [f for f in faces if f[1] == order[0]]
    for s in {UPRIGHT: (UPRIGHT, OBLIQUE, ITALIC), ITALIC: (ITALIC, OBLIQUE, UPRIGHT), OBLIQUE: (OBLIQUE, ITALIC, UPRIGHT)}[slope]:
        if some := [f for f in faces if f[2] == s]:
            break
    weights = sorted(f[0] for f in some)
    below, above = [w for w in reversed(weights) if w < weight], [w for w in weights if w >= weight]
    if 400 <= weight <= 500:
        order = [w for w in above if w <= 500] + below + [w for w in above if w > 500]
    else:
        order = ([w for w in weights if w == weight] + below + above) if weight < 400 else above + below
    return order[0], order_width(some), some[0][2]


def order_width(some: list) -> int:
    return some[0][1]


def match(seed: int) -> int:
    rng = random.Random(seed)
    with tempfile.TemporaryDirectory(dir=program.folder) as folder:
        cases, families = [], {}
        for k in range(4):
            faces = list({(rng.choice([100, 200, 300, 350, 400, 450, 500, 600, 700, 900]), rng.choice(WIDTHS[1:7]), rng.choice([UPRIGHT, UPRIGHT, ITALIC, OBLIQUE])) for _ in range(rng.randint(1, 9))})
            families[f"Family {k}"] = faces
            for i, (weight, width, slope) in enumerate(faces):
                Path(folder, f"{k}-{i}").write_bytes(saved(font(f"Family {k}", weight, width, slope)))
                cases.append((0, str(Path(folder, f"{k}-{i}")).encode()))
        added, wishes = len(cases), []
        for _ in range(60):
            k = rng.randrange(4)
            w = rng.choice([1, 100, 250, 300, 400, 450, 500, 501, 600, 700, 1000]), rng.choice(WIDTHS), rng.randrange(3)
            wishes.append((f"Family {k}", w))
            cases.append(wish(rng.choice([f"family {k}", f'  "FAMILY {k}" , serif', f"Nobody, 'Family {k}'"]), "", *w))
        answers = ask(cases)
    assert all(a[0] == 1 for a in answers[:added])
    first, rows = min(a[3] for a in answers[added:]), [f for family in families.values() for f in family]
    for (family, (weight, width, slope)), (_, made_up, _, row, name, _) in zip(wishes, answers[added:]):
        got, want = rows[row - 3], best(families[family], weight, width, slope)
        assert name == family and got == want, (families[family], (weight, width, slope), got, want)
        assert bool(made_up & 1) == (weight >= 600 and got[0] < 600)
    return len(wishes)


print(f"{sum(suite.spread(match, range(suite.count(60)))):,} wishes get the face that CSS says")


# --- Characters that a font doesn't have
def has(name: str, text: str) -> bool:
    return all(ord(c) in covered(name) for c in text)


def covered(path: str, kept: dict = {}) -> dict:
    if path not in kept:
        f = TTCollection(path, lazy=True).fonts[0] if path.endswith("ttc") else TTFont(path, lazy=True)
        kept[path] = f.getBestCmap() or {}
    return kept[path]


FONTS = {"amiri", "notosanscjk", "notosansdevanagari", "notoserifhebrew", "notosansthai", "notosansbengali", "notosanstamil", "notosanskhmer", "notosansmyanmar", "notosanssyriac", "emoji-colr", "notosansmath", "notoseriftibetan", "notosansmongolian"}
with tempfile.TemporaryDirectory(dir=program.folder) as folder:
    (Path(folder) / "fonts").mkdir()
    for name in FONTS:
        os.symlink(asset(name), Path(folder, "fonts", name))
    system = OURS | {"XDG_DATA_HOME": folder, "XDG_DATA_DIRS": "/nowhere", "XDG_CACHE_HOME": folder, "LANG": "ja_JP.UTF-8"}
    texts = {"Arab": ("السلام", "Amiri"), "Hani": ("漢字", "Noto Sans CJK KR"), "Deva": ("नमस्ते", "Noto Sans Devanagari"), "Hebr": ("שָׁלוֹם", "Noto Serif Hebrew"), "Thai": ("สวัสดี", "Noto Sans Thai"), "Beng": ("নমস্কার", "Noto Sans Bengali"),
             "Taml": ("வணக்கம்", "Noto Sans Tamil"), "Khmr": ("សួស្តី", "Noto Sans Khmer"), "Mymr": ("မင်္ဂလာပါ", "Noto Sans Myanmar"), "Syrc": ("ܫܠܡܐ", "Noto Sans Syriac"), "Tibt": ("བཀྲ་ཤིས", "Noto Serif Tibetan"), "Mong": ("ᠮᠣᠩᠭᠣᠯ", "Noto Sans Mongolian"),
             "Latn": ("Ångström", "Inter"), "Cyrl": ("Привет", "Inter"), "Grek": ("Γειά", "Inter"), "Zyyy": ("∰", "Noto Sans Math")}
    cases, wants = [], []
    for script, (text, family) in texts.items():
        for c in text:
            if c.isalpha():                                                 # a mark alone may come from anywhere
                cases.append(wish("Inter", c, script=script))
                wants.append(family)
    # Whole graphemes: one font for a letter and its marks, the first that has both (U+0331 isn't in Inter), or the letter at least; pictures in colours by themselves or when asked for
    more = {"e\u0301": "Inter", "\u0915\u094D\u0937": "Noto Sans Devanagari", "q\u0331": "Noto Sans Math", "x\u0F72": "Noto Serif Tibetan", "x\uA9B3": "Inter", "\U0001F600": "Noto Color Emoji", "\u2764\uFE0F": "Noto Color Emoji", "\U0001F44D\U0001F3FD": "Noto Color Emoji",
            "\U0001F469\u200D\U0001F52C": "Noto Color Emoji", "\U0001F1E9\U0001F1EA": "Noto Color Emoji", "1\uFE0F\u20E3": "Noto Color Emoji", "1": "Inter", "\u2665\uFE0E": "Inter", "\u2194\uFE0F": "Noto Color Emoji", "\u2194": "Inter"}
    for t, family in more.items():
        cases.append(wish("Inter, sans-serif", t))
        wants.append(family)
    cases += [wish("Inter", "\uE123"), wish("Inter", "\U0010FFFD"), wish("Inter", "\uE123")]
    for level in "O2", "O0":
        answers = ask(cases, system, system=True, level=level)
        for case, want, (n, _, _, _, name, path) in zip(cases, wants, answers):
            text = case[-1].split(b"\0")[1].decode()
            assert name == want and n >= 0, (text, [f"{ord(c):04X}" for c in text], name, want)
        assert [a[0] for a in answers[-3:]] == [-1, -1, -1]
    # Of fonts that help, the style is the nearest one; of a list, the first that has it
    [(_, made_up, axes, _, name, _), (_, _, thin, _, _, _), (*_, first, _), (*_, mono, _)] = ask([wish("Inter", "\u0905", 700, script="Deva"), wish("Inter", "\u0905", 300, script="Deva"), wish("Nobody, monospace", "a"), wish("monospace", "\u0905", script="Deva")], system, system=True)
    assert name == "Noto Sans Devanagari" and axes[:2] == [700, 1000] and thin[0] == 300 and made_up == 0 and first == "JetBrains Mono" and mono == "Noto Sans Devanagari", (axes, thin, first, mono)
    [(_, bold, *_, name, _)] = ask([wish("Inter", "\u0627", 700, slope=ITALIC, script="Arab")], system, system=True)
    assert name == "Amiri" and bold == 3
print(f"{len(wants)} graphemes of 16 scripts, and pictures, come from a font for them as a whole")

# --- Kinds of files, and what is wrong with them
inter = ROOT / "assets/fonts/Inter.ttf"
plain = font("Plain", characters="ABC\u00e9")
collection = TTCollection()
collection.fonts = [font("One"), font("Two", 700)]
out = io.BytesIO()
collection.save(out)
kinds = {"ttf": saved(plain), "woff": saved(plain, "woff"), "ttc": out.getvalue(), "otf": (asset("sourcesans3") / "SourceSans3-Regular.otf").read_bytes()}
web = suite.ROOT.parent / "npktext-shape/tests/data/woff2"
with tempfile.TemporaryDirectory(dir=program.folder) as folder:
    paths = {}
    for kind, b in kinds.items():
        paths[kind] = Path(folder, f"font.{kind}")
        paths[kind].write_bytes(b)
    answers = ask([*((0, str(p).encode()) for p in paths.values()), wish("Plain", "A"), wish("Two", "A"), wish("Source Sans 3", "A"), (0, b"/there/is/no/font"), (0, str(ROOT / "README.md").encode()), wish("Plain", "A")])
    assert [a[0] for a in answers[:4]] == [1, 1, 2, 1] and [a[4] for a in answers[4:7]] == ["Plain", "Two", "Source Sans 3"] and answers[7][0] == answers[8][0] == 0, answers
    # A number that was given stays what it was
    assert answers[9][0] == answers[4][0]

    def spoil(seed: int) -> int:
        rng, cases = random.Random(seed), []
        for k in range(25):
            b = bytearray(rng.choice([*kinds.values()]))
            if rng.random() < 0.3:
                del b[rng.randrange(len(b)):]
            for _ in range(rng.randint(0, 8)):
                at = rng.randrange(min(len(b), rng.choice([64, 400, 1 << 20]))) if b else 0
                b[at:at + 4] = rng.choice([b"\xff\xff\xff\xff", b"\0\0\0\0", rng.randbytes(4), rng.randbytes(1)])
            Path(folder, f"{seed}-{k}").write_bytes(b)
            cases += [(0, str(Path(folder, f"{seed}-{k}")).encode()), *(wish(f, c) for f in ("Plain", "One", "Source Sans 3") for c in ("A", "\u00e9", ""))]
        answers = ask(cases)
        assert all(a[0] >= 0 for a in answers)
        return sum(a[0] > 0 for a in answers[::10])

    good = suite.spread(spoil, range(suite.count(60)))
print(f"files of four kinds are taken, and of {25 * len(good):,} spoiled ones {sum(good)}, which do no harm")

# --- Nothing at all
for environment in {}, {"HOME": "/nowhere", "XDG_DATA_DIRS": "/nowhere"}:
    answers = ask([wish("Inter", chr(c)) for c in (*range(0x20, 0x7F), *range(0xA0, 0x100), 0x2026, 0x2192)] + [wish("monospace"), wish("", "x", 700)], environment)
    assert all(a[4] == "npkgui Embedded" and a[0] >= 0 for a in answers) and answers[-1][1] == 1, [(i, a) for i, a in enumerate(answers) if a[4] != "npkgui Embedded"][:5]
subprocess.run(["python3", "-B", ROOT / "tools/gen_embedded_font.py", "--check"], check=True)
assert all((ROOT / f"assets/fonts/{p.stem}-OFL.txt").is_file() for p in (ROOT / "assets/fonts").glob("*.ttf"))
# What a program costs that only wants to begin: the kept index of this machine, and a label
print("WP-03 PASS: without a single font file there are Latin letters all the same")
