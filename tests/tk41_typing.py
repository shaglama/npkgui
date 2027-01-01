#!/usr/bin/env python3
"""WP-TK-41 (AT-TK-32): random typing, moving, choosing, cutting, pasting and taking back in a field and in a box with several lines, next to a model of a few lines in Python whose graphemes and words come from the rules of Unicode 18.0.0;
and what an input method is working on never gets into the text."""

import random
import struct

import suite

from unicode_rules import GRAPHEMES, RECORDS, WORDS, places

SHIFT, CTRL = 1, 4
BACK, ENTER, HOME, LEFT, UP, RIGHT, DOWN, END, DELETE, INSERT = 65288, 65293, 65360, 65361, 65362, 65363, 65364, 65367, 65535, 65379
KEY, TEXT, PASTE, CLICK, MOVE, PREEDIT, TIME = range(1, 8)
M64 = 2**64 - 1
LETTERS = ["a", "b", "c", "x", " ", " ", "_", ".", ",", "1", "é", "e\u0301", "ß", "Ω", "ж", "👍🏽", "👩\u200d🔬", "-", "'", "中"]


def mixed(h: int, v: int) -> int:
    x = ((h ^ v) & M64) * 7046029254386353131 & M64
    return x ^ x >> 29


def hash_of(b: bytes) -> int:
    h = mixed(-3750763034362895579 & M64, len(b))
    whole = len(b) // 8 * 8
    for i in range(0, whole, 8):
        h = mixed(h, int.from_bytes(b[i:i + 8], "little"))
    for c in b[whole:]:
        h = mixed(h, c)
    return h - 2**64 if h >= 2**63 else h


class Model:
    def __init__(self, text: str, several: bool):
        self.text, self.several, self.at, self.anchor, self.working = text, several, 0, 0, False

    def marks(self):
        t = self.text
        return places("grapheme", GRAPHEMES, t) if t else [True], places("word", WORDS, t) if t else [True]

    def put(self, new: str):
        a, b = sorted((self.at, self.anchor))
        self.text = self.text[:a] + new + self.text[b:]
        self.at = self.anchor = a + len(new)

    def taken(self, new: str) -> str:
        new = new.replace("\r\n", "\n").replace("\r", "\n")
        new = "".join(c for c in new if c == "\n" or c == "\t" and self.several or ord(c) >= 32 and ord(c) != 127)
        return new if self.several else new.replace("\n", " ")

    def target(self, key: int, ctrl: bool) -> int:
        graphemes, words = self.marks()
        t, n = self.text, len(self.text)
        edges = [i for i in range(n + 1) if words[i]]
        spoken = lambda a, b: any(RECORDS[ord(c)] & 1 << 20 and (RECORDS[ord(c)] >> 7 & 31) not in (4, 5, 6) for c in t[a:b])
        if key in (RIGHT, DELETE):
            if not ctrl:
                return next((i for i in range(self.at + 1, n + 1) if graphemes[i]), n)
            return next((b for a, b in zip(edges, edges[1:]) if b > self.at and spoken(a, b)), n)
        if key in (LEFT, BACK):
            if not ctrl:
                return next((i for i in range(self.at - 1, -1, -1) if graphemes[i]), 0)
            return max((a for a, b in zip(edges, edges[1:]) if a < self.at and spoken(a, b)), default=0)
        if key == HOME:
            return 0 if ctrl else t.rfind("\n", 0, self.at) + 1
        stop = t.find("\n", self.at)
        return n if ctrl or stop < 0 else stop

    def key(self, key: int, mods: int) -> int:
        """Says what was asked of the clipboard"""
        shift, ctrl = bool(mods & SHIFT), bool(mods & CTRL)
        if self.working:
            return 0
        a, b = sorted((self.at, self.anchor))
        if key in (LEFT, RIGHT, HOME, END):
            if not shift and a < b and key in (LEFT, RIGHT) and not ctrl:
                self.at = self.anchor = a if key == LEFT else b
            else:
                self.at = self.target(key, ctrl)
                if not shift:
                    self.anchor = self.at
        elif key in (BACK, DELETE):
            if a == b:
                self.anchor = self.target(key, ctrl)
            self.put("")
        elif key == ENTER:
            if self.several:
                self.put("\n")
        elif ctrl and key == ord("a"):
            self.anchor, self.at = 0, len(self.text)
        elif ctrl and key in (ord("c"), ord("x")):
            size = len(self.text[a:b].encode())
            if key == ord("x") and a < b:
                self.put("")
            return 1 + size if size else 0
        elif ctrl and key == ord("v"):
            return 1
        return 0


def event(what: int, x: int = 0, y: int = 0, text: str = "") -> bytes:
    b = text.encode()
    return struct.pack("<4q", what, x, y, len(b)) + b


