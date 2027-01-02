#!/usr/bin/env python3
"""WP-TK-07, WP-TK-13, WP-TK-15, WP-TK-18..21, WP-TK-38 (AT-TK-09, AT-TK-15, AT-TK-17, AT-TK-20, AT-TK-21, AT-TK-28): the gallery is used as somebody would, with the pointer and with the keyboard alone, and what a screen reader is told afterwards has to be
right; its pages are the pictures they were; and then it is used by somebody who presses anything anywhere, which it has to survive, with the same result at -O0 and -O2."""

import hashlib
import io
import json
from pathlib import Path
import random
import re
import sys

import suite            # says where numpy and Pillow are
import numpy as np
from PIL import Image

program = suite.Program(suite.ROOT / "tests/ui_player.npk")
GOLDEN = suite.ROOT / "tests/golden_ui.json"


ROLES = sorted(re.findall(r'pass "([a-z ]+)"; }', (suite.ROOT / "src/ui/access_tree.npk").read_text()), key=len, reverse=True)


class Tree:
    """What access_text says"""

    def __init__(self, text: str):
        self.rows, around = [], []
        for line in text.splitlines():
            m = re.fullmatch(rf'( *)({"|".join(ROLES)})(?: "(.*?)")?(?: = "(.*)")?((?: [^@"]*)?) @ (-?\d+) (-?\d+) (\d+) (\d+)', line)
            assert m, line
            depth = len(m[1]) // 2
            around = around[:depth]
            self.rows.append({"role": m[2], "name": m[3] or "", "value": m[4], "state": m[5].split(), "box": tuple(map(int, m.groups()[5:])), "in": list(around)})
            around.append(m[3] or m[2])

    def find(self, role: str, name: str | None = None) -> dict:
        found = [r for r in self.rows if r["role"] == role and name in (None, r["name"])]
        assert found, f"there is no {role} {name}"
        return found[0]

    def has(self, role: str, name: str | None = None) -> bool:
        return any(r["role"] == role and name in (None, r["name"]) for r in self.rows)

    def focused(self) -> str:
        return next((r["name"] or r["role"] for r in self.rows if "focused" in r["state"]), "")


def play(script: str, level: str = "O2", scale: int = 120, size: str = "1000 640") -> tuple[list[Tree], list[bytes]]:
    """Each line `tree` or `shot` gives a tree or a picture"""
    trees, shots, lines = [], [], [f"size {size} {scale}"]
    folder = program.folder / level
    folder.mkdir(exist_ok=True)
    for line in script.strip().splitlines():
        line = line.strip()
        if line in ("tree", "shot"):
            files = trees if line == "tree" else shots
            files.append(folder / f"{line}{len(files)}")
            line = f"{line} {files[-1]}"
        lines.append(line)
    (folder / "script").write_text("\n".join(lines) + "\n")
    program.run("gallery", folder / "script", level=level)
    return [Tree(f.read_text()) for f in trees], [f.read_bytes() for f in shots]


def menus() -> None:
    (a, b, c, d, e), _ = play("""
        click "File"
        tree
        key Down
        key Down
        key Down
        key Right
        tree
        key Down
        key Enter
        tree
        click "File"
        key Right
        tree
        key Down
        key Enter
        click "View"
        tree""")
    assert a.has("menu") and a.focused() == "menu" and "open" in a.find("menu item", "File")["state"]
    assert b.focused() == "notes.txt" and b.find("menu item", "notes.txt")["in"][-1] == "menu"
    assert not c.has("menu") and c.has("label", "Pressed 1003 times"), [r for r in c.rows if "Pressed" in r["name"]]
    assert "open" in d.find("menu item", "View")["state"] and "checked" in d.find("menu item check box", "Wrap long lines")["state"]
    assert "checked" not in e.find("menu item check box", "Wrap long lines")["state"] and "checked" not in e.find("check box", "Wrap long lines")["state"]
    # A letter goes to what begins with it, Escape shuts one after the other, and a press outside shuts all and does nothing else
    (a, b, c, d), _ = play("""
        click "File"
        type q
        tree
        type o
        type o
        key Right
        key Escape
        tree
        key Escape
        tree
        click "File"
        click "Save changes"
        tree""")
    assert a.focused() == "Quit" and b.focused() == "Open recent" and not c.has("menu")
    assert not d.has("menu") and d.has("label", "Pressed 0 times")
    print("WP-TK-20 menus, one in the other, with the pointer and the keyboard")


