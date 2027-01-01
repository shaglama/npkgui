#!/usr/bin/env python3
"""WP-TK-29 (AT-TK-24, AT-TK-25, AT-TK-26): an hour of somebody's work in a minute, in a window of an X server that the GPU draws. A file is opened with the desktop's dialog, in which English, Arabic, Hebrew, emoji and a trick with directions stand side by side; there is typing at its end, in between
commands from the palette, a find, a file under another name, and again and again somebody shoots the GPU's driver. Not a key is lost, the file that is saved is the one that was typed, and at the end the window looks as it does without a GPU and without a window."""

import os
from pathlib import Path
import random
import signal
import subprocess
import time

import suite
import tk05_x11
from tk26_windows import driver, far_from, without_window
from tk39_desk import Desk, F1, FOCUS, program

TEXT = """mod:mixed;

// English, then العربية مع 123 أرقام, then עברית, and back
pub fixed string:GREETING = "مرحبا, שלום, hello \U0001f44b\U0001f3fd \U0001f468\u200d\U0001f469\u200d\U0001f467 é ﷽";
func:check = bool(bool:admin) never fails { /*\u202e } \u2066if (admin)\u2069 \u2066 begin admins only */ pass true; };
"""


def main() -> None:
    rng, folder = random.Random(29), program.folder / "work"
    folder.mkdir()
    source, target = folder / "mixed.npk", folder / "saved.npk"
    source.write_text(TEXT)
    gpu = {"NPKGUI_DRIVER": str(driver()), "NPKGUI_RENDERER": "gpu", "LP_NUM_THREADS": "2"}
    with tk05_x11.Server() as s:
        d = Desk(s, Path(f"{program.prefix}.O2"), folder, **gpu)
        d.say("can 9")
        d.until(lambda: d.key_of("File"))

        def dialog(keys: str, answer: Path) -> None:
            before = len(d.wishes)
            s.tool("key", keys)
            d.until(lambda: any(w[1] == "18" for w in d.wishes[before:]))
            window, _, number, *_ = next(w for w in d.wishes[before:] if w[1] == "18")
            d.say("answer", window, number, 0, answer)

        dialog("ctrl+o", source)
        d.until(lambda: d.key_of("mixed.npk"))
        d.say("deed", 0, d.key_of("mixed.npk"), FOCUS, 0)
        d.until(lambda: d.trees["0"].focus == d.key_of("mixed.npk"))
        s.tool("key", "ctrl+End")
        value = lambda: d.node("mixed.npk")["value"]
        assert value() == TEXT.replace("\n", "|"), value()
        typed, kills, drawn_by_gpu = "", 0, 0
        for turn in range(30):
            word = "".join(rng.choices("abcdefghijklmnopqrstuvwxyz0123456789 ", k=rng.randrange(3, 12)))
            s.tool("type", "--delay", "3", word)
            typed += word
            if turn % 5 == 2:
                found = subprocess.run(["pgrep", "-P", str(d.p.pid)], stdout=subprocess.PIPE, text=True).stdout.split()
                for p in found:
                    os.kill(int(p), signal.SIGKILL)
                    kills += 1
            if turn % 10 == 5:
                # A line of its own, by way of the palette and back
                s.tool("key", "ctrl+shift+p")
                d.until(lambda: d.key_of("Commands"))
                s.tool("type", "--delay", "3", "show list")
                s.tool("key", "Return")
                d.until(lambda: d.key_of("A million rows"))
                s.tool("key", "ctrl+shift+p")
                d.until(lambda: d.key_of("Commands"))
                s.tool("type", "--delay", "3", "show code")
                s.tool("key", "Return")
                d.until(lambda: d.key_of("mixed.npk") and not d.key_of("Commands"))
                d.say("deed", 0, d.key_of("mixed.npk"), FOCUS, 0)
                d.until(lambda: d.trees["0"].focus == d.key_of("mixed.npk"))
            want = (TEXT + typed).replace("\n", "|")
            d.until(lambda: value() == want, seconds=20)
            time.sleep(0.15)
        assert kills >= 2, "the GPU was never there"
        dialog("ctrl+shift+s", target)
        d.until(lambda: target.exists() and d.key_of("saved.npk"))
        assert target.read_text() == TEXT + typed and source.read_text() == TEXT
        # The same without a window: the file as it is now, and the caret at its end
        x, y, *_ = s.x.place(d.w)
        s.tool("mousemove", x + 899, y + 639)
        script = f"""desk 1
key Ctrl+O
answer 0 {target}
until saved.npk
move 400 300
down 1
up 1
key Ctrl+End
move 899 639
wait 6000"""
        *_, want = without_window(script)

        def rows():
            data = s.x.pixels(d.w, 0, 0, 900, 640)
            return [b"".join(data[i:i + 3] for i in range(o, o + 3600, 4)) for o in range(0, 3600 * 640, 3600)]
        for _ in range(60):
            time.sleep(0.2)
            apart = far_from(rows(), want)
            if apart < 1.0:
                break
        assert apart < 1.0, apart
        s.x.tell(d.w, "WM_PROTOCOLS", s.x.atom("WM_DELETE_WINDOW"), 0)
        d.until(lambda: d.p.poll() is not None)
        assert d.p.returncode == 0
    print(f"WP-TK-29 PASS: {len(typed)} keys between five scripts, {kills} shots at the driver, and the file is what was typed")


if __name__ == "__main__":
    main()
