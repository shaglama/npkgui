"""WP-TK-25, WP-TK-26, WP-TK-29, WP-TK-31 (AT-TK-05, AT-TK-24, AT-TK-25) -- a program in real windows, of Wayland and of X: it looks as it does without a window, it does nothing while nobody does anything, and no key is lost, whatever
happens to the GPU."""

import concurrent.futures
import os
from pathlib import Path
import random
import re
import signal
import struct
import subprocess
import sys
import tempfile
import time
import traceback
import zlib

import suite
import tk05_x11
from wayland_mock import Mock
import tk03_wayland as way

program = suite.Program(suite.ROOT / "tests/window_player.npk")
still = suite.Program(suite.ROOT / "tests/ui_player.npk")
VULKAN = suite.ROOT.parent / "npkvulkan"


def decoded(png: bytes, most=1 << 30) -> tuple[int, int, list[bytes]]:
    """Width, height and the rows of an opaque picture, as blue, green and red: the first ones, if there are more than `most`"""
    at, data = 8, b""
    while at < len(png):
        size, = struct.unpack_from(">I", png, at)
        kind = png[at + 4:at + 8]
        if kind == b"IHDR":
            width, height, depth, colour = struct.unpack_from(">IIBB", png, at + 8)
        if kind == b"IDAT":
            data += png[at + 8:at + 8 + size]
        at += 12 + size
    n = {2: 3, 6: 4}[colour]
    assert depth == 8
    raw, rows, before = zlib.decompress(data), [], bytearray(n * width)
    for y in range(min(height, most)):
        line = raw[y * (n * width + 1):(y + 1) * (n * width + 1)]
        how, row = line[0], bytearray(line[1:])
        for i in range(len(row)):
            a, b, c = row[i - n] if i >= n else 0, before[i], before[i - n] if i >= n else 0
            if how == 1:
                row[i] = row[i] + a & 255
            elif how == 2:
                row[i] = row[i] + b & 255
            elif how == 3:
                row[i] = row[i] + (a + b) // 2 & 255
            elif how == 4:
                p = a + b - c
                row[i] = row[i] + min((abs(p - a), 0, a), (abs(p - b), 1, b), (abs(p - c), 2, c))[2] & 255
        rows.append(bytes(row))
        before = row
    return width, height, [b"".join(bytes((r[i + 2], r[i + 1], r[i])) for i in range(0, n * width, n)) for r in rows]


def without_window(script: str, width=900, height=640, scale=120) -> tuple[int, int, list[bytes]]:
    with tempfile.TemporaryDirectory(prefix="npkgui-") as folder:
        Path(folder, "s").write_text(f"size {width} {height} {scale}\n{script}\nshot {folder}/p.png\n")
        subprocess.run([f"{still.prefix}.O2", "gallery", f"{folder}/s"], check=True)
        return decoded(Path(folder, "p.png").read_bytes())


def busy(pid: int) -> int:
    """How long it has worked, in hundredths of a second"""
    v = Path(f"/proc/{pid}/stat").read_text().rsplit(")", 1)[1].split()
    return int(v[11]) + int(v[12])


def shown_rows(w: Mock, s, left: int, top: int, width: int, height: int) -> list[bytes]:
    b = w.buffers[s.buffer]
    out = []
    for y in range(top, top + height):
        o = b["offset"] + y * b["stride"] + 4 * left
        row = b["memory"][o:o + 4 * width]
        out.append(b"".join(row[i:i + 3] for i in range(0, 4 * width, 4)))
    return out


def equal(got: list[bytes], want: list[bytes], what: str, most=0):
    assert len(got) == len(want), what
    for y, (a, b) in enumerate(zip(got, want)):
        if a != b:
            far = max(abs(p - q) for p, q in zip(a, b))
            assert far <= most, f"{what}: row {y} is another one, by up to {far}"


def start(w: Mock, path: str, env=None, size=None, states=(4,)):
    w.size, w.states = size or (0, 0), states
    w.start([path, "wayland", "gallery"], env)
    w.until(lambda: w.windows and w.windows[0].commits, seconds=20, what="for the first picture")
    w.settle()
    return w.windows[0]