def text_menus() -> None:
    """The menu of a text comes over that of the page, does what its keys do, and has nothing that can't be done just now"""
    press = "move {} {}\ndown 3\nup 3"
    field, editor = press.format(300, 425), press.format(500, 300)
    asked = [program.folder / f"asked{i}" for i in range(2)]
    trees, _ = play(f"""
        {field}
        tree
        click "Select all"
        {field}
        tree
        click "Cut"
        wishes {asked[0]}
        tree
        {field}
        click "Undo"
        tree
        {field}
        click "Redo"
        tree
        click "Password"
        type secret
        key Ctrl+A
        key Menu
        tree
        key Escape
        click "Code"
        {editor}
        click "Select all"
        {editor}
        click "Copy"
        wishes {asked[1]}
        {editor}
        tree
        """)
    off = lambda t: {r["name"] for r in t.rows if r["role"] == "menu item" and "off" in r["state"] and r["in"][-1:] == ["menu"]}
    assert not any(t.has("menu item", "Start again") for t in trees)
    assert off(trees[0]) == {"Undo", "Redo", "Cut", "Copy"} and off(trees[1]) == {"Undo", "Redo"}, (off(trees[0]), off(trees[1]))
    assert asked[0].read_text() == "0 0 0 Ada Lovelace\n"
    assert [t.find("text box", "Name")["value"] for t in trees[2:5]] == [None, "Ada Lovelace", None] and trees[3].focused() == "Name"
    assert {"Cut", "Copy"} <= off(trees[5]) and "Undo" not in off(trees[5])
    assert asked[1].read_text().startswith("0 0 0 mod:scales;\n") and off(trees[6]) == {"Undo", "Redo"}
    print("WP-TK-19 texts have a menu, in fields and in the editor")


def controls() -> None:
    (a, b, c, d), _ = play("""
        click "Save changes"
        click "Save changes"
        click "Check spelling"
        click "Large"
        click "Sync between devices"
        tree
        click "Volume"
        key Home
        key Right
        key PageUp
        tree
        key Tab
        tree
        key Shift+Tab
        key Shift+Tab
        key Space
        tree""")
    assert a.has("label", "Pressed 2 times") and "checked" in a.find("check box", "Check spelling")["state"] and "checked" not in a.find("switch")["state"]
    assert [("checked" in a.find("radio button", n)["state"]) for n in ("Small", "Medium", "Large")] == [False, False, True]
    assert b.find("slider", "Volume")["state"][:3] == ["11", "of", "0..100"] and b.focused() == "Volume"
    assert c.focused() == "More about sound" and d.focused() == "Large"
    # Only with the keyboard: Tab goes through everything that can be used, in the order in which it is read, and comes back to the first
    (trees), _ = play("\n".join(["key Tab\ntree"] * 40))
    order = [t.focused() for t in trees]
    first = order[0]
    once = order[:order.index(first, 1)]
    assert len(once) == len(set(once)) and {"File", "Controls", "Save changes", "Wrap long lines", "Small", "Volume", "Name", "Password", "Notes", "Font"} <= set(once) and "Not now" not in once, once
    print(f"WP-TK-19 controls do what they say, and {len(once)} of them are reached by Tab")


def lists() -> None:
    (a, b, c, d, e, f), _ = play("""
        click "Lists"
        wait 200
        tree
        click 400 200
        key End
        tree
        key PageUp
        tree
        click "A tree"
        click 300 120
        key Left
        tree
        key Right
        key Down
        tree
        click "A table"
        click "Name"
        tree""")
    rows = [r for r in a.rows if r["role"] == "option"]
    assert rows[0]["state"] == ["1/1000000"] and len(rows) < 40, (len(rows), rows[0])
    last = [r for r in b.rows if r["role"] == "option"][-1]
    assert last["state"] == ["1000000/1000000", "chosen"] and last["box"][1] + last["box"][3] <= 640, last
    chosen = next(r for r in c.rows if "chosen" in r["state"] and r["role"] == "option")
    assert 999970 < int(chosen["state"][0].split("/")[0]) < 1000000, chosen
    items = lambda t: [r["name"] for r in t.rows if r["role"] == "tree item"]
    assert items(d) == [f"Folder {i}" for i in range(1, 9)] and "open" in e.find("tree item", "Folder 1")["state"]
    assert len(items(e)) == 24 or len(items(e)) > 20
    assert "engine-4999.npk" in [r["name"] for r in f.rows if r["role"] == "cell"], "the table isn't turned round"
    print("WP-TK-21 a million rows, a tree and a table")


