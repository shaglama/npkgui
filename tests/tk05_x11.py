"""WP-TK-05, WP-TK-14, WP-TK-16 (AT-TK-07, AT-TK-14, AT-TK-16) -- windows of a real X server: what its programs and its window manager see of them, and what they do to them. No request may be a mistake."""

import concurrent.futures
import os
from pathlib import Path
import random
import shutil
import struct
import subprocess
import sys
import tempfile
import time
import traceback
import urllib.parse

import suite
from x_mock import XMock, scroll_classes
from x_side import X

program = suite.Program(suite.ROOT / "tests/host_player.npk")
keys = suite.Program(suite.ROOT / "tests/keymap_player.npk")
WM = os.environ.get("NPKGUI_OPENBOX") or shutil.which("openbox")


def plain(text) -> str:
    return "".join(chr(c) if 32 < c < 127 and c != 37 else f"%{c:02x}" for c in (text.encode() if isinstance(text, str) else text))


def given(line) -> bytes:
    return urllib.parse.unquote_to_bytes(line[2]["text"])


class Server:
    """An X server with nobody else on it, a client that looks, and the player."""

    def __init__(self, *options, cookie=None):
        self.folder = Path(tempfile.mkdtemp(prefix="npkgui-x-"))
        if cookie:
            (self.folder / "auth").write_bytes(struct.pack(">HH", 65535, 0) + struct.pack(">H", 0) + struct.pack(">H", 18) + b"MIT-MAGIC-COOKIE-1" + struct.pack(">H", 16) + cookie)
            options = ("-auth", self.folder / "auth", *options)
        # A number of our own: two servers that look for a free one at the same moment take each other's socket away
        for _ in range(20):
            self.number = random.SystemRandom().randint(200, 9000)
            self.files = [Path(f"/tmp/.X11-unix/X{self.number}"), Path(f"/tmp/.X{self.number}-lock")]
            if any(f.exists() for f in self.files):
                continue
            self.server = subprocess.Popen(["Xvfb", f":{self.number}", "-screen", "0", "1280x800x24", "-nolisten", "tcp", "-noreset", "-dpi", "96", *map(str, options)], stderr=subprocess.DEVNULL)
            end = time.monotonic() + 20
            while not self.files[0].exists() and self.server.poll() is None and time.monotonic() < end:
                time.sleep(0.01)
            if self.server.poll() is None:
                break
        self.display = f":{self.number}"
        self.env = {**{k: v for k, v in os.environ.items() if k not in ("WAYLAND_DISPLAY", "XAUTHORITY", "DESKTOP_STARTUP_ID")}, "DISPLAY": self.display, "HOME": str(self.folder), "XCOMPOSEFILE": "/nowhere", "XCURSOR_THEME": "no-such-theme"}
        self.player, self.text, self.lines, self.others = None, b"", [], []
        self.x = None if cookie else X(self.display)

    def __enter__(self):
        return self

    def __exit__(self, *_):
        for p in [self.player, *self.others, self.server]:
            if p:
                if p.poll() is None:
                    p.terminate()
                p.wait()
        for f in self.files:                            # of a server that was killed
            f.unlink(missing_ok=True)
        if self.player:
            self.player.stdin.close()
            self.player.stdout.close()
        if self.x:
            self.x.close()
        shutil.rmtree(self.folder)

    def start(self, path, line="open 400 300 framed", env=None):
        self.player = subprocess.Popen([path, "x11"], stdin=subprocess.PIPE, stdout=subprocess.PIPE, env={**self.env, **(env or {})})
        os.set_blocking(self.player.stdout.fileno(), False)
        if line:
            self.say(line)
            self.until(lambda: any(l[0] == "MayDraw" for l in self.lines), what="for a window")
            self.settle()
            self.w = self.x.find("Host player")
            assert self.w

    def other(self, *command):
        self.others.append(subprocess.Popen(command, env=self.env, stderr=subprocess.DEVNULL, stdout=subprocess.DEVNULL))

    def tool(self, *words):
        subprocess.run(["xdotool", *map(str, words)], env=self.env, check=True)

    def say(self, line):
        self.player.stdin.write(line.encode() + b"\n")
        self.player.stdin.flush()

    def read(self):
        if not self.player:
            return
        try:
            self.text += os.read(self.player.stdout.fileno(), 1 << 20)
        except BlockingIOError:
            return
        *whole, self.text = self.text.split(b"\n")
        for l in whole:
            w = l.decode().split(" ")
            self.lines.append([w[0], int(w[1]) if len(w) > 1 and w[1].lstrip("-").isdigit() else None, {k: (v if k == "text" else int(v)) for k, _, v in (x.partition("=") for x in w[2:] if "=" in x)}])

    def heard(self, kind=None):
        out = [l for l in self.lines if kind in (None, l[0])]
        self.lines = [l for l in self.lines if kind not in (None, l[0])]
        return out

    def until(self, done, seconds=5.0, what=""):
        end = time.monotonic() + seconds
        while not done():
            self.read()
            if time.monotonic() > end:
                raise AssertionError(f"waited in vain {what}; the last lines: {self.lines[-4:]}")
            time.sleep(0.002)

    def wait_for(self, kind, n=1, **kw):
        self.until(lambda: sum(l[0] == kind for l in self.lines) >= n, **kw, what=f"for {kind}")
        return self.heard(kind)

    def settle(self, seconds=0.06):
        end = time.monotonic() + seconds
        while time.monotonic() < end:
            self.read()
            time.sleep(0.005)

    def done(self):
        """It ends well, and the server has understood everything."""
        self.say("quit")
        self.until(lambda: self.player.poll() is not None)
        self.read()
        assert self.player.returncode == 0 and self.heard("mistakes")[0][2]["a"] == 0, self.lines[-3:]


