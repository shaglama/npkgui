#!/usr/bin/env python3
"""WP-TK-39, WP-TK-40 (AT-TK-29, AT-TK-30): what a desktop has beside windows, with one that is played: a screen reader hears of the windows from the moment that it is there and uses them, colours and motion are as somebody wants them, a dialog of the desktop answers
with a file that threads read, an input method gets keys first, and links go to whoever opens links. Nothing of it has to be there."""

import os
from pathlib import Path
import re
import stat
import subprocess
import time

import suite
import tk05_x11
from tk15_access import FOCUSED, Told

program = suite.Program(suite.ROOT / "tests/window_player.npk")
F1, F12 = 67, 96                     # key codes: by their names xdotool would press Alt as well
PRESS, FOCUS, NUMBER, TEXT, SHOW, OPEN, USE, CHOOSE, INSERT = range(1, 10)


class Desk:
    """A program in a window of Xvfb, and the desktop that it talks to"""

    def __init__(self, server, path: Path, folder: Path, **env):
        self.s, self.rest = server, b""
        self.wishes, self.trees, self.closed, self.updates = [], {}, [], 0
        os.environ.pop("NPKGUI_TEST_DESK", None)
        # The server's own helpers would read what the program says
        self.p = subprocess.Popen([path, "x11", "gallery"], stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                         env={**server.env, "NPKGUI_DATA_DIR": os.environ.get("NPKGUI_DATA_DIR", str(suite.ROOT / "assets")), "NPKGUI_TEST_DESK": "1", "HOME": str(folder), "PATH": f"{folder}/bin:{os.environ['PATH']}", **env})
        server.others.append(self.p)
        os.set_blocking(self.p.stdout.fileno(), False)
        server.until(lambda: server.x.find("npkgui gallery"), seconds=20)
        self.w = server.x.find("npkgui gallery")
        server.settle(0.5)
        server.tool("windowfocus", "--sync", self.w)

    def say(self, *words) -> None:
        self.p.stdin.write((" ".join(map(str, words)) + "\n").encode())
        self.p.stdin.flush()

    def hear(self) -> None:
        self.rest += self.p.stdout.read() or b""
        *lines, self.rest = self.rest.split(b"\n")
        # A tree ends with the line F. What is not whole yet waits
        while lines:
            l = lines[0].decode(errors="replace")
            if l.startswith("tree "):
                end = next((i for i, q in enumerate(lines) if q.startswith(b"F ")), None)
                if end is None:
                    break
                window, whole = l.split(" ")[1:3]
                t = Told({} if whole == "1" else self.trees[window].tree, [q.decode(errors="replace") for q in lines[1:end + 1]])
                t.title, t.size = l.split(" ", 3)[3], sum(map(len, lines[:end + 1]))
                t.whole = whole == "1"
                self.trees[window], lines = t, lines[end + 1:]
                self.updates += 1
                continue
            if l.startswith("wish "):
                self.wishes.append(l.split(" ", 6)[1:])
            elif l.startswith("closed "):
                self.closed.append(l.split()[1])
            lines = lines[1:]
        self.rest = b"".join(q + b"\n" for q in lines) + self.rest

    def until(self, what, seconds=10):
        end = time.monotonic() + seconds
        self.hear()
        while not what():
            assert time.monotonic() < end, f"waited in vain: {[n['name'] for t in self.trees.values() for n in t.tree.values()][-60:]} {self.wishes[-3:]}"
            time.sleep(0.002)
            self.hear()

    def key_of(self, name: str, window="0") -> int:
        return next((k for k, n in self.trees[window].tree.items() if n["name"] == name), 0) if window in self.trees else 0

    def node(self, name: str, window="0"):
        return self.trees[window].tree.get(self.key_of(name, window))


