#!/usr/bin/env python3
"""WP-TK-14, WP-TK-40 (AT-TK-14): pictures of a program: read from a file by a thread, shown pixel for pixel, made smaller where there is no room, copied for other programs as a PNG file, and a broken one is only a message."""

import os
from pathlib import Path
import random
import struct
import zlib

import suite
from tk19_use import program
from tk40_chooser import make_home


def png(width: int, height: int, pixel) -> bytes:
    """`pixel` gives red, green and blue for a place"""
    rows = b"".join(b"\0" + b"".join(bytes(pixel(x, y)) for x in range(width)) for y in range(height))

    def part(kind: bytes, data: bytes) -> bytes:
        return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data))
    return b"\x89PNG\r\n\x1a\n" + part(b"IHDR", struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0)) + part(b"IDAT", zlib.compress(rows, 1)) + part(b"IEND", b"")


def pixels(data: bytes) -> tuple[int, int, list[bytes]]:
    """Of an opaque PNG: its rows, three bytes for a pixel"""
    at, packed = 8, b""
    while at < len(data):
        size, = struct.unpack_from(">I", data, at)
        kind = data[at + 4:at + 8]
        if kind == b"IHDR":
            width, height, depth, colour = struct.unpack_from(">IIBB", data, at + 8)
        if kind == b"IDAT":
            packed += data[at + 8:at + 8 + size]
        at += 12 + size
    n = {2: 3, 6: 4}[colour]
    assert depth == 8
    raw, out, before, pitch = zlib.decompress(packed), [], bytes(width * n), width * n + 1
    for y in range(height):
        how, row = raw[y * pitch], bytearray(raw[y * pitch + 1:(y + 1) * pitch])
        for i in range(len(row)):
            a, b, c = (row[i - n] if i >= n else 0), before[i], (before[i - n] if i >= n else 0)
            if how == 4:
                p = a + b - c
                a = min((a, b, c), key=lambda v: abs(p - v))
            row[i] = (row[i] + (0, a, b, (a + b) // 2, a)[how]) & 255
        out.append(bytes(row) if n == 3 else b"".join(row[i:i + 3] for i in range(0, len(row), 4)))
        before = bytes(row)
    return width, height, out


def play(home: Path, script: str) -> None:
    (program.folder / "pictures_script").write_text("size 1000 640 120\n" + script)
    os.environ["HOME"] = str(home)
    program.run("gallery", program.folder / "pictures_script")


def main() -> None:
    home, rng, folder = make_home(), random.Random(3), program.folder
    noise = {(x, y): (rng.randrange(256), rng.randrange(256), rng.randrange(256)) for x in range(301) for y in range(173)}
    (home / "noise.png").write_bytes(png(301, 173, lambda x, y: noise[x, y]))
    (home / "wide.png").write_bytes(png(5000, 50, lambda x, y: (200, 100, 50)))
    (home / "broken.png").write_bytes((home / "noise.png").read_bytes()[:3000])
    play(home, f"""click "Pictures"
key Ctrl+O
until hello.npk
type noise
key Enter
gone Find
until The picture
tree {folder}/tree
shot {folder}/shot
click "Copy"
wishes {folder}/copied
key Ctrl+O
until hello.npk
type wide
key Enter
gone Find
until 2048 x 20 pixels
shot {folder}/wide
key Ctrl+O
until hello.npk
type broken
key Enter
gone Find
until This picture can't be read
tree {folder}/after
""")
    place = next(l for l in (folder / "tree").read_text().splitlines() if 'image "The picture"' in l)
    x, y, w, h = map(int, place.split("@ ")[1].split())
    assert (w, h) == (301, 173), place
    _, _, rows = pixels((folder / "shot").read_bytes())
    want = [b"".join(bytes(noise[i, k]) for i in range(301)) for k in range(173)]
    assert [r[3 * x:3 * (x + w)] for r in rows[y:y + h]] == want
    kind, number, how, data = (folder / "copied").read_bytes().split(b" ", 3)
    assert pixels(data[:-1]) == (301, 173, want), (kind, number, how)
    rows = pixels((folder / "wide").read_bytes())[2]
    assert any(bytes((200, 100, 50)) * 700 in r for r in rows)
    assert "2048 x 20 pixels" in (folder / "after").read_text()
    print("WP-TK-14 PASS: a picture is shown and copied pixel for pixel, a large one is made smaller, a broken one is a message")


if __name__ == "__main__":
    main()
