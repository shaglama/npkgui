"""An X server for the tests that has no screen: it answers what the host asks, and says what the test wants."""

import os
from pathlib import Path
import random
import select
import socket
import struct
import subprocess
import time
import urllib.parse

NAMES = ["BIG-REQUESTS", "MIT-SHM", "XKEYBOARD", "XInputExtension", "XFIXES", "SYNC", "RANDR", "Present", "RENDER"]
MAJOR = {n: 130 + i for i, n in enumerate(NAMES)}
EVENT = {n: 64 + 4 * i for i, n in enumerate(NAMES)}
ROOT, VISUAL = 0x50, 0x21


def fp(v: float) -> bytes:
    """32.32, as axes have it"""
    n = round(v * 2 ** 32)
    return struct.pack("<iI", n >> 32, n & 0xFFFFFFFF)


def scroll_classes(device: int, vertical: float, across: float) -> tuple[int, bytes]:
    """Axes 2 and 3 of a device scroll"""
    out = b""
    for number, kind, step in ((2, 2, across), (3, 1, vertical)):
        out += struct.pack("<HHHHHHI", 3, 6, device, number, kind, 0, 0) + fp(step)
    return 2, out


class XMock:
    def __init__(self, without=()):
        while True:
            self.number = random.SystemRandom().randint(200, 9000)
            self.path = Path(f"/tmp/.X11-unix/X{self.number}")
            if not self.path.exists():
                break
        self.path.parent.mkdir(exist_ok=True)
        self.door = socket.socket(socket.AF_UNIX)
        self.door.bind(str(self.path))
        self.door.listen()
        self.there = [n for n in NAMES if n not in without]
        self.sock, self.player, self.text, self.lines, self.buffer, self.files = None, None, b"", [], b"", []
        self.sequence, self.atoms, self.calls, self.windows, self.tape, self.marks = 0, {}, [], [], b"", []
        self.devices = [(2, 1, scroll_classes(11, 15.0, 15.0))]

    def __enter__(self):
        return self

    def __exit__(self, *_):
        if self.player:
            if self.player.poll() is None:
                self.player.terminate()
            self.player.wait()
            self.player.stdin.close()
            self.player.stdout.close()
        for f in (self.sock, self.door):
            if f:
                f.close()
        for f in self.files:
            os.close(f)
        self.path.unlink()

    def start(self, path):
        env = {k: v for k, v in os.environ.items() if k not in ("WAYLAND_DISPLAY", "DESKTOP_STARTUP_ID")}
        self.player = subprocess.Popen([path, "x11"], stdin=subprocess.PIPE, stdout=subprocess.PIPE, env={**env, "DISPLAY": f":{self.number}", "XAUTHORITY": "/nowhere", "XCOMPOSEFILE": "/nowhere", "XCURSOR_THEME": "no-such-theme", "HOME": "/nowhere"})
        os.set_blocking(self.player.stdout.fileno(), False)
        self.sock, _ = self.door.accept()
        head = self.sock.recv(12, socket.MSG_WAITALL)
        assert head[:4] == b"l\0\x0b\0", head
        screen = struct.pack("<IIIIIHHHHHHIBBBB", ROOT, 0x20, 0xFFFFFF, 0, 0, 1280, 800, 338, 211, 1, 1, VISUAL, 0, 0, 24, 1) + struct.pack("<BxHxxxx", 24, 1) + struct.pack("<IBBHIIIxxxx", VISUAL, 4, 8, 256, 0xFF0000, 0xFF00, 0xFF)
        body = struct.pack("<IIIIHHBBBBBBBBxxxx", 1, 0x400000, 0x1FFFFF, 0, 4, 65535, 1, 1, 0, 0, 32, 32, 8, 255) + b"Mock" + struct.pack("<BBBxxxxx", 24, 32, 32) + screen
        self.put(struct.pack("<BxHHH", 1, 11, 0, len(body) // 4) + body)

    def put(self, data: bytes):
        self.tape += data
        try:
            self.sock.sendall(data)
        except ConnectionError:
            pass

    def mark(self):
        self.marks.append(len(self.tape))

    def reply(self, data1: int, body: bytes):
        body += b"\0" * max(24 - len(body), 0)
        body += b"\0" * (-len(body) % 4)
        self.put(struct.pack("<BBHI", 1, data1, self.sequence & 0xFFFF, (len(body) - 24) // 4) + body)

    def event(self, code: int, detail: int, body: bytes):
        self.put(struct.pack("<BBH", code, detail, self.sequence & 0xFFFF) + body + b"\0" * (28 - len(body)))

    def generic(self, name: str, kind: int, body: bytes):
        """One of the long events: `body` is what comes behind its kind"""
        body += b"\0" * max(22 - len(body), 0)
        body += b"\0" * ((2 - len(body)) % 4)
        self.put(struct.pack("<BBHIH", 35, MAJOR[name], self.sequence & 0xFFFF, (len(body) - 22) // 4, kind) + body)

    def input(self, kind: int, window: int, x: float, y: float, detail=0, device=2, source=11, axes=None, flags=0, mods=0, when=1000):
        axes = axes or {}
        mask = struct.pack("<I", sum(1 << n for n in axes))
        self.generic("XInputExtension", kind, struct.pack("<HIIIIIiiiiHHHxxI4I4B", device, when, detail, ROOT, window, 0, round((x + 50) * 65536), round((y + 60) * 65536), round(x * 65536), round(y * 65536), 1, 1, source, flags, mods, 0, 0, mods, 0, 0, 0, 0) + b"\0" * 4 + mask + b"".join(fp(axes[n]) for n in sorted(axes)))

    def crossing(self, kind: int, window: int, x: float, y: float, mode=0):
        self.generic("XInputExtension", kind, struct.pack("<HIHBBIIIiiiiBBH4I4B", 2, 1000, 11, mode, 0, ROOT, window, 0, round((x + 50) * 65536), round((y + 60) * 65536), round(x * 65536), round(y * 65536), 1, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0))

    def atom(self, name: str) -> int:
        return self.atoms.setdefault(name, 200 + len(self.atoms))

    def message(self, window: int, kind: str, *numbers):
        numbers += (0,) * (5 - len(numbers))
        self.event(33 | 128, 32, struct.pack("<II5I", window, self.atom(kind), *numbers))

    def property(self, kind: int, form: int, data: bytes):
        self.reply(form, struct.pack("<III", kind, 0, len(data) // max(form // 8, 1)) + b"\0" * 12 + data)

    def take(self, opcode: int, data1: int, body: bytes):
        self.calls.append((opcode, data1, body))
        name = next((n for n, m in MAJOR.items() if m == opcode), None)
        if opcode == 98:
            n = body[4:4 + struct.unpack_from("<H", body)[0]].decode()
            self.reply(0, struct.pack("<BBBB", n in self.there, MAJOR[n], EVENT[n], 200))
        elif opcode == 16:
            self.reply(0, struct.pack("<I", self.atom(body[4:4 + struct.unpack_from("<H", body)[0]].decode())))
        elif opcode == 43:
            self.reply(0, struct.pack("<I", 0))
        elif opcode == 20:
            self.property(0, 0, b"")
        elif opcode == 23:
            self.reply(0, struct.pack("<I", 0))
        elif opcode == 40:
            self.reply(1, struct.pack("<Ihh", 0, 50, 60))
        elif opcode == 26:
            self.reply(0, b"")
        elif opcode == 1:
            self.windows.append(struct.unpack_from("<I", body)[0])
        elif opcode == 8:
            w, = struct.unpack_from("<I", body)
            self.event(19, 0, struct.pack("<II", w, w))
            self.event(15, 0, struct.pack("<IB", w, 0))
            self.event(12, 0, struct.pack("<IHHHHH", w, 0, 0, 400, 300, 0))
        elif name:
            assert name in self.there, f"{name} isn't there"
            self.extension(name, data1, body)

    def extension(self, name: str, minor: int, body: bytes):
        if name == "BIG-REQUESTS":
            self.reply(0, struct.pack("<I", 4194303))
        elif name == "MIT-SHM" and minor == 0:
            self.reply(1, struct.pack("<HH", 1, 2))
        elif name == "MIT-SHM" and minor == 3 and body[26]:
            self.event(EVENT[name], 0, struct.pack("<IHBxII", struct.unpack_from("<I", body)[0], 3, MAJOR[name], *struct.unpack_from("<II", body, 28)))
        elif name == "XKEYBOARD" and minor == 8:
            self.reply(3, self.keys())
        elif name == "XKEYBOARD" and minor in (0, 21):
            self.reply(1, struct.pack("<HH", 1, 0))
        elif name == "XInputExtension" and minor == 47:
            self.reply(0, struct.pack("<HH", 2, 2))
        elif name == "XInputExtension" and minor == 48:
            out = b""
            for device, use, (count, classes) in self.devices:
                out += struct.pack("<HHHHHBx", device, use, 0, count, 5, 1) + b"Mouse\0\0\0" + classes
            self.reply(0, struct.pack("<H", len(self.devices)) + b"\0" * 22 + out)
        elif (name in ("XFIXES", "RANDR", "Present", "RENDER", "SYNC")) and minor == 0:
            self.reply(1, struct.pack("<II", 1, 5))
        elif name == "RANDR" and minor == 42:
            self.reply(0, struct.pack("<III", 0, 2, 0) + b"\0" * 12 + struct.pack("<IBBHhhHHII", 1, 1, 1, 0, 0, 0, 640, 800, 0, 0) + struct.pack("<IBBHhhHHIII", 2, 0, 1, 1, 640, 0, 640, 800, 0, 0, 77))
        elif name == "RENDER" and minor == 1:
            self.reply(0, struct.pack("<IIIII", 1, 1, 1, 1, 0) + b"\0" * 4 + struct.pack("<IBBxxHHHHHHHHI", 0x30, 1, 32, 16, 255, 8, 255, 0, 255, 24, 255, 0))
        elif name == "Present" and minor == 2:
            window, serial = struct.unpack_from("<II", body)
            self.generic(name, 1, struct.pack("<BBIIIQQ", 1, 0, 0x99, window, serial, 1, 2))

    def keys(self) -> bytes:
        """What GetMap answers, from its ninth byte on: two types, and the keys 38 (a A), 50 (Shift) and 64 (Alt)"""
        types = struct.pack("<BBHBBBB", 0, 0, 0, 1, 0, 0, 0) + struct.pack("<BBHBBBB", 1, 1, 0, 2, 1, 1, 0) + struct.pack("<BBBBHxx", 1, 1, 1, 1, 0) + struct.pack("<BBH", 0, 0, 0)
        syms = b""
        for code in range(38, 65):
            v = {38: (97, 65), 50: (65505, 65505), 64: (65513, 65511)}.get(code, ())
            syms += struct.pack("<4BBBH", 1, 1, 0, 0, 1 if v else 0, 2 if v else 0, len(v)) + b"".join(struct.pack("<I", s) for s in v)
        mods = bytes([50, 1, 64, 8])
        head = struct.pack("<HBBHBBBBHBBHBBBBBBBBBBBBBxH", 0, 8, 255, 7, 0, 2, 2, 38, 6, 27, 0, 0, 0, 0, 0, 0, 0, 0, 0, 50, 15, 2, 0, 0, 0, 0)
        return head + types + syms + mods

    # --- Both together, like wayland_mock
    def say(self, line: str):
        self.player.stdin.write(line.encode() + b"\n")
        self.player.stdin.flush()

    def heard(self, kind=None):
        out = [l for l in self.lines if kind in (None, l[0])]
        self.lines = [l for l in self.lines if kind not in (None, l[0])]
        return out

    def until(self, done=None, seconds=5.0, what=""):
        end = time.monotonic() + seconds
        while not (done and done()):
            left = end - time.monotonic()
            if left <= 0:
                assert not done, f"waited in vain {what}; the last requests: {[c[:2] for c in self.calls[-5:]]}, and lines: {self.lines[-4:]}"
                return
            ready, _, _ = select.select([self.player.stdout] + ([self.sock] if self.sock else []), [], [], min(left, 0.2))
            if self.player.stdout in ready:
                self.read_player()
                if self.player.poll() is not None:
                    return
            if self.sock in ready:
                data, files, _, _ = socket.recv_fds(self.sock, 1 << 20, 16)
                self.files += files
                if not data:
                    self.sock.close()
                    self.sock = None
                    continue
                self.buffer += data
                while len(self.buffer) >= 4:
                    opcode, data1, words = struct.unpack_from("<BBH", self.buffer)
                    at = 4
                    if words == 0:
                        if len(self.buffer) < 8:
                            break
                        words, = struct.unpack_from("<I", self.buffer, 4)
                        at = 8
                    assert words, "a request without a length"
                    if len(self.buffer) < 4 * words:
                        break
                    body, self.buffer = self.buffer[at:4 * words], self.buffer[4 * words:]
                    self.sequence += 1
                    self.take(opcode, data1, body)

    def read_player(self):
        try:
            self.text += os.read(self.player.stdout.fileno(), 1 << 20)
        except BlockingIOError:
            return
        *whole, self.text = self.text.split(b"\n")
        for l in whole:
            w = l.decode().split(" ")
            self.lines.append([w[0], int(w[1]) if len(w) > 1 and w[1].lstrip("-").isdigit() else None, {k: (urllib.parse.unquote(v) if k == "text" else int(v)) for k, _, v in (x.partition("=") for x in w[2:] if "=" in x)}])

    def settle(self):
        self.until(seconds=0.05)
