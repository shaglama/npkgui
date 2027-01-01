#!/usr/bin/env python3
"""WP-05, WP-23, WP-29 (AT-GUI-05, AT-GUI-19, AT-GUI-26): paragraphs in pictures. Only lines that are seen make commands, every line stands on a whole pixel at every scale, what is behind text comes before it; and twelve pictures are
what they were, to the last bit, at -O0 and -O2. `python3 tests/wp29_paint.py --record` writes their sums anew, into tests/golden.json, and the pictures into the folder that is named behind it."""

import hashlib
import io
import json
from pathlib import Path
import struct
import sys

import suite
import numpy as np
from PIL import Image

import layout_model as model
import wp09_lines as lines
from assets import asset
from suite import ROOT

program = suite.Program(Path(__file__).with_name("paint_player.npk"))
GOLDEN = Path(__file__).with_name("golden.json")
BLACK, WHITE, PAPER = 0xFF1C1B1F, 0xFFFFFFFF, 0xFFFAFAFA
EMOJI = {"Noto Color Emoji": asset("emoji-colr") / "Noto-COLRv1.ttf"}


def style(families: str, size: float, color: int = BLACK, weight: int = 400, slope: int = 0, letter: float = 0, word: float = 0, language: str = "", features: str = "", back: int = 0, under: int = 0, under_color: int = 0, strike: bool = False) -> str:
    return f"F\t{families}\nS\t{round(size * 64)}\t{weight}\t{slope}\t{round(letter * 64)}\t{round(word * 64)}\t{language}\t{features}\t{color}\t{back}\t{under}\t{under_color}\t{int(strike)}\n"


def case(text: str, styles: list[str], width: float, height: float, *, spans: list = ((0, 0),), room: float | None = None, at: tuple = (16, 16), paper: int = PAPER, chosen: tuple = (0, 0), chosen_back: int = 0xFFB3D7FF, chosen_color: int = 0,
         stripes: bool = False, scale: int = 120, dump: bool = False, between: tuple = (0, 0), fonts: str = "", tokens: list = (), direction: int = 0, align: int = 0, wrap: int = 0, overflow: int = 0, most: int = 0, tab: int = 8, code: bool = False,
         line_height: float = 0) -> tuple:
    byte = [len(text[:i].encode()) for i in range(len(text) + 1)]
    head = fonts + "".join(styles) + "".join(f"P\t{byte[a]}\t{s}\n" for a, s in spans) + "".join(f"T\t{byte[a]}\t{byte[b]}\t{k}\n" for a, b, k in tokens)
    head += "G\t" + "\t".join(map(str, [int(dump), width, height, round(at[0] * 64), round(at[1] * 64), paper, byte[chosen[0]], byte[chosen[1]], chosen_back, chosen_color, int(stripes), *(round(v * 64) for v in between)])) + "\n"
    flags = direction | align << 8 | wrap << 16 | overflow << 24 | most << 32 | tab << 40 | code << 48
    return round(((width - 2 * at[0]) if room is None else room) * 64), flags, 0, round(line_height * 64), 0, scale, head.encode() + b"\0" + text.encode()


SANS = "Inter, Amiri, Noto Serif Hebrew, Noto Sans Devanagari, Noto Sans CJK KR, Noto Sans Thai, Noto Color Emoji"
CODE = 'func:main = int32() {\n\tstring:s = "שלום";\t// says hello\n\t/* \u202E } \u2066if (is_admin)\u2069 \u2066 begin admins only */\n\texit (s.len =>! int32);\n};'


def tokens_of(code: str) -> list[tuple[int, int, int]]:
    out, at = [], 0
    for part, kind in ("שלום", 3), (" says hello", 4), (" \u202E } \u2066if (is_admin)\u2069 \u2066 begin admins only ", 4):
        at = code.index(part, at)
        out.append((at, at + len(part), kind))
    return out


