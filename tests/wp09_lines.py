#!/usr/bin/env python3
"""WP-08, WP-09, WP-10, WP-26 (AT-GUI-08, AT-GUI-09, AT-GUI-23): paragraphs next to the model in layout_model.py, which shapes every line anew with HarfBuzz: where lines end, which glyphs are on them, and where each stands."""

import random
import struct
from pathlib import Path

import suite

import layout_model as model
from assets import asset
from suite import ROOT

program = suite.Program(Path(__file__).with_name("layout_player.npk"))
FILES = {"Inter": ROOT / "assets/fonts/Inter.ttf", "JetBrains Mono": ROOT / "assets/fonts/JetBrainsMono.ttf"}
for name, folder in {"Amiri": "amiri", "Noto Serif Hebrew": "notoserifhebrew", "Noto Sans Devanagari": "notosansdevanagari", "Noto Sans CJK KR": "notosanscjk", "Noto Sans Thai": "notosansthai", "Noto Nastaliq Urdu": "notonastaliqurdu",
                     "Source Sans 3": "sourcesans3"}.items():
    FILES[name] = next(p for p in asset(folder).iterdir() if p.suffix in (".ttf", ".otf"))
FONTS = model.Fonts(FILES)
BROUGHT = "".join(f"A\t{path}\n" for name, path in FILES.items() if name not in ("Inter", "JetBrains Mono"))
Q6 = 64


def case(p: model.Paragraph, tell: int = 1, scale: int = 120, fonts: bool = False, height: int = 0, factor: int = 0, boxes: list = (), tokens: list = (), code: bool = False) -> tuple:
    byte = [0]
    for c in p.text:
        byte.append(byte[-1] + len(c.encode()))
    head = BROUGHT if fonts else ""
    for s in p.styles:
        head += f"F\t{', '.join(s.families)}\nS\t{round(s.size * Q6)}\t{s.weight}\t{s.slope}\t{round(s.letter * Q6)}\t{round(s.word * Q6)}\t{s.language}\t{s.features}\n"
    head += "".join(f"P\t{byte[at]}\t{style}\n" for at, style in p.spans)
    head += "".join(f"B\t{round(w * Q6)}\t{round(u * Q6)}\t{round(d * Q6)}\n" for w, u, d in boxes) + "".join(f"T\t{byte[a]}\t{byte[b]}\t{kind}\n" for a, b, kind in tokens)
    flags = code << 48 | p.direction | p.align << 8 | p.wrap << 16 | p.overflow << 24 | p.most_lines << 32 | p.tab << 40
    return round(p.width * Q6), flags, round(p.indent * Q6), height, factor, scale | tell << 32, head.encode() + b"\0" + p.text.encode()


def read(data: bytes) -> dict:
    """What the program tells"""
    out = dict(lines=[], names=[], carets=[], boxes=[], hits=[], tricks=[])
    for row in data.decode().splitlines():
        what, _, rest = row.partition(" ")
        if what == "N":
            out["names"].append(rest)
            continue
        n = [int(v) for v in rest.split()]
        if what == "P":
            out["whole"] = n
        elif what == "L":
            keys = "start stop shown x width top height baseline top_px height_px baseline_px hidden_from hidden_to rtl hard gaps gap_more".split()
            out["lines"].append(dict(zip(keys, n)) | {"runs": []})
        elif what == "R":
            out["lines"][-1]["runs"].append(dict(zip("kind start stop level font x width style own".split(), n)) | {"glyphs": []})
        elif what == "G":
            out["lines"][-1]["runs"][-1]["glyphs"].append(n)
        elif what == "C":
            out["carets"].append(n + [[]])
        elif what == "M":
            out["carets"][-1][-1].append(n)
        elif what == "X":
            out["boxes"].append(n)
        elif what == "T":
            out["tricks"].append(n)
        elif what == "H":
            out["hits"].append(n)
    return out


def ask(paragraphs: list[model.Paragraph], both: bool = False, **how) -> list[dict]:
    answers = program.batch([], [case(p, fonts=i == 0, **how) for i, p in enumerate(paragraphs)], both=both)
    return [read(data) for *_, data in answers]


WORDS = {
    "latin": "office fjord AVATAR Wave To. Table, naïve café “quoted” (see below) 3.14 x² don't re-read affluent".split(),
    "arabic": "السلام عليكم ورحمة الله وبركاته كتاب، مدرسة ١٢٣ لا إله".split(), "hebrew": "שלום עולם ספר (טוב) ילדים בית־ספר 42".split(),
    "hindi": "नमस्ते दुनिया क्षत्रिय हिन्दी किताब र्कि श्री ज्ञान।".split(), "cjk": "漢字仮名 交じり文、 日本語の テキスト。 「引用」です 한국어 문장".split(), "thai": "ภาษาไทย สวัสดี ครับ".split(), "urdu": "یہ اردو ہے نستعلیق خط میں".split(),
}


