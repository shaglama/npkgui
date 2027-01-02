#!/usr/bin/env python3
"""WP-TK-26, 29 (AT-TK-34) -- a program that draws by itself and asks before it goes (tests/drawer_player.npk), in a window of X: its glyphs are those of the toolkit, what blinks with a caret comes and goes with it, keys say what they are
without modifiers and which locks are on, the window gets the size that the program asks for, and the fonts of the machine are found while it runs."""

from concurrent.futures import ThreadPoolExecutor
import os
from pathlib import Path
import shutil
import subprocess
import time

import suite
import tk05_x11

program = suite.Program(suite.ROOT / "tests/drawer_player.npk")
FONT = next((suite.CACHE / "assets/firacode").glob("*.ttf"))
WHITE, INK, RED, GREEN = b"\xff\xff\xff", b"\0\0\0", b"\xff\0\0", b"\0\xff\0"
F2, F3, CAPS, NUM = 68, 69, 66, 77        # key codes: by their names xdotool would press Alt as well


class Window(tk05_x11.Server):
    def begin(self, path, **env):
        fonts = {"XDG_DATA_HOME": str(self.folder / "data"), "XDG_CACHE_HOME": str(self.folder / "cache"), "XDG_DATA_DIRS": "/nowhere", "NPKGUI_DATA_DIR": str(suite.ROOT / "assets"), "NPKGUI_RENDERER": "processor"}
        self.player = subprocess.Popen([path], stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE, env={**self.env, **fonts, **env, "DBUS_SESSION_BUS_ADDRESS": "unix:path=/nowhere"})
        os.set_blocking(self.player.stdout.fileno(), False)
        self.w = 0
        self.until(lambda: self.named("ready"), "for the window", 20)
        self.w = self.named("ready")
        self.tool("windowfocus", "--sync", self.w)
        self.until(lambda: self.part(0, 0, 1, 1) == [[WHITE]], "for a picture")

    def until(self, done, what="", seconds=10.0):
        end = time.monotonic() + seconds
        while not (v := done()):
            assert time.monotonic() < end, f"waited in vain {what}"
            time.sleep(0.005)
        return v

    def named(self, name):
        return self.x.find(name)

    def title(self):
        return self.x.prop(self.w, "_NET_WM_NAME")[1].decode()

    def part(self, x, y, width, height):
        """Rows of pixels in the box that the program draws in, red, green and blue"""
        b = self.x.pixels(self.w, x, 36 + y, width, height)
        return [[b[i:i + 3][::-1] for i in range(4 * width * r, 4 * width * (r + 1), 4)] for r in range(height)]

    def key(self, *keys):
        self.tool("key", *keys)


def ink(rows):
    """What isn't white, without the white around it"""
    there = [r for r in range(len(rows)) if any(p != WHITE for p in rows[r])]
    across = [c for c in range(len(rows[0])) if any(row[c] != WHITE for row in rows)]
    return [row[across[0]:across[-1] + 1] for row in rows[there[0]:there[-1] + 1]] if there else []


def draws(path):
    with Window() as s:
        s.begin(path)
        # The same text, set by the toolkit and laid out by the program
        ours, its = ink(s.part(0, 60, 100, 30)), ink(s.part(0, 0, 100, 30))
        assert ours == its and len(ours[0]) > 60, (len(ours), len(its))
        red = s.part(198, 8, 24, 24)
        assert all(red[y][x] == (RED if 2 <= x < 22 and 2 <= y < 22 else WHITE) for y in range(24) for x in range(24))
        picture = s.part(248, 8, 36, 36)
        inside, outside = picture[18][18], {picture[y][x] for y in range(36) for x in range(36) if not (2 <= x < 34 and 2 <= y < 34)}
        assert outside == {WHITE} and inside not in (WHITE, INK) and all(picture[y][x] == inside for y in range(3, 33) for x in range(3, 33)), inside
        # A caret, and what comes and goes with it
        seen = set()
        end = time.monotonic() + 2.4
        while time.monotonic() < end:
            p = s.part(198, 58, 90, 24)
            seen.add((p[3][3], p[9][9], p[9][19], p[9][70]))
            time.sleep(0.01)
        assert seen == {(GREEN, INK, INK, INK), (WHITE, WHITE, WHITE, INK)}, seen


