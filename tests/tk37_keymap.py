#!/usr/bin/env python3
"""WP-TK-37 (AT-TK-27): keymaps of every layout that the machine has, in the form that compositors send them, next to libxkbcommon: which keysym each key gives with each set of modifiers, which of these it has used up, and whether it repeats.
Then what all keysyms write, their capitals, and sequences of the compose key and of dead keys. Spoiled keymaps do no harm. Where libxkbcommon isn't installed, as on hosted runners, the layouts in tests/keymaps.xz are compared with what it said."""

import ctypes
import json
import lzma
from pathlib import Path
import random
import re
import struct
import sys

import suite

program = suite.Program(suite.ROOT / "tests/keymap_player.npk")
KEPT = Path(__file__).with_name("keymaps.xz")
MASKS = [0, 1, 2, 4, 8, 16, 128, 1 | 2, 1 | 128, 2 | 128, 1 | 4, 1 | 2 | 16, 64, 4 | 8, 32, 32 | 1, 16 | 128, 2 | 32]


def pack(values) -> bytes:
    values = list(values)
    return struct.pack(f"<{len(values)}q", *values)


def numbers(data: bytes) -> tuple:
    return struct.unpack(f"<{len(data) // 8}q", data)


class Xkb:
    """libxkbcommon, as far as it is needed"""

    def __init__(self):
        x = self.x = ctypes.CDLL("libxkbcommon.so.0")
        p, u, i, s = ctypes.c_void_p, ctypes.c_uint32, ctypes.c_int, ctypes.c_char_p
        for name, back, takes in [("xkb_context_new", p, [i]), ("xkb_keymap_new_from_names", p, [p, p, i]), ("xkb_keymap_new_from_string", p, [p, s, i, i]), ("xkb_keymap_get_as_string", p, [p, i]), ("xkb_state_new", p, [p]), ("xkb_state_update_mask", i, [p] + [u] * 6),
                                  ("xkb_state_key_get_one_sym", u, [p, u]), ("xkb_state_key_get_consumed_mods2", u, [p, u, i]), ("xkb_keymap_key_repeats", i, [p, u]), ("xkb_keymap_num_layouts", u, [p]), ("xkb_keymap_unref", None, [p]), ("xkb_state_unref", None, [p]),
                                  ("xkb_keysym_to_utf32", u, [u]), ("xkb_keysym_to_upper", u, [u]), ("xkb_keysym_to_lower", u, [u]), ("xkb_compose_table_new_from_locale", p, [p, s, i]), ("xkb_compose_table_new_from_buffer", p, [p, s, ctypes.c_size_t, s, i, i]), ("xkb_compose_state_new", p, [p, i]),
                                  ("xkb_compose_state_feed", i, [p, u]), ("xkb_compose_state_get_status", i, [p]), ("xkb_compose_state_get_utf8", i, [p, s, ctypes.c_size_t]), ("xkb_compose_state_reset", None, [p])]:
            f = getattr(x, name)
            f.restype, f.argtypes = back, takes
        self.context = x.xkb_context_new(0)

    def keymap(self, layout: str, options: str = "") -> bytes | None:
        class Names(ctypes.Structure):
            _fields_ = [(n, ctypes.c_char_p) for n in ("rules", "model", "layout", "variant", "options")]
        layouts, variants = zip(*[re.fullmatch(r"(\w+)(?:\((.*)\))?", l).groups() for l in layout.split(",")])
        n = Names(b"evdev", b"pc105", ",".join(layouts).encode(), ",".join(v or "" for v in variants).encode(), options.encode())
        k = self.x.xkb_keymap_new_from_names(self.context, ctypes.byref(n), 0)
        if not k:
            return None
        at = self.x.xkb_keymap_get_as_string(k, 1)
        self.x.xkb_keymap_unref(k)
        return ctypes.string_at(at)

    def says(self, text: bytes, groups: int) -> list[int] | None:
        k = self.x.xkb_keymap_new_from_string(self.context, text, 1, 0)
        if not k:
            return None
        out = []
        for g in range(groups):
            state = self.x.xkb_state_new(k)
            for m in MASKS:
                self.x.xkb_state_update_mask(state, m, 0, 0, 0, 0, g)
                out += [self.x.xkb_state_key_get_one_sym(state, c) | (self.x.xkb_state_key_get_consumed_mods2(state, c, 0) & 255) << 32 for c in range(8, 256)]
            self.x.xkb_state_unref(state)
        out += [self.x.xkb_keymap_key_repeats(k, c) for c in range(8, 256)]
        self.x.xkb_keymap_unref(k)
        return out