def session(rng: random.Random) -> tuple[bytes, list, str, bool]:
    several = rng.random() < 0.6
    start = "".join(rng.choice(LETTERS + ["\n"] * several) for _ in range(rng.randint(0, 30)))
    m, events, want = Model(start, several), [], []
    for _ in range(rng.randint(5, 60)):
        asked, what = 0, rng.random()
        if what < 0.35:
            c = rng.choice(LETTERS)
            events.append(event(KEY, ord(c[0]) if c.isascii() else 0x1000000 + ord(c[0]), 0, c))
            if not m.working:
                m.put(c)
        elif what < 0.75:
            key = rng.choice([LEFT, RIGHT, LEFT, RIGHT, HOME, END, BACK, BACK, DELETE, ENTER])
            mods = 0 if key == ENTER else (rng.random() < 0.3 and key != DELETE and SHIFT) | (rng.random() < 0.3 and CTRL)
            if key == BACK:
                mods &= ~SHIFT
            events.append(event(KEY, key, mods))
            m.key(key, mods)
        elif what < 0.85:
            key = ord(rng.choice("acxv"))
            events.append(event(KEY, key, CTRL))
            asked = m.key(key, CTRL)
        elif what < 0.92:
            new = "".join(rng.choice(LETTERS + ["\n", "\r\n", "\r", "\t", "\x01"]) for _ in range(rng.randint(1, 8)))
            kind = rng.choice([TEXT, PASTE])
            events.append(event(kind, 0, 0, new))
            m.working = m.working and kind == PASTE
            m.put(m.taken(new)) if m.taken(new) else None
        elif what < 0.97:
            new = rng.choice(["ni", "にほ", "", ""])
            events.append(event(PREEDIT, 0, 0, new))
            m.working = bool(new)
        else:
            events.append(event(TIME, rng.randint(0, 3 * 10**9)))
        before = len(m.text[:m.at].encode()), len(m.text[:m.anchor].encode())
        want.append((*before, len(m.text.encode()), hash_of(m.text.encode()), asked))
    return start.encode(), list(zip(events, want)), m.text, several


if __name__ == "__main__":
    program = suite.Program(suite.ROOT / "tests/typing_player.npk")
    rng = random.Random("typing")
    sessions = [session(rng) for _ in range(suite.count(3000))]
    out = program.batch([], [(int(several), 6000, len(start), start + b"".join(e for e, _ in steps)) for start, steps, _, several in sessions], both=True, many=True)
    count = 0
    for i, (start, steps, final, several) in enumerate(sessions):
        got = [struct.unpack_from("<5q", out[2 * i][-1], 40 * k) for k in range(len(steps))]
        for k, ((e, want), mine) in enumerate(zip(steps, got)):
            assert mine == want, (i, several, start.decode(), [(struct.unpack_from("<3q", x[0]), x[0][32:].decode()) for x in steps[max(0, k - 2):k + 1]], "got", mine, "want", want)
            count += 1
        assert out[2 * i + 1][-1].decode() == final
    print(f"WP-TK-41 {count} events in {len(sessions)} fields do what they should")

    # Taking back goes through texts that were there, down to the first one, and doing again comes back to the last
    cases, texts = [], []
    for start, steps, final, several in sessions[:suite.count(800)]:
        rest = event(PREEDIT)
        undo, redo = event(KEY, ord("z"), CTRL), event(KEY, ord("z"), CTRL | SHIFT)
        cases.append((int(several), 6000, len(start), start + b"".join(e for e, _ in steps) + rest + undo * 70 + redo * 70))
        texts.append(({w[2:4] for _, w in steps} | {(len(start), hash_of(start))}, len(steps) + 1, start, final))
    out = program.batch([], cases, both=True, many=True)
    taken = 0
    for i, (seen, n, start, final) in enumerate(texts):
        got = [struct.unpack_from("<5q", out[2 * i][-1], 40 * k)[2:4] for k in range(n + 140)]
        assert got[n + 69] == (len(start), hash_of(start)), (i, start, final)
        assert got[n + 139] == (len(final.encode()), hash_of(final.encode())) and out[2 * i + 1][-1].decode() == final, i
        assert sum(g not in seen for g in got) <= 2 * n, i
        taken += len(set(got[n:n + 70])) - 1
    print(f"WP-TK-41 {taken} steps of {len(cases)} fields were taken back and done again")

    # The pointer: a click, two and three of them, and pulling
    text = "one two-three  four\nfive six".encode()
    program_says = lambda *events: [struct.unpack_from("<2q", program.batch([], [(1, 600, len(text), text + b"".join(events))], both=True, many=True)[0][-1], 40 * k) for k in range(len(events))]
    at = (12, 15)
    assert program_says(event(CLICK, *at)) == [(0, 0)]
    assert program_says(event(CLICK, *at), event(CLICK, *at), event(CLICK, *at), event(CLICK, *at)) == [(0, 0), (3, 0), (20, 0), (0, 0)]
    assert program_says(event(CLICK, *at), event(TIME, 10**9), event(CLICK, *at)) == [(0, 0)] * 3
    assert program_says(event(CLICK, *at, "held"), event(MOVE, 12, 300)) == [(0, 0), (20, 0)]
    assert program_says(event(CLICK, *at), event(CLICK, *at, "held"), event(MOVE, 590, 15))[-1] == (19, 0)
    print("WP-TK-41 PASS: words and lines are chosen by two and three clicks")