def hears(path):
    with Window() as s:
        s.begin(path)

        def said(keys, want):
            s.key(*keys)
            s.until(lambda: s.title() == want, f"for {want}: there is {s.title()}")
        said(["a"], "key 97 base 97 bare 97 locks 0")
        said(["shift+a"], "key 65 base 97 bare 97 locks 0")
        s.key(CAPS)
        said(["a"], "key 65 base 97 bare 97 locks 1")
        s.key(NUM)
        said(["shift+b"], "key 98 base 98 bare 98 locks 3")
        s.key(CAPS, NUM)
        said(["ctrl+b"], "key 98 base 98 bare 98 locks 0")
        # Another layout: what stands on the key is a letter of that, and the base key stays what it is on an English one
        if shutil.which("setxkbmap") and shutil.which("xkbcomp"):
            subprocess.run(["setxkbmap", "ru"], env=s.env, check=True)
            time.sleep(0.2)
            s.tool("key", 54)               # the key of c
            s.until(lambda: s.title().startswith("key 1747 base 99 bare 1747"), f"for a letter of another layout: {s.title()}")
        # The size that the program asks for
        s.key(F2)
        s.until(lambda: s.x.place(s.w)[2:] == (500, 420), "for another size")
        s.until(lambda: s.part(0, 0, 1, 1) == [[WHITE]], "for a picture")


def asks(path):
    for how in ("desktop", "title bar", "program"):
        with Window() as s:
            s.begin(path)

            def wanted():
                if how == "desktop":
                    s.x.tell(s.w, "WM_PROTOCOLS", s.x.atom("WM_DELETE_WINDOW"), 0)
                    s.x.sync()
                elif how == "title bar":
                    s.tool("mousemove", "--window", s.w, 400 - 18, 18, "sleep", 0.05, "click", 1)
                else:
                    s.key(F3)
            # Once asked and kept, and asked again. What is behind the question is darker
            for n in (1, 2):
                wanted()
                s.until(lambda: s.title() == f"asked {n}", f"for question {n} by the {how}")
                s.until(lambda: s.part(0, 0, 1, 1) != [[WHITE]], "for the question")
                time.sleep(0.2)
                assert s.player.poll() is None and s.x.find(f"asked {n}"), how
                if n == 1:
                    s.key("Escape")
                    s.until(lambda: s.part(0, 0, 1, 1) == [[WHITE]], "for the end of the question")
            s.key("shift+Tab", "Return")
            s.until(lambda: s.player.poll() is not None, "for the end")
            assert s.player.returncode == 0


def finds(path):
    with Window() as s, Window() as later:
        # Without the font
        s.begin(path)
        without = ink(s.part(0, 110, 120, 30))
        # It is there, but nobody has looked for it before
        folder = later.folder / "data/fonts/some"
        folder.mkdir(parents=True)
        shutil.copy(FONT, folder)
        later.begin(path)
        later.until(lambda: ink(later.part(0, 110, 120, 30)) not in ([], without), "for the font of this machine", 20)
        later.until((later.folder / "cache/npkgui/fonts-1.index").exists, "for what is kept about fonts")
        found = ink(later.part(0, 110, 120, 30))
        assert ink(s.part(0, 110, 120, 30)) == without
        # And at rest afterwards
        at = lambda: sum(map(int, Path(f"/proc/{s.player.pid}/stat").read_text().rsplit(")", 1)[1].split()[11:13]))
        time.sleep(0.3)
        before = at()
        time.sleep(1)
        assert at() - before <= 10, at() - before
        # The next time it is known from the beginning
        later.player.terminate()
        later.player.wait()
        later.player.stdin.close()
        later.player.stdout.close()
        later.begin(path)
        later.until(lambda: ink(later.part(0, 110, 120, 30)) == found, "for the same font")


def main():
    with ThreadPoolExecutor(4) as pool:
        jobs = [(part.__name__, level, pool.submit(part, f"{program.prefix}.{level}")) for part in (draws, hears, asks, finds) for level in suite.LEVELS]
        bad = []
        for name, level, job in jobs:
            try:
                job.result()
            except Exception as e:
                bad.append(f"{name} ({level}): {type(e).__name__} {e}")
    assert not bad, "\n".join(bad)
    print("TK-26 PASS: a program that draws by itself, and asks before it goes")


if __name__ == "__main__":
    main()