def keys_for_all() -> None:
    """What a pointer can do the keyboard can, too: the titles of a table, a tree's arrow, a card on the canvas; and who has written code gets out of the editor again"""
    (a, b, c, d, e, f, g, h), _ = play("""
        click "Lists"
        click "A table"
        key Tab
        tree
        key Right
        key Shift+Right
        key Shift+Right
        tree
        key Left
        key Enter
        tree
        click "A tree"
        click 300 190
        wait 800
        tree
        click 216 112
        tree
        click "Code"
        click 700 200
        key Tab
        tree
        key Escape
        key Tab
        tree
        key Ctrl+Z
        tree""")
    titles = lambda t: [(r["name"], r["box"][0], r["box"][2], "chosen" in r["state"]) for r in t.rows if r["role"] == "column header"]
    assert "focused" in a.find("row", "Files")["state"] and titles(a) == [("Name", 209, 233, True), ("Size", 449, 83, False), ("Changed", 539, 133, False), ("Kind", 679, 113, False)], titles(a)
    assert titles(b) == [("Name", 209, 233, False), ("Size", 449, 115, True), ("Changed", 571, 133, False), ("Kind", 711, 113, False)], titles(b)
    assert [r["name"] for r in c.rows if r["role"] == "cell"][0] == "engine-4999.npk" and a.has("tab list", "Ways to show a list")
    assert [r["name"] for r in a.rows if r["role"] == "separator"][2:] == ["Name", "Size", "Changed", "Kind"]
    # Somebody presses the arrow: it is turned, and what was chosen stays so
    items = lambda t: [r for r in t.rows if r["role"] == "tree item"]
    chosen = lambda t: [r["name"] for r in items(t) if "chosen" in r["state"]]
    assert "open" in items(d)[0]["state"] and "shut" in items(e)[0]["state"] and len(items(e)) == 8 < len(items(d)) and chosen(d) == ["page-1.md"] and chosen(e) == ["Folder 1"], (items(d)[:4], items(e)[:3])
    # Tab writes, and behind Escape it leaves
    assert f.focused() == "scales.npk" and f.has("label", "Changed") and g.focused() not in ("scales.npk", "") and h.focused() == g.focused(), (f.focused(), g.focused())
    # A window that is too low for the list of pages: all of them can be reached
    (a, b), _ = play("""
        tree
        move 100 100
        wheel 0 -400
        wait 300
        tree""", size="700 200")
    pages = lambda t: [r for r in t.rows if r["role"] == "tab"]
    assert {r["box"][3] for r in pages(a)} == {32} and pages(a)[-1]["box"][1] > 200 and pages(b)[-1]["box"][1] + 32 <= 200, (pages(a)[-1], pages(b)[-1])
    print("WP-TK-21, 23 nothing needs a pointer")


def frame() -> None:
    (a, b, c, d), _ = play("""
        move 197 300
        down
        move 300 300
        up
        tree
        key F1
        tree
        key Tab
        key Tab
        key Tab
        key Tab
        tree
        key Escape
        key Ctrl+Shift+P
        type wrap
        key Enter
        tree""")
    assert a.find("separator", "Width of the list of pages")["box"][0] in (299, 300, 301), a.find("separator", "Width of the list of pages")
    assert b.find("dialog")["name"] == "About this gallery" and b.focused() == "About this gallery"
    assert "dialog" in [r["role"] for r in c.rows] and c.focused() in ("Close", "Copy details", "Done")
    assert not d.has("dialog") and "checked" not in d.find("check box", "Wrap long lines")["state"]
    # Its title: a click is nothing, two make it large, and who pulls moves it, with a finger as well
    asked = [program.folder / f"frame{i}" for i in range(4)]
    play(f"""
        click 400 15
        wishes {asked[0]}
        wait 600
        click 400 15
        click 400 15
        wishes {asked[1]}
        wait 600
        move 400 15
        down
        move 402 17
        move 420 30
        move 440 40
        up
        move 500 40
        wishes {asked[2]}
        wait 600
        finger 1 400 15
        finger 1 420 40
        finger 1 430 50
        lift 1
        wishes {asked[3]}""")
    assert [[int(l.split()[0]) for l in a.read_text().splitlines()] for a in asked] == [[], [8], [10], [10]], [a.read_text() for a in asked]
    print("WP-TK-38 what divides the window, its dialogs and its list of commands")


