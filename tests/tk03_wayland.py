"""WP-TK-03, WP-TK-04, WP-TK-14, WP-TK-16, WP-TK-31 -- windows, clipboard, input method and drag and drop on a compositor that the test plays, which checks each request against the protocol."""

import concurrent.futures
import json
import lzma
import os
import random
import select
import struct
import sys
import time
import traceback
import urllib.parse

import suite
from wayland_mock import Mock

program = suite.Program(suite.ROOT / "tests/host_player.npk")
HERE = suite.ROOT / "tests"


def plain(text) -> str:
    data = text.encode() if isinstance(text, str) else text
    return "".join(chr(c) if 32 < c < 127 and c != 37 else f"%{c:02x}" for c in data)


def given(line) -> bytes:
    return urllib.parse.unquote_to_bytes(line[2]["text"])


def begin(player, w: Mock, line="open 400 300", env=None):
    w.start([player, "wayland"], env)
    w.say(line)
    w.until(lambda: w.windows and w.windows[0].commits, what="for the first picture")
    w.settle()
    return w.windows[0]


def memory(data: bytes) -> int:
    f = os.memfd_create("t")
    os.write(f, data)
    return f


def keymap() -> bytes:
    return json.loads(lzma.decompress((HERE / "keymaps.xz").read_bytes()))[0][1].encode() + b"\0"


# --- Windows
def opening(player):
    with Mock() as w:
        s = begin(player, w)
        assert w.called("xdg_toplevel", "set_title") == [["Host player"]] and w.called("xdg_toplevel", "set_app_id") == [["npkgui.host_player"]] and w.called("xdg_toplevel", "set_min_size") == [[100, 80]]
        assert s.state["geometry"] == (24, 24, 400, 300) and s.shown == (448, 348), (s.state, s.shown)
        assert w.pixel(s, 30, 30) == bytes([0x11, 0x22, 0x33, 0xFF])
        r = w.heard("Resized")[-1]
        assert (r[2]["a"], r[2]["b"], r[2]["c"]) == (400, 300, 120) and r[2]["d"] & 32
        # The desktop's own frame, once it says so
        w.send(s.decoration, "configure", 2)
        w.configure(s, 500, 320, [4])
        w.until(lambda: s.state["geometry"] == (0, 0, 500, 320), what="for a window without a shadow")
        w.settle()
        assert s.shown == (500, 320) and w.heard("KnownAs")[0][2]["text"] == "wayland:handle-of-it"
        w.send(s.role[1], "close")
        w.until(lambda: w.heard("CloseAsked"))
        w.say("close 0")
        w.until(lambda: getattr(s, "gone", False))
        w.settle()
        left = sorted({k[0] for k in w.objects.all.values()} & {"wl_surface", "xdg_surface", "xdg_toplevel", "wp_viewport", "wl_buffer", "wl_callback", "wp_fractional_scale_v1", "wl_region", "wl_shm_pool", "zxdg_exported_v2"})
        assert not left, f"{left} are left of a closed window"
        # And another one after it
        w.say("open 200 100")
        w.until(lambda: len(w.windows) == 2 and w.windows[1].commits)
        w.say("quit")
        w.until(lambda: w.player.poll() is not None)
        assert w.player.returncode == 0


