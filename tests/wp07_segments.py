#!/usr/bin/env python3
"""WP-06, WP-07, WP-28 (AT-GUI-06, AT-GUI-07, AT-GUI-25): where text can be cut, next to the official tests of Unicode 18.0.0 for graphemes, words and lines, and next to the rules written down once more, in Python and by
looking from every place in both directions, for a hundred thousand random texts."""

import random
import subprocess
import sys
from pathlib import Path

import suite
from assets import asset
from suite import ROOT

from unicode_rules import GRAPHEMES, RECORDS, RULES, WORDS, W, places

GRAPHEME, LINE, MUST, WORD, LETTERS = 1, 2, 4, 8, 16
AUXILIARY = asset("ucd") / "auxiliary"
subprocess.run([sys.executable, "-B", ROOT / "tools/gen_text_tables.py", "--check"], check=True)
program = suite.Program(Path(__file__).with_suffix(".npk"))


def marks(texts: list[str]) -> list[list[int]]:
    """For each text what is true in front of each character, and at the end"""
    answers = program.batch([], [(t.encode(),) for t in texts], both=True)
    out = []
    for t, (*_, data) in zip(texts, answers, strict=True):
        at, each = 0, []
        for c in t:
            each.append(data[at])
            n = len(c.encode())
            assert not any(data[at + 1:at + n]), "a mark inside of a character"
            at += n
        out.append([*each, data[at]])
        assert len(data) == at + 1
    return out


# --- The official tests
for name, bit in ("GraphemeBreakTest", GRAPHEME), ("WordBreakTest", WORD), ("LineBreakTest", LINE):
    cases = []
    for line in (AUXILIARY / f"{name}.txt").read_text().splitlines():
        if cells := line.partition("#")[0].split():
            cases.append(("".join(chr(int(c, 16)) for c in cells[1::2]), [c == "÷" for c in cells[0::2]]))
    wrong = [(t, want, got) for (t, want), got in zip(cases, marks([t for t, _ in cases])) if [bool(m & bit) for m in got] != want]
    print(f"{name}: {len(cases) - len(wrong)} of {len(cases)}")
    for t, want, got in wrong[:5]:
        print([f"{ord(c):04X}" for c in t], want, [bool(m & bit) for m in got])
    assert not wrong

kinds = {}
for c, v in enumerate(RECORDS):
    if not 0xD800 <= c < 0xE000:
        kinds.setdefault(v, []).append(c)
kinds = list(kinds.items())
UNDIVIDED = 1 << 21


def compare(seed: int) -> int:
    rng, texts = random.Random(seed), []
    for _ in range(40):
        few = rng.sample(kinds, rng.randint(2, 7))
        texts.append("".join(chr(rng.choice(rng.choice(few)[1])) for _ in range(rng.randint(1, 24))))
    for t, got in zip(texts, marks(texts)):
        show = [f"{ord(c):04X}" for c in t]
        assert [bool(m & GRAPHEME) for m in got] == places("grapheme", GRAPHEMES, t), ("graphemes", show)
        want = places("word", WORDS, t)
        of = lambda c: W[RECORDS[ord(c)] >> 7 & 31]
        for i in range(1, len(t)):
            k = i - 1
            while k > 0 and of(t[k]) in ("Extend", "Format", "ZWJ") and of(t[k - 1]) not in ("CR", "LF", "Newline"):
                k -= 1
            near = t[k], t[i]
            if want[i] and all(RECORDS[ord(c)] & UNDIVIDED for c in near):
                want[i] = False
        assert [bool(m & WORD) for m in got] == want, ("words", show, want, got)
        want = places("line", RULES, t)
        assert [bool(m & LINE) for m in got][1:] == want[1:], ("lines", show, want, [bool(m & LINE) for m in got])
    return len(texts)


print(f"graphemes, words and lines of {sum(suite.spread(compare, range(suite.count(2500)))):,} random texts are where the rules say, read once more from the other side")


# --- One character after another, damaged bytes, and going by words
def others(seed: int) -> int:
    rng, texts, spoiled = random.Random(seed), [], []
    for _ in range(50):
        few = rng.sample(kinds, rng.randint(2, 7))
        texts.append("".join(chr(rng.choice(rng.choice(few)[1])) for _ in range(rng.randint(1, 24))))
        b = bytearray(texts[-1].encode())
        for _ in range(rng.randint(0, 6)):
            k = rng.randrange(len(b) + 1)
            b[k:k + rng.randint(0, 2)] = bytes(rng.choice([rng.randrange(256), 0xE0, 0xED, 0xF0, 0xF4, 0xBF, 0x80, 0xC2]) for _ in range(rng.randint(0, 2)))
        spoiled.append(bytes(b))
    steps = program.batch([], [(1, t.encode("utf-32-le")) for t in texts], both=True)
    for (*_, data), whole in zip(steps, marks(texts)):
        assert [bool(v) for v in data] == [bool(m & GRAPHEME) for m in whole[:-1]]
    for b, (n, *_, data) in zip(spoiled, program.batch([], [(2, b) for b in spoiled], both=True)):
        want = b.decode(errors="replace")
        four = (len(data) - n) // 8
        assert data[:4 * four].decode("utf-32-le") == want == data[4 * four:8 * four].decode("utf-32-le")[::-1] and data[8 * four:].decode() == want, b
    for t, whole in zip(texts, marks(texts)):
        at = rng.randint(0, len(t))
        [(_, span, after, before, _)] = program.batch([], [(0, len(t[:at].encode()), t.encode())])
        begins = [i for i, m in enumerate(whole) if m & WORD]
        byte = lambda i: len(t[:i].encode())
        here = min(at, len(t) - 1)
        k = max(i for i in begins if i <= here)
        assert (span & 0xFFFFFFFF, span >> 32) == (byte(k), byte(min(i for i in begins if i > k))), (t, at)
        worded = [(i, j) for i, j in zip(begins, begins[1:]) if whole[i] & LETTERS]
        assert after == byte(next((j for i, j in worded if j > at), len(t))) and before == byte(next((i for i, j in reversed(worded) if i < at), 0)), (t, at, after, before)
        assert all(bool(whole[i] & LETTERS) == any(RECORDS[ord(c)] & 1 << 20 and (RECORDS[ord(c)] >> 7 & 31) not in (4, 5, 6) for c in t[i:j]) for i, j in zip(begins, begins[1:])), t
    return len(texts)


n = sum(suite.spread(others, range(suite.count(120))))
words = lambda t: [t.encode()[a:b].decode() for a, b in zip([i for i, m in enumerate(data_of(t)) if m & WORD], [i for i, m in enumerate(data_of(t)) if m & WORD][1:])]
data_of = lambda t: program.batch([], [(t.encode(),)])[0][-1]
assert words("don't 3.14 npk_gui สวัสดีครับ 日本 e.g.") == ["don't", " ", "3.14", " ", "npk_gui", " ", "สวัสดีครับ", " ", "日", "本", " ", "e.g", "."], words("don't 3.14 npk_gui สวัสดีครับ 日本 e.g.")
prose = (ROOT / "research/NPKGUI-MASTER-ARCHITECTURE-AND-FUTURE-ROADMAP.md").read_bytes()
took = min(program.batch([], [(0, 0, 1, prose)])[0][0] for _ in range(5)) / len(prose)
assert took < 150, took
print(f"WP-07 PASS: {n:,} texts go one character after another as well, damaged bytes are what everybody else reads, and a byte of prose takes {took:.0f} ns")
