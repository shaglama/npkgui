#!/usr/bin/env python3
"""tools/gen_text_tables.py [--check]

Makes src/text/text_tables_u18.npk from the Unicode 18.0.0 files that tests/assets.lock pins: one number for each character, with everything that the boundaries of graphemes and words (UAX #29) and the places where lines
may break (UAX #14) depend on. --check only compares with the file that is there.

The number of a character is found in three steps: its high bits choose a row of the second table, the next ones a row of the third. Equal rows are there once."""

from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tests"))
from assets import asset

UCD = asset("ucd")
LAST = 0x110000
GRAPHEME = "Other CR LF Control Extend ZWJ Regional_Indicator Prepend SpacingMark L V T LV LVT".split()
CONJUNCT = "None Consonant Linker Extend".split()
WORD = "Other CR LF Newline Extend ZWJ Format Regional_Indicator WSegSpace Katakana Hebrew_Letter ALetter MidLetter MidNum MidNumLet Numeric ExtendNumLet Single_Quote Double_Quote".split()
# QI and QF are quotation marks that begin or end something (Pi, Pf), and DC is U+25CC, which is AL otherwise
LINE = "AL CM ZWJ BK CR LF NL SP ZW WJ GL HY HH BA BB B2 CB CL CP EX SY IS OP QU QI QF NS IN NU PR PO ID EB EM HL JL JV JT H2 H3 RI AP AK AS VF VI DC".split()

# Sets of classes for lines, as a bit for each
SETS = {
    "HARD": "BK CR LF NL", "OPEN": "BK CR LF NL SP ZW", "QUOTES": "QU QI QF", "LETTERS": "AL HL DC", "HYPHENS": "HY HH", "PICTURES": "ID EB EM", "SYLLABLES": "JL JV JT H2 H3", "FIXES": "PR PO", "BASES": "AK DC AS",
    "NOT_BEFORE": "CL CP EX SY", "STUCK": "BA HH HY NS", "BEFORE_QUOTE": "BK CR LF NL OP QU QI QF GL SP ZW", "AFTER_QUOTE": "SP GL WJ CL QU QI QF CP EX IS SY BK CR LF NL ZW", "BEFORE_HYPHEN": "BK CR LF NL SP ZW CB GL",
}


def rows(name: str) -> list[list[str]]:
    lines = (line.partition("#")[0] for line in (UCD / name).read_text().splitlines())
    return [[cell.strip() for cell in line.split(";")] for line in lines if ";" in line]


def ranges(name: str, only: str | None = None, column: int = 1) -> dict[int, str]:
    found = {}
    for cells in rows(name):
        if only is None or cells[1] == only:
            first, _, last = cells[0].partition("..")
            found.update(dict.fromkeys(range(int(first, 16), int(last or first, 16) + 1), cells[column]))
    return found


def line_classes(general: dict[int, str]) -> dict[int, str]:
    """As LB1 resolves them"""
    found = ranges("LineBreak.txt")
    for c, name in found.items():
        mark = general.get(c) in ("Mn", "Mc")
        if name in ("AI", "SG", "XX") or name == "SA" and not mark:
            name = "AL"
        elif name == "SA":
            name = "CM"
        elif name == "CJ":
            name = "NS"
        elif name == "QU":
            name = {"Pi": "QI", "Pf": "QF"}.get(general.get(c), "QU")
        found[c] = name
    found[0x25CC] = "DC"
    return found


def records() -> list[int]:
    general = ranges("extracted/DerivedGeneralCategory.txt")
    grapheme, word, line = ranges("auxiliary/GraphemeBreakProperty.txt"), ranges("auxiliary/WordBreakProperty.txt"), line_classes(general)
    conjunct, picture = ranges("DerivedCoreProperties.txt", "InCB", 2), ranges("emoji/emoji-data.txt", "Extended_Pictographic")
    wide = {c for c, w in ranges("EastAsianWidth.txt").items() if w in ("F", "W", "H")}
    emoji, could = ranges("emoji/emoji-data.txt", "Emoji_Presentation"), ranges("emoji/emoji-data.txt", "Emoji")
    south_east = {c for c, name in ranges("LineBreak.txt").items() if name == "SA"}
    whole = []
    for c in range(LAST):
        v = GRAPHEME.index(grapheme.get(c, "Other")) | CONJUNCT.index(conjunct.get(c, "None")) << 4 | (c in picture) << 6 | WORD.index(word.get(c, "Other")) << 7
        v |= LINE.index(line.get(c, "AL")) << 12 | (c in wide) << 18 | (c in picture and general.get(c, "Cn") == "Cn") << 19
        v |= (general.get(c, "Cn")[0] in "LN" or general.get(c) == "Pc") << 20 | (c in south_east) << 21 | (c in emoji) << 22 | (c in could) << 23
        whole.append(v)
    return whole


