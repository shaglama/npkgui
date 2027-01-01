#!/usr/bin/env python3
"""WP-24 (AT-GUI-21): what a font file says of itself, next to fontTools, for the fonts of the tests and all that this machine has; and a thousand spoiled copies of them do no harm."""

import os
from pathlib import Path
import random
import subprocess
import tempfile

import suite
from fontTools.ttLib import TTFont, TTCollection

from assets import ASSETS

program = suite.Program(Path(__file__).with_suffix(".npk"))
WIDTHS = [1000, 500, 625, 750, 875, 1000, 1125, 1250, 1500, 2000]
COLOURED = {"COLR", "CBDT", "sbix", "SVG "}


def told(names: list[Path]) -> list[list[tuple[list[int], list[str]]]]:
    """For each file and each of its faces the numbers, and the names"""
    out = []
    for n, *_, data in program.batch([], [(str(name).encode(),) for name in names], both=True):
        faces = [part.decode().split("\n") for part in data.split(b"\0")[:-1]]
        assert len(faces) == n
        out.append([([int(v) for v in lines[0].split()], lines[1:-1]) for lines in faces])
    return out


def expected(font: TTFont) -> tuple[list[int], str | None]:
    os2, head, axes = font.get("OS/2"), font["head"], {a.axisTag: a for a in font["fvar"].axes} if "fvar" in font else {}
    weight, width = 700 if head.macStyle & 1 else 400, 1000
    italic, oblique, mono = bool(head.macStyle & 2), False, bool(font["post"].isFixedPitch) if "post" in font else False
    if os2:
        weight = os2.usWeightClass * 100 if 1 <= os2.usWeightClass <= 9 else os2.usWeightClass if 1 <= os2.usWeightClass <= 1000 else 400
        width = WIDTHS[os2.usWidthClass if os2.usWidthClass <= 9 else 0]
        italic, oblique = italic or bool(os2.fsSelection & 1), bool(os2.fsSelection & 512)
        mono = mono or os2.panose.bFamilyType == 2 and os2.panose.bProportion == 9
    weights = [int(axes["wght"].minValue), int(axes["wght"].maxValue)] if "wght" in axes else [weight, weight]
    widths = [int(axes["wdth"].minValue * 10), int(axes["wdth"].maxValue * 10)] if "wdth" in axes else [width, width]
    blocks = [0] * 16
    for c in font.getBestCmap() or {}:
        if c < 0x40000:
            blocks[c >> 14] |= 1 << (c >> 8 & 63)
    names = {n.nameID: n.toUnicode(errors="replace") for n in reversed(font["name"].names) if n.platformID == 3 and n.langID == 0x409}
    slants = any(axes[a].minValue < axes[a].maxValue for a in ("slnt", "ital") if a in axes)
    return [*weights, *widths, 2 if oblique else int(italic), int(slants), int(mono), int(bool(COLOURED & set(font.keys()))), int(bool(axes)), *blocks], names.get(16) or names.get(1)


system = [Path(line.strip().rstrip(":")) for line in subprocess.run(["fc-list", ":", "file"], capture_output=True, text=True).stdout.splitlines()] if Path("/usr/bin/fc-list").exists() else []
fonts = sorted(p for p in {*ASSETS.rglob("*.[to]t[fc]"), *system} if p.suffix.lower() in (".ttf", ".otf", ".ttc") and p.is_file())
faces = other = 0
for path, found in zip(fonts, told(fonts)):
    collection = TTCollection(path, lazy=True).fonts if path.suffix == ".ttc" else [TTFont(path, lazy=True)]
    assert len(found) == len(collection), path
    for i, (font, (numbers, names)) in enumerate(zip(collection, found)):
        want, name = expected(font)
        good, numbers = numbers[0], [v & (1 << 64) - 1 for v in numbers[1:]]
        # Blocks may be too many where a font has an entry for a character that leads to nothing
        assert numbers[:9] == want[:9], (path, i, numbers[:9], want[:9])
        assert all(a & b == b for a, b in zip(numbers[9:], want[9:])), (path, "misses a block")
        other += numbers[9:] != want[9:]
        assert good == bool(names) and (not name or names[0] == name.strip("\0")), (path, names, name)
        faces += 1
        if i == 0:
            rng, known = random.Random(path.name), font.getBestCmap() or {}
            ask = rng.sample(sorted(known), min(8, len(known))) + [rng.randrange(1, 0x30000) for _ in range(8)]
            answers = [bool(a) for a, *_ in program.batch([], [(c, i, str(path).encode()) for c in ask])]
            assert answers == [c in known and font.getGlyphID(known[c]) != 0 for c in ask], (path, ask, answers)
print(f"{faces} faces of {len(fonts)} files are what fontTools says; {other} say that they have more characters than they do")

# --- Spoiled ones
with tempfile.TemporaryDirectory(prefix="npkgui-facts-") as folder:
    def spoil(seed: int) -> int:
        rng, names = random.Random(seed), []
        for k in range(20):
            b = bytearray(rng.choice([p for p in fonts if p.stat().st_size < 1 << 20]).read_bytes())
            if rng.random() < 0.3:
                del b[rng.randrange(len(b)):]
            for _ in range(rng.randint(1, 12)):
                at = rng.randrange(min(len(b), rng.choice([400, 400, 1 << 20])))
                b[at:at + 4] = rng.choice([b"\xff\xff\xff\xff", b"\0\0\0\0", rng.randbytes(4), rng.randbytes(1)])
            names.append(Path(folder, f"{seed}-{k}"))
            names[-1].write_bytes(b)
        good = sum(bool(numbers[0]) for faces in told(names) for numbers, _ in faces)
        for name in names:
            name.unlink()
        return good

    found = suite.spread(spoil, range(suite.count(50)))
print(f"WP-24 PASS: of {20 * len(found):,} spoiled fonts {sum(found)} are still fonts")
