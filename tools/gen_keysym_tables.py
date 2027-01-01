#!/usr/bin/env python3
"""tools/gen_keysym_tables.py [--check]

Makes src/host/keysym_table.npk and src/host/compose_table.npk: the names of X's keysyms, which characters they write, which are the capitals of which, and what compose keys and dead keys make of several. All of it is asked of libxkbcommon and
read from the Compose file of libX11 for en_US.UTF-8, which is under the MIT license. --check only compares with the files that are there, and says so when one of both isn't installed."""

import ctypes
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[1]
COMPOSE = Path("/usr/share/X11/locale/en_US.UTF-8/Compose")
SYMBOLS = Path("/usr/share/X11/xkb/symbols")


def library():
    lib = ctypes.CDLL("libxkbcommon.so.0")
    lib.xkb_keysym_from_name.argtypes = [ctypes.c_char_p, ctypes.c_int]
    lib.xkb_keysym_from_name.restype = ctypes.c_uint32
    lib.xkb_keysym_get_name.argtypes = [ctypes.c_uint32, ctypes.c_char_p, ctypes.c_size_t]
    for name in "xkb_keysym_to_utf32", "xkb_keysym_to_upper", "xkb_keysym_to_lower":
        getattr(lib, name).argtypes, getattr(lib, name).restype = [ctypes.c_uint32], ctypes.c_uint32
    lib.xkb_state_new.restype = ctypes.c_void_p
    lib.xkb_state_update_mask.argtypes = [ctypes.c_void_p] + [ctypes.c_uint32] * 6
    lib.xkb_state_key_get_one_sym.argtypes, lib.xkb_state_key_get_one_sym.restype = [ctypes.c_void_p, ctypes.c_uint32], ctypes.c_uint32
    lib.xkb_state_key_get_consumed_mods2.argtypes, lib.xkb_state_key_get_consumed_mods2.restype = [ctypes.c_void_p, ctypes.c_uint32, ctypes.c_int], ctypes.c_uint32
    return lib


def numbers(values, kind: str) -> str:
    values = list(values)
    rows = [", ".join(f"{v}{kind}" for v in values[i:i + 24]) for i in range(0, len(values), 24)]
    return ",\n    ".join(rows)


def caseless(lib, syms: list[int], capital: bool) -> list[int]:
    """Which of them libxkbcommon takes for small letters although no capital belongs to them, or the other way round: a key with one and a letter beside it is of the type ALPHABETIC then"""
    lib.xkb_context_new.restype = lib.xkb_keymap_new_from_string.restype = lib.xkb_keymap_get_as_string.restype = ctypes.c_void_p
    lib.xkb_keymap_new_from_string.argtypes, lib.xkb_keymap_get_as_string.argtypes = [ctypes.c_void_p, ctypes.c_char_p, ctypes.c_int, ctypes.c_int], [ctypes.c_void_p, ctypes.c_int]
    context, found = lib.xkb_context_new(0), []
    types = "".join(f'type "{n}" {{ modifiers= Shift+Lock; map[Shift]= Level2; {"map[Lock]= Level2;" * (n == "ALPHABETIC")} }};' for n in ("TWO_LEVEL", "ALPHABETIC", "KEYPAD")) + 'type "ONE_LEVEL" { modifiers= none; };'
    for at in range(0, len(syms), 200):
        part = syms[at:at + 200]
        keys = "".join(f"key <K{i}> {{ [ {'a' if capital else hex(s)}, {hex(s) if capital else 'A'} ] }};" for i, s in enumerate(part))
        text = f"xkb_keymap {{ xkb_keycodes {{ {''.join(f'<K{i}> = {i + 9};' for i in range(len(part)))} }}; xkb_types {{ {types} }}; xkb_compat {{ }}; xkb_symbols {{ {keys} }}; }};"
        keymap = lib.xkb_keymap_new_from_string(context, text.encode(), 1, 0)
        state = ctypes.c_void_p(lib.xkb_state_new(ctypes.c_void_p(keymap)))
        lib.xkb_state_update_mask(state, 2, 0, 0, 0, 0, 0)
        # With Caps Lock the second symbol comes from an ALPHABETIC key alone
        found += [s for i, s in enumerate(part) if lib.xkb_state_key_get_consumed_mods2(state, i + 9, 0) & 2 and lib.xkb_state_key_get_one_sym(state, i + 9) in ((s, lib.xkb_keysym_to_upper(s)) if capital else (0x41,))]
    return found


