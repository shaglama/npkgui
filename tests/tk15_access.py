"""WP-TK-15, WP-TK-16 (AT-TK-17, AT-TK-18) -- what a screen reader hears: a tree that only hears of changes is at every moment the one that is there, little is said when little happens, and everything can be done by its name."""

import random
from pathlib import Path

import suite

program = suite.Program(suite.ROOT / "tests/access_player.npk")
FOCUSED, CAN_FOCUS, CAN_PRESS, OFF, SEEN = (1 << n for n in (20, 21, 22, 23, 25))


class Told:
    """One step: what was said, and the tree that comes of it"""

    def __init__(self, before: dict, lines: list[str]):
        self.new, self.moved, self.gone, self.tree = [], [], [], dict(before)
        for l in lines:
            if l[0] == "N":
                head, name, value, children = (l[2:].split("|", 1)[0], *split(l))
                key, parent, state, x, y, w, h, number, place_in, role = head.split(" ", 9)
                self.tree[int(key)] = {"parent": int(parent), "state": int(state), "box": (int(x), int(y), int(w), int(h)), "number": int(number), "place": int(place_in), "role": role, "name": name, "value": value, "children": [int(c) for c in children.split()]}
                self.new.append(int(key))
            elif l[0] == "M":
                key, *box = map(int, l[2:].split())
                self.tree[key] = self.tree[key] | {"box": tuple(box)}
                self.moved.append(key)
            elif l[0] == "G":
                self.gone.append(int(l[2:]))
            elif l[0] == "F":
                self.focus = int(l.split()[1])
            elif l.startswith("END"):
                self.good, self.took = l.split()[1] == "1", int(l.split()[2])
        for key in self.gone:
            del self.tree[key]

    def named(self, name: str) -> dict:
        return next(n for n in self.tree.values() if n["name"] == name)


def split(l: str) -> tuple[str, str, str]:
    _, name, rest = l.split("|", 2)
    value, children = rest.rsplit("|", 1)
    return name, value, children


def listen(script: list[str], level="O2", timed=False) -> list[Told]:
    path = program.folder / f"script{abs(hash((tuple(script), level)))}"
    path.write_text("\n".join(script) + "\n")
    out = program.run(path, *(["timed"] if timed else []), level=level).decode(errors="replace").split("\n")
    path.unlink()
    steps, lines, tree = [], [], {}
    for l in out[:-1]:
        lines.append(l)
        if l.startswith("END"):
            # Who asks for everything anew begins with nothing
            steps.append(Told({} if script[len(steps)] == "anew" else tree, lines))
            tree, lines = steps[-1].tree, []
    assert len(steps) == len(script), (len(steps), len(script))
    return steps


def focus():
    """The focus goes from one button to the next: two things are said, in little room"""
    steps = listen(["do Save_changes focus", "key Tab", "key Tab"])
    for s in steps[1:]:
        assert len(s.new) == 2 and not s.moved and not s.gone and s.tree[s.focus]["state"] & FOCUSED, (s.new, s.moved, s.gone)
    assert [steps[i].tree[steps[i].focus]["name"] for i in range(3)] == ["Save changes", "Preview", "Delete"]
    print("WP-TK-15 two changes for a step of the focus")


def deeds():
    steps = listen(["wait 1", "do Save_changes press", "do Volume number 73", "do Volume number 5000", "do Mail text 0 somebody@example.org", "do Not_now press", "do Save_changes text 0 x", "do Check_spelling press", "do Nothing press", "size 1000 300", "do Font show", "do Lists press",
                    "do Numbers focus", "key End", "do Code press"])
    assert steps[1].good and steps[1].named("Pressed 1 times") and steps[2].named("Volume")["number"] == 73 and steps[3].named("Volume")["number"] == 100
    assert steps[4].named("Mail")["value"] == "somebody@example.org" and not steps[5].good and not steps[6].good and steps[7].good and not steps[8].good
    y, h = steps[10].named("Font")["box"][1::2]
    assert steps[9].named("Font")["box"][1] > 300 and 66 <= y and y + h <= 300, (steps[9].named("Font"), steps[10].named("Font"))
    # Scrolling says where everything is now, and what has come into sight or gone out of it. The places of letters are in the window, too
    other = [(steps[9].tree[k], steps[10].tree[k]) for k in steps[10].new]
    assert steps[10].moved and all(a["state"] ^ b["state"] == SEEN or b["role"] in ("text box", "text area") for a, b in other), other
    rows = [n for n in steps[13].tree.values() if n["role"] == "option"]
    assert max(n["place"] for n in rows) == 1_000_000 and len(rows) < 60
    # Everything that can be used has a name or is in something that has one, a place, and can be used with the keyboard
    for s in steps:
        for n in s.tree.values():
            if n["state"] & CAN_PRESS and not n["state"] & OFF:
                assert n["role"] not in ("", "group") and n["box"][2] > 0 and n["box"][3] > 0, n
                assert n["name"] or n["role"] in ("option", "tree item", "row", "text area", "text box", "menu", "list box", "cell"), n
    print("WP-TK-15 everything by its name")


