#!/usr/bin/env python3
"""WP-10, WP-26 (AT-GUI-09, AT-GUI-23): carets, hits, selections and movement next to where the model in layout_model.py has each grapheme; then alignment, justified lines, ellipses, heights and boxes in the text."""

import random

import suite

import layout_model as model
import wp09_lines as paragraphs
from wp09_lines import FONTS, Q6, ask, program

LEFT, RIGHT, NEXT, BEFORE, WORD_LEFT, WORD_RIGHT, LINE_START, LINE_END, UP, DOWN = range(10)


def one(p: model.Paragraph, got: dict, rng: random.Random) -> int:
    m = model.Model(FONTS, p)
    lines = m.lines()
    if m.near:
        return 0
    byte = [0]
    for c in p.text:
        byte.append(byte[-1] + len(c.encode()))
    say = lambda *what: (p, *what)
    assert len(lines) == len(got["lines"])
    placed = []
    for l, mine in zip(lines, got["lines"]):
        boxes = m.boxes(l.start, l.stop) if l.stop > l.start else []
        hung = boxes[0][2] - min([b[2] for b in boxes if b[1] <= l.shown], default=boxes[0][2]) if boxes and l.rtl else 0
        placed.append([(byte[a], byte[b], x0 + hung + mine["x"] / Q6, x1 + hung + mine["x"] / Q6, rtl, shared) for a, b, x0, x1, rtl, shared in boxes])
    hard = [bool(mine["hard"]) for mine in got["lines"]]
    lines_of = {(False, at): max(k for k, l in enumerate(lines) if byte[l.start] <= at) for at in byte}
    for at in byte:
        k = lines_of[False, at]
        if at == byte[lines[k].start] and k > 0 and not hard[k - 1]:
            k -= 1
        lines_of[True, at] = k

    def edge(at: int, upstream: bool):
        for s, e, x0, x1, rtl, shared in placed[lines_of[upstream, at]]:
            if (e if upstream else s) == at:
                return (x0 if rtl else x1) if upstream else (x1 if rtl else x0), rtl, shared
        return None

    for at, side, line, x, rtl, split, other, moves in got["carets"]:
        upstream = bool(side)
        want, across = edge(at, upstream), edge(at, not upstream) if lines_of[upstream, at] == lines_of[not upstream, at] else None
        assert line == lines_of[upstream, at], say("line", at, side, line, lines_of[upstream, at])
        want = want or across
        if want and not want[2]:
            assert abs(x / Q6 - want[0]) < 0.06 and bool(rtl) == want[1], say("caret", at, side, x / Q6, want)
        row = placed[line]
        # Movement by sight: between which two graphemes it stands, and then over the next one
        for how, to, up, left in moves:
            if how in (NEXT, BEFORE):
                starts = [byte[s] for s in m.starts]
                i = starts.index(at)
                over = i == len(starts) - 1 if how == NEXT else i == 0
                assert left == over and (over or to == starts[i + (1 if how == NEXT else -1)]), say("next", at, how, to)
            elif how in (LEFT, RIGHT):
                seen = [b for b in row if not (b[0] == byte[lines[line].shown] and m.is_break(byte.index(b[0])))]
                slot = next((i + (1 - b[4] if upstream else b[4]) for i, b in enumerate(seen) if (b[1] if upstream else b[0]) == at), None)
                if slot is None:
                    continue
                if 0 <= slot - (how == LEFT) < len(seen):
                    b = seen[slot - (how == LEFT)]
                    # Going right one comes to its right side, which is its end when it is read from left to right
                    ends = (how == RIGHT) != b[4]
                    assert (to, bool(up), left) == (b[1] if ends else b[0], ends, 0), say("by sight", at, side, how, (to, up, left), b)
            elif how == LINE_START:
                assert to == byte[lines[line].start], say("line start", at, to)
    # Hits: the half of a grapheme that is hit says on which side of it one comes
    for line, x, at, up in got["hits"]:
        row = [b for b in placed[line] if not m.is_break(byte.index(b[0]))]
        x /= Q6
        inside = [b for b in row if b[2] + 0.1 < x < b[3] - 0.1 and abs(x - (b[2] + b[3]) / 2) > 0.1 and not b[5]]
        if inside:
            s, e, x0, x1, rtl, _ = inside[0]
            late = (x > (x0 + x1) / 2) != rtl
            assert (at, bool(up)) == (e if late else s, late), say("hit", line, x, (at, up), inside[0])
        elif row and x < min(b[2] for b in row) - 0.1:
            b = min(row, key=lambda b: b[2])
            assert at == (b[1] if b[4] else b[0]), say("hit left of all", line, x, at, b)
    # What lies behind chosen text
    chosen = {}
    for a, b, line, x0, x1 in got["boxes"]:
        chosen.setdefault((a, b, line), []).append((x0 / Q6, x1 / Q6))
    for (a, b, line), boxes in chosen.items():
        row = sorted((x0, x1, shared) for s, e, x0, x1, rtl, shared in placed[line] if a <= s and e <= b and not m.is_break(byte.index(s)))
        if any(r[2] for r in row):
            continue
        whole = sum(x1 - x0 for x0, x1, _ in row)
        more = got["lines"][line]["height"] / 4 / Q6 if hard[line] and b >= byte[lines[line].stop] and m.is_break(lines[line].stop - 1) else 0
        assert abs(sum(x1 - x0 for x0, x1 in boxes) - whole - more) < 0.1 * (len(row) + 1), say("boxes", (a, b, line), boxes, row, more)
        assert all(any(x0 - 0.1 <= (r[0] + r[1]) / 2 <= x1 + 0.1 for x0, x1 in boxes) for r in row if r[1] > r[0]), say("box away", (a, b, line), boxes, row)
    return len(got["carets"])


def carets(seed: int) -> int:
    rng = random.Random(seed)
    some = []
    while len(some) < 10:
        p = paragraphs.paragraph(rng)
        if len(p.text) < 60:
            some.append(p)
    return sum(one(p, got, rng) for p, got in zip(some, ask(some, both=True, tell=7)))


if __name__ == "__main__":
    found = suite.spread(carets, range(100, 100 + suite.count(60)))
    print(f"{sum(found):,} carets stand where the model has them, and go left and right, by lines and by hits")