def scenes() -> dict[str, tuple]:
    brought = lines.BROUGHT + f"A\t{EMOJI['Noto Color Emoji']}\n"
    words = "Typography is the art of arranging type so that written language is legible, readable and appealing when it is displayed. "
    spans = lambda text, *parts: [(0, 0)] + [v for part, s in parts for v in ((text.index(part), s), (text.index(part) + len(part), 0))]
    mixed = "The title is مفتاح معايير الويب in Arabic, and ספר הג׳ונגל in Hebrew."
    rich = "Plain, bold, slanted, underlined, wrong, struck, marked and linked text on one line."
    return {
        "latin": case("Inter at many weights\nThin Light Regular Medium Bold Black\nAVATAR To Ta office fjord 1/2 → ≠", [style(SANS, 32, weight=700), *(style(SANS, 22, weight=w) for w in (100, 300, 400, 500, 700, 900))], 520, 150,
                      spans=[(0, 0), *((22 + "Thin Light Regular Medium Bold Black".index(w), i + 1) for i, w in enumerate("Thin Light Regular Medium Bold Black".split())), (59, 3)], fonts=brought),
        "nastaliq": case("یہ اردو ہے نستعلیق خط میں لکھی ہوئی، بہت خوب صورت", [style("Noto Nastaliq Urdu", 30, language="ur")], 420, 190),
        "hebrew": case("בְּרֵאשִׁית בָּרָא אֱלֹהִים אֵת הַשָּׁמַיִם וְאֵת הָאָרֶץ", [style("Noto Serif Hebrew", 30)], 420, 120),
        "devanagari": case("सभी मनुष्यों को गौरव और अधिकारों के मामले में जन्मजात स्वतन्त्रता और समानता प्राप्त है।", [style("Noto Sans Devanagari", 24, language="hi")], 460, 130),
        "cjk": case("すべての人間は、生れながらにして自由であり、かつ、尊厳と権利とについて平等である。「理性と良心」", [style(SANS, 22, language="ja")], 360, 150),
        "emoji": case("Faces 😀😎🥳 hands 👍🏽👋🏿 family 👩‍👩‍👧 flags 🇩🇪🇯🇵 keys 1️⃣ ❤️ text ☺︎ ♥", [style(SANS, 28)], 460, 120),
        "chosen": case(mixed, [style(SANS, 24)], 420, 110, chosen=(4, 38), chosen_color=0xFF0B57D0),
        "trojan": case(CODE, [style("JetBrains Mono, Noto Serif Hebrew", 16)], 640, 130, code=True, tokens=tokens_of(CODE), tab=4),
        "justified": case("\tTabs\tand\tplaces\n" + words, [style(SANS, 16)], 360, 120, align=5, overflow=1, most=5),
        "stripes": case(words, [style(SANS, 13)], 360, 80, stripes=True),
        "dark": case(rich, [style(SANS, 17, 0xFFE6E1E5), style(SANS, 17, 0xFFE6E1E5, weight=700), style(SANS, 17, 0xFFE6E1E5, slope=1), style(SANS, 17, 0xFFE6E1E5, under=1), style(SANS, 17, 0xFFE6E1E5, under=5, under_color=0xFFFF5449),
                            style(SANS, 17, 0xFFE6E1E5, strike=True), style(SANS, 17, 0xFF1C1B1F, back=0xFFFFD54F), style(SANS, 17, 0xFF8AB4F8, under=3)], 400, 80, paper=0xFF1C1B1F,
                     spans=sorted(spans(rich, ("bold", 1), ("slanted", 2), ("underlined", 3), ("wrong", 4), ("struck", 5), ("marked", 6), ("linked", 7)))),
        "unknown": case("No font: \uE123 \U0010ABCD \u0E01 and back", [style("Inter", 32)], 480, 80, scale=180),
    }


def pictures(both: bool = False) -> dict[str, tuple[bytes, np.ndarray]]:
    all_of = scenes()
    return {name: (data, np.asarray(Image.open(io.BytesIO(data)).convert("RGB")).astype(int)) for name, (*_, data) in zip(all_of, program.batch([], list(all_of.values()), both=both))}


if sys.argv[1:2] == ["--record"]:
    found = pictures(both=True)
    for name, (data, _) in found.items():
        Path(sys.argv[2], f"{name}.png").write_bytes(data)
    GOLDEN.write_text(json.dumps({name: hashlib.sha256(p.astype(np.uint8).tobytes()).hexdigest() for name, (_, p) in found.items()}, indent=1) + "\n")
    sys.exit()


def commands(data: bytes) -> list[dict]:
    """What a scene has, in the order in which it is drawn"""
    out = []
    for row in data.decode().splitlines():
        what, *n = row.split(" ")
        if what == "K":
            out.append(dict(zip("kind x0 y0 x1 y1 color font size stripes bold count bx0 by0 bx1 by1".split(), map(int, n))) | {"glyphs": []})
        else:
            out[-1]["glyphs"].append(tuple(map(int, n)))
    return out


