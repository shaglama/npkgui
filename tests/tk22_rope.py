#!/usr/bin/env python3
"""WP-TK-22 (AT-TK-22): random edits of texts, damaged ones too, next to plain bytes in Python: what is where, lines, UTF-16 units, hidden bidi characters, finding; snapshots stay as they were, and nothing is lost when all are given back.
Then 40 MiB with a million lines: how long that takes."""

import random
import struct

import suite

program = suite.Program(suite.ROOT / "tests/rope_player.npk")
PARTS = ["a", "b", " ", "\n", "\n", "\r\n", "é", "中", "👍", "\u202e", "\u2067", "\u061c", "\u200f", "word ", "line of text\n"]


def units(b: bytes) -> int:
    """How many UTF-16 units there are, when every byte that is no UTF-8 is one"""
    n, i = 0, 0
    while i < len(b):
        for size in (1, 2, 3, 4):
            try:
                if len(b[i:i + size].decode()) == 1 and len(b[i:i + size]) == size:
                    n += 2 if size == 4 else 1
                    i += size
                    break
            except UnicodeDecodeError:
                continue
        else:
            n += 1
            i += 1
    return n


def controls(b: bytes) -> int:
    return sum(c in "\u061c\u200e\u200f\u202a\u202b\u202c\u202d\u202e\u2066\u2067\u2068\u2069" for c in b.decode(errors="replace"))


def some(rng: random.Random, size: int, damaged: bool) -> bytes:
    b = b"".join(rng.choice(PARTS).encode() for _ in range(size))
    if damaged and b:
        b = bytearray(b)
        for _ in range(len(b) // 20 + 1):
            b[rng.randrange(len(b))] = rng.randrange(256)
    return bytes(b)


def op(what: int, x: int = 0, y: int = 0, b: bytes = b"") -> bytes:
    return struct.pack("<4q", what, x, y, len(b)) + b


def edge(b: bytes, rng: random.Random) -> int:
    i = rng.choice([0, len(b), rng.randint(0, len(b)), rng.randint(0, len(b))])
    while 0 < i < len(b) and b[i] & 0xC0 == 0x80:
        i -= 1
    return i


def one(seed: int) -> int:
    rng = random.Random(f"rope {seed}")
    damaged = seed % 3 == 0
    text = start = some(rng, rng.choice([0, 3, 200, rng.randint(0, 3000)]), damaged)
    ops, want, kept = [], [], []
    listed = lambda b: (len(b), *b)
    for _ in range(rng.randint(5, 80)):
        what = rng.random()
        if what < 0.5:
            a, z = sorted((edge(text, rng), edge(text, rng)))
            if rng.random() < 0.7:
                z = a if rng.random() < 0.6 else min(z, a + rng.randint(0, 20))
                while a < z < len(text) and text[z] & 0xC0 == 0x80:
                    z -= 1
            new = some(rng, rng.choice([0, 1, 1, 1, 5, rng.randint(0, 900)]), damaged and rng.random() < 0.3)
            text = text[:a] + new + text[z:]
            ops.append(op(1, a, z, new))
            want.append((1,))
        elif what < 0.6:
            a, z = sorted(rng.randint(0, len(text)) for _ in range(2))
            z = min(z, a + 400)
            ops.append(op(2, a, z))
            want.append(listed(text[a:z]))
        elif what < 0.7:
            at = edge(text, rng)
            if not damaged:
                ops.append(op(3, at))
                want.append((at, text[:at].count(b"\n"), units(text[:at]), controls(text[:at])))
        elif what < 0.8:
            lines = text.split(b"\n")
            row = rng.randrange(len(lines))
            begin = sum(len(x) + 1 for x in lines[:row])
            last = row == len(lines) - 1
            ops.append(op(4, row))
            want.append((begin, begin + len(lines[row]) - (not last and lines[row].endswith(b"\r"))))
        elif what < 0.85 and not damaged:
            at = edge(text, rng)
            ops.append(op(5, units(text[:at])))
            want.append((at,))
        elif what < 0.9:
            kept.append(text)
            ops.append(op(6))
        elif what < 0.95 and any(k is not None for k in kept):
            i = rng.choice([i for i, k in enumerate(kept) if k is not None])
            ops.append(op(7, i))
            want.append(listed(kept[i]))
            if rng.random() < 0.5:
                ops.append(op(8, i))
                kept[i] = None
        elif text:
            at = rng.randrange(len(text))
            what, fold = text[at:at + rng.randint(1, 6)], rng.randrange(2)
            begin = rng.randint(0, len(text))
            ops.append(op(9, begin, fold, what.upper() if fold else what))
            want.append((text.lower().find(what.lower(), begin) if fold else text.find(what, begin),))
    for i, k in enumerate(kept):
        if k is not None:
            ops.append(op(8, i))
    ops += [op(2, 0, len(text)), op(1, 0, len(text)), op(10)]
    want += [listed(text), (1,), (0,)]
    _, _, lines, size, data = program.batch([], [(len(start), 0, start + b"".join(ops))], both=seed % 10 == 0)[0]
    got = struct.unpack(f"<{len(data) // 8}q", data)
    at = 0
    for i, w in enumerate(want):
        assert got[at:at + len(w)] == w, (seed, i, got[at:at + len(w)][:12], w[:12])
        at += len(w)
    assert at == len(got) and (lines, size) == (0, 0)
    return len(ops)


if __name__ == "__main__":
    done = sum(suite.spread(one, list(range(suite.count(3000)))))
    print(f"WP-TK-22 {done} edits and questions in {suite.count(3000)} texts")
    line = b"func:one = int64(int64:n) pure never fails {\n"
    big = line * (40 * 2**20 // len(line)) + b"\n" * (1_000_000 - 40 * 2**20 // len(line))
    rng = random.Random("big")
    spots = [rng.randint(0, 10**6) for _ in range(20000)]
    edits = b"".join(op(1, len(line) * i, len(line) * i, rng.choice([b"x", b"\n"])) for i in spots[:10000])
    asks = b"".join(op(4, i) for i in spots)
    took = [min(t) for t in zip(*[program.batch([], [(len(big), 1, big + more)])[0][:2] for more in (edits, edits)])]
    asked = min(program.batch([], [(len(big), 1, big + asks)])[0][1] for _ in range(2))
    assert took[0] < 600e6 and took[1] / 10000 < 60e3 and asked / 20000 < 30e3, (took, asked)
    print(f"WP-TK-22 PASS: {len(big) / 2**20:.0f} MiB with a million lines in {took[0] / 1e6:.0f} ms; an edit takes {took[1] / 1e7:.1f} us, and finding a line {asked / 2e7:.1f} us")
