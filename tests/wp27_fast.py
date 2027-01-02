#!/usr/bin/env python3
"""WP-27 (AT-GUI-24): nobody can tell whether plain text went the short way, or came out of the cache. Every line of this repository's sources and plans is laid out both ways, with two fonts, several styles and widths: the same
lines, glyphs and places. And what that saves."""

import random

import suite

import layout_model as model
from suite import ROOT
from wp09_lines import case, program, read

TEXTS = [line for path in [*sorted((ROOT / "src").rglob("*.npk")), *sorted((ROOT / "research").glob("*.md")), *sorted((ROOT / "tests").glob("*.py"))] if path.stat().st_size < 120_000 for line in path.read_text().splitlines() if line.strip()]


def with_way(c: tuple, way: int) -> tuple:
    return *c[:-1], f"W\t{way}\n".encode() + c[-1]


def both_ways(seed: int) -> int:
    rng, cases = random.Random(seed), []
    for _ in range(150):
        k = rng.randrange(len(TEXTS) - 3)
        text = "\n".join(TEXTS[k:k + rng.choice([1, 1, 1, 3])])[:600] + rng.choice(["", "", "\n", "\r\nmore", "\t"])
        style = lambda: model.Style((rng.choice(["Inter", "JetBrains Mono"]),), rng.choice([11, 13, 16]), rng.choice([400, 700]), 0, rng.choice([0, 0, 0, 1]), 0, "", rng.choice(["", "", "tnum", "calt 0"]))
        own = [style() for _ in range(rng.randint(1, 3))]
        spans = {0: 0} | {rng.randrange(len(text)): rng.randrange(len(own)) for _ in range(rng.choice([0, 2, 5]))}
        spans = {at: s for at, s in spans.items() if text[at - 1:at + 1] != "\r\n"}
        c = case(model.Paragraph(text, rng.choice([10000, rng.uniform(40, 700)]), own, sorted(spans.items()), rng.choice([model.AUTO, model.LTR]), tab=rng.choice([4, 8])), tell=1)
        cases += [with_way(c, 1), with_way(c, 0), with_way(c, 0)]
    answers = [data for *_, data in program.batch([], cases, both=seed % 8 == 0)]
    # One way may have opened a font for an empty part that no glyph is from: names are only compared as far as both have them
    strip = lambda data: b"\n".join(line for line in data.split(b"\n") if line[:2] not in (b"P ", b"N ")) + b"%d %d %d" % tuple(read(data)["whole"][:3])
    for i in range(0, len(answers), 3):
        assert all(len(set(names)) == 1 for names in zip(*(read(a)["names"] for a in answers[i:i + 3]))), cases[i]
        assert strip(answers[i]) == strip(answers[i + 1]) == strip(answers[i + 2]), (cases[i], read(answers[i]), read(answers[i + 1]))
    return len(answers) // 3


if __name__ == "__main__":
    n = sum(suite.spread(both_ways, range(suite.count(60))))
    source = [t for t in TEXTS if t.isascii()][:3000]
    took = {}
    for family in "JetBrains Mono", "Inter":
        cases = [case(model.Paragraph(t, 10000, [model.Style((family,), 13)]), tell=8) for t in source]
        for name, each in ("the long way", [with_way(c, 1) for c in cases]), ("the short way", [with_way(c, 0) for c in cases]), ("again", cases + cases):
            # Of each line the shortest time of five runs: other programs on the same machine disturb some lines of every run
            runs = [[a[0] + a[1] for a in program.batch([], each)[-len(source):]] for _ in range(5)]
            took[family, name] = sum(map(min, zip(*runs))) / len(source) / 1000
        # It pays off: what was there before costs a small part
        assert took[family, "again"] < 0.5 * took[family, "the long way"], took
    print(f"WP-27 PASS: {n:,} texts are laid out the same on every way; a line of source code takes " + ", ".join(f"{t:.0f} µs {name} ({family})" for (family, name), t in took.items()))