def reader(path: Path, folder: Path) -> None:
    with tk05_x11.Server() as s:
        d = Desk(s, path, folder)
        d.say("can 0")
        s.settle(0.3)
        d.hear()
        assert not d.trees
        # It comes while the program runs, and hears everything once
        d.say("can 8")
        d.until(lambda: d.key_of("Save changes"))
        first = d.trees["0"]
        assert first.whole and first.title == "npkgui gallery" and len(first.tree) > 40, (first.whole, first.title, len(first.tree))
        # It presses a button, which is little to tell
        d.say("deed", 0, d.key_of("Save changes"), PRESS, 0)
        d.until(lambda: d.key_of("Pressed 1 times"))
        now = d.trees["0"]
        assert not now.whole and len(now.new) + len(now.gone) + len(now.moved) <= 4 and now.size < 700, (now.new, now.gone, now.moved, now.size)
        d.say("deed", 0, d.key_of("Volume"), NUMBER, 77)
        d.until(lambda: d.node("Volume")["number"] == 77)
        d.say("deed", 0, d.key_of("Mail"), TEXT, 0, 0, "ada@example.org")
        d.until(lambda: d.node("Mail")["value"] == "ada@example.org")
        d.say("deed", 0, d.key_of("Mail"), FOCUS, 0)
        d.until(lambda: d.trees["0"].focus == d.key_of("Mail"))
        assert d.node("Mail")["state"] & FOCUSED
        # What isn't there can't be used, and does no harm
        for deed in range(-1, 12):
            d.say("deed", 0, 12345, deed, 0)
            d.say("deed", 77, d.key_of("Mail"), deed, 0)
        # A second window has a tree of its own, and is gone when it is closed
        d.say("deed", 0, d.key_of("View"), PRESS, 0)
        d.until(lambda: d.key_of("Another window"))
        d.say("deed", 0, d.key_of("Another window"), PRESS, 0)
        d.until(lambda: len(d.trees) == 2, seconds=20)
        other = next(w for w in d.trees if w != "0")
        assert d.trees[other].title == "Another window" and d.node("Press", other), d.trees[other].title
        d.say("deed", other, d.key_of("Press", other), PRESS, 0)
        d.until(lambda: d.key_of("Pressed 2 times", other))
        d.say("deed", other, d.key_of("Close", other), PRESS, 0)
        d.until(lambda: d.closed == [other])
        # Nobody listens any more: nothing is said, and who comes later hears all of it again
        d.say("can 0")
        s.settle(0.3)
        d.hear()
        before = d.updates
        s.tool("mousemove", *[v + 60 for v in s.x.place(d.w)[:2]], "click", 1)
        s.settle(0.4)
        d.hear()
        assert d.updates == before
        d.say("can 8")
        d.until(lambda: d.updates > before)
        assert d.trees["0"].whole
    print("a screen reader comes, hears all of it once and then little, and uses what is there")


