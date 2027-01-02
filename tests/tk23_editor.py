#!/usr/bin/env python3
"""WP-TK-22, WP-TK-23, WP-TK-24, WP-TK-41 (AT-TK-13, AT-TK-22, AT-TK-23, AT-TK-32, AT-TK-33): random keys at one and at many carets in the code editor, next to an editor of some lines in Python: typing, moving, choosing, rows that move,
are copied, commented, set in and out, the same word everywhere, the clipboard; all of it taken back and done again. Then a file with a million rows: how long it takes until it can be seen, to jump in it and to type at its beginning."""

import random
import struct

import suite

from tk41_typing import hash_of
from unicode_rules import RECORDS, WORDS, places

SHIFT, CTRL, ALT = 1, 4, 8
BACK, TAB, ENTER, ESCAPE, HOME, LEFT, UP, RIGHT, DOWN, PAGE_UP, PAGE_DOWN, END, DELETE = 65288, 65289, 65293, 65307, 65360, 65361, 65362, 65363, 65364, 65365, 65366, 65367, 65535
INDENT = 4


class Editor:
    def __init__(self, text: str):
        self.text, self.sel, self.main = text, [[0, 0, -1]], 0
        self.leaves = False     # After Escape the next Tab goes out of the editor, and nothing is written

    # Rows
    def row(self, at: int) -> int:
        return self.text.count("\n", 0, at)

    def start(self, row: int) -> int:
        at = 0
        for _ in range(row):
            at = self.text.find("\n", at) + 1
            if at == 0:
                return len(self.text)
        return at

    def stop(self, row: int) -> int:
        at = self.text.find("\n", self.start(row))
        return len(self.text) if at < 0 else at

    def rows(self) -> int:
        return self.text.count("\n") + 1

    # Selections
    def tidy(self):
        mine = self.sel[min(max(self.main, 0), len(self.sel) - 1)][0]
        order = sorted(range(len(self.sel)), key=lambda i: min(self.sel[i][:2]))
        out = []
        for s in (self.sel[i] for i in order):
            if out:
                p = out[-1]
                a, z = min(s[:2]), max(p[:2])
                if a < z or a == z and (s[0] == s[1] or p[0] == p[1]):
                    low, high = min(*p[:2], a), max(z, *s[:2])
                    empty = s[0] == s[1]
                    back = p[0] < p[1] if empty else s[0] < s[1]
                    out[-1] = [low if back else high, high if back else low, (p if empty else s)[2]]
                    continue
            out.append(list(s))
        self.sel = out
        self.main = max((i for i, s in enumerate(out) if min(s[:2]) <= mine <= max(s[:2])), default=0)

    def only(self, anchor: int, at: int):
        self.sel, self.main = [[at, anchor, -1]], 0

    def collapse(self):
        self.sel = [[max(s[:2]), max(s[:2]), -1] for s in self.sel]
        self.tidy()

    def edit(self, edits: list[tuple[int, int, str]]):
        """All measured in the text as it is"""
        if not any(a < z or new for a, z, new in edits):
            return

        def moved(at, a, z, n, behind):
            if at < a:
                return at
            if at > z:
                return at + n - (z - a)
            return a + n if at == z and (z > a or behind) else a if at == a and not behind else a + (n if behind else 0)
        for a, z, new in reversed(edits):
            if a == z and not new:
                continue
            self.text = self.text[:a] + new + self.text[z:]
            for s in self.sel:
                empty = s[0] == s[1]
                at = moved(s[0], a, z, len(new), empty or s[0] > s[1])
                s[1] = at if empty else moved(s[1], a, z, len(new), s[1] > s[0])
                s[0] = at
        self.tidy()

    def spans(self) -> list[list[int]]:
        out = []
        for i in range(len(self.sel)):
            r = self.span(i)
            if out and out[-1][1] >= r[0] - 1:
                out[-1][1] = max(out[-1][1], r[1])
            else:
                out.append(list(r))
        return out

    def span(self, i: int) -> tuple[int, int]:
        a, z = sorted(self.sel[i][:2])
        first, last = self.row(a), self.row(z)
        return first, last - (last > first and self.start(last) == z)

    # Moving
    def step(self, s: list, how: str) -> list:
        at, keep = s[0], s[2]
        row = self.row(at)
        a, z = self.start(row), self.stop(row)
        line = self.text[a:z]
        if how in ("top", "end"):
            return [0 if how == "top" else len(self.text), -1]
        if how in ("up", "down"):
            keep = keep if keep >= 0 else at - a
            to = row - 1 if how == "up" else row + 1
            if to < 0 or to >= self.rows():
                return [0 if how == "up" else len(self.text), -1]
            return [min(self.start(to) + keep, self.stop(to)), keep]
        if how == "home":
            i = next((k for k, c in enumerate(line) if c not in " \t"), len(line)) + a
            return [i if at != i else a, -1]
        if how == "stop":
            return [z, -1]
        back = how in ("left", "word left")
        if at == (a if back else z):
            to = row - 1 if back else row + 1
            return [at, -1] if to < 0 or to >= self.rows() else [self.stop(to) if back else self.start(to), -1]
        if how in ("left", "right"):
            return [at + (-1 if back else 1), -1]
        words = places("word", WORDS, line)
        edges = [i for i in range(len(line) + 1) if words[i]]
        spoken = lambda i, j: any(RECORDS[ord(c)] & 1 << 20 for c in line[i:j])
        k = at - a
        if back:
            return [a + max((i for i, j in zip(edges, edges[1:]) if i < k and spoken(i, j)), default=0), -1]
        return [a + next((j for i, j in zip(edges, edges[1:]) if j > k and spoken(i, j)), len(line)), -1]

    def move(self, how: str, choose: bool):
        for s in self.sel:
            if not choose and s[0] != s[1] and how in ("left", "right"):
                s[:] = [min(s[:2]) if how == "left" else max(s[:2])] * 2 + [-1]
            else:
                s[0], s[2] = self.step(s, how)
                if not choose:
                    s[1] = s[0]
        self.tidy()

    # Commands
    def put(self, new: str):
        self.leaves = False
        self.edit([(*sorted(s[:2]), new) for s in self.sel])
        self.collapse()

    def erase(self, how: str):
        edits, before = [], 0
        for s in self.sel:
            a, z = sorted(s[:2])
            if a == z:
                a, z = sorted((s[0], self.step(s, how)[0]))
                if how == "left":
                    first = self.start(self.row(s[0]))
                    lead = self.text[first:s[0]]
                    if lead and not lead.strip(" "):
                        a = s[0] - (len(lead) % INDENT or INDENT)
            a = max(a, before)
            z = max(z, a)
            before = z
            edits.append((a, z, ""))
        self.edit(edits)
        self.collapse()

    def lead(self, row: int, until: int) -> str:
        line = self.text[self.start(row):until]
        return line[:len(line) - len(line.lstrip(" \t"))]

    def new_rows(self, where: int):
        edits = []
        for s in self.sel:
            a, z = sorted(s[:2])
            row = self.row(a)
            first, stop = self.start(row), self.stop(row)
            edge = a if where == 0 else stop
            new = self.lead(row, edge)
            if where < 2 and edge > first and self.text[edge - 1] in "{([:":
                new += " " * INDENT
            edits.append((a, z, "\n" + new) if where == 0 else (stop, stop, "\n" + new) if where == 1 else (first, first, self.lead(row, stop) + "\n"))
        if where:
            self.sel = [[e[0], e[0], -1] for e in edits]
        self.edit(edits)
        self.collapse()
        if where == 2:
            self.sel = [[s[0] - 1, s[0] - 1, -1] for s in self.sel]

    def carry(self, down: bool, twice: bool):
        spans = self.spans()
        if not twice and (spans[-1][1] >= self.rows() - 1 if down else spans[0][0] == 0):
            return
        edits, spots = [], [list(s) for s in self.sel]
        for first, last in spans:
            a, z = self.start(first), self.stop(last)
            if twice:
                new = self.text[a:z] + "\n"
                edits.append((a, a, new))
                shift = len(new) if down else 0
            elif down:
                b, e = self.start(last + 1), self.stop(last + 1)
                new = self.text[b:e] + self.text[z:b]
                edits += [(a, a, new), (z, e, "")]
                shift = len(new)
            else:
                b, e = self.start(first - 1), self.stop(first - 1)
                edits += [(b, a, ""), (z, z, self.text[e:a] + self.text[b:e])]
                shift = b - a
            for k, s in enumerate(self.sel):
                if a <= min(s[:2]) <= z:
                    spots[k] = [s[0] + shift, s[1] + shift, s[2]]
        self.edit(edits)
        if not twice or len(spans) == 1:
            self.sel = [[min(s[0], len(self.text)), min(s[1], len(self.text)), s[2]] for s in spots]
            self.tidy()

    def comment(self):
        rows = [r for a, z in self.spans() for r in range(a, z + 1) if self.text[self.start(r):self.stop(r)].strip(" \t")]
        if not rows:
            return
        lines = {r: self.text[self.start(r):self.stop(r)] for r in rows}
        leads = {r: len(l) - len(l.lstrip(" \t")) for r, l in lines.items()}
        if all(lines[r][leads[r]:].startswith("//") for r in rows):
            self.edit([(self.start(r) + leads[r], self.start(r) + leads[r] + 2 + (lines[r][leads[r] + 2:leads[r] + 3] == " "), "") for r in rows])
        else:
            at = min(leads.values())
            self.edit([(self.start(r) + at, self.start(r) + at, "// ") for r in rows])

    def tab(self, back: bool):
        many = any(a < z for a, z in (self.span(i) for i in range(len(self.sel))))
        if back or many:
            edits = []
            for first, last in self.spans():
                for r in range(first, last + 1):
                    a, z = self.start(r), self.stop(r)
                    if not back:
                        if a < z:
                            edits.append((a, a, " " * INDENT))
                    else:
                        n = 0
                        while a + n < z and n < INDENT and self.text[a + n] == " ":
                            n += 1
                        if n:
                            edits.append((a, a + n, ""))
            self.edit(edits)
        else:
            self.edit([(min(s[:2]), max(s[:2]), " " * (INDENT - (min(s[:2]) - self.start(self.row(min(s[:2])))) % INDENT)) for s in self.sel])
            self.collapse()

    def same(self, everywhere: bool):
        m = self.sel[self.main]
        if m[0] == m[1]:
            inside = lambda c: c.isalnum() and c.isascii() or c == "_" or ord(c) >= 128
            for s in self.sel:
                if s[0] == s[1]:
                    a = z = s[0]
                    while a > 0 and inside(self.text[a - 1]):
                        a -= 1
                    while z < len(self.text) and inside(self.text[z]):
                        z += 1
                    s[:] = [z, a, -1]
            self.tidy()
            m = self.sel[self.main]
            if not everywhere or m[0] == m[1]:
                return
        a, z = sorted(m[:2])
        what = self.text[a:z]
        if everywhere:
            self.sel, at = [], self.text.find(what)
            while at >= 0:
                self.sel.append([at + len(what), at, -1])
                at = self.text.find(what, at + len(what))
            self.main = len(self.sel) - 1
            self.tidy()
            return
        known, begin, turned = {min(s[:2]) for s in self.sel}, z, False
        while True:
            at = self.text.find(what, begin)
            if at < 0:
                if turned:
                    break
                turned, begin = True, 0
                continue
            begin = at + len(what)
            if at in known:
                if turned and at >= a:
                    break
                continue
            self.sel.append([begin, at, -1])
            self.main = len(self.sel) - 1
            break
        self.tidy()

    def copied(self) -> str:
        parts = [self.text[min(s[:2]):max(s[:2])] for s in self.sel if s[0] != s[1]]
        return "\n".join(parts) if parts else "".join(self.text[self.start(a):self.stop(z)] + "\n" for a, z in self.spans())

    def delete_rows(self):
        edits = []
        for first, last in self.spans():
            a, z = self.start(first), self.start(last + 1)
            if z == len(self.text) and a > 0 and last == self.rows() - 1:
                a -= 1
            edits.append((a, z, ""))
        self.edit(edits)
        self.collapse()

    def paste(self, text: str):
        self.leaves = False
        lines = text.split("\n")
        if len(lines) > 1 and lines[-1] == "":
            lines.pop()
        if len(lines) == len(self.sel) and len(lines) > 1:
            self.edit([(*sorted(s[:2]), l) for s, l in zip(self.sel, lines)])
            self.collapse()
        else:
            self.put(text)

    def key(self, key: int, mods: int) -> int:
        """What goes to the clipboard, as a hash"""
        shift, ctrl, alt = mods & SHIFT, mods & CTRL, mods & ALT
        letter = chr(key) if key < 128 else ""
        leaves, self.leaves = self.leaves, key == ESCAPE
        if key in (UP, DOWN):
            if ctrl and alt:
                s = self.sel[0 if key == UP else -1]
                at, keep = self.step(s, "up" if key == UP else "down")
                if self.row(at) != self.row(s[0]):
                    self.sel.append([at, at, keep])
                    self.main = len(self.sel) - 1
                    self.tidy()
            elif alt:
                self.carry(key == DOWN, bool(shift))
            else:
                self.move("up" if key == UP else "down", bool(shift))
        elif key in (LEFT, RIGHT, HOME, END):
            how = {LEFT: ("left", "word left"), RIGHT: ("right", "word right"), HOME: ("home", "top"), END: ("stop", "end")}[key][bool(ctrl)]
            self.move(how, bool(shift))
        elif key in (BACK, DELETE):
            self.erase({BACK: ("left", "word left"), DELETE: ("right", "word right")}[key][bool(ctrl)])
        elif key == ENTER:
            self.new_rows((2 if shift else 1) if ctrl else 0)
        elif key == TAB:
            if not leaves:
                self.tab(bool(shift))
        elif key == ESCAPE:
            m = self.sel[self.main]
            if len(self.sel) > 1:
                self.only(m[1], m[0])
            elif m[0] != m[1]:
                self.only(m[0], m[0])
        elif letter in "cx" and ctrl:
            said = self.copied().encode()
            if letter == "x":
                self.delete_rows() if all(s[0] == s[1] for s in self.sel) else self.put("")
            return hash_of(said)
        elif letter == "a":
            self.only(0, len(self.text))
        elif letter == "d":
            self.same(False)
        elif letter == "l":
            if shift:
                self.same(True)
            else:
                self.sel = [[self.start(z + 1), self.start(a), -1] for a, z in (self.span(i) for i in range(len(self.sel)))]
                self.tidy()
        elif letter == "k":
            self.delete_rows()
        elif letter == "/":
            self.comment()
        elif letter in "[]":
            many = [[s[0], s[1], s[2]] for s in self.sel]
            del many
            edits = []
            for first, last in self.spans():
                for r in range(first, last + 1):
                    a, z = self.start(r), self.stop(r)
                    n = 0
                    while letter == "[" and a + n < z and n < INDENT and self.text[a + n] == " ":
                        n += 1
                    if letter == "]" and a < z:
                        edits.append((a, a, " " * INDENT))
                    elif n:
                        edits.append((a, a + n, ""))
            self.edit(edits)
        return 0


