#!/usr/bin/env python3
"""WP-TK-32 (AT-TK-10): a window of eight panes with 1,600 boxes, in which one row of one pane changes. All of it is described anew each time, and still what is drawn is that row and nothing beside it, no box is measured more than a few times, and a frame takes a few milliseconds."""

import suite

program = suite.Program(suite.ROOT / "tests/panes_player.npk")


def main() -> None:
    frames = [tuple(map(int, l.split())) for l in program.run("x" * 8).decode().splitlines()]
    assert len(frames) == 400
    for pane, _, _, x0, y0, x1, y1, steps, boxes in frames[1:]:
        left, top = pane % 4 * 480, pane // 4 * 540
        # A little more than the row is drawn when that costs less than two parts
        assert left <= x0 < x1 <= left + 480 and top <= y0 < y1 <= top + 540 and y1 - y0 <= 64, (pane, x0, y0, x1, y1)
        assert boxes > 1500 and steps <= 4 * boxes, (steps, boxes)
    middle = lambda n: sorted(f[n] for f in frames[1:])[len(frames) // 2] / 1e6
    view, draw = middle(1), middle(2)
    # A screen shows 60 in a second, and these machines may have other things to do
    assert view + draw < 16, (view, draw)
    assert program.run("x", level="O0")
    print(f"WP-TK-32 PASS: of {frames[0][-1]} boxes one row is drawn; saying what there is takes {view:.1f} ms, and drawing it {draw:.1f}")


if __name__ == "__main__":
    main()
