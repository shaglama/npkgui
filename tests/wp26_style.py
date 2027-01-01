#!/usr/bin/env python3
"""WP-26 (AT-GUI-23): how lines stand in their box. Alignment in both directions, spaces that fill a line, text that is left out for an ellipsis, lines of the same height on whole pixels at every scale, boxes in the text, source code,
and what is empty."""

import math
import random

import suite
from fontTools.ttLib import TTFont

import layout_model as model
import wp09_lines as paragraphs
from wp09_lines import FILES, FONTS, Q6, ask, case, program, read

INTER = model.Style(("Inter", "Amiri", "Noto Serif Hebrew", "Noto Sans Devanagari", "Noto Sans CJK KR", "Noto Sans Thai"))
bytes_of = lambda text: [len(text[:i].encode()) for i in range(len(text) + 1)]
seen_glyphs = lambda l: [(r, g) for r in l["runs"] if r["kind"] == 0 for g in r["glyphs"]]


def aligned(seed: int) -> int:
    rng = random.Random(seed)
    some = [paragraphs.paragraph(rng) for _ in range(8)]
    for p in some:
        p.wrap, p.width = rng.choice([model.WORDS, model.WORDS, model.NONE]), rng.uniform(60, 400)
    plain = ask(some)
    for align in model.START, model.END, model.LEFT, model.RIGHT, model.CENTER, model.JUSTIFY:
        for p in some:
            p.align = align
        for p, before, got in zip(some, plain, ask(some)):
            for k, (l, q) in enumerate(zip(got["lines"], before["lines"], strict=True)):
                assert (l["start"], l["stop"], l["top_px"]) == (q["start"], q["stop"], q["top_px"])
                first = k == 0 or before["lines"][k - 1]["hard"]
                indent = 0 if first else p.indent
                room = p.width - indent
                free, rtl = room - q["width"] / Q6, bool(l["rtl"])
                full = align == model.JUSTIFY and l["gaps"]
                if full:
                    assert not l["hard"] and free > 0 and abs(l["width"] / Q6 - room) < 0.05 and l["gap_more"] > 0, (p, k)
                    # Spaces share what is left: a byte for each, and none at the end
                    text = p.text.encode()[l["start"]:l["shown"]].decode()
                    assert l["gaps"] == text.count(" ") + text.count("\xa0")
                    share = l["gap_more"] / 65536 / l["gaps"]
                    was = {(g[1], r["start"], i): r["x"] / 65536 + g[2] / 65536 for r in q["runs"] for i, g in enumerate(r["glyphs"])}
                    for r in l["runs"]:
                        for i, g in enumerate(r["glyphs"]):
                            if r["start"] < l["shown"]:
                                away = (r["x"] + g[2]) / 65536 - was[g[1], r["start"], i]
                                n = away / share
                                assert abs(n - round(n)) < 0.02 and 0 <= round(n) <= l["gaps"], (p, k, n)
                    free = 0
                else:
                    assert l["width"] == q["width"]
                want = {model.START: free if rtl else 0, model.END: 0 if rtl else free, model.LEFT: 0, model.RIGHT: free, model.CENTER: free / 2, model.JUSTIFY: free if rtl else 0}[align] if free > 0 else free if rtl else 0
                assert abs(l["x"] / Q6 - want - (0 if rtl else indent)) < 0.05, (p, align, k, l["x"] / Q6, want, free, rtl)
    return sum(len(g["lines"]) for g in plain)


def cut(seed: int) -> int:
    """Text that is left out: as little as can be, never a part of a grapheme, and the ellipsis where it belongs"""
    rng = random.Random(seed)
    some, n = [], 0
    for _ in range(10):
        p = paragraphs.paragraph(rng)
        p.text = p.text.replace("\t", " ")
        p.overflow, p.width = rng.choice([model.AT_END, model.AT_END, model.AT_START, model.IN_MIDDLE]), rng.uniform(30, 300)
        p.wrap = model.NONE if p.overflow != model.AT_END else rng.choice([model.NONE, model.WORDS])
        p.most_lines = rng.choice([1, 2, 3]) if p.wrap == model.WORDS else 0
        some.append(p)
    for p, got in zip(some, ask(some, both=True)):
        m = model.Model(FONTS, p)
        byte = bytes_of(p.text)
        for k, l in enumerate(got["lines"]):
            a, b = l["hidden_from"], l["hidden_to"]
            if a == b:
                continue
            n += 1
            say = (p, k, (a, b), l["width"] / Q6)
            i, j, s, e = (byte.index(v) for v in (a, b, l["start"], l["shown"]))
            assert i in m.starts and j in m.starts and s <= i < j <= e, say
            dots = [r for r in l["runs"] if r["start"] == r["stop"] == a]
            assert len(dots) == 1 and len(dots[0]["glyphs"]) in (1, 3), say
            sign = dots[0]["width"] / 65536
            indent = 0 if k == 0 or got["lines"][k - 1]["hard"] else p.indent
            room = p.width - indent
            # It fits, unless there is no room for the ellipsis alone; and one grapheme more wouldn't
            assert l["width"] / Q6 <= max(room, sign) + 0.1, say
            shown = [(r, g) for r in l["runs"] for g in r["glyphs"] if r is not dots[0]]
            assert all(s <= byte.index(g[1]) < i or j <= byte.index(g[1]) < e for _, g in shown), say
            levels = {item["level"] for item in m.items if item["start"] < e and item["stop"] > s}
            middle = p.overflow == model.IN_MIDDLE and len(levels) == 1
            rtl = bool(l["rtl"])
            where = l["runs"].index(dots[0])
            if p.overflow == model.AT_START:
                assert i == s and where == (len(l["runs"]) - 1 if rtl else 0), say
            elif middle:
                assert s <= i and j <= e, say
            else:
                assert j == e and where == (0 if rtl else len(l["runs"]) - 1), say
            if p.overflow == model.AT_END and j > i:
                more = next(q for q in m.starts if q > i)
                while more < e and m.is_space(more - 1):
                    more = next(q for q in m.starts if q > more)
                wide = sum(w for *_, w in m.widths(s, more))
                # The ellipsis looks as the text in front of it, so behind other text it would have another size
                assert wide + sign > room - 0.2 or m.style(more - 1) != m.style(max(i - 1, s)), (say, wide, sign)
    return n


