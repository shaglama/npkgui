#!/usr/bin/env python3
"""WP-24 (AT-GUI-21): the system's fonts are found, also where folders go in circles and files are none; what was found is there at once the next time, and only what has changed is read again; whoever spoils the file that
keeps it gets another one and no wrong font."""

import os
from pathlib import Path
import random
import shutil
import struct
import subprocess
import tempfile

import suite
from fontTools.ttLib import TTFont

from suite import ROOT

program = suite.Program(Path(__file__).with_suffix(".npk"))
INTER, MONO = ROOT / "assets/fonts/Inter.ttf", ROOT / "assets/fonts/JetBrainsMono.ttf"


def xxh64(b: bytes) -> int:
    """The sum that the file has"""
    P = 11400714785074694791, 14029467366897019727, 1609587929392839161, 9650029242287828579, 2870177450012600261
    M = (1 << 64) - 1
    turn = lambda v, n: (v << n | v >> 64 - n) & M
    step = lambda a, v: turn((a + v * P[1]) & M, 31) * P[0] & M
    at, n = 0, len(b)
    h = P[4]
    if n >= 32:
        v = [(P[0] + P[1]) & M, P[1], 0, -P[0] & M]
        while at + 32 <= n:
            v = [step(a, w) for a, w in zip(v, struct.unpack_from("<4Q", b, at))]
            at += 32
        h = sum(turn(a, k) for a, k in zip(v, (1, 7, 12, 18))) & M
        for a in v:
            h = ((h ^ step(0, a)) * P[0] + P[3]) & M
    h = (h + n) & M
    while at + 8 <= n:
        h = (turn(h ^ step(0, struct.unpack_from("<Q", b, at)[0]), 27) * P[0] + P[3]) & M
        at += 8
    if at + 4 <= n:
        h = (turn(h ^ struct.unpack_from("<I", b, at)[0] * P[0] & M, 23) * P[1] + P[2]) & M
        at += 4
    for c in b[at:]:
        h = turn(h ^ c * P[4] & M, 11) * P[0] & M
    h = (h ^ h >> 33) * P[1] & M
    h = (h ^ h >> 29) * P[2] & M
    return h ^ h >> 32


def look(environment: dict, level: str = "O2") -> tuple[list[int], list[tuple]]:
    out = subprocess.run([f"{program.prefix}.{level}", "x"], env=environment, capture_output=True, check=True).stdout.decode(errors="replace").split("\n")[:-1]
    return [int(v) for v in out[0].split()], sorted(tuple(line.split("|")) for line in out[1:])