def code() -> None:
    (a, b, c), _ = play("""
        click "Code"
        click 700 200
        key Ctrl+H
        type used
        key Tab
        key Tab
        key Tab
        key Tab
        type taken_ones
        click "Replace all"
        tree
        key Escape
        click "Close"
        click 700 200
        key Ctrl+Z
        tree
        key Ctrl+A
        key Ctrl+D
        key Ctrl+Home
        key Ctrl+Alt+Down
        key Ctrl+Alt+Down
        type x
        tree""")
    assert any(r["name"] == "4 replaced" for r in a.rows) and a.has("label", "Changed"), [r["name"] for r in a.rows if r["role"] == "label"]
    assert b.has("label", "As it was") and c.has("label", "3 carets") and c.has("label", "Changed")
    print("WP-TK-23 finding, replacing and many carets in the gallery")


def long_use() -> None:
    """Somebody who has seen every page stays on one for a long time. What belonged to the others is forgotten meanwhile, also while a bar is held, and nothing of this page is"""
    rows = "\n".join(f"move 300 {120 + 37 * k % 480}\nwheel 0 3\nwait 20" for k in range(60))
    tour = "\n".join(f'click "{p}"\nwait 100' for p in ("Controls", f'Lists"\n{rows}\nclick "A tree"\n{rows}\nclick "A table"\n{rows}\nclick "A table', "Colours", "Pictures", "Instruments", "Code"))
    begin = f"{tour}\nclick 500 300\nmove 993 110\ndown\n"
    end = "move 993 300\nmove 993 330\nup\ntype x\nwait 400\ntree"
    (want,), _ = play(begin + end)
    for more in range(620, 920, 60):
        (got,), _ = play(begin + "\n".join(f"move 993 {150 + k % 90}" for k in range(more)) + "\n" + end)
        assert got.rows == want.rows, next((a, b) for a, b in zip(got.rows, want.rows) if a != b)
    typed = "type a\nkey Backspace\n"
    (was, now), _ = play(tour + "\nclick 500 300\ntype b\nkey Backspace\ntree\n" + typed * 700 + "tree")
    assert now.rows == was.rows, next((a, b) for a, b in zip(now.rows, was.rows) if a != b)
    print("WP-TK-07 what is there stays what it is when the rest is forgotten")


def fingers() -> None:
    """A finger scrolls what it is on and lets it glide on, presses, drags what can be dragged, and asks for a menu when it rests"""
    swipe = "finger 1 600 280\n" + "".join(f"wait 16\nfinger 1 600 {280 - 20 * k}\n" for k in range(1, 6))
    (a, b, c, d, e, f, g), _ = play(f"""
        {swipe.replace(chr(10), chr(10) + "        ")}
        tree
        lift 1
        wait 200
        tree
        wait 3000
        tree
        wait 500
        tree
        click "Lists"
        {swipe.replace(chr(10), chr(10) + "        ")}
        wait 400
        lift 1
        wait 400
        tree
        click "Controls"
        finger 2 600 120
        wait 600
        tree
        lift 2
        click "Start again"
        finger 1 280 92
        lift 1
        finger 3 300 400
        finger 1 500 100
        lift 3
        tree""", size="1000 300")
    y = [t.find("heading", "Controls")["box"][1] for t in (a, b, c, d)]
    still = play("tree", size="1000 300")[0][0].find("heading", "Controls")["box"][1]
    assert still - 101 <= y[0] <= still - 99 and y[1] < y[0] - 60 and y[2] < y[1] - 20 and y[3] == y[2], (still, y)
    # Rested before it left: no glide
    first = [r for r in e.rows if r["role"] == "option"][0]
    assert first["state"][0].startswith("1/") and -3 <= first["box"][1] <= 1, first
    assert f.has("menu item", "Start again")
    assert not g.has("menu item", "Start again")
    (a, b), _ = play("""
        click "Volume"
        key Home
        tree
        finger 1 670 287
        finger 1 750 287
        finger 1 950 300
        lift 1
        tree""")
    assert a.find("slider")["state"][0] == "0" and b.find("slider")["state"][0] == "100", (a.find("slider"), b.find("slider"))
    print("WP-TK-18 a finger scrolls, lets go, presses and rests")


