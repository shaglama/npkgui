"""WP-TK-30 (AT-TK-03..07) -- what comes from a window system is not trusted: thousands of conversations of which something is cut off, changed, put in twice or made up go to the hosts, which may end the connection, and nothing else."""

import concurrent.futures
import os
import random
import struct

import suite
from wayland_mock import Mock
from x_mock import EVENT, XMock
import tk03_wayland as way

program = suite.Program(suite.ROOT / "tests/packets_player.npk")


def recorded() -> tuple[bytes, list[int], list[int]]:
    """What a compositor says in a conversation with everything in it."""
    with Mock(seat=7, versions={"zwp_linux_dmabuf_v1": 3}) as w:
        w.start([f"{way.program.prefix}.O2", "wayland"])
        w.until(lambda: sum(c[2] == "sync" for c in w.calls) == 2)
        w.settle()
        w.mark()
        w.say("open 400 300")
        w.until(lambda: w.windows and w.windows[0].commits)
        w.settle()
        s, p, k, t, d, i = w.windows[0], w.first("wl_pointer"), w.first("wl_keyboard"), w.first("wl_touch"), w.first("wl_data_device"), w.first("zwp_text_input_v3")
        f = way.memory(way.keymap())
        w.send(k, "keymap", 1, f, 1000)
        os.close(f)
        w.send(k, "repeat_info", 25, 600)
        w.send(k, "enter", 7, s.number, b"\1\0\0\0")
        w.send(k, "modifiers", 8, 1, 0, 0, 0)
        for n in (30, 31, 42, 28):
            w.send(k, "key", 9, 1000, n, 1)
            w.send(k, "key", 9, 1001, n, 0)
        w.send(p, "enter", 10, s.number, 30.0, 30.0)
        for n in range(4):
            w.send(p, "motion", 1000 + n, 30.5 + n, 40.0)
            w.send(p, "button", 11, 1000, 0x110 + n, n % 2)
            w.send(p, "axis", 9, n % 2, 4.0)
            w.send(p, "axis_value120", n % 2, 120)
            w.send(p, "frame")
        w.send(t, "down", 12, 100, s.number, 0, 50.0, 50.0)
        w.send(t, "motion", 101, 0, 51.0, 50.0)
        w.send(t, "up", 13, 102, 0)
        w.configure(s, 500, 400, [1, 4])
        w.send(s.fraction, "preferred_scale", 180)
        w.send(s.decoration, "configure", 2)
        o = w.offer("wl_data_offer", d, [way.UTF8, "text/uri-list", "image/png"])
        w.send(d, "selection", o)
        q = w.offer("wl_data_offer", d, [way.UTF8])
        w.send(d, "enter", 14, s.number, 40.0, 40.0, q)
        w.send(d, "motion", 15, 41.0, 40.0)
        w.send(d, "drop")
        w.send(d, "leave")
        c = w.first("zwp_primary_selection_device_v1")
        r = w.offer("zwp_primary_selection_offer_v1", c, [way.UTF8])
        w.send(c, "selection", r)
        w.send(i, "enter", s.number)
        w.send(i, "preedit_string", "ab", 0, 1)
        w.send(i, "commit_string", "xyz")
        w.send(i, "delete_surrounding_text", 1, 1)
        w.send(i, "done", 1)
        w.send(w.first("xdg_wm_base"), "ping", 5)
        w.send(s.number, "enter", next(iter(w.screen_of.values())))
        w.send(w.registry, "global", 300, "wl_output", 4)
        w.send(w.registry, "global_remove", 300)
        w.send(w.seat, "capabilities", 2)
        w.send(s.role[1], "close")
        return w.tape, w.marks, w.files_sent