def press(w: Mock, s, x: int, y: int, margin=24):
    p = w.first("wl_pointer")
    w.send(p, "enter", w.next(), s.number, x + margin, y + margin)
    w.send(p, "motion", int(time.monotonic() * 1000) & 0xFFFFFFFF, x + margin, y + margin)
    for state in (1, 0):
        w.send(p, "button", w.next(), int(time.monotonic() * 1000) & 0xFFFFFFFF, 0x110, state)
        w.send(p, "frame")
        w.round()
    w.send(p, "leave", w.next(), s.number)
    w.send(p, "frame")
    w.round()


def type_in(w: Mock, text: str):
    """Keys of an American keyboard, one after the other"""
    k = w.first("wl_keyboard")
    order = "1234567890-=  qwertyuiop[]  asdfghjkl;'` \\zxcvbnm,./"
    for c in text:
        code = 57 if c == " " else order.index(c) + 2
        w.send(k, "key", w.next(), int(time.monotonic() * 1000) & 0xFFFFFFFF, code, 1)
        w.send(k, "key", w.next(), int(time.monotonic() * 1000) & 0xFFFFFFFF, code, 0)


def us_keys(w: Mock, s):
    """A keyboard, one of those that are kept, with the letters where an American one has them"""
    import json
    import lzma
    data = next(m[1] for m in json.loads(lzma.decompress((suite.ROOT / "tests/keymaps.xz").read_bytes())) if m[0] == "bw caps:none").encode() + b"\0"
    k, f = w.first("wl_keyboard"), way.memory(data)
    w.send(k, "keymap", 1, f, len(data))
    os.close(f)
    w.send(k, "enter", w.next(), s.number, b"")
    w.round()


def content(w: Mock) -> str:
    """Everything of the field with the focus, by way of the clipboard"""
    k, d = w.first("wl_keyboard"), w.first("wl_data_device_manager")
    n = len(w.called("wl_data_device", "set_selection"))
    w.send(k, "modifiers", w.next(), 4, 0, 0, 0)
    type_in(w, "ac")
    w.send(k, "modifiers", w.next(), 0, 0, 0, 0)
    w.until(lambda: len(w.called("wl_data_device", "set_selection")) > n, what="for what was copied", seconds=10)
    assert d
    r, out = os.pipe()
    w.send(w.called("wl_data_device", "set_selection")[-1][0], "send", way.UTF8, out)
    os.close(out)
    data = b""
    while more := os.read(r, 65536):
        data += more
    os.close(r)
    return data.decode()