def pictures() -> None:
    """The pages at two scales, byte for byte as they were looked at"""
    wanted = json.loads(GOLDEN.read_text())
    found = {}
    for name, theme, scale, script in [("gallery dark", "dark", 120, ""), ("gallery light", "light", 180, "click \"Name\"\nkey Ctrl+A\n"), ("gallery contrast", "contrast", 120, "key Tab\nkey Tab\nkey Tab\nkey Tab\nkey Tab\nkey Tab\nkey Tab\n"),
                                       ("gallery menu", "dark", 180, "click \"File\"\nkey Down\nkey Down\nkey Down\nkey Right\n"), ("gallery table", "light", 120, "click \"Lists\"\nclick \"A table\"\n"), ("gallery dialog", "dark", 120, "key F1\n"),
                                       ("gallery code", "dark", 180, "click \"Code\"\nclick 700 250\nmove 240 90\nclick 242 288\nkey Ctrl+F\ntype gram\n"),
                                       ("gallery colours", "light", 120, "click \"Colours\"\n"), ("gallery pictures", "dark", 120, "click \"Pictures\"\n"), ("gallery instruments", "light", 120, "click \"Instruments\"\n")]:
        for level in "O0", "O2":
            _, (png,) = play(f"theme {theme}\n{script}wait 400\nshot", level, scale)
            digest = hashlib.sha256(png).hexdigest()[:16]
            assert found.setdefault(name, digest) == digest, f"{name}: -O0 and -O2 differ"
            Path(suite.CACHE / "pictures").mkdir(parents=True, exist_ok=True)
            (suite.CACHE / "pictures" / f"{name}.png").write_bytes(png)
    if sys.argv[1:] == ["--accept"]:
        GOLDEN.write_text(json.dumps(wanted | found, indent=1) + "\n")
    else:
        assert all(wanted.get(k) == v for k, v in found.items()), f"pictures in {suite.CACHE / 'pictures'} are others than before: {[k for k, v in found.items() if wanted.get(k) != v]}"
    print(f"WP-TK-18 {len(found)} pictures of the gallery are as they were")


def anything(seed: int) -> str:
    rng = random.Random(f"anything {seed}")
    keys = ["Tab", "Shift+Tab", "Enter", "Space", "Escape", "Up", "Down", "Left", "Right", "Home", "End", "PageUp", "PageDown", "Ctrl+A", "Ctrl+Z", "Ctrl+Shift+Z", "Ctrl+X", "Ctrl+V", "Backspace", "Ctrl+Delete", "F1", "Ctrl+Shift+P", "Alt+Z", "Menu", "Shift+End", "Ctrl+Left"]
    lines = [f"size {rng.choice(['1000 640', '320 240', '60 40', '2400 1400'])} {rng.choice([60, 120, 150, 180, 240])}", f"theme {rng.choice(['dark', 'light', 'contrast'])}"]
    for _ in range(250):
        what = rng.random()
        if what < 0.45:
            x, y = rng.randint(-20, 1020), rng.choice([rng.randint(-20, 660), rng.randint(0, 110)])
            lines.append(rng.choice([f"move {x} {y}", f"move {x} {y}", f"click {max(x, 0)} {max(y, 0)}", "down 1", "up 1", "down 3", "up 3", "down 2"]))
        elif what < 0.8:
            lines.append(f"key {rng.choice(keys)}")
        elif what < 0.9:
            lines.append(f"type {rng.choice(['a', 'hello world', 'é👍🏽', 'שלום', '   '])}")
        elif what < 0.92:
            lines += [f"finger 1 {rng.randint(0, 1000)} {rng.randint(0, 640)}" for _ in range(rng.randint(1, 4))] + rng.choice([["lift 1"], ["wait 600", "lift 1"], []])
        elif what < 0.95:
            lines.append(f"wheel {rng.randint(-300, 300)} {rng.choice([-10**7, 10**7, 50, -50, 300])}")
        else:
            lines.append(f"wait {rng.choice([1, 16, 200, 700])}")
    return "\n".join(lines) + "\n"


def one(seed: int) -> int:
    trees = []
    for level in "O0", "O2":
        script, tree = program.folder / f"any{seed}.{level}", program.folder / f"tree{seed}.{level}"
        script.write_text(anything(seed) + f"tree {tree}\nshot {tree}.png\n")
        program.run("gallery", script, level=level)
        trees.append(tree.read_bytes() + Path(f"{tree}.png").read_bytes())
    assert trees[0] == trees[1], f"somebody {seed}: -O0 and -O2 differ"
    return len(Tree(trees[1].split(b"\x89PNG")[0].decode(errors="replace")).rows)


