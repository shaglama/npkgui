#!/usr/bin/env python3
"""tools/gen_embedded_font.py [--check]

Makes src/fonts/embedded_font.npk from assets/fonts/Inter.ttf: one regular face with Latin letters, punctuation, arrows and the shapes that widgets draw, as an array in the program. With it there is text on a machine without a
single font. --check only compares with the file that is there. Needs fontTools, which tests/suite.py --references brings."""

import io
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tests"))
import suite                    # says where fontTools is
from fontTools import subset
from fontTools.ttLib import TTFont
from fontTools.varLib import instancer

# Basic Latin, Latin-1, Latin Extended-A, general punctuation, currency, letter-like signs, arrows, mathematics, and geometric shapes
CHARACTERS = [*range(0x20, 0x7F), *range(0xA0, 0x180), 0x218, 0x219, 0x21A, 0x21B, *range(0x2010, 0x2028), *range(0x2030, 0x203B), 0x2044, 0x20AC, 0x20BF, 0x2116, 0x2122, *range(0x2190, 0x219A), 0x21A9, 0x21AA, 0x21B5,
              0x21E7, 0x2212, 0x2215, 0x221A, 0x221E, 0x2248, 0x2260, 0x2264, 0x2265, 0x2318, 0x2325, 0x232B, 0x25A0, 0x25A1, 0x25B2, 0x25B6, 0x25BC, 0x25C0, 0x25CB, 0x25CF, 0x25E6, 0x2605, 0x2606, 0x2713, 0x2717, 0xFFFD]
FEATURES = ["kern", "mark", "mkmk", "ccmp", "locl", "calt", "liga", "tnum", "case"]


def made() -> str:
    font = TTFont(ROOT / "assets/fonts/Inter.ttf", recalcTimestamp=False)
    font.cfg["fontTools.ttLib.tables.otBase:USE_HARFBUZZ_REPACKER"] = False         # the same bytes whether HarfBuzz is there or not
    font = instancer.instantiateVariableFont(font, {"opsz": 14, "wght": 400}, inplace=True)
    options = subset.Options(layout_features=FEATURES, hinting=False, desubroutinize=True, name_IDs=[1, 2, 4, 6], name_languages=[0x409], notdef_outline=True, drop_tables=["DSIG", "STAT", "gasp", "MVAR", "HVAR", "avar"])
    options.recalc_timestamp = False
    job = subset.Subsetter(options)
    job.populate(unicodes=CHARACTERS)
    job.subset(font)
    out = io.BytesIO()
    font.save(out, reorderTables=True)
    b = out.getvalue()
    lines = [", ".join(f"{v}u8" for v in b[i:i + 40]) for i in range(0, len(b), 40)]
    return f"""mod:embedded_font;

// Made by tools/gen_embedded_font.py from assets/fonts/Inter.ttf, under the SIL Open Font License 1.1 (assets/fonts/Inter-OFL.txt): a regular face with {len(font.getBestCmap())} characters, for machines without any font.
fixed uint8[{len(b)}]:FONT = [
    {(",{}    ".format(chr(10))).join(lines)}
];
pub func:embedded_font = buffer() never fails {{
    buffer:b = buffer_new({len(b)}i64);
    int64:i = 0i64;
    while (i < {len(b)}i64) decreases ({len(b)}i64 - i) {{ b[i] = FONT[i]; i = i + 1i64; }}
    pass b;
}};
"""


if __name__ == "__main__":
    target, text = ROOT / "src/fonts/embedded_font.npk", made()
    if sys.argv[1:] == ["--check"]:
        if target.read_text() != text:
            sys.exit(f"{target.name} isn't what tools/gen_embedded_font.py makes")
    elif sys.argv[1:]:
        sys.exit(__doc__)
    else:
        target.write_text(text)
        print(text.splitlines()[2], text.splitlines()[3])