def keysyms(lib) -> str:
    names = {}
    text = ctypes.create_string_buffer(128)
    for sym in [*range(0x20, 0x10000), *range(0x1000100, 0x1110000), *range(0x1000FE00, 0x10010000), *range(0x1004FF00, 0x10060000), *range(0x10080000, 0x10090000)]:
        if lib.xkb_keysym_get_name(sym, text, 128) > 0 and not re.fullmatch(rb"(0x|U)[0-9A-Fa-f]{4,}", text.value):
            names[text.value.decode()] = sym
    # Older names of the same, as layouts and Compose files write them
    spoken = set(re.findall(r"\b[A-Za-z]\w+", "".join(p.read_text(errors="replace") for p in SYMBOLS.rglob("*") if p.is_file()) + COMPOSE.read_text()))
    spoken |= {"Page_Up", "Page_Down", "Prior", "Next", "KP_Page_Up", "KP_Page_Down", "KP_Prior", "KP_Next", "quoteright", "quoteleft", "guillemotleft", "guillemotright", "Mode_switch", "script_switch", "ISO_Group_Shift", "SunF36", "SunF37", "dead_tilde", "dead_perispomeni"}
    for name in spoken - set(names):
        sym = lib.xkb_keysym_from_name(name.encode(), 0)
        if sym and not re.fullmatch(r"U[0-9A-Fa-f]{2,6}", name):
            names[name] = sym
    names = dict(sorted(names.items()))
    written = {s: u for s in range(0x100, 0x10000) if (u := lib.xkb_keysym_to_utf32(s))}
    every = [*range(0x20, 0x10000), *range(0x1000100, 0x1020000)]
    upper = {s: u for s in every if (u := lib.xkb_keysym_to_upper(s)) != s}
    lower = {s: u for s in every if (u := lib.xkb_keysym_to_lower(s)) != s}
    alone = [s for s in every if s not in upper and s not in lower]
    small, capital = caseless(lib, alone, False), caseless(lib, alone, True)
    assert max([*upper.values(), *lower.values()]) < 2**32

    def pairs(name: str, table: dict, what: str) -> str:
        return f"// {what}\npub fixed uint32[{len(table)}]:{name}_FROM = [\n    {numbers(table, 'u32')}\n];\npub fixed uint32[{len(table)}]:{name}_TO = [\n    {numbers(table.values(), 'u32')}\n];\n"
    return f"""mod:keysym_table;

// Made by tools/gen_keysym_tables.py from what libxkbcommon says: {len(names)} names of keysyms, each followed by a space, and their numbers in the same order.
pub func:keysym_names = string() pure never fails {{ pass "{' '.join(names)} "; }};
pub fixed uint32[{len(names)}]:KEYSYMS = [
    {numbers(names.values(), 'u32')}
];
{pairs("WRITES", written, "Which character a keysym writes, where that isn't to be seen from its number")}{pairs("CAPITAL", upper, "The capital letter to a small one, as keysyms")}{pairs("SMALL", lower, "And the other way round")}// Small letters that have no capital
pub fixed uint32[{len(small)}]:ONLY_SMALL = [
    {numbers(small, 'u32')}
];
// And capitals without small ones
pub fixed uint32[{len(capital)}]:ONLY_CAPITAL = [
    {numbers(capital, 'u32')}
];
"""


def sequences(lib) -> dict:
    found, longer = {}, {}
    for line in COMPOSE.read_text().splitlines():
        if m := re.match(r'\s*((?:<[^>]+>\s*)+):\s*"((?:[^"\\]|\\.)*)"', line):
            syms = tuple(lib.xkb_keysym_from_name(n.encode(), 0) for n in re.findall(r"<([^>]+)>", m[1]))
            text = re.sub(r'\\(x[0-9a-fA-F]+|[0-7]{1,3}|.)', lambda e: chr(int(e[1][1:], 16)) if e[1][0] == "x" else chr(int(e[1], 8)) if e[1][0].isdigit() else e[1], m[2])
            assert all(syms), line
            # The last one counts, also where one is only the beginning of the other
            for i in range(1, len(syms)):
                if found.pop(syms[:i], None) is not None:
                    longer.get(syms[:i], set()).clear()
            for s in longer.pop(syms, ()):
                found.pop(s, None)
            for i in range(1, len(syms)):
                longer.setdefault(syms[:i], set()).add(syms)
            found[syms] = text
    return dict(sorted(found.items()))


def compose(lib) -> str:
    found = sequences(lib)
    syms, starts, results, where = [], [], "", []
    for keys, text in found.items():
        starts.append(len(syms))
        syms += keys
        where.append(len(results.encode()))
        results += text
    starts.append(len(syms))
    where.append(len(results.encode()))
    data = results.encode()
    return f"""mod:compose_table;

// Made by tools/gen_keysym_tables.py from libX11's nls/en_US.UTF-8/Compose.pre (MIT license): {len(found)} sequences of keysyms in order, where each of them begins, and what it writes.
pub fixed uint32[{len(syms)}]:SEQUENCES = [
    {numbers(syms, 'u32')}
];
pub fixed uint16[{len(starts)}]:BEGINS = [
    {numbers(starts, 'u16')}
];
pub fixed uint8[{len(data)}]:WRITTEN = [
    {numbers(data, 'u8')}
];
pub fixed uint16[{len(where)}]:WRITTEN_AT = [
    {numbers(where, 'u16')}
];
"""


if __name__ == "__main__":
    if sys.argv[1:] not in ([], ["--check"]):
        sys.exit(__doc__)
    try:
        lib = library()
        COMPOSE.stat()
    except OSError as e:
        sys.exit(0 if sys.argv[1:] and not print(f"not compared: {e}") else 1)
    for name, make in ("keysym_table", keysyms), ("compose_table", compose):
        target, text = ROOT / f"src/host/{name}.npk", make(lib)
        if not sys.argv[1:]:
            target.write_text(text)
            print(f"{target.name}: {len(text)} bytes")
        elif target.read_text() != text:
            sys.exit(f"{target.name} isn't what tools/gen_keysym_tables.py makes")