with tempfile.TemporaryDirectory(prefix="npkgui-index-") as folder:
    top = Path(folder)
    home, shared, cache = top / "home", top / "shared", top / "cache"
    fonts = home / ".local/share/fonts"
    (fonts / "deep/er").mkdir(parents=True)
    (home / ".fonts").mkdir()
    (shared / "fonts").mkdir(parents=True)
    shutil.copy(INTER, fonts / "deep/er/A.ttf")
    shutil.copy(MONO, home / ".fonts/b.TTF")
    shutil.copy(MONO, shared / "fonts/c.otf")
    os.symlink(shared / "fonts/c.otf", fonts / "link.ttf")
    os.symlink(fonts, fonts / "deep/circle")
    os.symlink(top / "nowhere", fonts / "gone.ttf")
    (fonts / "empty.ttf").write_bytes(b"")
    (fonts / "cut.ttf").write_bytes(INTER.read_bytes()[:300])
    (fonts / "text.ttf").write_text("no font at all")
    (fonts / "readme.txt").write_text("nobody reads this")
    os.mkfifo(fonts / "pipe.ttf")
    spoiled = bytearray(MONO.read_bytes())
    at = next(i for i in range(12, 12 + 16 * 40, 16) if spoiled[i:i + 4] == b"name")
    spoiled[at + 8:at + 12] = struct.pack(">I", len(spoiled) + 10)
    (fonts / "names.ttf").write_bytes(spoiled)
    below = fonts
    for k in range(12):
        below /= f"d{k}"
        below.mkdir()
        shutil.copy(MONO, below / f"at{k + 1}.ttf")
    environment = {"HOME": str(home), "XDG_DATA_DIRS": f"{shared}/:/there/is/nothing", "XDG_CACHE_HOME": str(cache)}
    want = {fonts / "deep/er/A.ttf": "Inter", home / ".fonts/b.TTF": "JetBrains Mono", shared / "fonts/c.otf": "JetBrains Mono", fonts / "link.ttf": "JetBrains Mono"}
    below = fonts
    for k in range(8):                                                     # eight folders deep, and no deeper
        below /= f"d{k}"
        want[below / f"at{k + 1}.ttf"] = "JetBrains Mono"
    want = {str(p): name for p, name in want.items()}
    first, rows = look(environment)
    assert {r[0]: r[6] for r in rows if r[2] == "1"} == want and first[0] == 0 and first[5] == 1, (first, rows)
    assert {Path(r[0]).name for r in rows if r[2] == "0"} == {"empty.ttf", "cut.ttf", "text.ttf", "names.ttf"}, rows
    kept = cache / "npkgui/fonts-1.index"
    assert kept.stat().st_mode & 0o777 == 0o600 and not [p for p in kept.parent.iterdir() if p != kept]
    again, same = look(environment, "O0")
    assert same == rows and again[0] == 1 and again[3] == again[4] == len(rows) and again[5] == 0, (again, len(rows))

    # Another font in the place of one, with the same size and time: nobody reads it. With another time, somebody does
    one = fonts / "deep/er/A.ttf"
    times = one.stat()
    other = MONO.read_bytes()
    one.write_bytes(other + bytes(times.st_size - len(other)))
    os.utime(one, ns=(times.st_atime_ns, times.st_mtime_ns))
    assert look(environment)[1] == rows
    os.utime(one, ns=(times.st_atime_ns, times.st_mtime_ns + 1))
    (home / ".fonts/b.TTF").unlink()
    shutil.copy(INTER, home / ".fonts/new.ttf")
    changed, rows = look(environment)
    names = {Path(r[0]).name: r[6] for r in rows}
    assert changed[5] == 1 and names["A.ttf"] == "JetBrains Mono" and names["new.ttf"] == "Inter" and "b.TTF" not in names, (changed, names)
    assert look(environment)[0][5] == 0

    # --- Who spoils the file that keeps them
    good, rng, refused = kept.read_bytes(), random.Random(1), 0
    for k in range(suite.count(500)):
        b = bytearray(good)
        if k % 10 == 0:
            del b[rng.randrange(len(b)):]
        else:
            b[rng.randrange(len(b))] ^= 1 << rng.randrange(8)
        kept.write_bytes(b)
        q, found = look(environment)
        assert found == rows, (k, q)
        refused += q[3] == 0
    assert refused == suite.count(500), refused
    # One with a right sum and nonsense in it: what it says is wrong, but nobody falls over it, and files that it doesn't know are found
    assert struct.unpack_from("<Q", good, 8)[0] == xxh64(good[16:])
    for k in range(suite.count(200)):
        b = bytearray(good[16:])
        for _ in range(rng.randint(1, 5)):
            at = rng.randrange(len(b))
            b[at:at + 2] = rng.choice([b"\xff\xff", b"\0\0", rng.randbytes(2)])
        kept.write_bytes(good[:8] + struct.pack("<Q", xxh64(bytes(b))) + b)
        found = {r[0] for r in look(environment)[1]}
        assert found == {r[0] for r in rows}, (k, found ^ {r[0] for r in rows})
    kept.unlink()
    assert look({"XDG_DATA_DIRS": str(shared)})[1] and not (top / ".cache").exists()
print("WP-24 PASS: twelve faces among circles, pipes and files that are none; the index is only believed when it is whole")