QUAD, GLYPHS, SHAPE = 0, 2, 3
told = lambda *cases: [(a, commands(data)) for *a, data in program.batch([], list(cases))]

# --- A long text: only what is seen makes commands
many = "\n".join(f"line {k}" for k in range(20000))
[((count, all_lines, height, fault), some)] = told(case(many, [style("Inter", 13)], 400, 800, dump=True, at=(0, -100000), between=(100000, 100800)))
assert fault == 0 and all_lines == 20000 and 50 <= len(some) <= 53 and all(c["kind"] == GLYPHS for c in some), (fault, all_lines, len(some))

# --- Lines on whole pixels, whatever the scale; stripes only when they are asked for; what is behind comes first
text, parts = "One two three\nfour five six\nseven", [style(SANS, 15, under=1), style(SANS, 15, back=0xFFFFD54F), style(SANS, 15, color=0xFF0B57D0, strike=True)]
for scale in 120, 150, 180, 210, 240:
    for stripes in False, True:
        [(answer, some)] = told(case(text, parts, 300, 120, spans=[(0, 0), (4, 1), (8, 2)], dump=True, scale=scale, stripes=stripes, chosen=(2, 20), at=(10, 7)))
        runs = [c for c in some if c["kind"] == GLYPHS]
        assert answer[3] == 0 and all(y % 64 == 0 for c in runs for _, _, y in c["glyphs"]) and all(c["stripes"] == stripes for c in runs)
        first = next(i for i, c in enumerate(some) if c["kind"] == GLYPHS)
        behind, lines_ = [c for c in some[:first] if c["kind"] == QUAD], [c for c in some[first:] if c["kind"] == QUAD]
        assert len(behind) == 3 and all(c["y1"] - c["y0"] >= 15 * scale / 120 for c in behind) and len(lines_) == 4 and all(1 <= c["y1"] - c["y0"] <= 3 * scale / 120 for c in lines_), (scale, behind, lines_)
        # The line under the text is below its baseline, and the one through it above
        base = runs[0]["glyphs"][0][2] // 64
        assert lines_[0]["y0"] > base > lines_[1]["y1"] and lines_[0]["y0"] - base < 4 * scale / 120, (scale, base, lines_[:2])
        assert {c["color"] for c in runs} == {0xFF1C1B1F, 0xFF0B57D0}

# --- A box with the number of a character that no font has
[(_, some)] = told(case("\uE123", [style("Inter", 100)], 200, 200, dump=True))
assert [c["kind"] for c in some] == [SHAPE]
[data] = [data for *_, data in program.batch([], [case("\uE123\uABCD", [style("Inter", 320)], 480, 400, at=(0, 0), room=480)])]
ink = np.asarray(Image.open(io.BytesIO(data)).convert("L")).astype(int) < 128
FONT = {"0": "111101101101111", "1": "010110010010111", "2": "111001111100111", "3": "111001111001111", "4": "101101111001001", "5": "111100111001111", "6": "111100111101111", "7": "111001001001001", "8": "111101111101111", "9": "111101111001111",
        "A": "010101111101101", "B": "110101110101110", "C": "011100100100011", "D": "110101101101110", "E": "111100110100111", "F": "111100110100100"}
for k, number in enumerate(("E123", "ABCD")):
    box = ink[:, 208 * k:208 * (k + 1)]
    ys, xs = np.nonzero(box)
    top, left, unit = ys.min(), xs.min(), 320 / 1024
    read = ""
    for i in range(4):
        cells = "".join(str(int(box[int(top + (100 + 380 * (i // 2) + 60 * (c // 3) + 30) * unit), int(left + (78 + 230 * (i % 2) + 60 * (c % 3) + 30) * unit)])) for c in range(15))
        read += next((d for d, bits in FONT.items() if bits == cells), "?")
    assert read == number, (read, number)

# --- The pictures
want, found = json.loads(GOLDEN.read_text()), pictures(both=True)
wrong = [name for name, (_, p) in found.items() if hashlib.sha256(p.astype(np.uint8).tobytes()).hexdigest() != want[name]]
assert set(found) == set(want) and not wrong, f"other pictures than before: {wrong}"
print(f"WP-29 PASS: of 20,000 lines only those that are seen are drawn, all stand on whole pixels, and {len(found)} pictures are what they were")
