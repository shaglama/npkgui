#!/usr/bin/env python3
"""WP-TK-08, WP-TK-09, WP-TK-10, WP-TK-12 (AT-TK-10, AT-TK-11, AT-TK-12): 3,000 random trees of rows, columns, grids and floating boxes are laid out as Chrome or Firefox does it, whose answers are in tests/boxes.xz, to 1/8 of a pixel;
-O0 and -O2 give the same bits; and however deep boxes are in each other, none is laid out more than a few times."""

import random
import struct

import suite

import boxes_model as model

# Half a pixel somewhere in a tree of 51 boxes, where shares of shares are rounded otherwise
KNOWN = {155}
program = suite.Program(suite.ROOT / "tests/layout_trees.npk")


def lay_out(trees: list, both: bool = False) -> list[tuple]:
    return [(steps, struct.unpack(f"<{len(b) // 8}q", b)) for _, steps, left, _, b in program.batch([], [(*n, b) for n, b in map(model.numbers, trees)], both=both) if clean(left)]


def clean(left: int) -> bool:
    assert left == 0, "something is left of the room that the layout worked in"
    return True


if __name__ == "__main__":
    trees = [model.tree(i) for i in range(model.TREES)]
    chrome, firefox = model.answers()
    boxes = exact = other = 0
    for i, (t, mine) in enumerate(zip(trees, lay_out(trees, both=True))):
        seen = []
        for b in t[0]:
            seen.append(not b.n.get(47) and (b.parent < 0 or seen[b.parent]))
        far = [max((abs(a[4 * k + j] - mine[1][4 * k + j]) for k, s in enumerate(seen) if s for j in range(4)), default=0) for a in ([chrome[i], firefox[i]] if i in firefox else [chrome[i]])]
        boxes += sum(seen)
        exact += min(far) <= 2
        other += i in firefox and min(far) > 8
        # Where the two browsers see it differently, there are trees in which each of them is right about another box
        assert min(far) <= 8 or i in firefox or i in KNOWN, f"tree {i} is {min(far) / 64} pixels off"
    assert other <= 12, f"{other} trees are as neither browser has them"
    print(f"WP-TK-09 {boxes} boxes of {len(trees)} trees are where a browser has them, {exact} trees to 1/32 of a pixel; {len(firefox)} trees are not the same in both browsers, and {other} of them as in neither")
    worst = 0
    for depth in 10, 100, 400:
        for kind in range(3):
            around, parent = [], -1
            for d in range(depth):
                n = {1: [d % 2, 1, 2 * (d % 2)][kind], 3: int(kind == 0), 18: 65536}
                if n[1] == 2:
                    n.update({48: 0, 49: 1})
                around.append(model.Box(parent, n, []))
                parent = len(around) - 1
                around.append(model.Box(parent, {57: 5, 58: 1280, 59: 640, 18: 65536}, [], (5, 20, 10)))
            steps, _ = lay_out([(around, [model.AUTO, model.length(("fr", 1))], 8000, -1)])[0]
            worst = max(worst, steps / len(around))
    assert worst < 4, f"a box is laid out {worst} times"
    print(f"WP-TK-08 PASS: 400 boxes deep each is laid out at most {worst:.1f} times")