def all_of(s: Server, colour: bytes, width: int, height: int):
    """Everything of the window has this colour, as soon as a busy machine gets there"""
    def is_so():
        data = s.x.pixels(s.w, 0, 0, width, height)
        return len(data) == 4 * width * height and all(data[i::4] == colour[i:i + 1] * (width * height) for i in range(3))
    s.until(is_so, seconds=10, what=f"for a window of {width} x {height} that is {colour} everywhere")


def cookies(path):
    secret = bytes(range(16))
    with Server(cookie=secret) as s:
        for name, data, good in (("none", b"", False), ("wrong", struct.pack(">HHHH", 65535, 0, 0, 18) + b"MIT-MAGIC-COOKIE-1" + struct.pack(">H", 16) + bytes(16), False), ("right", (s.folder / "auth").read_bytes(), True),
                                 ("many", b"".join(struct.pack(">HH", 256, 4) + b"else" + struct.pack(">H", len(n)) + n + struct.pack(">H", 18) + b"MIT-MAGIC-COOKIE-1" + struct.pack(">H", 16) + c for n, c in ((b"9", bytes(16)), (s.display[1:].encode(), secret))), True),
                                 ("damaged", b"\1\0\xff\xff", False)):
            (s.folder / name).write_bytes(data)
            s.start(path, line="", env={"XAUTHORITY": str(s.folder / name)})
            if good:
                s.say("open 50 50")
                s.wait_for("MayDraw")
                s.done()
            else:
                s.until(lambda: s.player.poll() is not None)
                s.read()
                assert s.player.returncode == 3, name
            s.heard()
            s.player.stdin.close()
            s.player.stdout.close()


def window(path):
    with Server() as s:
        root = X(s.display)
        root.ask(2, 0, struct.pack("<III", root.root, 2048, 0x480000))             # what is sent to the window manager
        s.start(path, env={"DESKTOP_STARTUP_ID": "start-7-of-somebody-who-has-begun-it"})
        x, w = s.x, s.w
        assert x.prop(w, "WM_CLASS") == ("STRING", b"npkgui.host_player\0npkgui.host_player\0") and x.numbers(w, "_NET_WM_PID") == [s.player.pid] and x.prop(w, "_NET_STARTUP_ID")[1] == b"start-7-of-somebody-who-has-begun-it"
        assert {x.name(a) for a in x.numbers(w, "WM_PROTOCOLS")} == {"WM_DELETE_WINDOW", "_NET_WM_PING", "_NET_WM_SYNC_REQUEST"} and x.numbers(w, "_MOTIF_WM_HINTS")[:3] == [2, 0, 1] and x.numbers(w, "XdndAware") == [5]
        hints = x.numbers(w, "WM_NORMAL_HINTS")
        assert hints[0] & 16 and hints[5:7] == [100, 80]
        text = b"".join(struct.unpack_from("<20s", root.wait(lambda m: m[0] & 127 == 33), 12)[0] for _ in range(2))
        assert text.startswith(b"remove: ID=start-7-of-somebody-who-ha")
        all_of(s, b"\x11\x22\x33", 400, 300)
        s.say(f"wish 0 title 0 {plain('Größe')}")
        s.until(lambda: x.prop(w, "_NET_WM_NAME") == ("UTF8_STRING", "Größe".encode()))
        # Another colour, and then something that covers it and goes
        s.say(f"colour 0 {0xFF00FF80}")
        s.until(lambda: x.pixels(w, 5, 5, 1, 1)[:3] == b"\x80\xff\0")
        over = x.window(0, 0, 200, 100)
        x.ask(8, 0, struct.pack("<I", over))
        x.sync()
        x.ask(4, 0, struct.pack("<I", over))
        x.sync()
        s.settle()
        all_of(s, b"\x80\xff\0", 400, 300)
        # Sizes, faster than anybody can draw
        rng = random.Random(1)
        for _ in range(80):
            size = rng.randint(1, 900), rng.randint(1, 700)
            x.resize(w, *size)
            x.sync()
            s.settle(rng.choice([0, 0, 0.01]))
        s.until(lambda: s.lines and [l for l in s.lines if l[0] == "Resized"][-1][2]["a"] == size[0])
        s.settle(0.15)
        all_of(s, b"\x80\xff\0", *size)
        # A window manager that waits for the picture of a size
        counter = x.numbers(w, "_NET_WM_SYNC_REQUEST_COUNTER")[0]
        sync = x.answer(x.ask(98, 0, struct.pack("<Hxx", 4) + b"SYNC"))[9]
        x.tell(w, "WM_PROTOCOLS", x.atom("_NET_WM_SYNC_REQUEST"), 0, 70000, 1)
        x.resize(w, 333, 222)
        x.sync()

        def value():
            return struct.unpack_from("<iI", x.answer(x.ask(sync, 5, struct.pack("<I", counter))), 8)
        s.until(lambda: value() == (1, 70000), what="for the counter")
        all_of(s, b"\x80\xff\0", 333, 222)
        # Is it alive, and would it go?
        x.tell(w, "WM_PROTOCOLS", x.atom("_NET_WM_PING"), 1234, w)
        ping = root.wait(lambda m: m[0] & 127 == 33 and struct.unpack_from("<I", m, 12)[0] == x.atom("_NET_WM_PING"))
        assert struct.unpack_from("<II", ping, 16) == (1234, w)
        x.tell(w, "WM_PROTOCOLS", x.atom("WM_DELETE_WINDOW"), 0)
        s.wait_for("CloseAsked")
        # What the window manager is asked
        for wish, kind, numbers in (("maximize 0", "_NET_WM_STATE", (2, x.atom("_NET_WM_STATE_MAXIMIZED_VERT"), x.atom("_NET_WM_STATE_MAXIMIZED_HORZ"))), ("full 0", "_NET_WM_STATE", (2, x.atom("_NET_WM_STATE_FULLSCREEN"), 0)), ("minimize 0", "WM_CHANGE_STATE", (3, 0, 0)),
                                    ("raise 0", "_NET_ACTIVE_WINDOW", (1,))):
            s.say(f"wish 0 {wish} -")
            m = root.wait(lambda m: m[0] & 127 == 33 and struct.unpack_from("<I", m, 8)[0] == x.atom(kind))
            assert struct.unpack_from(f"<{len(numbers)}I", m, 12) == numbers, (wish, struct.unpack_from("<5I", m, 12))
        for n in range(14):
            s.say(f"pointer 0 {n}")
        s.say("close 0")
        s.until(lambda: not x.find("Größe"))
        s.say("open 60 60")
        s.wait_for("MayDraw")
        s.done()
        root.close()