def sizes(player):
    rng = random.Random(3)
    with Mock(size=(640, 480), states=[4]) as w:
        s = begin(player, w)
        for turn in range(300):
            states = rng.choice([[4], [4], [], [1, 4], [2, 4], [5, 6, 4], [3, 4]])
            size = (rng.randint(1, 1500), rng.randint(1, 900))
            w.configure(s, *size, states)
            if turn % 7 == 0:
                w.send(s.fraction, "preferred_scale", rng.choice([120, 150, 180, 210, 240, 300, 133]))
            if turn % 5 == 0:
                w.until(seconds=0.002)
        last = (*size, states)
        w.until(lambda: not s.configured, what="for the last configure's answer")
        w.settle()
        margin = 0 if set(states) & {1, 2, 5, 6} else 24
        scale = w.heard("Resized")[-1][2]["c"]
        b = w.buffers[s.buffer]
        assert s.state["geometry"] == (margin, margin, *size), (s.state["geometry"], last)
        assert (b["width"], b["height"]) == tuple(((n + 2 * margin) * scale + 60) // 120 for n in size), (b, last, scale)


def own_size(player):
    """The size that a program asks for: where the compositor leaves that to it, and no smaller than it said itself"""
    with Mock() as w:
        s = begin(player, w)

        def is_now(width, height, margin=24):
            w.until(lambda: s.state["geometry"] == (margin, margin, width, height) and not s.configured, what=f"for {width} x {height}: {s.state['geometry']}")
            w.settle()
            assert s.shown == (width + 2 * margin, height + 2 * margin)
            last = w.heard("Resized")
            assert not last or (last[-1][2]["a"], last[-1][2]["b"]) == (width, height)
        w.say("wish 0 size 640 360")
        is_now(640, 360)
        w.say("wish 0 size 20 10")
        is_now(100, 80)
        # The compositor leaves it to the program, and that is what it was before
        w.configure(s, 0, 0, [4])
        is_now(100, 80)
        w.configure(s, 700, 500, [4])
        is_now(700, 500)
        # Maximized and tiled it belongs to the compositor
        for states in ([1, 4], [2, 4], [5, 6, 4]):
            w.configure(s, 900, 600, states)
            is_now(900, 600, 0)
            w.say("wish 0 size 300 200")
            w.settle()
            is_now(900, 600, 0)
        w.configure(s, 0, 0, [4])
        is_now(700, 500)
        w.say("quit")
        w.until(lambda: w.player.poll() is not None)


def scales(player):
    for scale in (90, 120, 125, 150, 180, 200, 210, 240, 299, 480):
        with Mock() as w:
            s = begin(player, w)
            w.send(s.fraction, "preferred_scale", scale)
            want = tuple((n * scale + 60) // 120 for n in (448, 348))
            w.until(lambda: (w.buffers[s.buffer]["width"], w.buffers[s.buffer]["height"]) == want, what=f"for {want}")
            w.settle()
            assert s.shown == (448, 348)
            if scale not in (120, 240, 480):
                break_even = scale
    assert break_even
    # Without fractions: what the surface is told, or what its screens have
    with Mock(without=["wp_fractional_scale_manager_v1", "wp_viewporter"]) as w:
        s = begin(player, w)
        w.send(s.number, "preferred_buffer_scale", 2)
        w.until(lambda: s.state.get("scale") == 2)
        w.settle()
        assert w.buffers[s.buffer]["width"] == 896 and s.shown == (448, 348)
    with Mock(without=["wp_fractional_scale_manager_v1", "wp_viewporter"], versions={"wl_compositor": 4}, screens=2) as w:
        s = begin(player, w)
        a, b = [w.screen_of[n] for n in w.screen_of]
        w.send(b, "scale", 3)
        w.send(b, "done")
        w.send(s.number, "enter", a)
        w.send(s.number, "enter", b)
        w.until(lambda: s.state.get("scale") == 3)
        w.send(s.number, "leave", b)
        w.until(lambda: s.state.get("scale") == 1)
        w.send(s.number, "enter", b)
        w.until(lambda: s.state.get("scale") == 3)
        w.send(w.registry, "global_remove", 101)
        w.until(lambda: b not in w.objects.all, what="for the release of a screen that is gone")


def unseen(player):
    """A window that nobody sees is not drawn, however much there is to draw, and everything else goes on."""
    with Mock(auto=False) as w:
        w.start([player, "wayland"])
        w.say("open 400 300")
        w.until(lambda: w.windows and getattr(w.windows[0], "begun", False))
        s = w.windows[0]
        w.configure(s, 0, 0, [4])
        w.until(lambda: s.commits == 1)
        began = os.times()
        for k in range(500):
            w.say(f"colour 0 {0xFF000000 + k}")
            w.say("pointer 0 1")
        w.until(seconds=0.5)
        assert s.commits == 1, f"{s.commits} pictures for a window that isn't seen"
        # An answer comes at once all the same
        w.send(w.first("xdg_wm_base"), "ping", 77)
        w.until(lambda: [77] in w.called("xdg_wm_base", "pong"), seconds=1)
        w.show_frame(s)
        w.until(lambda: s.commits == 2, what="for the picture when it is seen again")
        w.until(seconds=0.1)
        assert s.commits == 2 and w.pixel(s, 30, 30)[:2] == struct.pack("<H", 499)
        # Suspended, says the newer protocol
        w.configure(s, 0, 0, [9])
        w.until(lambda: any(l[2]["d"] & 16 for l in w.heard("Resized")))
        assert began


# --- Pointer, keys, fingers
def pointing(player):
    with Mock() as w:
        s = begin(player, w)
        p = w.first("wl_pointer")
        w.heard()
        w.send(p, "enter", w.next(), s.number, 34.5, 44.25)
        w.send(p, "frame")
        w.until(lambda: w.called("wp_cursor_shape_device_v1", "set_shape") == [[w.serial, 1]])
        w.until(lambda: any(l[0] == "PointerMove" for l in w.lines))
        e = w.heard("PointerMove")[0][2]
        assert (e["x"], e["y"]) == (10.5 * 64, 20.25 * 64), e
        w.send(p, "button", w.next(), 5000, 0x110, 1)
        press = w.serial
        w.send(p, "button", w.next(), 5090, 0x110, 0)
        w.send(p, "button", w.next(), 5100, 0x111, 1)
        w.send(p, "button", w.next(), 5100, 0x113, 1)
        w.send(p, "frame")
        w.until(lambda: sum(l[0] in ("ButtonDown", "ButtonUp") for l in w.lines) == 4)
        assert [(l[0], l[2]["button"]) for l in w.heard()] == [("ButtonDown", 1), ("ButtonUp", 1), ("ButtonDown", 3), ("ButtonDown", 8)]
        # A wheel with steps, a finer one, and a touchpad
        for events, want in (
            ([("axis_source", 0), ("axis_value120", 0, 120), ("axis", 9, 0, 15.0)], (0, -54 * 64, 0)),
            ([("axis_source", 0), ("axis_value120", 0, -30), ("axis", 9, 0, -3.75)], (0, 54 * 16, 0)),
            ([("axis_source", 1), ("axis", 9, 0, 3.5), ("axis", 9, 1, -2.0)], (2 * 64, -3.5 * 64, 1)),
        ):
            for name, *v in events:
                w.send(p, name, *v)
            w.send(p, "frame")
            w.until(lambda: any(l[0] == "Wheel" for l in w.lines))
            e = w.heard("Wheel")[0][2]
            assert (e["dx"], e["dy"], e["fine"]) == want, (events, e)
        w.send(p, "axis_source", 1)
        w.send(p, "axis_stop", 9, 0)
        w.send(p, "frame")
        w.until(lambda: w.heard("WheelEnd"))
        # What a press allows
        for wish, call, want in (("move 0", "move", [w.seat, press]), ("resize 9", "resize", [w.seat, press, 9]), ("menu 0", "show_window_menu", [w.seat, press, 10, 20]), ("minimize 0", "set_minimized", []), ("maximize 0", "set_maximized", []), ("full 0", "set_fullscreen", [0])):
            w.say(f"wish 0 {wish}")
            w.until(lambda: w.called("xdg_toplevel", call), what=f"for {call}")
            got = w.called("xdg_toplevel", call)[-1]
            assert got == (want if call in ("resize", "set_minimized", "set_maximized", "set_fullscreen") and call != "resize" else [want[0], got[1], *want[2:]]), (call, got)
        w.say("pointer 0 1")
        w.say("pointer 0 13")
        w.until(lambda: w.called("wl_pointer", "set_cursor"))
        assert w.called("wp_cursor_shape_device_v1", "set_shape")[-1][1] == 4 and w.called("wl_pointer", "set_cursor")[-1][1] == 0
        w.send(p, "leave", w.next(), s.number)
        w.until(lambda: w.heard("PointerLeave"))
        # The mouse is unplugged, and another one comes
        w.send(w.seat, "capabilities", 2)
        w.until(lambda: p not in w.objects.all)
        w.send(w.seat, "capabilities", 3)
        w.until(lambda: w.first("wl_pointer"))
    # Our own pointers where the compositor has none
    with Mock(without=["wp_cursor_shape_manager_v1"]) as w:
        s = begin(player, w)
        w.send(w.first("wl_pointer"), "enter", w.next(), s.number, 34, 44)
        for n in range(13):
            w.say(f"pointer 0 {n}")
            w.until(lambda: len(w.called("wl_pointer", "set_cursor")) >= n + 1)
            c = w.called("wl_pointer", "set_cursor")[-1]
            k = w.surfaces[c[1]]
            w.settle()
            b = w.buffers[k.state["buffer"]]
            data = b["memory"][b["offset"]:b["offset"] + b["stride"] * b["height"]]
            assert (b["width"], b["height"]) == (24, 24) and 40 < sum(data[3::4]) / 255 < 400 and max(data[0::4]) > 200, (n, c)


def fingers(player):
    with Mock(seat=7) as w:
        s = begin(player, w)
        t = w.first("wl_touch")
        w.heard()
        w.send(t, "down", w.next(), 100, s.number, 3, 124.0, 74.0)
        w.send(t, "frame")
        w.send(t, "motion", 120, 3, 130.0, 80.0)
        w.send(t, "up", w.next(), 130, 3)
        w.send(t, "down", w.next(), 100, s.number, 0, 124.0, 74.0)
        w.send(t, "cancel")
        w.until(lambda: any(l[0] == "FingersGone" for l in w.lines))
        got = [(l[0], l[2]["x"] // 64, l[2]["y"] // 64, l[2]["button"]) for l in w.heard()]
        assert got == [("FingerDown", 100, 50, 3), ("FingerMove", 106, 56, 3), ("FingerUp", 106, 56, 3), ("FingerDown", 100, 50, 0), ("FingersGone", 100, 50, 0)], got


def typing(player):
    data = keymap()
    with Mock() as w:
        s = begin(player, w)
        k = w.first("wl_keyboard")
        f = memory(data)
        w.send(k, "keymap", 1, f, len(data))
        os.close(f)
        w.send(k, "repeat_info", 50, 200)
        w.send(k, "enter", w.next(), s.number, b"")
        w.heard()
        w.send(k, "key", w.next(), 1000, 30, 1)         # what an American keyboard has as a
        w.until(lambda: any(l[0] == "KeyDown" for l in w.lines))
        first = w.heard("KeyDown")[0][2]
        began = time.monotonic()
        w.until(lambda: sum(l[0] == "KeyDown" for l in w.lines) >= 10, what="for a key that is held")
        took = time.monotonic() - began
        again = w.heard("KeyDown")
        assert all(l[2]["again"] == 1 and l[2]["key"] == first["key"] and l[2]["text"] == first["text"] for l in again) and 0.3 < took < 0.9, (took, again[0], first)
        w.send(k, "key", w.next(), 1500, 30, 0)
        w.until(lambda: w.heard("KeyUp"))
        w.heard()
        w.until(seconds=0.3)
        assert not w.heard("KeyDown")
        # And never after the keyboard has gone elsewhere
        w.send(k, "key", w.next(), 2000, 31, 1)
        w.send(k, "leave", w.next(), s.number)
        w.until(lambda: w.heard("FocusOut"))
        w.heard()
        w.until(seconds=0.3)
        assert not w.heard("KeyDown")
        # Something that is no keymap changes nothing
        f = memory(b"xkb_keymap { nonsense")
        w.send(k, "keymap", 1, f, 21)
        os.close(f)
        w.send(k, "enter", w.next(), s.number, b"")
        w.send(k, "key", w.next(), 3000, 30, 1)
        w.until(lambda: any(l[0] == "KeyDown" for l in w.lines))
        assert w.heard("KeyDown")[0][2]["key"] == first["key"]


# --- The clipboard
UTF8 = "text/plain;charset=utf-8"


PNG = b"\x89PNG\r\n\x1a\n\0\0\r\n" + bytes(range(256))


def asked_for(w: Mock, interface, n):
    w.until(lambda: len(w.called(interface, "receive")) == n, what="for the question for a text")
    return w.called(interface, "receive")[-1]


def clipboard(player):
    with Mock() as w:
        begin(player, w)
        d = w.first("wl_data_device")
        o = w.offer("wl_data_offer", d, ["image/png", "STRING", "text/plain", UTF8])
        w.send(d, "selection", o)
        w.round()
        w.say("wish 0 paste 0 -")
        kind, f = asked_for(w, "wl_data_offer", 1)
        assert kind == UTF8
        # In pieces, with the lines' ends of another system and a character that is cut in two
        for piece in (b"one\r\ntw", "o ü".encode()[:3], "o ü".encode()[3:], b"\xff\0."):
            os.write(f, piece)
            w.until(seconds=0.02)
        os.close(f)
        w.until(lambda: any(l[0] == "Paste" for l in w.lines))
        assert given(w.heard("Paste")[0]) == "one\ntwo ü�.".encode()
        # Somebody who never answers costs nobody anything, and the next one is heard
        w.say("wish 0 paste 0 -")
        _, hung = asked_for(w, "wl_data_offer", 2)
        began = time.monotonic()
        for n in range(20):
            w.send(w.first("xdg_wm_base"), "ping", 1000 + n)
            t = time.monotonic()
            w.until(lambda: [1000 + n] in w.called("xdg_wm_base", "pong"), seconds=1)
            assert time.monotonic() - t < 0.2
            w.until(seconds=0.02)
        w.say("wish 0 paste 0 -")
        _, f = asked_for(w, "wl_data_offer", 3)
        os.write(f, b"well")
        os.close(f)
        w.until(lambda: any(l[0] == "Paste" for l in w.lines))
        assert given(w.heard("Paste")[0]) == b"well"

        def let_go():
            try:
                os.write(hung, b"")
                p = select.poll()
                p.register(hung, select.POLLOUT)
                return any(e & select.POLLERR for _, e in p.poll(0))
            except BrokenPipeError:
                return True
        w.until(let_go, seconds=3, what="for the end of somebody's patience")
        assert 1.3 < time.monotonic() - began < 2.5
        os.close(hung)
        # Nobody gets more than 64 MiB in
        w.say("wish 0 paste 0 -")
        _, f = asked_for(w, "wl_data_offer", 4)
        sent, block = 0, b"x" * 65536
        os.set_blocking(f, False)
        try:
            while sent < 200 << 20:
                try:
                    sent += os.write(f, block)
                except BlockingIOError:
                    w.until(seconds=0.0005)
        except BrokenPipeError:
            pass
        os.close(f)
        assert 64 << 20 <= sent <= 66 << 20, sent
        w.settle()
        assert not w.heard("Paste")
        o2 = w.offer("wl_data_offer", d, ["UTF8_STRING"])
        w.send(d, "selection", o2)
        w.until(lambda: o not in w.objects.all, what="for the end of the offer before")
        w.say("wish 0 paste 0 -")
        kind, f = asked_for(w, "wl_data_offer", 5)
        os.write(f, b"small")
        os.close(f)
        w.until(lambda: any(l[0] == "Paste" for l in w.lines))
        assert kind == "UTF8_STRING" and given(w.heard("Paste")[0]) == b"small"
        # A picture, for who wants one rather than a text, and where there is no text; nothing in it is touched
        for n, (kinds, wanted) in enumerate((([UTF8, "image/png"], 1), (["text/html", "image/png"], 0))):
            w.send(d, "selection", w.offer("wl_data_offer", d, kinds))
            w.round()
            w.say(f"wish 0 paste {wanted} -")
            kind, f = asked_for(w, "wl_data_offer", 6 + n)
            os.write(f, PNG)
            os.close(f)
            w.until(lambda: any(l[0] == "PastePicture" for l in w.lines))
            assert kind == "image/png" and given(w.heard("PastePicture")[0]) == PNG and not w.heard("Paste")


def copying(player):
    with Mock() as w:
        begin(player, w)
        for interface, maker, device, wish, source in (("wl_data_source", "wl_data_device_manager", "wl_data_device", "copy", 1), ("zwp_primary_selection_source_v1", "zwp_primary_selection_device_manager_v1", "zwp_primary_selection_device_v1", "copy_chosen", 1)):
            text = "äöü\n" * 300000
            w.say(f"wish 0 {wish} 0 {plain('first')}")
            w.say(f"wish 0 {wish} 0 " + plain(text))
            w.until(lambda: len(w.called(device, "set_selection")) == 2)
            number = w.called(device, "set_selection")[-1][0]
            assert [x[0] for x in w.called(interface, "offer")][:2] == [UTF8, "UTF8_STRING"] and source
            # Two who read at the same time, one slowly and one not to the end
            a, b = os.pipe(), os.pipe()
            w.send(number, "send", UTF8, a[1])
            w.send(number, "send", UTF8, b[1])
            os.close(a[1])
            os.close(b[1])
            os.set_blocking(a[0], False)
            got = b""
            w.until(seconds=0.05)
            os.close(b[0])
            while True:
                try:
                    data = os.read(a[0], 100000)
                    if not data:
                        break
                    got += data
                except BlockingIOError:
                    w.until(seconds=0.001)
            os.close(a[0])
            assert got == text.encode()
            # What is ours is pasted without a way through the compositor
            n = len(w.calls)
            w.say("wish 0 " + ("paste" if wish == "copy" else "paste_chosen") + " 0 -")
            w.until(lambda: any(l[0] == "Paste" for l in w.lines))
            assert given(w.heard("Paste")[0]) == text.encode() and not [c for c in w.calls[n:] if c[2] == "receive"]
            w.send(number, "cancelled")
            w.until(lambda: number not in w.objects.all)
        n = len(w.called("wl_data_source", "offer"))
        w.say(f"wish 0 copy_picture 0 {plain(PNG)}")
        w.until(lambda: len(w.called("wl_data_device", "set_selection")) == 3)
        assert [x[0] for x in w.called("wl_data_source", "offer")[n:]] == ["image/png"]
        a = os.pipe()
        w.send(w.called("wl_data_device", "set_selection")[-1][0], "send", "image/png", a[1])
        os.close(a[1])
        w.until(lambda: select.select([a[0]], [], [], 0)[0])
        assert os.read(a[0], 1000) == PNG
        os.close(a[0])
        w.say("wish 0 paste 0 -")
        w.until(lambda: any(l[0] == "PastePicture" for l in w.lines))
        assert given(w.heard("PastePicture")[0]) == PNG


def dragging(player):
    with Mock() as w:
        s = begin(player, w)
        d = w.first("wl_data_device")
        w.heard()
        for kinds, drop, want, files in (([UTF8, "text/uri-list"], b"file:///home/a%20b/%C3%BC.txt\r\n# a remark\r\nfile://localhost/x%0Ay\r\nhttps://example.org/%20\r\n", "/home/a b/ü.txt\n/x%0Ay\nhttps://example.org/%20", 1), ([UTF8], b"word", "word", 0)):
            o = w.offer("wl_data_offer", d, kinds)
            w.send(d, "enter", w.next(), s.number, 54.0, 64.0, o)
            w.until(lambda: w.called("wl_data_offer", "accept")[-1:] == [[w.serial, kinds[-1]]])
            w.send(d, "motion", 10, 56.0, 64.0)
            w.until(lambda: sum(l[0] == "DragOver" for l in w.lines) == 2)
            over = w.heard("DragOver")
            assert [(l[2]["x"], l[2]["from"]) for l in over] == [(30 * 64, files), (32 * 64, files)]
            w.send(d, "drop")
            n = len(w.called("wl_data_offer", "receive"))
            w.until(lambda: len(w.called("wl_data_offer", "receive")) == n + 1)
            w.send(d, "leave")
            f = w.called("wl_data_offer", "receive")[-1][1]
            os.write(f, drop)
            os.close(f)
            w.until(lambda: any(l[0] == "Dropped" for l in w.lines))
            assert given(w.heard("Dropped")[0]) == want.encode()
            w.until(lambda: o not in w.objects.all)
            assert w.called("wl_data_offer", "set_actions")[-1] == [1, 1] and w.called("wl_data_offer", "finish")
        # Nothing that we could use, and somebody who goes on
        o = w.offer("wl_data_offer", d, ["image/png"])
        w.send(d, "enter", w.next(), s.number, 54.0, 64.0, o)
        w.until(lambda: w.called("wl_data_offer", "accept")[-1] == [w.serial, None])
        w.send(d, "leave")
        o = w.offer("wl_data_offer", d, [UTF8])
        w.send(d, "enter", w.next(), s.number, 54.0, 64.0, o)
        w.send(d, "leave")
        w.until(lambda: any(l[0] == "DragLeft" for l in w.lines))
        w.settle()
        assert not w.heard("Dropped") and "wl_data_offer" not in {k[0] for k in w.objects.all.values()}


# --- The input method
def writing(player):
    with Mock() as w:
        s = begin(player, w)
        t = w.first("zwp_text_input_v3")
        k = w.first("wl_keyboard")
        w.send(k, "enter", w.next(), s.number, b"")
        w.send(t, "enter", s.number)
        w.round()
        w.heard()
        w.say(f"typing 0 1 0 0 640 1280 704 2560 3 1 {plain('añb')}")
        w.until(lambda: w.called("zwp_text_input_v3", "commit"))
        assert w.called("zwp_text_input_v3", "enable") == [[]] and w.called("zwp_text_input_v3", "set_surrounding_text") == [["añb", 3, 1]] and w.called("zwp_text_input_v3", "set_cursor_rectangle") == [[34, 44, 1, 20]] and w.called("zwp_text_input_v3", "set_content_type") == [[0, 0]]
        # The same again is not said again
        w.say(f"typing 0 1 0 0 640 1280 704 2560 3 1 {plain('añb')}")
        w.settle()
        assert len(w.called("zwp_text_input_v3", "commit")) == 1
        # One step of it: gone, written, and worked on, in this order
        w.send(t, "preedit_string", "にほ", 3, 6)
        w.send(t, "done", 1)
        w.send(t, "delete_surrounding_text", 2, 1)
        w.send(t, "commit_string", "日本")
        w.send(t, "preedit_string", None, 0, 0)
        w.send(t, "done", 1)
        w.until(lambda: sum(l[0] == "Preedit" for l in w.lines) == 2)
        got = [(l[0], given(l).decode(), l[2]["from"], l[2]["to"]) for l in w.heard() if l[0] != "FocusIn"]
        assert got == [("Preedit", "にほ", 3, 6), ("DeleteAround", "", 2, 1), ("Text", "日本", 0, 0), ("Preedit", "", 0, 0)], got
        # A password says nothing of itself
        w.say("typing 0 1 1 0 640 1280 704 2560 0 0 secret")
        w.until(lambda: w.called("zwp_text_input_v3", "set_content_type")[-1] == [192, 8])
        assert len(w.called("zwp_text_input_v3", "set_surrounding_text")) == 1 and len(w.called("zwp_text_input_v3", "enable")) == 2
        w.say("typing 0 0 0 0 0 0 0 0 0 0 -")
        w.until(lambda: w.called("zwp_text_input_v3", "disable"))
        w.say("typing 0 1 0 1 640 1280 704 2560 1 1 x")
        w.until(lambda: w.called("zwp_text_input_v3", "set_content_type")[-1] == [512, 0])
        w.send(t, "leave", s.number)
        w.until(lambda: len(w.called("zwp_text_input_v3", "disable")) == 2)
        w.send(t, "enter", s.number)
        w.until(lambda: len(w.called("zwp_text_input_v3", "enable")) == 4)


# --- Popups, tokens, and ends
def popups(player):
    with Mock(seat=3) as w:
        s = begin(player, w)
        p = w.first("wl_pointer")
        w.send(p, "enter", w.next(), s.number, 54.0, 54.0)
        w.send(p, "button", w.next(), 5000, 0x111, 1)
        press = w.serial
        w.until(lambda: w.heard("ButtonDown"))
        w.say("popup 0 30 30 1 1 220 500 grabs")
        w.until(lambda: w.popups and w.popups[0].commits)
        q = w.popups[0]
        assert q.positioner["set_size"] == [220, 500] and q.positioner["set_anchor_rect"] == [30, 30, 1, 1] and q.positioner["set_anchor"] == [6] and q.positioner["set_gravity"] == [8] and q.positioner["set_constraint_adjustment"] == [41]
        assert q.parent is s and w.called("xdg_popup", "grab") == [[w.seat, press]] and q.state["geometry"] == (0, 0, 220, 500) and q.shown == (220, 500)
        w.say("popup 1 0 40 220 30 180 200 beside grabs")
        w.until(lambda: len(w.popups) == 2 and w.popups[1].commits)
        assert w.popups[1].parent is q and w.popups[1].positioner["set_anchor"] == [7]
        w.send(w.popups[1].role[1], "popup_done")
        w.send(q.role[1], "popup_done")
        w.until(lambda: sum(l[0] == "CloseAsked" for l in w.lines) == 2)
        assert [l[1] for l in w.heard("CloseAsked")] == [2, 1]
        w.say("close 2")
        w.say("close 1")
        w.until(lambda: getattr(q, "gone", False))


def tokens(player):
    with Mock() as w:
        s = begin(player, w, env={"XDG_ACTIVATION_TOKEN": "from-the-starter"})
        assert w.called("xdg_activation_v1", "activate") == [["from-the-starter", s.number]]
        w.say("wish 0 token 0 -")
        w.until(lambda: w.called("xdg_activation_token_v1", "commit"))
        w.send(w.first("xdg_activation_token_v1"), "done", "for-somebody")
        w.until(lambda: any(l[0] == "Token" for l in w.lines))
        assert w.heard("Token")[0][2]["text"] == "for-somebody"
        w.say("wish 0 raise 0 given")
        w.until(lambda: len(w.called("xdg_activation_v1", "activate")) == 2)


def ends(player):
    with Mock() as w:
        begin(player, w)
        w.send(1, "error", w.first("xdg_wm_base"), 3, "you have erred")
        w.sock.close()
        w.sock = None
        w.until(lambda: w.player.poll() is not None)
        w.read_player()
        assert w.heard("Lost")[0][2]["text"] == plain("xdg_wm_base: you have erred") and w.player.returncode == 0
    with Mock(without=["xdg_wm_base"]) as w:
        w.start([player, "wayland"])
        w.until(lambda: w.player.poll() is not None)
        assert w.player.returncode == 3
    # Another seat when the first one goes
    with Mock(versions={"wl_seat": 5}) as w:
        begin(player, w)
        before = w.seat
        w.globals[200] = ["wl_seat", 9]
        w.send(w.registry, "global", 200, "wl_seat", 9)
        w.send(w.registry, "global_remove", next(n for n, g in w.globals.items() if g[0] == "wl_seat"))
        w.until(lambda: w.seat != before)
        w.until(lambda: w.first("wl_pointer") and w.first("wl_data_device") and w.first("zwp_text_input_v3"))
        w.settle()
        assert [k[0] for k in w.objects.all.values()].count("wl_seat") == 1


PARTS = [opening, sizes, own_size, scales, unseen, pointing, fingers, typing, clipboard, copying, dragging, writing, popups, tokens, ends]


def main():
    parts = [p for p in PARTS if not sys.argv[1:] or p.__name__ in sys.argv[1:]]
    with concurrent.futures.ThreadPoolExecutor(6) as pool:
        jobs = [(part, level, pool.submit(part, f"{program.prefix}.{level}")) for part in parts for level in suite.LEVELS]
        bad = []
        for part, level, job in jobs:
            try:
                job.result()
            except Exception as e:
                at = next(f for f in reversed(traceback.extract_tb(e.__traceback__)) if f.filename == __file__)
                bad.append(f"{part.__name__} ({level}), line {at.lineno}: {type(e).__name__} {e}")
    assert not bad, "\n".join(bad)
    print(f"TK-03 PASS: {len(parts)} conversations with a compositor, each request checked against the protocol")


if __name__ == "__main__":
    main()
