"""A small client of an X server for the tests: what other programs do to a window, and what they see of it."""

import select
import socket
import struct
import time


class X:
    def __init__(self, display: str):
        for turn in range(5):                           # a server that has just begun may let go of the first one
            try:
                self.sock = socket.socket(socket.AF_UNIX)
                self.sock.connect(f"/tmp/.X11-unix/X{display.lstrip(':').split('.')[0]}")
                self.sock.sendall(struct.pack("<BxHHHHxx", 108, 11, 0, 0, 0))
                head = self.exactly(8)
                break
            except (ConnectionError, AssertionError):
                self.sock.close()
                time.sleep(0.2)
        assert head[0] == 1, head
        body = self.exactly(4 * struct.unpack_from("<H", head, 6)[0])
        self.base, self.mask = struct.unpack_from("<II", body, 4)
        vendor, self.longest = struct.unpack_from("<HH", body, 16)
        at = 32 + (vendor + 3 & ~3) + 8 * body[21]
        self.root, = struct.unpack_from("<I", body, at)
        self.width, self.height = struct.unpack_from("<HH", body, at + 20)
        self.visual, = struct.unpack_from("<I", body, at + 32)
        self.number, self.ids, self.atoms, self.events, self.errors = 0, 0, {}, [], []

    def close(self):
        self.sock.close()

    def exactly(self, n: int) -> bytes:
        data = b""
        while len(data) < n:
            more = self.sock.recv(n - len(data))
            assert more, "the X server is gone"
            data += more
        return data

    def new(self) -> int:
        self.ids += 1
        return self.base | self.ids

    def ask(self, opcode: int, data: int, body: bytes = b"") -> int:
        body += b"\0" * (-len(body) % 4)
        self.sock.sendall(struct.pack("<BBH", opcode, data, 1 + len(body) // 4) + body)
        self.number += 1
        return self.number

    def one(self):
        head = self.exactly(32)
        if head[0] == 1 or head[0] & 127 == 35:
            head += self.exactly(4 * struct.unpack_from("<I", head, 4)[0])
        return head

    def answer(self, number: int) -> bytes:
        while True:
            m = self.one()
            if m[0] in (0, 1) and struct.unpack_from("<H", m, 2)[0] == number & 0xFFFF:
                assert m[0] == 1, f"X error {m[1]}"
                return m
            (self.errors if m[0] == 0 else self.events).append(m)

    def sync(self):
        self.answer(self.ask(43, 0))

    def wait(self, want, seconds=5.0):
        """The first event for which `want` says so."""
        end = time.monotonic() + seconds
        while True:
            for m in self.events:
                if want(m):
                    self.events.remove(m)
                    return m
            left = end - time.monotonic()
            if left <= 0:
                raise AssertionError(f"waited in vain; there were {[m[0] for m in self.events]}")
            if select.select([self.sock], [], [], left)[0]:
                m = self.one()
                (self.errors if m[0] == 0 else self.events).append(m)

    def atom(self, name: str) -> int:
        if name not in self.atoms:
            self.atoms[name] = struct.unpack_from("<I", self.answer(self.ask(16, 0, struct.pack("<Hxx", len(name)) + name.encode())), 8)[0]
        return self.atoms[name]

    def name(self, atom: int) -> str:
        m = self.answer(self.ask(17, 0, struct.pack("<I", atom)))
        return m[32:32 + struct.unpack_from("<H", m, 8)[0]].decode()

    def window(self, x=0, y=0, width=50, height=50, events=0x400000) -> int:
        w = self.new()
        self.ask(1, 0, struct.pack("<IIhhHHHHIII", w, self.root, x, y, width, height, 0, 1, 0, 1 << 11, events))
        return w

    def change(self, window: int, prop: str, kind: str, form: int, data: bytes):
        self.ask(18, 0, struct.pack("<IIIBxxxI", window, self.atom(prop), self.atom(kind), form, len(data) // (form // 8)) + data)

    def prop(self, window: int, prop: str, remove=False):
        """(type, bytes) of a property, or None"""
        m = self.answer(self.ask(20, int(remove), struct.pack("<IIIII", window, self.atom(prop), 0, 0, 1 << 24)))
        kind, _, n = struct.unpack_from("<III", m, 8)
        return (self.name(kind), m[32:32 + n * (m[1] // 8)]) if kind else None

    def numbers(self, window: int, prop: str) -> list[int]:
        p = self.prop(window, prop)
        return list(struct.unpack(f"<{len(p[1]) // 4}I", p[1])) if p else []

    def tell(self, window: int, kind: str, *numbers, to=None, mask=0):
        """A client message"""
        numbers += (0,) * (5 - len(numbers))
        self.ask(25, 0, struct.pack("<II", to or window, mask) + struct.pack("<BBHII5I", 33, 32, 0, window, self.atom(kind), *(n & 0xFFFFFFFF for n in numbers)))

    def own(self, selection: str, window: int, when=0):
        self.ask(22, 0, struct.pack("<III", window, self.atom(selection), when))

    def convert(self, window: int, selection: str, target: str, prop="TEST"):
        self.ask(24, 0, struct.pack("<IIIII", window, self.atom(selection), self.atom(target), self.atom(prop), 0))

    def answer_selection(self, request: bytes, given: bool):
        when, _, to, selection, target, prop = struct.unpack_from("<6I", request, 4)
        self.ask(25, 0, struct.pack("<II", to, 0) + struct.pack("<BBHIIIIIII", 31, 0, 0, when, to, selection, target, prop if given else 0, 0, 0))

    def children(self, window=None) -> list[int]:
        m = self.answer(self.ask(15, 0, struct.pack("<I", window or self.root)))
        return list(struct.unpack_from(f"<{struct.unpack_from('<H', m, 16)[0]}I", m, 32))

    def place(self, window: int) -> tuple[int, int, int, int]:
        """On the screen, without its frame"""
        g = self.answer(self.ask(14, 0, struct.pack("<I", window)))
        t = self.answer(self.ask(40, 0, struct.pack("<IIhh", window, self.root, 0, 0)))
        return (*struct.unpack_from("<hh", t, 12), *struct.unpack_from("<HH", g, 16))

    def attributes(self, window: int) -> bytes:
        return self.answer(self.ask(3, 0, struct.pack("<I", window)))

    def pixels(self, drawable: int, x: int, y: int, width: int, height: int) -> bytes:
        return self.answer(self.ask(73, 2, struct.pack("<IhhHHI", drawable, x, y, width, height, 0xFFFFFFFF)))[32:]

    def resize(self, window: int, width: int, height: int):
        self.ask(12, 0, struct.pack("<IHxxII", window, 4 | 8, width, height))

    def find(self, name: str) -> int:
        """The window with this title, however deep"""
        rest = self.children()
        while rest:
            w = rest.pop()
            try:
                p = self.prop(w, "_NET_WM_NAME")
                if p and p[1].decode() == name:
                    return w
                rest += self.children(w)
            except AssertionError:
                pass                                    # it is gone already
        return 0