def width(values: list[int]) -> int:
    return 8 if max(values) < 256 else 16 if max(values) < 65536 else 32


def array(name: str, values: list[int]) -> str:
    bits, out, text = width(values), [f"fixed uint{width(values)}[{len(values)}]:{name} = ["], "   "
    for i, v in enumerate(values):
        cell = f" {v}u{bits}" + ("," if i + 1 < len(values) else "")
        if len(text) + len(cell) > 200:
            out.append(text)
            text = "   "
        text += cell
    return "\n".join([*out, text, "];"]) + "\n"


def stages(whole: list[int]) -> tuple[int, int, int, list[list[int]]]:
    """The smallest way to keep them"""
    best = None
    for low in range(3, 7):
        leaves, second = {}, []
        for at in range(0, LAST, 1 << low):
            second.append(leaves.setdefault(tuple(whole[at:at + (1 << low)]), len(leaves)))
        for middle in range(3, 8):
            parts, first = {}, []
            for at in range(0, len(second), 1 << middle):
                first.append(parts.setdefault(tuple(second[at:at + (1 << middle)]), len(parts)))
            tables = [first, [v for part in parts for v in part], [v for leaf in leaves for v in leaf]]
            size = sum(len(t) * width(t) // 8 for t in tables)
            if best is None or size < best[0]:
                best = size, low, middle, tables
    return best


def made() -> str:
    whole = records()
    kinds = sorted(set(whole))
    size, low, middle, (first, second, third) = stages([kinds.index(v) for v in whole])
    names = [(prefix, name, i) for prefix, group in (("G", GRAPHEME), ("C", CONJUNCT), ("W", WORD), ("L", LINE)) for i, name in enumerate(group)]
    constants = "\n".join(f"pub fixed int64:{prefix}_{name.upper()} = {i}i64;" for prefix, name, i in names)
    sets = "\n".join(f"pub fixed int64:S_{name} = {sum(1 << LINE.index(c) for c in classes.split())}i64;       // {classes}" for name, classes in SETS.items())
    return f"""mod:text_tables_u18;

// Made by tools/gen_text_tables.py from Unicode 18.0.0. What boundaries of graphemes, words and lines depend on, {size + 4 * len(kinds)} bytes.
// A record: 4 bits for graphemes (G_...), 2 for conjuncts of Indic scripts (C_...), 1 for pictures, 5 for words (W_...), 6 for lines (L_..., as LB1 resolves them), 1 for what is wide in East Asia,
// 1 for pictures that are still to be assigned, 1 for what makes a word: letters, digits and the low line, 1 for the scripts of South East Asia, whose words nothing divides, 1 for what is an emoji
// by itself, and 1 for what can be one.
{constants}
// Classes of lines, a bit for each
{sets}
pub fixed int64:REC_PICTURE = 64i64;
pub fixed int64:REC_WIDE = 262144i64;
pub fixed int64:REC_RESERVED_PICTURE = 524288i64;
pub fixed int64:REC_LETTER = 1048576i64;
pub fixed int64:REC_UNDIVIDED = 2097152i64;
pub fixed int64:REC_EMOJI = 4194304i64;
pub fixed int64:REC_CAN_BE_EMOJI = 8388608i64;

{array("RECORDS", kinds)}
{array("CHAR_1", first)}
{array("CHAR_2", second)}
{array("CHAR_3", third)}
pub func:text_record = int64(uint32:c) never fails {{
    if (c >= {LAST}u32) {{ pass (RECORDS[0i64] => int64); }}
    int64:i = c => int64;
    int64:row = (CHAR_1[i >> {low + middle}i64]) => int64;
    int64:leaf = (CHAR_2[(row << {middle}i64) | ((i >> {low}i64) & {(1 << middle) - 1}i64)]) => int64;
    pass (RECORDS[(CHAR_3[(leaf << {low}i64) | (i & {(1 << low) - 1}i64)]) => int64] => int64);
}};
"""


if __name__ == "__main__":
    target, text = ROOT / "src/text/text_tables_u18.npk", made()
    if sys.argv[1:] == ["--check"]:
        if target.read_text() != text:
            sys.exit(f"{target.name} isn't what tools/gen_text_tables.py makes")
    elif sys.argv[1:]:
        sys.exit(__doc__)
    else:
        target.write_text(text)
        print(f"{target}: {text.splitlines()[2]}")