def poorly(path):
    """Servers that lack what makes it fast."""
    for options in (("-extension", "MIT-SHM"), ("-extension", "Present", "-extension", "RENDER"), ("-extension", "MIT-SHM", "-extension", "Present", "-extension", "SYNC", "-extension", "RANDR", "-extension", "XFIXES")):
        with Server(*options) as s:
            s.start(path)
            all_of(s, b"\x11\x22\x33", 400, 300)
            for k in range(5):
                s.say(f"colour 0 {0xFF000000 + k * 77}")
                s.until(lambda: s.x.pixels(s.w, 5, 5, 1, 1)[:2] == struct.pack("<H", k * 77))
            s.x.resize(s.w, 1200, 700)
            s.settle(0.3)
            all_of(s, struct.pack("<I", 4 * 77), 1200, 700)
            s.say("pointer 0 1")
            s.settle()
            s.done()


def input(path):
    with Server() as s:
        s.start(path)
        x, y, *_ = s.x.place(s.w)
        s.tool("mousemove", x + 100, y + 50)
        e = s.wait_for("PointerMove")[-1][2]
        assert (e["x"] // 64, e["y"] // 64) == (100, 50)
        s.tool("click", 1, "click", 3, "click", 4, "click", 5, "click", 7)
        s.wait_for("Wheel", 3)
        s.tool("mousedown", 1, "mousemove", x + 500, y + 50, "mouseup", 1)
        s.until(lambda: any(l[0] == "PointerLeave" for l in s.lines) and sum(l[0] == "ButtonUp" for l in s.lines) >= 3)
        got = [(l[0], l[2]["button"]) for l in s.heard() if l[0].startswith("Button")]
        assert got == [("ButtonDown", 1), ("ButtonUp", 1), ("ButtonDown", 3), ("ButtonUp", 3), ("ButtonDown", 1), ("ButtonUp", 1)], got
        s.tool("mousemove", x + 20, y + 20)
        s.tool("windowfocus", "--sync", s.w)
        s.wait_for("FocusIn")
        # Every letter as it is typed, those too for which the tool changes the keymap on its way, which takes it some time
        text = "Grüße, Zoë! 你好 €50 ∮ Ω {[|]} ~^`'\" done"
        for delay in (50, 300, 1500):
            s.tool("type", "--delay", delay, text)
            s.until(lambda: b"".join(given(l) for l in s.lines if l[0] == "KeyDown").endswith(b"done"))
            got = b"".join(given(l) for l in s.heard() if l[0] == "KeyDown").decode()
            # It lends a key to each rare character for so long, and on a busy machine that may be over before the program has asked what the key is now
            if got == text:
                break
        assert got == text, got
        # Held down
        s.tool("keydown", "b")
        s.until(lambda: sum(l[0] == "KeyDown" for l in s.lines) > 6)
        s.tool("keyup", "b")
        downs = s.heard("KeyDown")
        assert [l[2]["again"] for l in downs] == [0] + [1] * (len(downs) - 1) and {given(l) for l in downs} == {b"b"}
        s.settle()
        assert sum(l[0] == "KeyUp" for l in s.heard()) == 1
        s.tool("key", "ctrl+shift+p")
        e = [l[2] for l in s.wait_for("KeyDown", 3)][-1]
        assert (e["mods"], e["base"], e["text"]) == (5, ord("p"), ""), e
        # Keys that make one letter together
        subprocess.run(["setxkbmap", "us", "intl"], env=s.env, check=True)
        s.settle()
        s.heard()
        s.tool("key", "dead_acute", "e", "dead_acute", "space")
        s.until(lambda: sum(l[0] == "KeyUp" for l in s.lines) >= 4)
        assert b"".join(given(l) for l in s.heard("KeyDown")).decode() == "é'"
        # Two layouts
        subprocess.run(["setxkbmap", "us,ru", "-option", "grp:alt_shift_toggle"], env=s.env, check=True)
        s.settle()
        s.tool("key", "q")
        s.tool("key", "alt+shift+Shift_L", "keyup", "alt", "keyup", "shift")
        s.settle()
        s.tool("keydown", "alt", "keydown", "shift", "keyup", "shift", "keyup", "alt")
        s.settle()
        s.heard()
        s.tool("windowfocus", "--sync", s.x.root)
        s.wait_for("FocusOut")
        s.done()


PNG = b"\x89PNG\r\n\x1a\n\0\0\r\n" + bytes(range(256))


class Owner:
    """Somebody else with something to paste."""

    def __init__(self, s: Server, kinds: dict, selection="CLIPBOARD", pieces=0, targets=True, hangs=False):
        self.x, self.kinds, self.selection, self.pieces, self.targets, self.hangs = X(s.display), kinds, selection, pieces, targets, hangs
        self.asked = 0                                  # how often somebody wanted something
        self.w = self.x.window()
        self.x.own(selection, self.w)
        self.x.sync()

    def serve(self, n=2, most=None):
        """Answers as often as it is asked"""
        for _ in range(n):
            m = self.x.wait(lambda m: m[0] & 127 == 30)
            self.asked += 1
            _, _, to, _, target, prop = struct.unpack_from("<6I", m, 4)
            name = self.x.name(target)
            if self.hangs:
                continue
            if name == "TARGETS" and self.targets:
                atoms = [self.x.atom("TARGETS"), *map(self.x.atom, self.kinds)]
                self.x.ask(18, 0, struct.pack("<IIIBxxxI", to, prop, self.x.atom("ATOM"), 32, len(atoms)) + struct.pack(f"<{len(atoms)}I", *atoms))
                self.x.answer_selection(m, True)
            elif name in self.kinds:
                data = self.kinds[name]
                if not self.pieces:
                    self.x.ask(18, 0, struct.pack("<IIIBxxxI", to, prop, target, 8, len(data)) + data)
                    self.x.answer_selection(m, True)
                    continue
                self.x.ask(2, 0, struct.pack("<III", to, 2048, 0x400000))
                self.x.ask(18, 0, struct.pack("<IIIBxxxI", to, prop, self.x.atom("INCR"), 32, 1) + struct.pack("<I", 10))
                self.x.answer_selection(m, True)
                at, sent = 0, 0
                while True:
                    try:
                        self.x.wait(lambda m: m[0] & 127 == 28 and struct.unpack_from("<II", m, 4) == (to, prop) and m[16] == 1, seconds=1)
                    except AssertionError:
                        return sent                     # nobody takes it any more
                    piece = data[at:at + self.pieces] if most is None else (data if sent < most else b"")
                    self.x.ask(18, 0, struct.pack("<IIIBxxxI", to, prop, target, 8, len(piece)) + piece)
                    at, sent = at + len(piece), sent + len(piece)
                    if not piece:
                        break
                return sent
            else:
                self.x.answer_selection(m, False)
        self.x.sync()

    def close(self):
        self.x.close()


def pasting(path):
    with Server() as s:
        s.start(path)

        def paste(owner, n=2, wish="paste", **kw):
            s.say(f"wish 0 {wish} 0 -")
            result = owner.serve(n, **kw)
            return result
        o = Owner(s, {"UTF8_STRING": "one\r\ntwo ü".encode(), "STRING": b"no"})
        paste(o)
        assert given(s.wait_for("Paste")[0]).decode() == "one\ntwo ü"
        o.close()
        o = Owner(s, {"STRING": "Füße".encode("latin-1")}, selection="PRIMARY")
        paste(o, wish="paste_chosen")
        assert given(s.wait_for("Paste")[0]).decode() == "Füße"
        o.close()
        # Somebody who doesn't know how to say what there is
        o = Owner(s, {"UTF8_STRING": b"old"}, targets=False)
        paste(o)
        assert given(s.wait_for("Paste")[0]) == b"old"
        o.close()
        # A picture, for who wants one rather than a text, and where there is no text; nothing in it is touched
        for kinds, wanted in (({"UTF8_STRING": b"no", "image/png": PNG}, 1), ({"text/html": b"no", "image/png": PNG}, 0)):
            o = Owner(s, kinds)
            s.say(f"wish 0 paste {wanted} -")
            o.serve(2)
            assert given(s.wait_for("PastePicture")[0]) == PNG and not s.heard("Paste")
            o.close()
        # Much of it
        text = bytes(random.Random(5).choices(range(32, 127), k=1_500_000))
        o = Owner(s, {"text/plain;charset=utf-8": text}, pieces=100_000)
        paste(o)
        assert given(s.wait_for("Paste", seconds=10)[0]) == text
        o.close()
        # Somebody who never answers, and while nobody does, everything goes on
        o = Owner(s, {"UTF8_STRING": b"x"}, hangs=True)
        s.say("wish 0 paste 0 -")
        o.serve(1)
        began = time.monotonic()
        for k in range(8):
            t = time.monotonic()
            s.say(f"colour 0 {0xFF000000 + k + 1}")
            s.until(lambda: s.x.pixels(s.w, 1, 1, 1, 1)[0] == k + 1)
            assert time.monotonic() - t < 0.25
        assert time.monotonic() - began < 1.5
        o.close()
        o = Owner(s, {"UTF8_STRING": b"healthy"})
        paste(o)
        assert given(s.wait_for("Paste")[0]) == b"healthy"
        o.close()
        # Who has asked twice gets it twice, also when the second time comes before the first answer
        o = Owner(s, {"UTF8_STRING": b"again"})
        s.say("wish 0 paste 0 -")
        paste(o, 4)
        assert [given(e) for e in s.wait_for("Paste", 2)] == [b"again"] * 2
        o.close()
        # And those who never answer, however many, aren't waited for by what comes after them
        silent = Owner(s, {"UTF8_STRING": b"x"}, hangs=True)
        for _ in range(9):
            s.say("wish 0 paste 0 -")
        silent.serve(9)
        o, began = Owner(s, {"UTF8_STRING": b"healthy"}), time.monotonic()
        paste(o)
        assert given(s.wait_for("Paste")[0]) == b"healthy" and time.monotonic() - began < 1, time.monotonic() - began
        o.close()
        silent.close()
        # Somebody who never stops
        o = Owner(s, {"UTF8_STRING": b"z" * 250_000}, pieces=250_000)
        sent = paste(o, most=100 << 20)
        assert 64 << 20 <= sent <= 66 << 20, sent
        s.settle()
        assert not s.heard("Paste")
        o.close()
        s.done()


def copying(path):
    with Server() as s:
        s.start(path)
        small, large = "Größe ∮", "öäü" * 700_000
        for selection, wish, text in (("CLIPBOARD", "copy", small), ("PRIMARY", "copy_chosen", small), ("CLIPBOARD", "copy", large), ("CLIPBOARD", "copy_picture", PNG)):
            s.say(f"wish 0 {wish} 0 {plain(text)}")
            s.until(lambda: struct.unpack_from("<I", s.x.answer(s.x.ask(23, 0, struct.pack("<I", s.x.atom(selection)))), 8)[0] == s.w)
            x = X(s.display)
            to = x.window()
            s.settle()

            def get(target):
                x.convert(to, selection, target)
                m = x.wait(lambda m: m[0] & 127 == 31)
                if struct.unpack_from("<I", m, 20)[0] == 0:
                    return None
                # What is told from here on is about the pieces: the first may already come while the property is read
                x.events.clear()
                kind, data = x.prop(to, "TEST", remove=True)
                if kind != "INCR":
                    return kind, data
                whole = b""
                while True:
                    x.wait(lambda m: m[0] & 127 == 28 and m[16] == 0)
                    kind, data = x.prop(to, "TEST", remove=True)
                    if not data:
                        s.say(f"wish 0 {wish} 0 {plain(text)}")
                        s.say("wish 0 paste 0 -")
                        s.wait_for("Paste", seconds=20)
                        s.heard("Paste")
                        return kind, whole
                    whole += data
                    # What is copied meanwhile is none of their business
                    if len(whole) == len(data):
                        s.say(f"wish 0 {wish} 0 {plain('else')}")
            kinds = {x.name(a) for a in struct.unpack(f"<{len(get('TARGETS')[1]) // 4}I", get("TARGETS")[1])}
            if text is PNG:
                assert kinds == {"TARGETS", "TIMESTAMP", "image/png"} and get("image/png") == ("image/png", PNG) and get("UTF8_STRING") is None
                s.say("wish 0 paste 0 -")
                assert given(s.wait_for("PastePicture")[0]) == PNG
                x.close()
                continue
            assert {"TARGETS", "UTF8_STRING", "STRING", "text/plain;charset=utf-8", "TIMESTAMP"} <= kinds
            assert get("UTF8_STRING") == ("UTF8_STRING", text.encode()) and get("image/png") is None
            assert get("STRING") == ("STRING", text.encode("latin-1", "replace"))
            x.close()
        # It is ours no more
        x = X(s.display)
        x.own("CLIPBOARD", x.window())
        x.sync()
        s.settle()
        s.done()
        x.close()


def dropping(path):
    with Server() as s:
        s.start(path)
        x, y, *_ = s.x.place(s.w)
        for kinds, data, want, files in ((["a/b", "c/d", "text/plain", "text/uri-list"], b"file:///tmp/a%20b\r\nfile:///c\r\n", "/tmp/a b\n/c", 1), (["UTF8_STRING"], "wörd".encode(), "wörd", 0), (["image/png"], b"", None, 0)):
            o = X(s.display)
            me = o.window()
            o.change(me, "XdndTypeList", "ATOM", 32, struct.pack(f"<{len(kinds)}I", *map(o.atom, kinds)))
            o.own("XdndSelection", me)
            o.tell(s.w, "XdndEnter", me, 5 << 24 | (len(kinds) > 3), *(map(o.atom, kinds[:3])))
            o.sync()
            s.settle(0.05)
            o.tell(s.w, "XdndPosition", me, 0, (x + 40) << 16 | (y + 30), 0, o.atom("XdndActionCopy"))
            m = o.wait(lambda m: m[0] & 127 == 33 and struct.unpack_from("<I", m, 8)[0] == o.atom("XdndStatus"))
            assert struct.unpack_from("<I", m, 16)[0] & 1 == (want is not None)
            if want is not None:
                e = s.wait_for("DragOver")[0][2]
                assert (e["x"] // 64, e["y"] // 64, e["from"]) == (40, 30, files)
            o.tell(s.w, "XdndDrop", me, 0, 0)
            if want is not None:
                m = o.wait(lambda m: m[0] & 127 == 30)
                _, _, to, _, target, prop = struct.unpack_from("<6I", m, 4)
                assert o.name(target) == kinds[-1]
                o.ask(18, 0, struct.pack("<IIIBxxxI", to, prop, target, 8, len(data)) + data)
                o.answer_selection(m, True)
                assert given(s.wait_for("Dropped")[0]).decode() == want
            m = o.wait(lambda m: m[0] & 127 == 33 and struct.unpack_from("<I", m, 8)[0] == o.atom("XdndFinished"))
            assert struct.unpack_from("<I", m, 16)[0] == (want is not None)
            o.close()
        s.done()


def settings(items) -> bytes:
    data = struct.pack("<BxxxII", 0, 1, len(items))
    for name, v in items.items():
        data += struct.pack("<BxH", 1 if isinstance(v, str) else 0, len(name)) + name.encode() + b"\0" * (-len(name) % 4) + struct.pack("<I", 0)
        data += struct.pack("<I", len(v)) + v.encode() + b"\0" * (-len(v) % 4) if isinstance(v, str) else struct.pack("<i", v)
    return data


def scaling(path):
    with Server() as s:
        s.x.change(s.x.root, "RESOURCE_MANAGER", "STRING", 8, b"*foo:\t1\nXft.dpi:\t144\nXft.antialias:\t1\n")
        s.x.sync()
        s.start(path)
        r = s.heard("Resized")[-1][2]
        assert (r["a"], r["b"], r["c"]) == (400, 300, 180) and s.x.place(s.w)[2:] == (600, 450)
        s.x.change(s.x.root, "RESOURCE_MANAGER", "STRING", 8, b"Xft.dpi: 115.2\n")
        s.x.sync()
        r = s.wait_for("Resized")[-1][2]
        assert (r["a"], r["c"]) == (500, 144)
        # A settings manager comes, and changes its mind
        o = X(s.display)
        me = o.window()
        o.change(me, "_XSETTINGS_SETTINGS", "_XSETTINGS_SETTINGS", 8, settings({"Net/ThemeName": "Adwaita-dark", "Xft/DPI": 192 * 1024, "Gdk/WindowScalingFactor": 2, "Gtk/CursorThemeName": "nothing"}))
        o.own("_XSETTINGS_S0", me)
        o.tell(o.root, "MANAGER", 0, o.atom("_XSETTINGS_S0"), me, mask=0x20000)
        o.sync()
        assert s.wait_for("Resized")[-1][2]["c"] == 240 and s.wait_for("Look")[-1][2]["a"] == 1
        o.change(me, "_XSETTINGS_SETTINGS", "_XSETTINGS_SETTINGS", 8, settings({"Net/ThemeName": "Adwaita", "Xft/DPI": 96 * 1024}))
        o.sync()
        assert s.wait_for("Resized")[-1][2]["c"] == 120 and s.wait_for("Look")[-1][2]["a"] == 2
        # And nonsense
        for data in (b"", b"\0" * 11, settings({"a": "b"})[:-5], struct.pack("<BxxxII", 0, 1, 0xFFFFFFFF) + b"\1\0\xff\xff" * 30):
            o.change(me, "_XSETTINGS_SETTINGS", "_XSETTINGS_SETTINGS", 8, data)
        o.sync()
        s.settle()
        s.done()
        o.close()


def popups(path):
    with Server() as s:
        s.start(path, line="open 300 200")
        s.x.ask(12, 0, struct.pack("<IHxxII", s.w, 3, 900, 500))
        s.x.sync()
        s.settle()
        before = set(s.x.children())
        for line, want in (("popup 0 20 30 60 20 200 100", (920, 550)), ("popup 0 280 190 10 10 200 300", (1080, 390)), ("popup 0 100 50 100 20 250 90 beside", (750, 550)), ("popup 0 0 0 10 10 1200 790", (80, 10))):
            s.say(line)
            s.until(lambda: set(s.x.children()) - before)
            p = (set(s.x.children()) - before).pop()
            s.wait_for("MayDraw")
            s.settle()
            assert s.x.place(p)[:2] == want, (line, s.x.place(p))
            s.say("close 1")
            s.until(lambda: p not in s.x.children())
            s.heard()
        # A press elsewhere is told to the menu, which has the pointer
        s.say("popup 0 20 30 60 20 200 100 grabs")
        s.wait_for("MayDraw")
        s.settle()
        s.tool("mousemove", 30, 30, "click", 1)
        s.wait_for("CloseAsked")
        s.done()


def managed(path):
    if not WM:
        print("TK-05: openbox isn't here, so nothing is said about window managers", file=sys.stderr)
        return
    with Server() as s:
        s.other(WM, "--sm-disable")
        s.until(lambda: s.x.prop(s.x.root, "_NET_SUPPORTING_WM_CHECK"), what="for the window manager", seconds=10)
        s.settle(0.5)                                   # and it has looked at what was there
        s.start(path, line="open 400 300")
        last = {}

        def states(bit, on, wish=None):
            if wish:
                s.say(f"wish 0 {wish} 0 -")
            def reached():
                for l in s.heard("Resized"):
                    last.update(l[2])
                return bool(last.get("d", 0) & bit) == on
            s.until(reached, what=f"for {bit} {on}")
        states(1, True)
        s.say("wish 0 size 500 260")
        s.until(lambda: s.x.place(s.w)[2:] == (500, 260), what="for another size")
        states(2, True, "maximize")
        large = s.x.place(s.w)
        # Its size is the window manager's matter now
        s.say("wish 0 size 300 200")
        s.settle(0.2)
        assert s.x.place(s.w) == large and large[2] > 1200
        states(2, False, "maximize")
        s.until(lambda: s.x.place(s.w)[2:] == (500, 260), what="for the size before")
        states(4, True, "full")
        assert s.x.place(s.w) == (0, 0, 1280, 800)
        states(4, False, "full")
        states(16, True, "minimize")
        s.say("wish 0 raise 0 -")
        states(16, False)
        # It is moved by its own title bar
        x, y, *_ = s.x.place(s.w)
        s.tool("mousemove", x + 50, y + 10, "mousedown", 1)
        s.wait_for("ButtonDown")
        s.say("wish 0 move 0 -")
        s.settle(0.15)
        s.tool("mousemove", x + 100, y + 60, "mousemove", x + 120, y + 70, "mouseup", 1)
        s.until(lambda: s.x.place(s.w)[:2] == (x + 70, y + 60), what="for the move")
        s.x.tell(s.w, "_NET_CLOSE_WINDOW", to=s.x.root, mask=0x180000)
        s.wait_for("CloseAsked")
        s.done()


def lost(path):
    with Server() as s:
        s.start(path)
        s.x.close()
        s.x = None
        s.server.kill()
        s.wait_for("Lost")
        s.until(lambda: s.player.poll() is not None)
        assert s.player.returncode == 0


def xcursor(pictures: dict[int, tuple[int, int, int]]) -> bytes:
    """A file with a square of one colour for each size"""
    head, body = struct.pack("<IIII", 0x72756358, 16, 0x10000, len(pictures)), b""
    for size, (colour, hot_x, hot_y) in pictures.items():
        head += struct.pack("<III", 0xFFFD0002, size, 16 + 12 * len(pictures) + len(body))
        body += struct.pack("<9I", 36, 0xFFFD0002, size, 1, size, size, hot_x, hot_y, 0) + struct.pack("<I", colour) * size * size
    return head + body


def pointers(path):
    """Those of a theme, of what it falls back to, and our own where there is none"""
    with Server() as s:
        icons = s.folder / ".icons"
        for theme, names in (("trial", {"pointer": xcursor({24: (0xFF102030, 3, 4), 48: (0xFF405060, 6, 8)})}), ("base", {"xterm": xcursor({24: (0x80402010, 12, 12)}), "wait": b"Xcur damaged"})):
            (icons / theme / "cursors").mkdir(parents=True)
            for name, data in names.items():
                (icons / theme / "cursors" / name).write_bytes(data)
        (icons / "trial/index.theme").write_text("[Icon Theme]\nName=Trial\nInherits = base,hicolor\n")
        (icons / "base/index.theme").write_text("[Icon Theme]\nInherits=base\n")
        s.x.change(s.x.root, "RESOURCE_MANAGER", "STRING", 8, b"Xcursor.theme:\ttrial\nXcursor.size: 26\n")
        s.x.sync()
        s.start(path, env={"XCURSOR_THEME": ""})
        x, y, *_ = s.x.place(s.w)
        s.tool("mousemove", x + 50, y + 50)
        s.wait_for("PointerMove")
        fixes = s.x.answer(s.x.ask(98, 0, struct.pack("<Hxx", 6) + b"XFIXES"))[9]
        s.x.answer(s.x.ask(fixes, 0, struct.pack("<II", 5, 0)))

        def now():
            m = s.x.answer(s.x.ask(fixes, 4))
            w, h, hot_x, hot_y = struct.unpack_from("<4H", m, 12)
            return w, h, hot_x, hot_y, m[32:32 + 4 * w * h]
        for n, want in ((1, (24, 24, 3, 4, 0xFF102030)), (2, (24, 24, 12, 12, 0x80402010))):
            s.say(f"pointer 0 {n}")
            s.until(lambda: now()[:4] == want[:4] and now()[4] == struct.pack("<I", want[4]) * 576, what=f"for pointer {n}")
        s.say("pointer 0 13")
        s.until(lambda: not any(now()[4]), what="for no pointer")
        for n in (3, 11):
            s.say(f"pointer 0 {n}")
            s.until(lambda: 20 < sum(now()[4][3::4]) / 255 < 2000, what="for some pointer")
        s.done()


LAYOUTS = ["us", "de", "fr", "us,ru", "jp", "de(neo)", "ch(fr)", "us(intl)", "gb,il,gr", "tr", "ca(multix)", "ara", "us(dvorak)", "br", "in(iipa)", "vn", "cm(qwerty)"]


def keymaps():
    """What the server says of its keys, and the same as xkbcomp writes it down: every key gives the same with every set of modifiers."""
    with Server() as s:
        cases = []
        for layout in LAYOUTS:
            subprocess.run(["setxkbmap", "-layout", ",".join(x.split("(")[0] for x in layout.split(",")), "-variant", ",".join((x + "()").split("(")[1].rstrip(")") for x in layout.split(","))], env=s.env, check=True)
            x = X(s.display)
            xkb = x.answer(x.ask(98, 0, struct.pack("<Hxx", 9) + b"XKEYBOARD"))[9]
            x.answer(x.ask(xkb, 0, struct.pack("<HH", 1, 0)))
            told = x.answer(x.ask(xkb, 8, struct.pack("<HH", 256, 7) + bytes(20)))
            x.close()
            text = subprocess.run(["xkbcomp", "-w", "0", "-xkb", s.display, "-"], env=s.env, check=True, stdout=subprocess.PIPE).stdout
            groups = layout.count(",") + 1
            masks = struct.pack("<32q", *(m & 15 | (m & 16) << 3 for m in range(32)))
            cases += [(1, groups, len(text), text + masks), (5, groups, len(told), told + masks)]
    answers = keys.batch([], cases, both=True)
    for k, layout in enumerate(LAYOUTS):
        a, b = (struct.unpack(f"<{len(d) // 8}q", d) for *_, d in answers[2 * k:2 * k + 2])
        n = 6 + (layout.count(",") + 1) * 32 * 248
        assert a[0] == b[0] == 1 and a[1] == b[1] and a[2:6] == b[2:6], (layout, a[:6], b[:6])
        wrong = [(i % 248 + 8, i // 248 % 32, hex(u), hex(v)) for i, (u, v) in enumerate(zip(a[6:n], b[6:n])) if u & 0xFFFFFFFF != v & 0xFFFFFFFF]
        assert not wrong, f"{layout}: {len(wrong)} of {n - 6} differ, as key, modifiers, text, server: {wrong[:4]}"


def played(path):
    """What only special devices do, by a server that is none."""
    for without in ((), ("XFIXES", "RANDR", "Present", "RENDER", "SYNC", "MIT-SHM")):
        with XMock(without) as m:
            m.start(path)
            m.say("open 400 300 framed")
            m.until(lambda: any(l[0] == "MayDraw" for l in m.lines))
            m.settle()
            w = m.windows[0]
            m.heard()
            m.crossing(7, w, 10, 20)
            # The first value of an axis after the pointer has come says nothing
            m.input(6, w, 10, 20, axes={0: 5, 3: 1000.0})
            m.input(6, w, 10, 20, axes={3: 1015.0})
            m.input(6, w, 10, 20, axes={3: 1011.25})
            m.input(6, w, 10, 20, axes={2: 7.0})
            m.input(6, w, 10, 20, axes={2: -8.0, 3: 1011.25})
            m.input(4, w, 10, 20, detail=5, flags=65536)        # what the server makes of it for older programs
            m.input(5, w, 10, 20, detail=5, flags=65536)
            m.crossing(8, w, 10, 20)
            m.crossing(7, w, 30, 20)
            m.input(6, w, 30, 20, axes={3: 5000.0})
            m.input(6, w, 30, 20, axes={3: 5015.0}, source=12)          # of a device that has no such axis
            m.until(lambda: sum(l[0] == "PointerMove" for l in m.lines) >= 6)
            wheels = [(l[2]["dx"] / 64, l[2]["dy"] / 64, l[2]["fine"]) for l in m.heard("Wheel")]
            assert wheels == [(0, -54, 0), (0, 13.5, 1), (54, 0, 0)], wheels
            # Another mouse, whose wheel has finer steps
            count, classes = scroll_classes(12, 120.0, 120.0)
            m.generic("XInputExtension", 1, struct.pack("<HIHHB11x", 2, 1000, count, 12, 1) + classes)
            m.input(6, w, 30, 20, axes={3: 0.0}, source=12)
            m.input(6, w, 30, 20, axes={3: 60.0}, source=12)
            m.until(lambda: any(l[0] == "Wheel" for l in m.lines))
            assert [l[2]["dy"] / 64 for l in m.heard("Wheel")] == [-27]
            m.heard()
            m.input(18, w, 100, 50, detail=7)
            m.input(19, w, 110, 50.5, detail=7)
            m.input(20, w, 110, 50.5, detail=7)
            m.until(lambda: any(l[0] == "FingerUp" for l in m.lines))
            assert [(l[0], l[2]["x"] / 64, l[2]["y"] / 64, l[2]["button"]) for l in m.heard() if l[0].startswith("Finger")] == [("FingerDown", 100, 50, 7), ("FingerMove", 110, 50.5, 7), ("FingerUp", 110, 50.5, 7)]
            # A mistake with shared memory: everything is drawn another way
            if not without:
                before = len([c for c in m.calls if c[0] == 72])
                m.put(struct.pack("<BBHIHB", 0, 10, m.sequence & 0xFFFF, 0, 6, 131) + bytes(21))
                m.until(lambda: len([c for c in m.calls if c[0] == 72]) > before, what="for a picture through the socket")
                assert any(l[0] == "DrawAll" for l in m.lines)


PARTS = [cookies, window, poorly, input, pasting, copying, dropping, scaling, popups, managed, lost, pointers, played]


def main():
    if not sys.argv[1:] or "keymaps" in sys.argv[1:]:
        keymaps()
    parts = [p for p in PARTS if not sys.argv[1:] or p.__name__ in sys.argv[1:]]
    with concurrent.futures.ThreadPoolExecutor(6) as pool:
        jobs = [(part, level, pool.submit(part, f"{program.prefix}.{level}")) for part in parts for level in suite.LEVELS]
        bad = []
        for part, level, job in jobs:
            try:
                job.result()
            except Exception as e:
                at = next(f for f in reversed(traceback.extract_tb(e.__traceback__)) if f.filename == __file__)
                bad.append(f"{part.__name__} ({level}), line {at.lineno}: {type(e).__name__} {e}")
    assert not bad, "\n".join(bad)
    print(f"TK-05 PASS: {len(parts)} conversations with an X server, without a mistake")


if __name__ == "__main__":
    main()
