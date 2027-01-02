#!/usr/bin/env python3
"""The words of the toolkit in other languages: assets/words/LANGUAGE.po, which translators write, becomes LANGUAGE.mo, which programs read.

    tools/make_words.py            writes the .mo files
    tools/make_words.py --check    says whether they are up to date, and whether each language has every text that the sources ask for
    tools/make_words.py --new xx   begins a language

With `--of FOLDER` in front of that it does the same for a program that is made with the toolkit: for the texts in FOLDER/src that the toolkit hasn't got, and the catalogues in FOLDER/assets/words.
"""

import ast
from pathlib import Path
import re
import struct
import sys

ROOT = Path(__file__).resolve().parent.parent


def asked_for(sources: list[Path]) -> dict[str, str | None]:
    """Every text in the sources that goes through the catalogue, and how more of them are called"""
    found = {}
    for path in sorted(sources):
        text = "\n".join(line for line in path.read_text().splitlines() if not line.lstrip().startswith("//"))
        for one in re.findall(r'raw word\(ui, ("(?:[^"\\]|\\.)*")\)', text):
            found.setdefault(ast.literal_eval(one), None)
        for one, more in re.findall(r'raw counted\(ui, ("(?:[^"\\]|\\.)*"), ("(?:[^"\\]|\\.)*"),', text):
            found[ast.literal_eval(one)] = ast.literal_eval(more)
    return found


def read_po(text: str) -> dict[str, tuple[str | None, list[str]]]:
    """What is there, by its text: how more of them are called, and its words"""
    out, key, more, words, field = {}, None, None, [], None
    for line in [*text.splitlines(), 'msgid ""']:
        m = re.fullmatch(r'(?:(msgid|msgid_plural|msgstr|msgstr\[\d\]) )?(".*")', line.strip())
        if not m:
            assert not line.strip() or line.startswith("#"), line
            continue
        value = ast.literal_eval(m[2])
        if m[1] == "msgid":
            if key is not None:
                out[key] = more, words
            key, more, words = "", None, []
        elif m[1] == "msgid_plural":
            more = ""
        elif m[1]:
            words.append("")
        field = m[1] or field
        if field == "msgid":
            key += value
        elif field == "msgid_plural":
            more += value
        else:
            words[-1] += value
    return out


def to_mo(words: dict[str, tuple[str | None, list[str]]]) -> bytes:
    """The same for a program. Keys are in the order of their bytes"""
    rows = sorted(((k if more is None else f"{k}\0{more}").encode(), "\0".join(w).encode()) for k, (more, w) in words.items() if any(w))
    at, keys, values, data = 28 + 16 * len(rows), b"", b"", b""
    for n, table in enumerate(("keys", "values")):
        packed = b""
        for row in rows:
            packed += struct.pack("<2I", len(row[n]), at + len(data))
            data += row[n] + b"\0"
        keys, values = (packed, values) if table == "keys" else (keys, packed)
    return struct.pack("<7I", 0x950412DE, 0, len(rows), 28, 28 + 8 * len(rows), 0, 28 + 16 * len(rows)) + keys + values + data


def main() -> int:
    args = sys.argv[1:]
    wanted, folder = asked_for([*(ROOT / "src/ui").glob("*.npk"), ROOT / "src/app/file_chooser.npk"]), ROOT
    if args[:1] == ["--of"]:
        folder, args = Path(args[1]), args[2:]
        wanted = {one: more for one, more in asked_for([*(folder / "src").rglob("*.npk")]).items() if one not in wanted}
    catalogues = folder / "assets/words"
    if args[:1] == ["--new"]:
        lines = [f'# {args[1]}', 'msgid ""', 'msgstr ""', f'"Language: {args[1]}\\n"', '"Content-Type: text/plain; charset=UTF-8\\n"', '"Plural-Forms: nplurals=2; plural=(n != 1);\\n"', ""]
        quote = lambda s: '"' + s.replace("\\", "\\\\").replace('"', '\\"').replace("\n", "\\n") + '"'
        for one, more in wanted.items():
            lines += [f"msgid {quote(one)}", *(['msgstr ""'] if more is None else [f"msgid_plural {quote(more)}", 'msgstr[0] ""', 'msgstr[1] ""']), ""]
        catalogues.mkdir(parents=True, exist_ok=True)
        (catalogues / f"{args[1]}.po").write_text("\n".join(lines))
        return 0
    bad = []
    for path in sorted(catalogues.glob("*.po")):
        words = read_po(path.read_text())
        bad += [f"{path.name}: nothing for {t!r}" for t in wanted if not all(words.get(t, (None, [""]))[1])]
        bad += [f"{path.name}: {t!r} is asked for nowhere" for t in words if t and t not in wanted]
        bad += [f"{path.name}: {t!r} has lost its number" for t, (more, w) in words.items() if more is not None and not all("%d" in s for s in w)]
        target, data = path.with_suffix(".mo"), to_mo(words)
        if args != ["--check"]:
            target.write_bytes(data)
        elif not target.exists() or target.read_bytes() != data:
            bad.append(f"{target.name} is not what {path.name} makes")
    print("\n".join(bad) or f"{len(wanted)} texts in {len(list(catalogues.glob('*.po')))} languages")
    return bool(bad)


if __name__ == "__main__":
    sys.exit(main())