def looks(path):
    """The same picture as without a window, at two scales; with a shadow, and maximized without one"""
    for scale in (120, 180):
        with Mock() as w:
            s = start(w, path)
            if scale != 120:
                w.send(s.fraction, "preferred_scale", scale)
                w.until(lambda: w.buffers[s.buffer]["width"] == (948 * scale + 60) // 120)
            press(w, s, 60, 194)                        # the page of colours, where nothing moves
            w.until(seconds=0.6)
            width, height, want = without_window("click 60 194\nmove 899 639\nwait 600", scale=scale)
            edge = 24 * scale // 120
            got = shown_rows(w, s, edge, edge, width, height)
            # But for the corners and the line round the window
            cut = 12 * scale // 120
            equal([r[3 * cut:-3 * cut] for r in got[cut:-cut]], [r[3 * cut:-3 * cut] for r in want[cut:-cut]], f"at {scale}")
            assert w.pixel(s, 1, 1)[3] < 20 and 10 < w.pixel(s, edge - 2, edge + 100)[3] < 200, "no shadow"
            if scale == 120:
                w.configure(s, 1280, 800, [1, 4])
                w.until(lambda: s.shown == (1280, 800))
                w.until(seconds=0.5)
                *_, want = without_window("click 60 194\nmove 1279 799\nwait 600", 1280, 800)
                got = shown_rows(w, s, 0, 0, 1280, 800)
                # Its button says now that it makes the window smaller again
                equal(got[40:], want[40:], "maximized")


def rests(path):
    """Nothing is drawn and nearly nothing done while nothing happens; and when something moves, only as often as the screen wants"""
    with Mock() as w:
        s = start(w, path)
        press(w, s, 60, 194)
        w.until(seconds=1.0)
        commits, work = s.commits, busy(w.player.pid)
        w.until(seconds=2.0)
        assert s.commits == commits and busy(w.player.pid) - work <= 2, (s.commits - commits, busy(w.player.pid) - work)
        # The first page has something that moves all the time. Nobody sees it: nothing is done
        press(w, s, 60, 92)
        w.until(seconds=0.5)
        moving = s.commits
        w.until(seconds=0.5)
        assert s.commits > moving + 10
        w.auto = False
        w.until(seconds=0.2)
        commits, work = s.commits, busy(w.player.pid)
        w.until(seconds=1.5)
        assert s.commits == commits and busy(w.player.pid) - work <= 2, (s.commits - commits, busy(w.player.pid) - work)
        w.auto = True
        w.show_frame(s)
        w.until(lambda: s.commits > commits + 3)
        # It goes when it is asked to
        w.send(s.role[1], "close")
        w.until(lambda: w.player.poll() is not None)
        assert w.player.returncode == 0


def keys(path, driver=None):
    """Every key arrives, in its order, and soon; with a GPU also while that is taken away again and again"""
    rng = random.Random(9)
    env = driver and {"NPKGUI_DRIVER": str(driver), "NPKGUI_RENDERER": "gpu", "LP_NUM_THREADS": "2"}
    with Mock() as w:
        s = start(w, path, env)
        us_keys(w, s)
        press(w, s, 680, 690 - 70)
        typed, kills, waits = "", 0, []
        for turn in range(40):
            word = "".join(rng.choices("abcdefghijklmnopqrstuvwxyz ", k=rng.randint(1, 9)))
            commits, t = s.commits, time.monotonic()
            type_in(w, word)
            typed += word
            w.until(lambda: s.commits > commits, what="for a picture with what was typed", seconds=10)
            waits.append(time.monotonic() - t)
            if driver and turn % 6 == 3:
                found = subprocess.run(["pgrep", "-P", str(w.player.pid)], stdout=subprocess.PIPE, text=True).stdout.split()
                for p in found:
                    os.kill(int(p), signal.SIGKILL)
                    kills += 1
            elif driver:
                w.until(seconds=0.25)
        w.settle()
        text = content(w)
        assert text.endswith(typed) or typed in text, (typed, text)
        if driver:
            assert kills >= 2, "the GPU was never there"
        else:
            waits.sort()
            assert waits[len(waits) // 2] < 0.1, waits
            # On a page where nothing moves, and nobody types any more: the caret goes and comes back, and nothing else is done
            press(w, s, 60, 159)
            press(w, s, 500, 300)
            w.settle()
            seen, commits, end = [], s.commits, time.monotonic() + 3.1
            while time.monotonic() < end:
                w.until(seconds=0.02)
                if s.commits > commits + len(seen):
                    seen.append(time.monotonic())
            steps = [b - a for a, b in zip(seen, seen[1:])]
            assert 4 <= len(seen) <= 7 and all(0.35 < d < 0.7 for d in steps), steps


def on_x(path):
    with tk05_x11.Server() as s:
        s.player = subprocess.Popen([path, "x11", "gallery"], stdin=subprocess.PIPE, stdout=subprocess.PIPE, env={**s.env, "NPKGUI_DATA_DIR": os.environ.get("NPKGUI_DATA_DIR", str(suite.ROOT / "assets"))})
        os.set_blocking(s.player.stdout.fileno(), False)
        s.until(lambda: s.x.find("npkgui gallery"), seconds=20)
        w = s.x.find("npkgui gallery")
        s.settle(0.5)
        s.tool("windowfocus", "--sync", w)
        x, y, *_ = s.x.place(w)
        s.tool("mousemove", x + 60, y + 194, "click", 1, "mousemove", x + 899, y + 639)
        s.settle(0.8)
        width, height, want = without_window("click 60 194\nmove 899 639\nwait 600")

        def rows():
            data = s.x.pixels(w, 0, 0, width, height)
            return [b"".join(data[i:i + 3] for i in range(o, o + 4 * width, 4)) for o in range(0, 4 * width * height, 4 * width)]
        equal(rows(), want, "on X")
        work = busy(s.player.pid)
        s.settle(1.5)
        assert busy(s.player.pid) - work <= 2
        s.x.resize(w, 700, 500)
        s.settle(0.5)
        width, height, want = without_window("click 60 194\nmove 699 499\nwait 600", 700, 500)
        equal(rows(), want, "on X, smaller")
        s.x.tell(w, "WM_PROTOCOLS", s.x.atom("WM_DELETE_WINDOW"), 0)
        s.until(lambda: s.player.poll() is not None)
        assert s.player.returncode == 0


def each_key(path):
    """A key that somebody presses is a view for it, another one because something is different, and one picture. That it comes up again is nothing to anybody"""
    def typed(n: int) -> tuple[int, int]:
        with tk05_x11.Server() as s:
            s.player = subprocess.Popen([path, "x11", "gallery"], stdin=subprocess.PIPE, stdout=subprocess.PIPE, env={**s.env, "NPKGUI_DATA_DIR": os.environ.get("NPKGUI_DATA_DIR", str(suite.ROOT / "assets"))})
            os.set_blocking(s.player.stdout.fileno(), False)
            s.until(lambda: s.x.find("npkgui gallery"), seconds=20)
            w = s.x.find("npkgui gallery")
            s.settle(0.5)
            s.tool("windowfocus", "--sync", w)
            x, y, *_ = s.x.place(w)
            s.tool("mousemove", x + 60, y + 159, "click", 1)
            s.settle(0.5)
            s.tool("mousemove", x + 500, y + 300, "click", 1, "mousemove", x + 899, y + 639)
            s.settle(0.8)
            s.tool("type", "--delay", "60", "q" * n)
            s.settle(0.3)
            s.x.tell(w, "WM_PROTOCOLS", s.x.atom("WM_DELETE_WINDOW"), 0)
            frames, views = re.fullmatch(r"(\d+) frames, (\d+) views", s.player.communicate(timeout=20)[0].decode()).groups()
            return int(frames), int(views)
    few, many = typed(5), typed(45)
    frames, views = (many[0] - few[0]) / 40, (many[1] - few[1]) / 40
    assert 0.8 <= frames <= 1.2 and 1.6 <= views <= 2.3, (frames, views)


def driver() -> Path:
    done = subprocess.run([VULKAN / "scripts/build_driver.sh"], stdout=subprocess.PIPE, text=True, env=os.environ | {"NPKVULKAN_BUILD_DIR": str(suite.CACHE / "driver")})
    assert done.returncode == 0, done.stdout
    return Path(done.stdout.split()[-1])


def with_gpu(path):
    keys(path, driver())


def far_from(got: list[bytes], want: list[bytes]) -> float:
    """How far apart the colours are on average. The GPU's letters are not those of the processor to the last bit"""
    return sum(abs(a - b) for g, w in zip(got[::7], want[::7]) for a, b in zip(g, w)) / sum(map(len, want[::7]))


def handed_over(path):
    """Images of the GPU itself as pictures of a Wayland window, and a GPU that draws into a window of X by itself"""
    env = {"NPKGUI_DRIVER": str(driver()), "NPKGUI_RENDERER": "gpu", "LP_NUM_THREADS": "2"}
    *_, want = without_window("click 60 194\nmove 899 639\nwait 600")
    # Mesa makes such images of a GPU that is a program with /dev/udmabuf, which not every machine has
    if os.access("/dev/udmabuf", os.W_OK):
        with Mock(versions={"zwp_linux_dmabuf_v1": 3}) as w:
            s = start(w, path, env)
            # The first page moves all the time: the GPU is there as soon as it can
            w.until(lambda: w.buffers[s.buffer].get("handed"), seconds=20, what="for an image of the GPU")
            press(w, s, 60, 194)
            w.until(seconds=0.8)
            got = shown_rows(w, s, 24, 24, 900, 640)
            assert far_from(got[12:-12], want[12:-12]) < 1.0, far_from(got[12:-12], want[12:-12])
            w.configure(s, 700, 500, [4])
            w.until(lambda: s.shown == (748, 548) and w.buffers[s.buffer].get("handed"), what="for another size")
    else:
        print("TK-26: no /dev/udmabuf, so no images of the GPU for Wayland", file=sys.stderr)
    with tk05_x11.Server() as s:
        s.player = subprocess.Popen([path, "x11", "gallery"], stdin=subprocess.PIPE, stdout=subprocess.PIPE, env={**s.env, **env, "NPKGUI_DATA_DIR": os.environ.get("NPKGUI_DATA_DIR", str(suite.ROOT / "assets"))})
        os.set_blocking(s.player.stdout.fileno(), False)
        s.until(lambda: s.x.find("npkgui gallery"), seconds=20)
        w = s.x.find("npkgui gallery")
        s.tool("windowfocus", "--sync", w)
        x, y, *_ = s.x.place(w)
        def rows(width, height):
            data = s.x.pixels(w, 0, 0, width, height)
            return [b"".join(data[i:i + 3] for i in range(o, o + 4 * width, 4)) for o in range(0, 4 * width * height, 4 * width)]
        # Until the GPU is there the processor draws, and their letters differ a little
        for turn in range(30):
            s.tool("mousemove", x + 60, y + 92, "click", 1)
            s.settle(0.6)
            s.tool("mousemove", x + 60, y + 194, "click", 1, "mousemove", x + 899, y + 639)
            s.settle(0.8)
            got = rows(900, 640)
            assert far_from(got, want) < 1.0, far_from(got, want)
            if got != want:
                break
        assert got != want, "the GPU has never drawn"
        s.x.resize(w, 700, 500)
        s.settle(1.5)
        *_, want = without_window("click 60 194\nmove 699 499\nwait 600", 700, 500)
        assert far_from(rows(700, 500), want) < 1.0, far_from(rows(700, 500), want)


def over(w: Mock, s, x: float, y: float, click=True):
    """The pointer comes to a place on a surface, presses there, and goes"""
    p = w.first("wl_pointer")
    w.send(p, "enter", w.next(), s.number, x, y)
    w.send(p, "frame")
    w.round()
    for state in (1, 0) if click else ():
        w.send(p, "button", w.next(), int(time.monotonic() * 1000) & 0xFFFFFFFF, 0x110, state)
        w.send(p, "frame")
        w.round()
    w.send(p, "leave", w.next(), s.number)
    w.send(p, "frame")
    w.round()


def menus(path):
    """In a window that is too low for them menus are surfaces of their own, which the pointer and the keyboard reach"""
    with Mock() as w:
        s = start(w, path, size=(420, 200))
        us_keys(w, s)
        press(w, s, 60, 194)
        over(w, s, 26 + 24, 51 + 24)
        w.until(lambda: w.popups and w.popups[0].commits, what="for a menu", seconds=10)
        q = w.popups[0]
        width, height = q.positioner["set_size"]
        assert 150 < width < 300 and 150 < height < 260 and q.parent is s and q.positioner["set_anchor_rect"][:2] == [5, 34] or q.positioner["set_anchor_rect"][1] > 30, (q.positioner, q.shown)
        # It looks as in a window where it has room
        *_, want = without_window('click "File"\nmove 800 600\nwait 300', 900, 640)
        x, y, _, high = q.positioner["set_anchor_rect"]
        left, top = x, y + high
        w.until(seconds=0.5)
        # As far as its left half: a surface has whole pixels, and what stands at its right end may stand a part of one elsewhere
        got = shown_rows(w, q, 12, 12, 110, height - 24)
        equal(got, [r[3 * (left + 12):3 * (left + 122)] for r in want[top + 12:top + height - 12]], "the menu")
        # The mock says that it is at 0, 0: everything is meant relative to that. A menu that comes out of it belongs to it
        over(w, q, 60, 82)
        w.until(lambda: len(w.popups) == 2 and w.popups[1].commits, what="for the menu in the menu", seconds=10)
        q2 = w.popups[1]
        assert q2.parent is q and w.called("xdg_popup", "grab"), q2.positioner
        over(w, q2, 40, 20)
        w.until(lambda: getattr(q, "gone", False) and getattr(q2, "gone", False), what="for the end of both", seconds=10)
        # What was chosen counts, and the keyboard is the window's again
        k = w.first("wl_keyboard")
        w.configure(s, 900, 640, [4])
        w.until(lambda: s.state["geometry"][2:] == (900, 640))
        assert k
        over(w, s, 800, 600, click=False)
        *_, want = without_window('click "File"\nclick "Open recent"\nclick "notes.txt"\nmove 899 639\nwait 400', 900, 640)
        w.until(lambda: shown_rows(w, s, 24 + 205, 24 + 170, 660, 50) == [r[3 * 205:3 * 865] for r in want[170:220]], seconds=10, what="for what the menu has done")
        # Nobody wants it any more: the compositor says so
        w.configure(s, 420, 200, [4])
        w.until(lambda: s.state["geometry"][2:] == (420, 200))
        n = len(w.popups)
        over(w, s, 26 + 24, 51 + 24)
        w.until(lambda: len(w.popups) > n and w.popups[-1].commits, seconds=10)
        w.send(w.popups[-1].role[1], "popup_done")
        w.until(lambda: getattr(w.popups[-1], "gone", False), what="for a menu that was let go", seconds=10)


def second(path):
    """Two windows of one program: what happens in one is seen in the other"""
    with Mock() as w:
        s = start(w, path)
        press(w, s, 76, 51)
        w.until(seconds=0.3)
        press(w, s, 90, 150)
        w.until(lambda: len(w.windows) == 2 and w.windows[1].commits, what="for another window", seconds=10)
        o = w.windows[1]
        assert w.called("xdg_toplevel", "set_title")[-1] == ["Another window"] and o.state["geometry"][2:] == (360, 220)
        for _ in range(3):
            press(w, o, 50, 105)
        *_, want = without_window("window 1\nclick 50 105\nclick 50 105\nclick 50 105\nmove 359 219\nwait 500", 360, 220)
        w.until(lambda: shown_rows(w, o, 24 + 20, 24 + 50, 200, 100) == [r[60:660] for r in want[50:150]], what="for three presses", seconds=10)
        *_, want = without_window('click "Save changes"\nclick "Save changes"\nclick "Save changes"\nmove 899 639\nwait 500')
        w.until(lambda: shown_rows(w, s, 24 + 205, 24 + 170, 660, 50) == [r[3 * 205:3 * 865] for r in want[170:220]], what="for the same in the first window", seconds=10)
        # One goes, and the other stays; and it may come again
        w.send(o.role[1], "close")
        w.until(lambda: getattr(o, "gone", False))
        assert w.player.poll() is None
        press(w, s, 76, 51)
        w.until(seconds=0.3)
        press(w, s, 90, 150)
        w.until(lambda: len(w.windows) == 3 and w.windows[2].commits, what="for the window once more", seconds=10)
        w.send(s.role[1], "close")
        w.until(lambda: getattr(s, "gone", False))
        assert w.player.poll() is None
        w.send(w.windows[2].role[1], "close")
        w.until(lambda: w.player.poll() is not None)
        assert w.player.returncode == 0


PARTS = [looks, rests, keys, each_key, on_x, with_gpu, handed_over, menus, second]


def main():
    parts = [p for p in PARTS if not sys.argv[1:] or p.__name__ in sys.argv[1:]]
    with concurrent.futures.ThreadPoolExecutor(3) as pool:
        jobs = [(part, pool.submit(part, f"{program.prefix}.O2")) for part in parts]
        bad = []
        for part, job in jobs:
            try:
                job.result()
            except Exception as e:
                at = next(f for f in reversed(traceback.extract_tb(e.__traceback__)) if f.filename == __file__)
                if not isinstance(e, AssertionError):
                    traceback.print_exception(e)
                bad.append(f"{part.__name__}, line {at.lineno}: {type(e).__name__} {str(e)[:600]}")
    assert not bad, "\n".join(bad)
    print(f"TK-26 PASS: {', '.join(p.__name__ for p in parts)}")


if __name__ == "__main__":
    main()
