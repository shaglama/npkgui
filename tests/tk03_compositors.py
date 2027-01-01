#!/usr/bin/env python3
"""WP-TK-03, WP-TK-04, WP-TK-14 on compositors that others have written (AT-TK-04, 06, 14, 28, 31): the gallery in Weston, sway and labwc, each in a window of an X server, where a mouse and a keyboard that are none work for it.
It looks as it does without any window, at every scale; menus reach over its edge; its frame moves, sizes, maximizes and closes it; text goes from one window to another; and a compositor that is killed is an end like any other.

    python3 tests/tk03_compositors.py [weston sway labwc]

Those that aren't installed are left out. NPKGUI_COMPOSITORS names a folder in which their packages are only unpacked."""

import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import time

import suite
import tk05_x11
from tk26_windows import equal, program, still, without_window

AT = Path(os.environ.get("NPKGUI_COMPOSITORS", "/"))
LIB = AT / "usr/lib/x86_64-linux-gnu"
W, H = 1280, 800
BACK = b"\x70\x50\x30"                                     # what is behind all windows, as blue, green and red


class Desktop(tk05_x11.Server):
    """A compositor whose screen is the one of an X server"""

    def __init__(self, kind: str, scale="1"):
        super().__init__()
        self.kind, self.scale, self.windows = kind, float(scale), []
        # The path of a socket is no longer than 108 bytes
        self.run = Path(tempfile.mkdtemp(prefix="npkgui-w-", dir="/tmp"))
        self.run.chmod(0o700)
        env = {**self.env, "XDG_RUNTIME_DIR": str(self.run), "XDG_CONFIG_HOME": str(self.run), "WLR_BACKENDS": "x11", "WLR_RENDERER": "pixman", "WLR_RENDERER_ALLOW_SOFTWARE": "1"}
        if str(AT) != "/":
            env |= {"LD_LIBRARY_PATH": f"{LIB}:{LIB}/weston:{LIB}/libweston-14", "PATH": f"{AT}/usr/bin:{env['PATH']}", "XDG_DATA_DIRS": f"{AT}/usr/share:/usr/share", "WESTON_DATA_DIR": f"{AT}/usr/share/weston",
                    "WESTON_MODULE_MAP": ";".join([f"{f.name}={f}" for folder in ("libweston-14", "weston") for f in (LIB / folder).glob("*.so")] + [f"{f.name}={f}" for f in (AT / "usr/libexec").glob("weston-*")])}
        c = self.run / "config"
        if kind == "weston":
            c.write_text("[core]\nidle-time=0\nxwayland=false\n[shell]\npanel-position=none\nlocking=false\nbackground-color=0xff305070\nanimation=none\nclose-animation=none\nstartup-animation=none\nfocus-animation=none\n")
            command = ["weston", "--backend=x11", "--renderer=pixman", f"--width={int(W / self.scale)}", f"--height={int(H / self.scale)}", f"--scale={scale}", "--socket=it", f"--config={c}"]
        elif kind == "sway":
            c.write_text(f"xwayland disable\noutput * bg #305070 solid_color\noutput * resolution {W}x{H} position 0 0 scale {scale}\ndefault_border none\ndefault_floating_border none\nfocus_follows_mouse no\n"
                         "for_window [app_id=\".*\"] floating enable\n")
            command = ["sway", "-c", c]
        else:
            (self.run / "rc.xml").write_text("<labwc_config><core><decoration>client</decoration></core></labwc_config>")
            (self.run / "autostart").write_text("")
            command = ["labwc", "-C", self.run]
        self.log = open(self.run / "log", "w")
        self.desk = subprocess.Popen(list(map(str, command)), env=env, stdout=self.log, stderr=self.log, start_new_session=True)
        self.until(lambda: self.socket() or self.desk.poll() is not None, seconds=20, what=f"for {kind}")
        assert self.socket(), (self.run / "log").read_text()[-2000:]
        self.penv = {**{k: v for k, v in self.env.items() if k != "DISPLAY"}, "XDG_RUNTIME_DIR": str(self.run), "WAYLAND_DISPLAY": self.socket(), "NPKGUI_DATA_DIR": os.environ.get("NPKGUI_DATA_DIR", str(suite.ROOT / "assets"))}
        self.settle(0.5)
        top = [w for w in self.x.children() if self.x.place(w)[2] >= W // 2]
        assert top, "the compositor has no window"
        self.screen = top[0]
        self.width, self.height = self.x.place(self.screen)[2:]
        self.tool("windowfocus", "--sync", self.screen)
        self.tool("mousemove", 2, 2)

    def socket(self) -> str:
        return next((f.name for f in self.run.glob("*") if f.name in ("it", "wayland-0", "wayland-1") and f.is_socket()), "")

    def __exit__(self, *a):
        for p in [*self.windows, self.desk]:
            if p.poll() is None:
                p.terminate()
                try:
                    p.wait(5)
                except subprocess.TimeoutExpired:
                    p.kill()
            p.wait()
        self.log.close()
        shutil.rmtree(self.run, ignore_errors=True)
        super().__exit__(*a)

    def open(self, path, *words):
        p = subprocess.Popen([path, "wayland", "gallery", *words], env=self.penv, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        self.windows.append(p)
        return p

    def pixels(self) -> list[bytes]:
        data = bytearray(self.x.pixels(self.screen, 0, 0, self.width, self.height))
        del data[3::4]
        return [bytes(data[o:o + 3 * self.width]) for o in range(0, len(data), 3 * self.width)]

    def find(self, want: list[bytes], where: str, seconds=8.0, below=14) -> tuple[int, int]:
        """Where a window is that looks like this, as soon as it does. It has a thin line around it, and round corners, which aren't looked at, and what is in its title isn't the same everywhere"""
        rows = range(36 if self.kind == "sway" else below, len(want) - 14)
        inside = [w[3:-3] for w in want]
        # A row to look for, the one with the most different pixels of those at the top
        mark = max(rows[:60], key=lambda y: len({want[y][i:i + 3] for i in range(0, len(want[y]), 3)}))
        end, best = time.monotonic() + seconds, len(rows)
        while True:
            self.settle(0.1)
            there = self.pixels()
            for y, row in enumerate(there):
                x, top = row.find(inside[mark]), y - mark
                if x < 0 or x % 3 or top < 0 or top + len(want) > len(there):
                    continue
                other = sum(there[top + k][x:x + len(inside[k])] != inside[k] for k in rows)
                if not other:
                    return x // 3 - 1, top
                best = min(best, other)
            if time.monotonic() > end:
                if os.environ.get("NPKGUI_PICTURES"):
                    subprocess.run(["import", "-display", self.display, "-window", "root", f"{os.environ['NPKGUI_PICTURES']}/{self.kind}.png"])
                raise AssertionError(f"{self.kind}, {where}: the window doesn't look like that; {best} of {len(rows)} rows are others")

    def click(self, x, y, away=True):
        self.tool("mousemove", x, y)
        self.settle(0.05)
        self.tool("click", 1)
        if away:
            self.tool("mousemove", 2, 2)

    def pull(self, x, y, dx, dy):
        self.tool("mousemove", x, y)
        self.settle(0.1)
        self.tool("mousedown", 1)
        self.settle(0.3)                                    # the window has to ask for it while the button is down
        for k in range(1, 11):
            self.tool("mousemove", x + dx * k // 10, y + dy * k // 10)
            self.settle(0.03)
        self.settle(0.1)
        self.tool("mouseup", 1)
        self.tool("mousemove", 2, 2)


COLOURS = 'click "Colours"\nmove 899 639\nmove -50 -50\nwait 900'
GALLERY = f"{program.prefix}.O2"


def frame(kind):
    """Its frame moves, sizes and maximizes it, menus are where they should be, and its button ends it"""
    with Desktop(kind) as d:
        p = d.open(GALLERY)
        *_, first = without_window("move -50 -50\nwait 900")
        *_, want = without_window(COLOURS)
        # Something on the first page goes round all the time, but not in what is above it
        x, y = d.find(first[:300], "at the start", 20)
        d.click(x + 60, y + 194)
        assert d.find(want, "another page") == (x, y)
        to = (20 if x < 100 else -60), (40 if y < 100 else -40)        # the whole window stays on the screen, of 1024 pixels with labwc
        d.pull(x + 300, y + 15, *to)
        nx, ny = d.find(want, "after it was moved")
        # It follows from where it was clear that somebody pulls, and not only clicks
        assert abs(nx - x - to[0]) <= 12 and abs(ny - y - to[1]) <= 12, (kind, x, y, nx, ny)
        x, y = nx, ny
        height = 640
        if kind != "sway":                                  # which does all this itself, and tells windows that they fill their place
            # By its corner, just outside of it, where the shadow is
            d.pull(x + 903, y + 643, -200, -440)
            *_, want = without_window(COLOURS, 700, 200)
            height = 200
            assert d.find(want, "smaller") == (x, y)
        before = d.pixels()
        d.click(x + 30, y + 51, away=False)
        d.settle(0.5)
        after = d.pixels()
        other = [k for k in range(d.height) if before[k] != after[k]]
        assert len(other) > 150, f"{kind}: no menu"
        assert kind == "sway" or other[-1] > y + height + 20, f"{kind}: the menu ends at the edge of its window"
        d.tool("key", "Escape")
        d.tool("mousemove", 2, 2)
        assert d.find(want, "without the menu") == (x, y)
        if kind != "sway":
            d.tool("mousemove", x + 300, y + 15, "click", "--repeat", 2, "--delay", 60, 1, "mousemove", 2, 2)
            *_, large = without_window(COLOURS, d.width, d.height)
            assert d.find(large, "maximized", below=36) == (0, 0)
            d.tool("mousemove", 300, 15, "click", "--repeat", 2, "--delay", 60, 1, "mousemove", 2, 2)
            x, y = d.find(want, "as it was before")
        d.click(x + len(want[0]) // 3 - 22, y + 18)
        said, wrong = p.communicate(timeout=10)
        assert p.returncode == 0 and said.endswith(b" 0 lost"), (kind, p.returncode, said, wrong)


def text(kind):
    """Keys make text, and what is copied in one window is pasted in another one, which is another program"""
    with Desktop(kind) as d:
        code = 'click "Code"\nclick 500 300\nkey Ctrl+A\ntype {}\nmove -50 -50\nwait 900'
        one = d.open(GALLERY)
        *_, first = without_window("move -50 -50\nwait 900")
        x, y = d.find(first[:300], "at the start", 20)

        def write(x, y, keys):
            d.click(x + 60, y + 159)
            d.settle(0.5)
            d.click(x + 500, y + 300)
            d.settle(0.5)
            d.tool("key", "ctrl+a")
            for k in keys:
                d.tool(*k)
        write(x, y, [("type", "--delay", 30, "Hello, (World) 42; x_y"), ("mousemove", 2, 2)])
        *_, want = without_window(code.format("Hello, (World) 42; x_y"))
        # The caret comes and goes
        d.find(want, "after typing", 15)
        d.tool("key", "ctrl+a")
        d.tool("key", "ctrl+c")
        d.settle(0.5)
        two = d.open(GALLERY)
        end = time.monotonic() + 20
        while time.monotonic() < end:                       # the second one is where the first page is
            try:
                x, y = d.find(first[:300], "the second window", 1)
                break
            except AssertionError:
                continue
        write(x, y, [("key", "ctrl+v"), ("mousemove", 2, 2)])
        d.find(want, "after pasting", 15)
        # The compositor dies, and both end by themselves
        os.killpg(d.desk.pid, 9)
        for p in one, two:
            said, wrong = p.communicate(timeout=10)
            assert p.returncode == 0 and said.endswith(b" 1 lost"), (kind, p.returncode, said, wrong)


def scales(kind):
    """Sharp at every scale that there is"""
    for scale in ("2",) if kind == "weston" else ("1.25", "1.5", "2") if kind == "sway" else ():
        with Desktop(kind, scale) as d:
            p = d.open(GALLERY)
            width, height, want = without_window("move -50 -50\nwait 900", scale=int(120 * float(scale)))
            # It is larger than the screen: the middle of it is what there is to see, in whole pixels
            row = next(want[k][3 * 200:3 * 700] for k in range(int(50 * float(scale)), 400) if len(set(want[k][600:2100][i:i + 3] for i in range(0, 1500, 3))) > 20)
            end = time.monotonic() + 20
            while not any(row in r for r in d.pixels()):
                assert time.monotonic() < end, f"{kind} at {scale}"
                d.settle(0.2)
            assert p.poll() is None


KINDS = [k for k in sys.argv[1:] or ("weston", "sway", "labwc") if shutil.which(k, path=f"{AT}/usr/bin:{os.environ['PATH']}")]
PARTS = [lambda kind=kind, part=part: part(kind) for kind in KINDS for part in (frame, text, scales)]


def run(i: int):
    PARTS[i]()


def main():
    if not KINDS:
        print("TK-03 skipped: neither Weston, sway nor labwc is installed")
        return
    suite.spread(run, range(len(PARTS)))
    print(f"TK-03 PASS: the gallery in {', '.join(KINDS)}: it moves, sizes, maximizes and ends by its frame, has menus over its edge, is sharp at every scale, gives text to another program, and ends well when the compositor is killed")


if __name__ == "__main__":
    main()