# --- Heights
def metrics(family: str) -> tuple[float, float, float]:
    f = TTFont(FILES[family], lazy=True)
    h, o, em = f["hhea"], f["OS/2"], f["head"].unitsPerEm
    up, down, gap = (o.sTypoAscender, -o.sTypoDescender, o.sTypoLineGap) if o.fsSelection & 128 else (h.ascent, -h.descent, h.lineGap)
    return up / em, down / em, gap / em


def px(v: float) -> int:
    return math.floor(v + 0.5)


def heights() -> None:
    for scale in 120, 150, 180, 210, 240, 97:
        for size in 12, 13.5, 16, 21:
            texts = ["one\ntwo\nthree", "a漢\nb", "x\nनमस्ते\nz", ""]
            some = [model.Paragraph(t, 400, [model.Style(INTER.families, size)]) for t in texts]
            for p, got in zip(some, ask(some, scale=scale)):
                top = 0
                for line, l in zip(p.text.split("\n"), got["lines"], strict=True):
                    fonts = {"Inter"} | {next(f for f in INTER.families if all(ord(c) in FONTS.characters(f) for c in ch)) for ch in line}
                    parts = [metrics(f) for f in fonts]
                    above, below = (max(each) for each in zip(*((px(u * size * scale / 120) + px(g * size * scale / 120) // 2, px(d * size * scale / 120) + px(g * size * scale / 120) - px(g * size * scale / 120) // 2) for u, d, g in parts)))
                    assert (l["top_px"], l["height_px"], l["baseline_px"]) == (top, above + below, top + above), (p.text, size, scale, l, top, above, below)
                    assert abs(l["baseline"] * scale / 120 / Q6 - l["baseline_px"]) < 0.01 * scale / 120 and abs(l["top"] * scale / 120 / Q6 - top) < 0.02
                    top += above + below
            # A height that is given: every line has it, whatever font steps in, and all stand on whole pixels
            for how in dict(height=20 * Q6), dict(factor=98304):
                got = read(program.batch([], [case(model.Paragraph("one 漢字\nनमस्ते\nthree", 400, [model.Style(INTER.families, size)]), scale=scale, fonts=True, **how)])[0][-1])
                want = px((20 if "height" in how else size * 1.5) * scale / 120)
                assert {l["height_px"] for l in got["lines"]} == {want} and len({l["baseline_px"] - l["top_px"] for l in got["lines"]}) == 1, (size, scale, got["lines"])


def told(p: model.Paragraph, **how) -> dict:
    return read(program.batch([], [case(p, fonts=True, **how)], both=True)[0][-1])


def boxes_and_code() -> None:
    # --- Things in the text that aren't text
    p = model.Paragraph("ab\uFFFCcd \uFFFC", 400, [INTER])
    got = told(p, boxes=[(50, 30, 10), (20, 5, 0)], tell=3)
    [l] = got["lines"]
    runs = [(r["kind"], r["width"] / 65536) for r in l["runs"]]
    assert [k for k, _ in runs] == [0, 2, 0, 2] and runs[1][1] == 50 and runs[3][1] == 20 and l["height_px"] == 40 and l["baseline_px"] == 30, l
    plain = told(model.Paragraph("abcd ", 400, [INTER]))["lines"][0]["width"]
    assert abs(l["width"] - plain - 70 * Q6) < 80 * Q6 and {c[0]: c[3] for c in got["carets"] if not c[1]}[5] - {c[0]: c[3] for c in got["carets"] if not c[1]}[2] == 50 * Q6
    # One that doesn't fit goes to the next line, and lies on the side where its direction puts it
    got = told(model.Paragraph("שלום \uFFFC עולם", 75, [INTER]), boxes=[(40, 10, 10)])
    assert [[r["kind"] for r in l["runs"]] for l in got["lines"]][1][-1] == 2 and len(got["lines"]) >= 2 and all(l["rtl"] for l in got["lines"])

    # --- Source code: what a comment says about directions ends with it
    text = 'x = "שלום" + "עולם"; /*\u202E } \u2066if (admin)\u2069 */ f()'
    at = text.index
    tokens = [(0, 1, 1), (4, 10, 3), (13, 19, 3), (at("/*"), at("*/") + 2, 4), (len(text) - 3, len(text) - 2, 1)]
    order = lambda got: [c for _, c in sorted(((r["x"] + g[2]), text.encode()[:g[1]].decode().count("") - 1) for r in got["lines"][0]["runs"] for g in r["glyphs"] if r["kind"] == 0)]
    code, prose = told(model.Paragraph(text, 4000, [INTER]), code=True, tokens=tokens), told(model.Paragraph(text, 4000, [INTER]))
    place = {c: i for i, c in enumerate(order(code))}
    words = [(0, 1), (2, 3), (4, 10), (11, 12), (13, 19), (19, 20), (at("/*"), at("*/") + 2), (len(text) - 3, len(text))]
    middle = [sum(place.get(i, 0) for i in range(a, b)) / sum(i in place for i in range(a, b)) for a, b in words]
    assert middle == sorted(middle), middle
    there = {c: i for i, c in enumerate(order(prose))}
    assert there[at("ש")] > there[at("+")] > there[at("ע")], "prose is turned"
    # And the marks that could deceive somebody are told
    kinds = {text.encode().decode()[len(text.encode()[:b].decode())]: flag for b, _, flag in code["tricks"]}
    assert "\u202E" in kinds and len(code["tricks"]) >= 1 and not told(model.Paragraph("x = 1; // fine", 400, [INTER]), code=True)["tricks"], code["tricks"]

    # --- Nothing, and next to nothing
    for text, lines in ("", 1), ("\n", 2), ("a\n", 2), ("\n\n", 3), (" ", 1), ("\r\nb", 2), ("a\u2028b", 2):
        for direction in model.AUTO, model.RTL:
            got = told(model.Paragraph(text, 100, [INTER], direction=direction), tell=7)
            assert len(got["lines"]) == lines and all(l["height_px"] > 0 for l in got["lines"]) and got["whole"][1] == sum(l["height"] for l in got["lines"]), (text, got["lines"])
            assert {c[0] for c in got["carets"]} >= {0, len(text.encode())}
    got = told(model.Paragraph("one two three four five six", 60, [INTER], most_lines=2))
    assert len(got["lines"]) == 2 and got["whole"][2] == 1 and got["lines"][1]["hidden_from"] == got["lines"][1]["hidden_to"]


def natural(seed: int) -> int:
    """The narrowest and the widest that a paragraph says it can use"""
    rng = random.Random(seed)
    some = [paragraphs.paragraph(rng) for _ in range(10)]
    for p in some:
        p.wrap, p.indent = model.WORDS, 0
    first = ask(some)
    for which in 3, 4:
        for p, got in zip(some, first):
            p.width = (got["whole"][which] + 1) / Q6
        for p, got in zip(some, ask(some)):
            m = model.Model(FONTS, p)
            byte = bytes_of(p.text)
            hard = {byte[i] for i, must in enumerate(m.must) if must} | {byte[-1]}
            ends = {l["stop"] for l in got["lines"]}
            if which == 4:
                assert ends == hard, (p, ends, hard)
            else:
                assert all(m.may[byte.index(e)] for e in ends), (p, ends)
    return len(some)


def resize() -> None:
    """A long text at fifty widths: nearly nothing goes through the shaper again"""
    rng = random.Random(1)
    words = [w for name in ("latin", "latin", "latin", "hebrew", "arabic", "hindi", "cjk") for w in paragraphs.WORDS[name]]
    text = " ".join(rng.choice(words) for _ in range(10000))
    p = model.Paragraph(text, 200, [INTER])
    first, all_widths, again, lines, _ = program.batch([], [case(p, tell=16, fonts=True)])[0]
    size = len(text.encode())
    assert again < 0.05 * 50 * size, (again, size)
    print(f"10,000 words are shaped in {first / 1e6:.0f} ms, and laid out at fifty widths, {lines:,} lines, in {all_widths / 50e6:.1f} ms each; {again / (50 * size):.2%} of the text is shaped again")


if __name__ == "__main__":
    print(f"{sum(suite.spread(aligned, range(suite.count(60)))):,} lines are aligned in six ways")
    print(f"{sum(suite.spread(cut, range(suite.count(60)))):,} lines leave out as much as they have to, and say so")
    heights()
    print("lines stand on whole pixels at six scales")
    boxes_and_code()
    print(f"{sum(suite.spread(natural, range(suite.count(40))))} paragraphs are as narrow and as wide as they say")
    resize()
    print("WP-26 PASS")