def rows():
    """A row that one can choose is called what stands in it"""
    a, b, c = listen(["do Lists press", "do A_table press", "do A_million_rows press"])
    assert next(n for n in b.tree.values() if n["role"] == "row" and n["place"] == 1)["name"] == "engine-0.npk 12 kB 2026-10-10 Source", [n for n in b.tree.values() if n["role"] == "row"][:2]
    for s in a, b, c:
        assert all(n["name"] for n in s.tree.values() if n["role"] in ("row", "option", "tree item", "tab list")), [n for n in s.tree.values() if not n["name"]][:4]
    print("WP-TK-15 rows have names")


def more_deeds():
    """What needs more than a click: menus, trees, and the places of a text"""
    steps = listen(["do File press", "do New press", "do Lists press", "do A_tree press", "do Folder_2 press", "do Folder_2 open", "do Folder_1 open", "do Controls press", "do Name text 0 Grüße_an_alle", "do Name choose 5 3", "do Name insert 0 uu",
                    "do Code press", "do scales.npk choose 4 0", "do scales.npk insert 0 // MOD", "do scales.npk choose 2000000 2000000", "do Wrap_long_lines open",
                    "do scales.npk choose 0 6", "do scales.npk insert 0", "do Controls press", "do Name choose 0 6", "do Name insert 0"])
    assert steps[0].good and steps[0].named("New")["role"] == "menu item" and steps[1].good
    assert all(n["name"] != "New" for n in steps[1].tree.values()), "a menu is gone after its entry was used"
    shown = [next(n for n in s.tree.values() if n["name"] == "Folder 2" and n["place"] == 18) for s in steps[4:7]]
    assert steps[4].good and shown[0]["state"] & 4 and [bool(n["state"] & 8) for n in shown] == [False, True, True], shown
    # Bytes 3 and 5 of Grüße are in the middle of ü and ß: a place is before whole characters
    assert steps[9].good and steps[10].named("Name")["value"] == "Gruuße_an_alle", steps[10].named("Name")
    code = steps[13].named("scales.npk")
    assert code["value"].startswith("// MODscales;||") and code["number"] == 6, (code["value"][:30], code["number"])
    assert steps[14].good and steps[14].named("scales.npk")["number"] == len(code["value"].encode()) and not steps[15].good
    # Nothing instead of something takes it away
    assert steps[17].named("scales.npk")["value"].startswith("scales;||") and steps[20].named("Name")["value"] == "e_an_alle", (steps[17].named("scales.npk")["value"][:20], steps[20].named("Name")["value"])
    print("WP-TK-15 menus, trees and places in texts")


def follows(seed: int) -> tuple[int, int]:
    """Whatever happens, the tree of changes is the tree that one gets anew"""
    rng = random.Random(seed)
    names = ["Save_changes", "Preview", "Delete", "Controls", "Lists", "Code", "Colours", "File", "View", "Help", "Volume", "Name", "scales.npk", "Folder_2", "Folder_3", "Font", "Wrap_long_lines", "Small", "Large", "A_tree", "A_table", "Numbers", "Open_recent", "About", "Another_window", "Close", "Search"]
    keys = ["Tab", "Shift+Tab", "Enter", "Space", "Escape", "Up", "Down", "Left", "Right", "Home", "End", "PageUp", "PageDown", "Ctrl+A", "Ctrl+Shift+P", "F1", "Ctrl+Z", "Backspace"]
    script = []
    for _ in range(60):
        what = rng.random()
        if what < 0.5:
            script.append(f"do {rng.choice(names)} {rng.choice(['press', 'press', 'press', 'focus', 'show', 'number 7', 'text 0 some words', 'open', 'use', f'choose {rng.randrange(60)} {rng.randrange(60)}', 'insert 0 ünd'])}")
        elif what < 0.85:
            script.append(f"key {rng.choice(keys)}")
        elif what < 0.93:
            script.append(f"size {rng.choice([300, 1000, 1400])} {rng.choice([200, 640, 1000])}")
        else:
            script.append(f"wait {rng.choice([20, 300, 2000])}")
    # A listener that hears everything anew after each step, next to one that only hears changes
    whole, both = listen([l for s in script for l in (s, "anew")]), listen([l for s in script for l in (s, "nothing")])
    said = every = 0
    for i in range(1, len(whole), 2):
        a, b = both[i].tree, whole[i].tree
        assert a == b, (seed, i, script[i // 2], [(k, a.get(k), b.get(k)) for k in set(a) | set(b) if a.get(k) != b.get(k)][:2])
        said, every = said + len(both[i - 1].new) + len(both[i].new), every + 2 * len(b)
    return said, every


def held() -> None:
    """Who wants to hear of keys that come up again does, and for everybody else not even a view is made"""
    downs, ups, views, downs_2, ups_2, views_2 = map(int, program.both("held").split())
    assert (downs, ups, views) == (5, 5, 10) and (downs_2, ups_2, views_2) == (5, 0, 5), (downs, ups, views, downs_2, ups_2, views_2)
    print("WP-TK-15 keys that come up again")


if __name__ == "__main__":
    held()
    focus()
    deeds()
    rows()
    more_deeds()
    got = suite.spread(follows, list(range(suite.count(60))))
    took = min(s.took for s in listen(["key Tab"] * 40, timed=True)[1:])
    print(f"WP-TK-15 PASS: {len(got)} trees that only hear of changes are right at {60 * len(got)} moments, and heard of {sum(a for a, _ in got)} things where {sum(b for _, b in got)} are; a step takes {took / 1000:.0f} µs")