def event(what: int, x: int = 0, y: int = 0, text: str = "") -> bytes:
    b = text.encode()
    return struct.pack("<4q", what, x, y, len(b)) + b


PIECES = ["a", "b", "one", "two", "_x", " ", " ", "  ", "    ", "\n", "\n", "\n", "{", "}", "(", ")", ":", ";", "// ", "//", "é", "1", ".", "one two\n", "    one {\n"]
KEYS = ([(k, m) for k in (LEFT, RIGHT, UP, DOWN, HOME, END) for m in (0, 0, 0, SHIFT, CTRL if k not in (UP, DOWN) else 0, SHIFT | CTRL if k not in (UP, DOWN) else SHIFT)] + [(BACK, 0)] * 4 + [(BACK, CTRL), (DELETE, 0), (DELETE, CTRL), (ENTER, 0), (ENTER, 0), (ENTER, CTRL), (ENTER, CTRL | SHIFT),
        (TAB, 0), (TAB, 0), (TAB, SHIFT), (ESCAPE, 0), (UP, ALT), (DOWN, ALT), (UP, ALT | SHIFT), (DOWN, ALT | SHIFT)] + [(UP, CTRL | ALT), (DOWN, CTRL | ALT)] * 3 + [(ord(c), CTRL) for c in "acxddl/[]"] + [(ord("l"), CTRL | SHIFT), (ord("k"), CTRL | SHIFT)])


