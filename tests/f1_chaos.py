#!/usr/bin/env python3
"""WP-F1I-14 (AT-F1I-17, AT-F1I-18): everything goes wrong while somebody types. The gallery in a window of X, drawn by the GPU, on a desktop with a portal, an input method and a screen reader. Its GPU driver is shot again and again,
also while it draws widgets that move; the clipboard belongs to somebody who never answers, never stops, or dies in the middle; and the bus goes while the input method holds keys. Not a key is lost or in the wrong place, no file stays
open, and the program ends as it should. And how much of a processor each key takes."""

import os
from pathlib import Path
import random
import re
import signal
import subprocess
import tempfile
import threading
import time

import suite            # says where numpy is
import numpy as np

import tk05_x11
from bus_side import IBUS, PORTAL, Variant
from f1_desktop import Seen, Window, path
from tk26_windows import driver, still
from x_side import X

DESK_DIALOGS, DESK_READER = 1, 8           # of src/ui/events.npk
LETTERS = "abcdefghijklmnopqrstuvwxyz0123456789 "


def files_of(pid: int) -> dict[str, int]:
    """What it has open, by kind"""
    kinds: dict[str, int] = {}
    for f in Path(f"/proc/{pid}/fd").iterdir():
        try:
            kind = re.sub(r"[\d]+|npkgui-x-\w+", "N", os.readlink(f))
        except FileNotFoundError:
            continue
        kinds[kind] = kinds.get(kind, 0) + 1
    return kinds


def shoot(pid: int, how: int) -> int:
    """Whoever draws for it"""
    found = subprocess.run(["pgrep", "-P", str(pid)], stdout=subprocess.PIPE, text=True).stdout.split()
    for p in found:
        os.kill(int(p), how)
    return len(found)


class Hostile(threading.Thread):
    """Owns the clipboard, and serves it in its way"""

    WAYS = "hangs", "endless", "dies", "none"

    def __init__(self, s, way: str):
        super().__init__(daemon=True)
        kinds = {"UTF8_STRING": b"z" * 250_000 if way == "endless" else b"never whole " * 1_000_000}
        self.way, self.o = way, tk05_x11.Owner(s, {} if way == "none" else kinds, pieces={"endless": 250_000, "dies": 2000}.get(way, 0), hangs=way == "hangs")
        self.start()

    def run(self) -> None:
        try:
            self.o.serve(2, most=100 << 20 if self.way == "endless" else None)
        except (AssertionError, OSError, ValueError):
            pass                                                # nobody asked, or it has been closed

    def gone(self) -> None:
        self.o.x.sock.close()


def pastes(s, w, text: str) -> None:
    """Somebody decent, in small pieces"""
    o = tk05_x11.Owner(s, {"UTF8_STRING": text.encode()}, pieces=7)
    t = threading.Thread(target=lambda: o.serve(2), daemon=True)
    t.start()
    w.key("ctrl+v")
    while t.is_alive():
        w.d.turn()
        time.sleep(0.002)
    w.d.rest(0.3)
    o.close()


def copied(s, w) -> str:
    """All of the text, as another program gets it"""
    w.key("ctrl+a", "ctrl+c")
    s.settle(0.5)
    x = X(s.display)
    to = x.window()
    x.convert(to, "CLIPBOARD", "UTF8_STRING")
    x.wait(lambda m: m[0] & 127 == 31)
    kind, data = x.prop(to, "TEST", remove=True)
    assert kind == "UTF8_STRING", kind
    x.close()
    return data.decode()