def looks(path: Path, folder: Path) -> None:
    with tk05_x11.Server() as s:
        d = Desk(s, path, folder)
        x, y, *_ = s.x.place(d.w)
        s.tool("mousemove", x + 899, y + 639)

        def at(px, py):
            b, g, r, _ = s.x.pixels(d.w, px, py, 1, 1)
            return r, g, b
        page, accent = (880, 600), (0, 0)
        # The main button, by its tree
        d.say("can 8")
        d.until(lambda: d.key_of("Save changes"))
        bx, by, bw, bh = d.node("Save changes")["box"]
        accent = (bx + 6, by + bh // 2)
        dark = at(*page)
        assert max(dark) < 60, dark
        d.say("look 2 0 0 0")
        d.until(lambda: min(at(*page)) > 200)
        d.say("look", 1, 0xE01B24, 0, 1)                                # dark again, and red
        d.until(lambda: at(*page) == dark)
        d.until(lambda: at(*accent)[0] > 180 and at(*accent)[1] < 60)
        d.say("look 1 0 1 0")
        d.until(lambda: at(*page) == (0, 0, 0))
    print("the desktop says how everything should look: light, dark, with strong contrast, and with a colour of somebody's own")


def inspector(path: Path, folder: Path) -> None:
    """WP-TK-27 (AT-TK-18, AT-TK-24): F12 shows what frames cost, and then every box; that is seen by nobody else, and nothing moves because of it"""
    with tk05_x11.Server() as s:
        d = Desk(s, path, folder)
        x, y, *_ = s.x.place(d.w)
        s.tool("mousemove", x + 60, y + 194, "click", 1, "mousemove", x + 300, y + 130)          # a page on which nothing moves
        d.say("can 8")
        d.until(lambda: next((True for n in d.trees.get("0", Told({}, [])).tree.values() if n["role"] == "heading" and n["name"] == "Colours"), False))

        def seen():
            data = s.x.pixels(d.w, 0, 0, 900, 640)
            return [data[i:i + 3600] for i in range(0, len(data), 3600)]

        def stays():
            """Until it is the same twice"""
            before = None
            for _ in range(100):
                time.sleep(0.1)
                now = seen()
                if now == before:
                    return now
                before = now
            raise AssertionError("it never rests")
        plain, tree = stays(), dict(d.trees["0"].tree)
        s.tool("key", F12)
        d.until(lambda: seen() != plain)
        figures = stays()
        # Only its own corner is another one
        assert all(a[:4 * 560] == b[:4 * 560] for a, b in zip(plain, figures)) and plain[400:] == figures[400:]
        ticks = lambda: sum(map(int, Path(f"/proc/{d.p.pid}/stat").read_text().rsplit(")")[-1].split()[11:13]))
        work = ticks()
        time.sleep(1)
        assert ticks() - work <= 2, ticks() - work
        s.tool("key", F12)
        d.until(lambda: seen() != figures)
        boxes = stays()
        assert sum(a != b for a, b in zip(figures[400:], boxes[400:])) > 100
        d.hear()
        now = d.trees["0"].tree
        assert now == tree, [(now.get(k), tree.get(k)) for k in {**now, **tree} if now.get(k) != tree.get(k)][:3]
        s.tool("key", F12)
        d.until(lambda: seen() == plain)
    print("F12 shows what frames cost and every box, and nothing of it is heard or costs anything while nothing happens")


def dialogs(path: Path, folder: Path) -> None:
    (folder / "some").mkdir(exist_ok=True)
    (folder / "some" / "long.npk").write_text("".join(f"// line {n}\n" for n in range(200000)))
    opener = folder / "bin" / "xdg-open"
    opener.parent.mkdir(exist_ok=True)
    opener.write_text(f"#!/bin/sh\necho \"$#\" \"$1\" >> {folder}/opened\n")
    opener.chmod(opener.stat().st_mode | stat.S_IXUSR)
    with tk05_x11.Server() as s:
        d = Desk(s, path, folder)
        d.say("can 15")
        d.until(lambda: d.key_of("File"))
        s.tool("key", "ctrl+o")
        d.until(lambda: any(w[1] == "18" for w in d.wishes))
        window, _, number, how, handle, text = next(w for w in d.wishes if w[1] == "18")
        assert how == "0" and handle == f"x11:{d.w:x}" and text == f"Open a file\\n{folder}\\n", (how, handle, text)
        d.say("answer", window, number, 0, folder / "some" / "long.npk")
        d.until(lambda: d.key_of("long.npk"))
        assert d.node("long.npk")["value"].startswith("// line 0|// line 1|"), d.node("long.npk")["value"][:60]
        # All of it, by the keyboard: it was read by a thread while the window went on
        s.tool("windowfocus", "--sync", d.w)
        d.say("deed", 0, d.key_of("long.npk"), FOCUS, 0)
        d.until(lambda: d.trees["0"].focus == d.key_of("long.npk"))
        d.until(lambda: not d.key_of("Reading the file"))
        s.tool("key", "ctrl+End")
        d.until(lambda: d.node("long.npk")["value"].endswith("// line 199998|// line 199999|"))
        assert len(d.node("long.npk")["value"]) <= 24576
        # An input method takes some keys for itself
        d.say("keys 1")
        s.settle(0.2)
        s.tool("type", "xyx")
        d.until(lambda: d.node("long.npk")["value"].endswith("// line 199999|y"))
        d.say("keys 0")
        s.settle(0.2)
        # A link
        s.tool("key", F1)
        d.until(lambda: d.key_of("npkgui on GitHub"))
        d.say("deed", 0, d.key_of("npkgui on GitHub"), PRESS, 0)
        d.until(lambda: (folder / "opened").exists() and (folder / "opened").read_text().endswith("\n"))
        assert (folder / "opened").read_text() == "1 https://github.com/shaglama/npkgui\n"
        children = subprocess.run(["ps", "--ppid", str(d.p.pid), "-o", "stat="], stdout=subprocess.PIPE, text=True).stdout.split()
        assert not [c for c in children if "Z" in c], children
        s.x.tell(d.w, "WM_PROTOCOLS", s.x.atom("WM_DELETE_WINDOW"), 0)
        d.until(lambda: d.p.poll() is not None)
        assert d.p.returncode == 0, d.p.returncode
    print("the desktop's dialog gives a file of 200,000 lines, an input method gets keys first, and a link goes to who opens links")


def main() -> None:
    path = Path(f"{program.prefix}.O2")
    for n, part in enumerate((reader, looks, inspector, dialogs)):
        folder = program.folder / f"home{n}"
        folder.mkdir()
        part(path, folder)
    print("WP-TK-39 PASS: what a desktop has beside windows")


if __name__ == "__main__":
    main()