def session(rng: random.Random, level: bool = False) -> tuple:
    """With `level` nobody goes up or down, where hints make a difference"""
    start = "".join(rng.choice(PIECES) for _ in range(rng.randint(0, 40)))
    m, events, want = Editor(start), [], []
    for _ in range(rng.randint(5, 50)):
        said, what = 0, rng.random()
        if what < 0.3:
            c = rng.choice(["a", "b", " ", "_", "{", "(", "é", "1", "/", "."])
            events.append(event(1, ord(c), 0, c))
            m.put(c)
        elif what < 0.93:
            key, mods = rng.choice(KEYS)
            if level and key in (UP, DOWN) and not (mods & ALT and not mods & CTRL):
                continue
            events.append(event(1, key, mods))
            said = m.key(key, mods)
        elif what < 0.97:
            new = "".join(rng.choice(PIECES) for _ in range(rng.randint(1, 5)))
            events.append(event(3, 0, 0, new))
            m.paste(new)
        else:
            events.append(event(7, rng.randint(0, 3 * 10**9)))
        bytes_to = lambda at: len(m.text[:at].encode())
        want.append((len(m.text.encode()), hash_of(m.text.encode()), len(m.sel), *[bytes_to(v) for s in m.sel for v in s[:2]], said))
    return start, events, want, m.text