def ours(data: bytes) -> tuple:
    v = numbers(data)
    return v[6:-496] + v[-496::2]


def compare(items: list[tuple[str, bytes, int, list[int]]]) -> None:
    cases = [(1, groups, len(text), 0, text + pack(MASKS)) for _, text, groups, _ in items]
    for (name, _, groups, want), (*_, data) in zip(items, program.batch([], cases)):
        got = [v & 0xFF_FFFFFFFF for v in ours(data)]
        if got != want:
            i = next(i for i, (a, b) in enumerate(zip(got, want)) if a != b)
            n = groups * len(MASKS) * 248
            what = f"layout {i // 248 // len(MASKS)}, mask {MASKS[i // 248 % len(MASKS)]}, key {i % 248 + 8}" if i < n else f"whether key {i - n + 8} repeats"
            sys.exit(f"{name}: {what}: {got[i]:#x} and not {want[i]:#x}; {sum(a != b for a, b in zip(got, want))} of {len(want)}")


def spoiled(rng: random.Random, text: bytes) -> bytes:
    b = bytearray(text)
    for _ in range(rng.choice([1, 3, 30])):
        what, at = rng.random(), rng.randrange(len(b))
        if what < 0.3:
            b[at] = rng.randrange(256)
        elif what < 0.5:
            del b[at:at + rng.randint(1, 200)]
        elif what < 0.7:
            b[at:at] = rng.choice([b"{", b"}", b"[", b"]", b"<", b">", b'"', b";", b"=", b"999999999999", b"0xffffffff", b"{{{{{{{{", b"key <AD01> {", b"xkb_symbols {"])
        elif what < 0.85:
            a = rng.randrange(len(b))
            b[at:at] = b[a:a + rng.randint(1, 2000)]
        else:
            del b[at:]
        b = b or bytearray(b" ")
    return bytes(b)