def stays() -> None:
    """What somebody reads in wrapped lines stays where it is while rows come above it that nobody has seen yet, and when the window gets another width; and what was folded stays folded"""
    rng = random.Random(23)
    file = program.folder / "long.npk"
    file.write_text("".join("// " + " ".join("".join(rng.choices("abcdefgh", k=rng.randint(2, 9))) for _ in range(rng.choice((1, 4, 9, 30)))) + "\n" for _ in range(600)))
    steps = [rng.randint(5, 90) for _ in range(40)]
    _, shots = play(f"desk 1\nclick \"Code\"\nkey ctrl+o\nanswer 0 {file}\nuntil long.npk\nwait 500\nclick 400 300\nkey Ctrl+End\nwait 900\nwheel 0 400\nwait 900\nshot\n" + "".join(f"wheel 0 {d}\nwait 900\nshot\n" for d in steps)
                    + "".join(f"size {w} 420 120\nwait 50\nsize 700 420 120\nwait 50\nshot\n" for w in (560, 900, 480)), size="700 420")
    parts = [np.asarray(Image.open(io.BytesIO(s)).convert("RGB"))[68:394, 203:690].astype(int) for s in shots]
    for k, (a, b, d) in enumerate(zip(parts, parts[1:], steps)):
        assert (a[:-d] == b[d:]).all(), f"step {k}: {d} pixels up, and the text has moved by something else"
    last = parts[len(steps)]
    for k, after in enumerate(parts[len(steps) + 1:]):
        # The first row may be another part of itself
        assert any((last[max(s, 0):len(last) + min(s, 0)] == after[max(-s, 0):len(last) + min(-s, 0)]).all() for s in range(-200, 201)), f"width {k}: another row is at the top"
    _, (a, b, c, d) = play("""
        click "Code"
        shot
        click 242 288
        move 500 500
        shot
        size 820 640
        wait 50
        size 1000 640
        wait 50
        shot
        theme light
        wait 50
        theme dark
        wait 50
        shot""")
    assert a != b and b == c == d
    print("WP-TK-22 the text stays in its place, and folded, with new rows above it, another width and other colours")


def editing(seed: int) -> int:
    """Somebody writes, and much of the editor is what it was for the last picture. With other colours for a moment everything is made anew, and then the picture has to be the same"""
    rng = random.Random(f"editing {seed}")
    (theme, other), folder = rng.choice([("dark", "light"), ("light", "dark")]), program.folder / f"editing{seed}"
    folder.mkdir()
    lines = [f"size {rng.choice(['1000 640', '700 420'])} {rng.choice([120, 120, 150, 180])}", f"theme {theme}", 'click "Code"', "click 500 300"]
    for moment in range(6):
        for _ in range(rng.randint(1, 25)):
            lines.append(rng.choice([f"type {rng.choice(['a', 'x = 1i64;', '{ }', 'func:f = ', '// 字 é', '(', '    '])}"] * 4 + [f"key {k}" for k in ("Enter", "Enter", "Backspace", "Backspace", "Delete", "Ctrl+Z", "Ctrl+Shift+Z", "Up", "Down", "Left", "Right", "End", "Home",
                                     "PageDown", "PageUp", "Shift+Down", "Shift+End", "Ctrl+D", "Ctrl+Alt+Down", "Escape", "Tab", "Shift+Tab", "Ctrl+Home", "Ctrl+End", "Alt+Z")]
                                    + [f"click {rng.randint(300, 600)} {rng.randint(150, 400)}", f"wheel 0 {rng.randint(-200, 200)}", f"click 242 {rng.randint(120, 400)}", "wait 30"]))
        lines += [f"shot {folder}/{moment}a", f"theme {other}", f"tree {folder}/tree", f"theme {theme}", f"shot {folder}/{moment}b"]
    (folder / "script").write_text("\n".join(lines) + "\n")
    program.run("gallery", folder / "script")
    for moment in range(6):
        assert (folder / f"{moment}a").read_bytes() == (folder / f"{moment}b").read_bytes(), f"editing {seed}, moment {moment}: what was kept isn't what it would be now"
    return 6


if __name__ == "__main__":
    # Shaders count with it, and what is handed to them
    program.no_floats(r"instruments|\w+_refl|\w+_cpu_fb|q16_rt")
    controls()
    menus()
    text_menus()
    lists()
    keys_for_all()
    frame()
    code()
    long_use()
    fingers()
    stays()
    pictures()
    print(f"WP-TK-22 {sum(suite.spread(editing, list(range(suite.count(150)))))} moments while somebody writes: what was kept for the next picture is what it would be if it were made anew")
    people = suite.count(120)
    rows = suite.spread(one, list(range(people)))
    print(f"WP-TK-13 PASS: {people} people who press anything, {250 * people} times, have done no harm")