def states(data: bytes):
    v, at = struct.unpack(f"<{len(data) // 8}q", data), 0
    while at < len(v):
        n = v[at + 2]
        yield v[at:at + 4 + 2 * n], v[at + 4 + 2 * n:at + 7 + 2 * n]
        at += 7 + 2 * n


if __name__ == "__main__":
    program = suite.Program(suite.ROOT / "tests/editor_player.npk")
    rng = random.Random("editor")
    sessions = [session(rng) for _ in range(suite.count(3000))]
    undo, redo = event(1, ord("z"), CTRL), event(1, ord("z"), CTRL | SHIFT)
    cases = [(4000, len(start.encode()), 0, 0, start.encode() + b"".join(events) + undo * 60 + redo * 60) for start, events, _, _ in sessions]
    count = carets = 0
    for i, ((start, events, want, final), out) in enumerate(zip(sessions, program.batch([], cases, both=True, many=True)[::2])):
        got = list(states(out[-1]))
        for k, w in enumerate(want):
            assert got[k][0] == w, (i, k, repr(start), [(*struct.unpack_from("<3q", e), e[32:].decode()) for e in events[max(0, k - 3):k + 1]], "got", got[k][0], "want", w, "before", got[k - 1][0] if k else None)
            rows, high = got[k][1][1], got[k][1][0]
            assert high == rows * (high // rows), "a row has another height than the others"
            count, carets = count + 1, max(carets, w[2])
        n = len(want)
        assert got[n + 59][0][:2] == (len(start.encode()), hash_of(start.encode())) and not got[n + 59][1][2], (i, "not all was taken back")
        assert got[n + 119][0][:2] == (len(final.encode()), hash_of(final.encode())), (i, "not all was done again")
    print(f"WP-TK-23 {count} keys in {len(sessions)} texts do what they should, with up to {carets} carets; all was taken back and done again")

    hinted = [session(rng, True) for _ in range(suite.count(600))]
    for i, ((start, events, want, _), out) in enumerate(zip(hinted, program.batch([], [(4000, len(s.encode()), 0, 0, 1, s.encode() + b"".join(e)) for s, e, _, _ in hinted], both=True, many=True)[::2])):
        for k, (w, g) in enumerate(zip(want, states(out[-1]))):
            assert g[0] == w, (i, k, repr(start), "with hints", g[0], w)
    print(f"WP-TK-23 the same in {len(hinted)} texts with hints that aren't in the text, and are passed in one step")

    # A million rows. Times are for a machine that does other things as well
    line = "    pass (raw weigh(left, 64i64)) => int64;      // what is left\n"
    big = "func:main = int32() {\n" + line * 999_998 + "}"
    jumps = [event(1, END, CTRL), event(1, HOME, CTRL)] + [event(4, -rng.randint(0, 20_000_000)) for _ in range(20)] + [event(4, rng.randint(0, 20_000_000)) for _ in range(20)]
    typing = [event(1, HOME, CTRL)] + [event(1, DOWN)] * 9 + [event(1, ord(c), 0, c) for c in "hello_there"] + [event(1, ENTER), event(1, BACK), event(1, BACK), event(1, ENTER)] * 5
    for wraps in 0, 1:
        runs = [program.batch([], [(1000, len(big), wraps, 1, big.encode() + b"".join(jumps + typing))], many=True)[0] for _ in range(3)]
        loaded, first = min(r[0] for r in runs), min(r[1] for r in runs)
        times = [min(t) for t in zip(*[struct.unpack(f"<{len(r[-1]) // 8}q", r[-1]) for r in runs])]
        shown = [a + b for a, b in zip(times[::2], times[1::2])]
        jump, typed = max(shown[2:len(jumps)]), sorted(shown[len(jumps) + 10:])[len(shown[len(jumps) + 10:]) * 9 // 10]
        print(f"WP-TK-24 {'wrapped' if wraps else 'plain'}: {len(big) / 2**20:.0f} MiB and a million rows in {loaded / 1e6:.0f} ms, seen {first / 1e6:.1f} ms later; a jump takes {jump / 1e6:.2f} ms, and a key at row 10 {typed / 1e6:.2f} ms")
        assert loaded < 1500e6 and first < 250e6 and jump < 40e6 and typed < 12e6
    print("WP-TK-24 PASS")
