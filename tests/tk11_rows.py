#!/usr/bin/env python3
"""WP-TK-11 (AT-TK-13): the heights of rows next to a list in Python, and a million of them at once; and the keys and letters that programs name."""

import bisect
import itertools
import random

import suite

from tk17_theme import numbers, pack, program


def rows(rng: random.Random) -> tuple:
    count, guess = rng.choice([0, 1, 2, rng.randint(0, 60), rng.randint(0, 3000)]), rng.randint(0, 3000)
    heights, ops, want = [guess] * count, [], []
    for _ in range(rng.randint(1, 150)):
        what = rng.choice([1, 1, 1, 2, 3, 3, 4] if heights else [2, 3, 4])
        if what == 1:
            i, h = rng.randrange(len(heights)), rng.choice([0, rng.randint(0, 5000), rng.randint(0, 2**30)])
            heights[i] = h
            ops += [1, i, h, 0]
        elif what == 2:
            i = rng.randint(0, len(heights))
            ops += [2, i, 0, 0]
            want.append(sum(heights[:i]))
        elif what == 3:
            total = sum(heights)
            y = rng.choice([-5, 0, total, total + 9, rng.randint(0, max(total, 1)), sum(heights[:rng.randint(0, len(heights))])])
            ops += [3, y, 0, 0]
            tops = list(itertools.accumulate(heights, initial=0))
            want.append(-1 if not heights else 0 if y < 0 else min(bisect.bisect_right(tops, y) - 1, len(heights) - 1))
        else:
            i = rng.randint(0, len(heights))
            gone, come = rng.randint(0, min(len(heights) - i, rng.choice([2, 40, 2000]))), rng.choice([0, 1, rng.randint(0, 40), rng.randint(0, 2000)])
            heights[i:i + gone] = [guess] * come
            ops += [4, i, gone, come]
            want.append(len(heights))
    return (4, count, guess, pack(ops)), want


if __name__ == "__main__":
    rng = random.Random("rows")
    cases = [rows(rng) for _ in range(suite.count(2000))]
    for (case, want), (*_, data) in zip(cases, program.batch([], [c for c, _ in cases], both=True)):
        assert list(numbers(data)) == want, (case[:3], want[:5], numbers(data)[:5])
    spots = [rng.randint(0, 10**6 - 1) for _ in range(20000)]
    took, changed = (min(t) for t in zip(*[program.batch([], [(4, 1000000, 1664, 1, pack(v for i in spots for v in (4, i, 0, 1, 3, 1664 * i, 0, 0)))])[0][:2] for _ in range(3)]))
    assert took < 60e6 and changed / 20000 < 60e3, f"a million rows take {took / 1e6:.0f} ms, and one more {changed / 2e7:.0f} us"
    print(f"WP-TK-11 PASS: {len(cases)} lists of rows that grow, shrink and change; a million of them are ready in {took / 1e6:.1f} ms, and one more and finding another takes {changed / 2e7:.1f} us")

    shift, ctrl, alt, super_ = 1, 4, 8, 64
    names = {b"Ctrl+S": (115, ctrl, 0, 0, 1), b"ctrl+shift+P": (112, ctrl | shift, 0, 0, 1), b"F5": (65474, 0, 0, 0, 1), b"Alt+Left": (65361, alt, 0, 0, 1), b"Ctrl+K Ctrl+S": (107, ctrl, 115, ctrl, 1), b"Ctrl++": (43, ctrl, 0, 0, 1),
             b"Ctrl+Plus": (43, ctrl, 0, 0, 1), b"Super+Space": (32, super_, 0, 0, 1), b"Shift+F12": (65481, shift, 0, 0, 1), b"PageDown": (65366, 0, 0, 0, 1), b"Hyper+A": (0, 0, 0, 0, 0), b"": (0, 0, 0, 0, 0), b"Ctrl+": (0, ctrl, 0, 0, 0),
             b"F25": (0, 0, 0, 0, 0), b"Ctrl+K Nothing": (107, ctrl, 0, 0, 0)}
    for (name, want), (*_, data) in zip(names.items(), program.batch([], [(5, n) for n in names], both=True)):
        assert numbers(data)[:len(want)] == want, (name, numbers(data), want)
    # How well a name answers to some letters: all in order, and better at the beginning of words and in a row
    best = {b"gtl": [b"Go to Line", b"Toggle Terminal"], b"save": [b"Save", b"Save All", b"Autosave Settings"], b"oc": [b"OpenClose", b"Block comment"], b"npk": [b"npkgui", b"Nitpick"]}
    for asked, texts in best.items():
        scores = [numbers(d)[0] for *_, d in program.batch([], [(6, len(t), t + asked) for t in texts], both=True)]
        assert scores == sorted(scores, reverse=True) and (scores[0] > scores[1] or len(set(texts)) == 1), (asked, scores)
    letters = b"abcABC_ /"
    for _ in range(20):
        cases = [(bytes(rng.choice(letters) for _ in range(rng.randint(0, 14))), bytes(rng.choice(b"abcABC") for _ in range(rng.randint(0, 4)))) for _ in range(500)]
        for (text, asked), (*_, data) in zip(cases, program.batch([], [(6, len(t), t + a) for t, a in cases])):
            rest = iter(text.lower())
            assert (numbers(data)[0] > 0) == all(c in rest for c in asked.lower()), (text, asked, numbers(data))
    print("WP-TK-20 PASS: keys by their names, and what answers to a few letters")