if __name__ == "__main__":
    try:
        xkb = Xkb()
        rules = Path("/usr/share/X11/xkb/rules/evdev.lst").read_text()
    except OSError:
        xkb = None
    if xkb:
        layouts = re.findall(r"^  (\w+) ", rules.split("! layout")[1].split("!")[0], re.M)
        names = layouts + [f"{l}({v})" for v, l in re.findall(r"^  (\S+)\s+(\w+): ", rules.split("! variant")[1].split("! option")[0], re.M)]
        rng = random.Random("layouts")
        names += [",".join(rng.sample(layouts, rng.randint(2, 4))) for _ in range(60)]
        options = ["", "", "", "caps:swapescape", "grp:alt_shift_toggle", "compose:ralt", "lv3:ralt_alt", "lv5:rctrl_switch", "altwin:swap_alt_win", "ctrl:nocaps", "caps:none", "numpad:mac", "keypad:oss", "eurosign:e", "terminate:ctrl_alt_bksp", "grp:switch"]
        items = []
        for i, name in enumerate(names[:suite.count(len(names))]):
            option = options[i % len(options)]
            text = xkb.keymap(name, option)
            if text and (want := xkb.says(text, name.count(",") + 1)):
                items.append((f"{name} {option}".strip(), text, name.count(",") + 1, want))
        assert len(items) > 0.9 * suite.count(len(names)), (len(items), len(names))
        compare(items)
        print(f"WP-TK-37 {len(items)} keymaps of {len(layouts)} layouts are what libxkbcommon makes of them")
        if sys.argv[1:] == ["--keep"]:
            some = [items[i] for i in range(0, len(items), 15)]
            KEPT.write_bytes(lzma.compress(json.dumps([(n, t.decode(), g, w) for n, t, g, w in some]).encode(), preset=9 | lzma.PRESET_EXTREME))
    kept = [(n, t.encode(), g, w) for n, t, g, w in json.loads(lzma.decompress(KEPT.read_bytes()))]
    compare(kept)
    took = min(program.batch([], [(1, 1, len(kept[0][1]), 0, 1, kept[0][1])])[0][0] for _ in range(5))
    print(f"WP-TK-37 {len(kept)} keymaps that are kept here as well; reading one takes {took / 1e6:.1f} ms")
    rng = random.Random("spoiled")
    bad = [(1, 2, len(t), 0, t + pack([0, 1, 129])) for t in (spoiled(rng, rng.choice(kept)[1]) for _ in range(suite.count(3000)))] + [(1, 1, len(t), 0, t) for t in (b"", b"{" * 100000, b"<" * 100000, b'"', b"xkb_symbols { key <A> { [" + b"a," * 50000, rng.randbytes(50000))]
    program.batch([], bad, both=True)
    print(f"WP-TK-37 {len(bad)} spoiled ones do no harm")
    if xkb:
        syms = [*range(0, 0x11000), *range(0x1000000, 0x1030000), *range(0x10FE00 + 0x1000000, 0x1110010), *range(0x1008FE00, 0x10090000), 0xFFFFFFFF, 0x1FFFFFFF]
        got = numbers(program.batch([], [(2, pack(syms))], both=True)[0][-1])
        for i, s in enumerate(syms):
            want = xkb.x.xkb_keysym_to_utf32(s), xkb.x.xkb_keysym_to_upper(s), xkb.x.xkb_keysym_to_lower(s)
            # Return, Tab and the like write control characters there, and nothing here; some numbers mean a character that has another keysym
            assert got[3 * i:3 * i + 3] == want or want[0] < 32 and got[3 * i] == 0 or want[0] == 127 or 0x1000000 <= s < 0x1000100 or 0xFDD0 <= s - 0x1000000, (hex(s), got[3 * i:3 * i + 3], want)
        table = xkb.x.xkb_compose_table_new_from_locale(xkb.context, b"en_US.UTF-8", 0)
        own = '# mine\ninclude "%L"\n<Multi_key> <o> <slash> : "\\"ö\\101" x\n<Multi_key> <q> <q> <q>\t: "qqq"\n<dead_acute> : "never"\n<Multi_key> <a> <e> <x> : "aex"\n<Multi_key> <z> <z> <a> : "1"\n<Multi_key> <z> <z> <b> : "2"\n<Multi_key> <z> <z> : "3"\n'.encode()
        mine = None
        for text in (None, own):
            if text:
                whole = text.replace(b"%L", b"/usr/share/X11/locale/en_US.UTF-8/Compose")
                mine = xkb.x.xkb_compose_table_new_from_buffer(xkb.context, whole, len(whole), b"en_US.UTF-8", 1, 0)
                if not mine:
                    break
            state = xkb.x.xkb_compose_state_new(mine or table, 0)
            source = (suite.ROOT / "src/host/compose_table.npk").read_text()
            used = [int(v) for v in re.findall(r"(\d+)u32", source.split("SEQUENCES")[1].split("];")[0])]
            starts = [int(v) for v in re.findall(r"(\d+)u16", source.split("BEGINS")[1].split("];")[0])]
            keys = [s for a, z in zip(starts, starts[1:]) for s in used[a:z]]
            for _ in range(20000):
                a = rng.randrange(len(starts) - 1)
                keys += used[starts[a]:starts[a] + rng.randint(1, starts[a + 1] - starts[a])] + [rng.choice(used)] * rng.randint(0, 1) + [0xFFE1] * rng.randint(0, 1)
            keys += [0xFF20, 0x6F, 0x2F, 0xFF20, 0x71, 0x71, 0x71, 0xFF20, 0x61, 0x65, 0x78, 0xFE51, 0x61, 0xFF20, 0x7A, 0x7A, 0x61]
            _, got = (program.batch([], [(4, text or b'include "%L"'), (3, pack(keys))], both=True))
            got, at = numbers(got[-1]), 0
            out = ctypes.create_string_buffer(64)
            for i, k in enumerate(keys):
                xkb.x.xkb_compose_state_feed(state, k)
                status = xkb.x.xkb_compose_state_get_status(state)      # 0 nothing, 1 goes on, 2 composed, 3 cancelled
                written = b""
                if status == 2:
                    xkb.x.xkb_compose_state_get_utf8(state, out, 64)
                    written = out.value
                size = got[at + 1]
                quiet = k == 0xFFE1
                assert quiet or (got[at], bytes(got[at + 2:at + 2 + size])) == (status, written), (i, [hex(x) for x in keys[max(0, i - 4):i + 1]], got[at:at + 2 + size], status, written)
                at += 2 + size
                if status in (2, 3):
                    xkb.x.xkb_compose_state_reset(state)
        print(f"WP-TK-37 {len(syms)} keysyms, and {len(keys)} keys of sequences{'' if mine else ', but not those of a file'}")
    print("WP-TK-37 PASS")
