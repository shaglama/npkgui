"""The other side of Wayland for the tests: messages with everything that the protocol says of them checked, and a proxy that shows what goes through it.

python3 tests/wayland_side.py SOCKET: stands between programs and a compositor: listens at SOCKET, passes everything on to $WAYLAND_DISPLAY, and writes each message to the standard output. A request that the protocol doesn't allow is said so."""

import json
import os
from pathlib import Path
import selectors
import socket
import struct
import sys

PROTOCOL = json.loads((Path(__file__).parent / "wayland_protocol.json").read_text())
SERVER = 0xFF000000


class Wrong(Exception):
    """A message that the protocol doesn't allow."""


class Line:
    """One direction: whole messages out of bytes and files."""

    def __init__(self):
        self.bytes, self.files = b"", []

    def take(self, sock) -> bool:
        data, files, _, _ = socket.recv_fds(sock, 65536, 64)
        self.bytes += data
        self.files += files
        return bool(data)

    def messages(self):
        while len(self.bytes) >= 8:
            target, head = struct.unpack("<II", self.bytes[:8])
            size = head >> 16
            if size < 8 or size & 3:
                raise Wrong(f"a message of {size} bytes")
            if len(self.bytes) < size:
                return
            body, self.bytes = self.bytes[8:size], self.bytes[size:]
            yield target, head & 0xFFFF, body


class Objects:
    """What the numbers stand for, for both sides: {number: [interface, version]}."""

    def __init__(self):
        self.all = {1: ["wl_display", 1]}
        self.dead = {}                  # destroyed by the program, and not yet let go by the compositor

    def parts(self, target: int, number: int, body: bytes, files: list, request: bool):
        """(name, values) of a message. Values are numbers, texts, bytes, files, and for new objects their numbers."""
        kind = self.all.get(target) or (None if request else self.dead.get(target))
        if kind is None:
            if not request and target >= SERVER:
                return None, []
            raise Wrong(f"object {target} isn't there")
        interface, version = kind
        table = PROTOCOL[interface]["requests" if request else "events"]
        if number >= len(table):
            raise Wrong(f"{interface} has no {'request' if request else 'event'} {number}")
        name, since, shape = table[number]
        if since > version:
            raise Wrong(f"{interface}.{name} is for version {since}, and this one has {version}")
        values, at = [], 0
        for letter, of, nothing in shape:
            if letter == "h":
                if not files:
                    raise Wrong(f"{interface}.{name} lacks its file")
                values.append(files.pop(0))
                continue
            if letter == "n" and of is None:            # wl_registry.bind: name and version go before it
                size, = struct.unpack_from("<I", body, at)
                text = body[at + 4:at + 4 + size - 1].decode()
                at += 4 + (size + 3 & ~3)
                bound, new = struct.unpack_from("<II", body, at)
                at += 8
                if text not in PROTOCOL:
                    raise Wrong(f"{text} isn't known")
                values.append((text, bound, new))
                continue
            value, = struct.unpack_from("<i" if letter in "if" else "<I", body, at)
            at += 4
            if letter == "f":
                value /= 256
            elif letter == "s":
                if value == 0:
                    if not nothing:
                        raise Wrong(f"{interface}.{name}: no text")
                    values.append(None)
                    continue
                if body[at + value - 1] != 0:
                    raise Wrong(f"{interface}.{name}: a text without an end")
                text = body[at:at + value - 1]
                if b"\0" in text:
                    raise Wrong(f"{interface}.{name}: a 0 in a text")
                at += value + 3 & ~3
                value = text.decode()                   # and it is UTF-8
            elif letter == "a":
                value, at = body[at:at + value], at + (value + 3 & ~3)
            elif letter == "o":
                if value == 0:
                    if not nothing:
                        raise Wrong(f"{interface}.{name}: no object")
                elif request and value not in self.all:
                    raise Wrong(f"{interface}.{name}: object {value} isn't there")
                elif request and of and self.all[value][0] != of:
                    raise Wrong(f"{interface}.{name}: object {value} is a {self.all[value][0]} and not a {of}")
            elif letter == "n":
                self.new(value, of, version, request)
            values.append(value)
        if at != len(body):
            raise Wrong(f"{interface}.{name}: {len(body) - at} bytes too many")
        for value in values:
            if isinstance(value, tuple):
                self.new(value[2], value[0], value[1], request)
        return name, values

    def new(self, number: int, interface: str, version: int, request: bool):
        if (number >= SERVER) == request or number == 0:
            raise Wrong(f"number {number} isn't this side's to give")
        if number in self.all or number in self.dead:
            raise Wrong(f"number {number} is in use")
        self.all[number] = [interface, version]

    def end(self, number: int):
        """The program has destroyed it."""
        kind = self.all.pop(number)
        if number < SERVER:
            self.dead[number] = kind


ENDS = {"destroy", "release"}                           # requests after which the object is gone


def packed(shape, values) -> tuple[bytes, list]:
    body, files = b"", []
    for (letter, _, _), value in zip(shape, values, strict=True):
        if letter == "h":
            files.append(value)
        elif letter in "sa":
            data = b"" if value is None else value.encode() + b"\0" if isinstance(value, str) else bytes(value)
            body += struct.pack("<I", len(data)) + data + b"\0" * (-len(data) % 4)
        else:
            body += struct.pack("<I", (round(value * 256) if letter == "f" else value) & 0xFFFFFFFF)
    return body, files


def show(line: str):
    print(line, flush=True)


def proxy(path: str):
    there = os.environ["WAYLAND_DISPLAY"]
    there = there if there.startswith("/") else os.path.join(os.environ["XDG_RUNTIME_DIR"], there)
    with socket.socket(socket.AF_UNIX) as door:
        door.bind(path)
        door.listen()
        show("ready")
        a, _ = door.accept()
    b = socket.socket(socket.AF_UNIX)
    b.connect(there)
    objects, lines = Objects(), {a: Line(), b: Line()}
    wait = selectors.DefaultSelector()
    for s in (a, b):
        wait.register(s, selectors.EVENT_READ)
    while True:
        for key, _ in wait.select():
            s, other, request = key.fileobj, b if key.fileobj is a else a, key.fileobj is a
            try:
                if not lines[s].take(s):
                    return
            except ConnectionError:
                return
            for target, number, body in lines[s].messages():
                files = list(lines[s].files)
                try:
                    kind = (objects.all.get(target) or objects.dead.get(target) or ["?"])[0]
                    name, values = objects.parts(target, number, body, lines[s].files, request)
                    show(f"{'->' if request else '<-'} {kind}@{target}.{name} {values}"[:400])
                    if request and name in ENDS:
                        objects.end(target)
                    if name == "delete_id":
                        objects.dead.pop(values[0], None)
                        if objects.all.get(values[0], [""])[0] == "wl_callback":
                            del objects.all[values[0]]
                except Wrong as e:
                    show(f"WRONG {e}")
                sent = files[:len(files) - len(lines[s].files)]
                try:
                    socket.send_fds(other, [struct.pack("<II", target, (8 + len(body)) << 16 | number) + body], sent)
                except ConnectionError:
                    return
                for f in sent:
                    os.close(f)


if __name__ == "__main__":
    proxy(sys.argv[1])