def recorded_x() -> tuple[bytes, list[int], list[int]]:
    """The same of an X server."""
    with XMock() as m:
        m.start(f"{way.program.prefix}.O2")
        m.until(lambda: sum(c[0] == 43 for c in m.calls) == 3)
        m.settle()
        m.mark()
        m.say("open 400 300")
        m.until(lambda: any(l[0] == "MayDraw" for l in m.lines))
        m.until(lambda: any(c[:2] == (137, 2) for c in m.calls))
        # The first answer to a picture
        m.marks.append(m.tape.rindex(struct.pack("<BB", 68, 0)))
        m.settle()
        w = m.windows[0]
        m.crossing(7, w, 10, 20)
        for n in range(4):
            m.input(6, w, 10 + n, 20, axes={0: 5, 3: 1000.0 + 15 * n})
            m.input(4, w, 10, 20, detail=n + 1)
            m.input(5, w, 10, 20, detail=n + 1)
            m.input(18 + n % 3, w, 30, 40, detail=7)
        m.generic("XInputExtension", 1, struct.pack("<HIHHB11x", 2, 1000, 2, 12, 1) + b"".join(x for x in [m.devices[0][2][1]]))
        for code in (38, 50, 64, 38):
            m.event(2, code, struct.pack("<IIIIhhhhHB", 1000, 0x50, w, 0, 10, 10, 10, 10, 0, 1))
            m.event(3, code, struct.pack("<IIIIhhhhHB", 1001, 0x50, w, 0, 10, 10, 10, 10, 1, 1))
        m.event(9, 3, struct.pack("<IB", w, 0))
        m.event(22, 0, struct.pack("<IIIhhHHHB", w, w, 0, 5, 5, 500, 400, 0, 0))
        m.event(EVENT["XKEYBOARD"], 1, bytes(28))
        m.event(EVENT["XKEYBOARD"], 2, bytes(28))
        m.message(w, "WM_PROTOCOLS", m.atom("_NET_WM_PING"), 5, w)
        m.message(w, "WM_PROTOCOLS", m.atom("_NET_WM_SYNC_REQUEST"), 5, 6, 7)
        m.message(w, "WM_PROTOCOLS", m.atom("WM_DELETE_WINDOW"), 5)
        m.message(w, "XdndEnter", 0x77, 5 << 24 | 1, m.atom("text/uri-list"))
        m.message(w, "XdndPosition", 0x77, 0, 60 << 16 | 70, 5, 0)
        m.message(w, "XdndDrop", 0x77, 0, 5)
        m.settle()
        m.event(31, 0, struct.pack("<IIIII", 5, w, m.atom("XdndSelection"), m.atom("text/uri-list"), m.atom("NPKGUI_1")))
        m.settle()
        m.event(28, 0, struct.pack("<IIIB", w, m.atom("_NET_WM_STATE"), 5, 0))
        m.event(28, 0, struct.pack("<IIIB", 0x50, 23, 5, 0))
        m.event(28, 0, struct.pack("<IIIB", w, m.atom("NPKGUI_1"), 5, 1))
        m.event(30, 0, struct.pack("<IIIIII", 5, w, 0x77, m.atom("CLIPBOARD"), m.atom("UTF8_STRING"), m.atom("X")))
        m.event(29, 0, struct.pack("<III", 5, w, m.atom("CLIPBOARD")))
        m.event(10, 3, struct.pack("<IB", w, 0))
        m.event(18, 0, struct.pack("<IIB", w, w, 0))
        m.event(12, 0, struct.pack("<IHHHHH", w, 0, 0, 400, 300, 0))
        m.settle()
        return m.tape, m.marks, []


def pieces_x(b: bytes, first: bool):
    """Where its messages begin, and how long they are."""
    at = 0
    if first:
        n = 8 + 4 * struct.unpack_from("<H", b, 6)[0]
        yield 0, n
        at = n
    while at + 32 <= len(b):
        n = 32 + (4 * struct.unpack_from("<I", b, at + 4)[0] if b[at] in (1, 35) else 0)
        yield at, n
        at += n