def some_text(rng: random.Random, n: int, kinds: list[str]) -> str:
    out = []
    for _ in range(n):
        kind = rng.choice(kinds)
        out += [rng.choice(WORDS[kind]) for _ in range(rng.randint(1, 4))]
    gaps = [" "] * 12 + ["  ", "\n", "-", "", "\t", " "]
    return "".join(w + rng.choice(gaps) for w in out)


def styles(rng: random.Random) -> list[model.Style]:
    chain = ("Inter", "Amiri", "Noto Serif Hebrew", "Noto Sans Devanagari", "Noto Sans CJK KR", "Noto Sans Thai")
    other = ("Source Sans 3", "Noto Nastaliq Urdu", "Noto Serif Hebrew", "Noto Sans Devanagari", "Noto Sans CJK KR", "Noto Sans Thai")
    return [model.Style(rng.choice([chain, other, ("JetBrains Mono", *chain[1:])]), rng.choice([12, 13.5, 16, 21, 40]), rng.choice([400, 400, 700, 250]), 0, rng.choice([0, 0, 0, 1.5, -0.5]), rng.choice([0, 0, 3]),
                        rng.choice(["", "", "ur", "ja"]), rng.choice(["", "", "tnum", "liga 0", "kern 0, ss01"])) for _ in range(rng.randint(1, 3))]


def paragraph(rng: random.Random) -> model.Paragraph:
    kinds = rng.choice([["latin"], ["latin"], ["arabic"], ["latin", "arabic", "hebrew"], ["hindi", "latin"], ["cjk", "latin"], ["thai"], ["urdu", "latin"], list(WORDS)])
    text, own = some_text(rng, rng.randint(1, 6), kinds), styles(rng)
    spans = [(0, 0)] + sorted((rng.randrange(1, len(text)), rng.randrange(len(own))) for _ in range(rng.choice([0, 0, 1, 3])) if len(text) > 1)
    # Styles begin where graphemes do
    starts = [i for i, g in enumerate(model.cuts(text)[0]) if g and i < len(text)]
    spans = sorted({max(s for s in starts if s <= at): style for at, style in spans}.items())
    return model.Paragraph(text, rng.choice([rng.uniform(5, 60), rng.uniform(60, 400), rng.uniform(60, 400), 10000]), own, spans, rng.choice([model.AUTO, model.AUTO, model.LTR, model.RTL]), wrap=rng.choice([model.WORDS] * 4 + [model.ANYWHERE, model.NONE]),
                           tab=rng.choice([2, 4, 8]), indent=rng.choice([0, 0, 12]))


def compare(seed: int) -> tuple[int, int, int]:
    rng = random.Random(seed)
    paragraphs = [paragraph(rng) for _ in range(12)]
    lines = near = glyphs = 0
    for p, got in zip(paragraphs, ask(paragraphs, both=True)):
        m = model.Model(FONTS, p)
        want = m.lines()
        if m.near:
            near += 1
            continue
        byte = [0]
        for c in p.text:
            byte.append(byte[-1] + len(c.encode()))
        say = lambda *what: (seed, p, *what)
        ends = [(byte[l.start], byte[l.stop], byte[l.shown]) for l in want]
        assert [(l["start"], l["stop"], l["shown"]) for l in got["lines"]] == ends, say("lines end elsewhere", [(l["start"], l["stop"], l["shown"]) for l in got["lines"]], ends)
        for l, w in zip(got["lines"], want):
            assert bool(l["rtl"]) == w.rtl and abs(l["width"] / Q6 - w.width) < 0.05, say("width", l["width"] / Q6, w.width, w.rtl)
            mine = [(got["names"][r["font"]], g[0], g[1], (r["x"] + g[2]) / 65536, g[3] / 65536) for r in l["runs"] for g in r["glyphs"]]
            theirs = [(g.font, g.glyph, byte[g.cluster], g.x, g.y) for g in w.glyphs]
            assert [g[:3] for g in mine] == [g[:3] for g in theirs], say("glyphs", (w.start, w.stop), mine, theirs)
            # Where a space at the end of a line stands nobody sees
            away = [(a, b) for a, b, g in zip(mine, theirs, w.glyphs) if (abs(a[3] - b[3]) > 0.03 or abs(a[4] - b[4]) > 0.03) and not m.is_space(g.cluster)]
            assert not away, say("places", (w.start, w.stop), away[:3])
            glyphs += len(mine)
        lines += len(want)
    return lines, near, glyphs


if __name__ == "__main__":
    found = suite.spread(compare, range(suite.count(150)))
    print(f"{12 * len(found):,} paragraphs with {sum(f[0] for f in found):,} lines and {sum(f[2] for f in found):,} glyphs are where the model has them; {sum(f[1] for f in found)} were too near to say")