def chaos() -> str:
    rng = random.Random(14)
    gpu = {"NPKGUI_DRIVER": str(driver()), "NPKGUI_RENDERER": "gpu", "LP_NUM_THREADS": "2"}
    with tk05_x11.Server() as s:
        w = Window(s, PORTAL, IBUS, reader=True, **gpu)
        d = w.d
        d.wants_keys = False                                    # letters are letters, but it gets each of them first
        x, y, *_ = s.x.place(w.w)

        def show(page: str) -> None:
            """By the palette, and nobody waits for it"""
            w.key("ctrl+shift+p")
            s.tool("type", "--delay", "2", f"show {page}")
            w.key("Return")
            d.rest(0.1)

        def to_the_end() -> None:
            s.tool("mousemove", x + 500, y + 300, "click", 1)
            w.key("ctrl+End")
            d.rest(0.1)
        show("code")
        place_of_code = lambda: next((p for p, n in Seen(d).all.items() if n["role"] == "text" and n["name"] != "Notes"), None)
        d.until(place_of_code, "for the code")
        to_the_end()
        code = d.until(place_of_code)
        text = lambda: d.ask(code, "Text", "GetText", "ii", 0, -1)[0]
        want = text()
        end = time.monotonic() + 20
        while shoot(w.p.pid, 0) == 0 or len(files_of(w.p.pid)) < 4:
            assert time.monotonic() < end, "the GPU was never there"
            d.turn()
        d.rest(1)
        before, shots, enemies, lost_bus = files_of(w.p.pid), 0, [], False
        turns = suite.count(36)
        for turn in range(turns):
            word = "".join(rng.choices(LETTERS, k=rng.randrange(3, 14)))
            if turn == turns // 2:
                # The bus goes while the input method has keys
                d.until(lambda: text() == want, "for the keys so far")
                d.hold = {"ProcessKeyEvent"}
                s.tool("type", "--delay", "2", word)
                d.until(lambda: d.held, "for held keys")
                for b in d.buses:
                    b.socket.close()
                    b.there = False
                d.buses, lost_bus = [], True
                want += word
                continue
            if turn % 4 == 1:
                enemies.append(Hostile(s, Hostile.WAYS[turn // 4 % 4]))
                w.key("ctrl+v")
                d.until(lambda: enemies[-1].o.asked, "for somebody who wants what is in the clipboard")
            s.tool("type", "--delay", "2", word)
            want += word
            if turn % 4 == 1:
                d.rest(0.1)
                if enemies[-1].way == "dies":
                    enemies[-1].gone()
            if turn % 6 == 2:
                shots += shoot(w.p.pid, rng.choice((signal.SIGKILL, signal.SIGSEGV)))
            if turn % 6 == 5:
                show("instruments")
                s.settle(rng.uniform(0.3, 1))
                shots += shoot(w.p.pid, rng.choice((signal.SIGKILL, signal.SIGSEGV)))
                s.settle(rng.uniform(0, 0.2))
                show("code")
                if not lost_bus:
                    code = d.until(place_of_code, "for the code")
                to_the_end()
            if turn % 9 == 7:
                more = "".join(rng.choices(LETTERS + "äß∮", k=60)) + "."
                pastes(s, w, more)
                want += more
            if not lost_bus:
                end = time.monotonic() + 20
                while (got := text()) != want:
                    assert time.monotonic() < end, (turn, word, got[-60:], want[-60:])
            d.rest(0.15)
            assert w.p.poll() is None, (turn, w.p.returncode)
        assert shots >= 3, shots                                # after three losses the processor draws for good
        for e in enemies:
            e.gone()
        s.settle(1)
        got = copied(s, w)
        assert got == want, (len(got), len(want), next((i for i, (a, b) in enumerate(zip(got, want)) if a != b), None), got[-200:], want[-200:])
        # As many files as before, whether there is a GPU now or not
        end = time.monotonic() + 15
        while more := {k: (n, before.get(k, 0)) for k, n in files_of(w.p.pid).items() if n > before.get(k, 0)}:
            assert time.monotonic() < end, more
            time.sleep(0.05)
        w.ends()
    return f"{turns} words typed while the driver was shot {shots} times, {len(enemies)} clipboards were hostile and the bus went: every key is there, and no file is left open"


USUAL = 900_000                 # ns for a copy of 2560 x 1440 pixels


def copy_ns() -> float:
    """What this machine needs for that just now: other programs may want it too, and then everything takes longer"""
    a, b = np.full((1440, 2560), 7, np.uint32), np.zeros((1440, 2560), np.uint32)
    times = []
    for _ in range(60):
        began = time.perf_counter_ns()
        np.copyto(b, a)
        times.append(time.perf_counter_ns() - began)
    return float(np.median(times[10:]))


def each_key() -> str:
    """From the key to the picture, in a file of 100,000 lines and a window of 1920 x 1080, with and without somebody who wants to hear of everything"""
    rng = random.Random(26)
    with tempfile.TemporaryDirectory() as folder:
        file, out, script = (Path(folder) / name for name in ("large.npk", "keys.txt", "script"))
        file.write_text("".join(f"func:step_{n} = int64(int64:a) never fails {{ pass a + {n}i64; }};    // {rng.choice(('one', 'another'))} of many\n" for n in range(100_000)))
        for attempt in range(5):
            copy, took = max(copy_ns(), USUAL), {}
            for desk, name in ((DESK_DIALOGS | DESK_READER, "with a screen reader"), (DESK_DIALOGS, "without one")):
                script.write_text(f'size 1920 1080\ndesk {desk}\nclick "Code"\nkey ctrl+o\nanswer 0 {file}\nuntil large.npk\nwait 1000\nmove 500 300\ndown\nup\nkeys 305 {out}\n')
                subprocess.run([f"{still.prefix}.O2", "gallery", script], check=True, timeout=120)
                keys = np.loadtxt(out, dtype=np.int64)
                assert keys.shape == (305, 5) and np.median(keys[:, 4]) <= 2, (keys.shape, np.median(keys[:, 4]))
                took[name] = float(np.median(keys[:, :4].sum(1))) / 1e6
            if max(took.values()) < 1.5 * copy / USUAL:
                break
        else:
            raise AssertionError(f"a key takes {took} ms, where a copy of a frame takes {copy / 1e6:.2f}")
    slower = "" if copy < 1.05 * USUAL else f", while this machine is {copy / USUAL:.1f} times as slow as it can be"
    return "in a file of 100,000 lines a key takes " + " and ".join(f"{ms:.2f} ms {name}" for name, ms in took.items()) + slower


PARTS = chaos, each_key


def main() -> None:
    for said in suite.spread(lambda i: PARTS[i](), list(range(len(PARTS))), jobs=2):
        print(said)
    print("WP-F1I-14 PASS: nothing is lost when everything goes wrong, and keys are quick")


if __name__ == "__main__":
    main()