def spoiled_x(rng: random.Random, tape: bytes, marks: list[int]) -> tuple[bytes, int, int]:
    parts = [bytearray(tape[:marks[0]]), bytearray(tape[marks[0]:marks[1]]), bytearray(tape[marks[1]:])]
    which = rng.choice([0, 0, 1, 2, 2, 2, 2])
    b = parts[which]
    where = list(pieces_x(b, which == 0))
    for _ in range(rng.choice([1, 1, 2, 4, 8, 40])):
        m, size = rng.choice(where)
        pick = rng.randrange(8)
        if m + size > len(b) or size < 8:
            continue
        if pick == 0 and rng.random() < 0.3:
            del b[rng.randrange(len(b)):]
            break
        if pick == 1:
            b[rng.randrange(len(b))] ^= 1 << rng.randrange(8)
        elif pick == 2:                                 # another kind of event
            b[m] = rng.choice([0, 1, *range(2, 36), 68, 72, 163, rng.randrange(256)])
        elif pick in (3, 4):                            # another number
            k = m + rng.randrange(size // 4) * 4
            struct.pack_into("<I", b, k, rng.choice([0, 1, 2, 3, 0x7FFFFFFF, 0x80000000, 0xFFFFFFFF, 0x3FFFFFFF, rng.getrandbits(32), rng.randrange(300), 0x400001 + rng.randrange(12)]))
        elif pick == 5:                                 # and a short one
            struct.pack_into("<H", b, m + 2 * rng.randrange(size // 2), rng.choice([0, 1, 255, 32767, 32768, 65535, rng.getrandbits(16)]))
        elif pick == 6:
            piece = bytes(b[m:m + size])
            to = rng.choice(where)[0]
            if not (which == 0 and to == 0):
                b[to:to] = piece
            break
        elif pick == 7:
            del b[m:m + size]
            break
    return b"".join(parts), len(parts[0]), len(parts[1])


def spoiled(rng: random.Random, tape: bytes, marks: list[int]) -> tuple[bytes, int, int]:
    """One conversation with something wrong in it, and where its parts end."""
    parts = [bytearray(tape[:marks[0]]), bytearray(tape[marks[0]:marks[1]]), bytearray(tape[marks[1]:])]
    which = rng.choice([0, 1, 2, 2, 2, 2])
    b = parts[which]
    starts, at = [], 0
    while at < len(b):
        starts.append(at)
        at += struct.unpack_from("<I", b, at + 4)[0] >> 16
    for _ in range(rng.choice([1, 1, 1, 2, 5, 30])):
        m = rng.choice(starts)
        size = struct.unpack_from("<I", b, m + 4)[0] >> 16 if m + 8 <= len(b) else 8
        pick = rng.randrange(9)
        if pick == 0 and len(b) > 4:
            del b[rng.randrange(len(b)):]
            break
        if m + 8 > len(b):
            continue
        if pick == 1:
            b[rng.randrange(len(b))] ^= 1 << rng.randrange(8)
        elif pick == 2:                                 # another object
            struct.pack_into("<I", b, m, rng.choice([0, 1, 2, 5, rng.randrange(60), 0xFF000000, 0xFF000001, 0xFF00FFFF, 0xFFFFFFFF, rng.getrandbits(32)]))
        elif pick == 3:                                 # another event
            struct.pack_into("<H", b, m + 4, rng.choice([rng.randrange(12), 65535]))
        elif pick == 4:                                 # another length
            struct.pack_into("<H", b, m + 6, rng.choice([0, 4, 8, 9, 12, max(size - 4, 0), min(size + 4, 65535), 65532, 65535]))
        elif pick == 5 and size > 8 and m + size <= len(b):        # another number
            struct.pack_into("<I", b, m + 8 + 4 * rng.randrange(max((size - 8) // 4, 1)), rng.choice([0, 1, 2, 0x7FFFFFFF, 0x80000000, 0xFFFFFFFF, 0xFF000000, 0xFF000003, rng.getrandbits(32), rng.randrange(64)]))
        elif pick == 6 and m + size <= len(b):          # twice, or somewhere else
            piece = bytes(b[m:m + size])
            to = rng.choice(starts)
            b[to:to] = piece
            break
        elif pick == 7 and m + size <= len(b):          # never
            del b[m:m + size]
            break
        elif pick == 8:                                 # made up
            n = rng.randrange(0, 12)
            b[m:m] = struct.pack("<II", rng.choice([1, 2, rng.randrange(40)]), (8 + 4 * n) << 16 | rng.randrange(8)) + rng.randbytes(4 * n)
            break
    return b"".join(parts), len(parts[0]), len(parts[1])


def hosts(n: int, kind: str, record, spoil):
    tape, marks, files = record()
    # How many files go with each part
    held = [sum(f <= marks[0] for f in files), sum(marks[0] < f <= marks[1] for f in files), sum(f > marks[1] for f in files)]
    whole = program.batch(kind, [(marks[0], marks[1] - marks[0], *held, tape)], both=True)
    assert whole[0][1] == 1 and whole[0][0] > 30 and whole[0][2] == 0, whole

    def share(seed: int):
        rng = random.Random(seed)
        cases = []
        for _ in range(min(n, 1250)):
            data, a, b = spoil(rng, tape, marks)
            cases.append((a, b, *(held if rng.random() < 0.8 else [rng.randrange(3) for _ in range(3)]), data))
        answers = program.batch(kind, cases)
        assert all(r[2] == 0 for r in answers), "files stay open"
        return sum(r[1] for r in answers), sum(r[0] for r in answers)

    with concurrent.futures.ThreadPoolExecutor(8) as pool:
        got = list(pool.map(share, range(max(n // 1250, 1))))
    print(f"TK-30 {kind}: {max(n // 1250, 1) * min(n, 1250)} spoiled conversations, {sum(a for a, _ in got)} of them with a beginning that is good enough, {sum(b for _, b in got)} events")


if __name__ == "__main__":
    hosts(suite.count(10000), "wayland", recorded, spoiled)
    hosts(suite.count(10000), "x11", recorded_x, spoiled_x)
    print("TK-30 PASS")
