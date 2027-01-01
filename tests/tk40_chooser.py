#!/usr/bin/env python3
"""WP-TK-20, WP-TK-39, WP-TK-40 (AT-TK-29, AT-TK-30): files are opened and saved with a dialog of this library, with the pointer and with the keyboard alone, while threads read folders and files; where the desktop has a dialog that one is asked,
and when it turns out that it has none, ours comes after all."""

import os
from pathlib import Path
import stat
import time

import suite
from tk19_use import Tree, program


def play(home: Path, script: str) -> list[Tree]:
    """Each line `tree` gives a tree"""
    trees, lines = [], ["size 1000 640 120"]
    for line in script.strip().splitlines():
        line = line.strip()
        if line == "tree":
            trees.append(program.folder / f"chooser{len(trees)}")
            line = f"tree {trees[-1]}"
        lines.append(line)
    (program.folder / "chooser_script").write_text("\n".join(lines) + "\n")
    os.environ["HOME"] = str(home)
    program.run("gallery", program.folder / "chooser_script")
    return [Tree(f.read_text()) for f in trees]


def names(t: Tree) -> list[str]:
    return [r["name"] for r in t.rows if r["role"] == "option"]


def make_home() -> Path:
    home = program.folder / "home"
    for folder in ("alpha", "Beta", "Ünder der Brücke", ".config", "alpha/deeper"):
        (home / folder).mkdir(parents=True, exist_ok=True)
    for name, text in {"file1.txt": "one\n", "file2.txt": "two\n", "file10.txt": "ten\n", "hello.npk": "mod:hello;\n\nfunc:main = int32() { exit 0i32; };\n", ".hidden": "h\n", "alpha/inside.txt": "in\n", "alpha/deeper/well.txt": "deep\n",
                       "a name\twith everything \"in\" it\\.txt": "x\n"}.items():
        (home / name).write_text(text)
    return home


def opens(home: Path) -> None:
    a, b, c, d, e, f = play(home, """
        key Ctrl+O
        until hello.npk
        tree
        click "Show hidden files"
        tree
        click "Find"
        type E1
        tree
        key Enter
        gone Find
        until file1.txt
        tree
        key Ctrl+O
        until hello.npk
        click "Folder"
        key Ctrl+A
        type %s/nowhere
        key Enter
        until Nothing
        """.replace("until Nothing", "until There is no such folder\n tree\n key Escape\n tree") % home)
    dialog = a.find("dialog")
    assert dialog["name"] == "Open a file" and a.focused() == "Find", a.focused()
    plain = ["alpha", "Beta", "Ünder der Brücke"]
    files = ["file1.txt", "file2.txt", "file10.txt", "hello.npk"]
    assert [n for n in names(a) if "everything" not in n] == plain + files and len(names(a)) == 8, names(a)
    assert ".hidden" in names(b) and ".config" in names(b) and len(names(b)) == 10, names(b)
    assert names(c) == ["file1.txt", "file10.txt"], names(c)
    assert d.find("code", "file1.txt")["value"] == "one\\n", d.find("code", "file1.txt")
    assert not names(e) and e.has("label", "There is no such folder")
    assert not f.has("dialog")
    print("a folder is listed as people count, hidden ones on demand, and what is typed finds a file, which is read into the editor")


def by_keyboard(home: Path) -> None:
    a, b, c, d, e = play(home, """
        key Ctrl+O
        until hello.npk
        key Down
        tree
        key Enter
        until inside.txt
        tree
        key Shift+Tab
        key End
        key Enter
        gone Find
        until inside.txt
        tree
        key Ctrl+O
        until deeper
        key Shift+Tab
        key Backspace
        until hello.npk
        tree
        key Alt+Up
        until home
        tree
        """)
    assert [r["name"] for r in a.rows if r["role"] == "option" and "chosen" in r["state"]] == ["alpha"], [r for r in a.rows if r["role"] == "option"]
    assert names(b) == ["deeper", "inside.txt"] and b.find("text box", "Folder")["value"].endswith("/home/alpha")
    assert c.find("code", "inside.txt")["value"] == "in\\n"
    assert "hello.npk" in names(d) and "home" in names(e)
    print("everything can be done with the keyboard: into a folder, to a file, and up again")


def saves(home: Path) -> None:
    target = home / "alpha" / "kept.npk"
    target.write_text("before\n")
    target.chmod(0o640)
    before = target.stat().st_ino
    a, b, c = play(home, """
        key Ctrl+O
        until hello.npk
        type hello
        key Enter
        gone Find
        until hello.npk
        click "hello.npk"
        key Ctrl+Home
        type // saved
        key Enter
        key Ctrl+Shift+S
        until kept.npk
        """.replace("until kept.npk", "until alpha\n tree\n key Ctrl+A\n type alpha/kept.npk\n key Enter\n gone Name\n until kept.npk\n key Ctrl+Shift+S\n until inside.txt\n tree\n key Enter\n tree\n key Enter\n gone Name\n until Saved"))
    assert a.find("text box", "Name")["value"] == "hello.npk" and a.focused() == "Name"
    assert target.read_text() == "// saved\nmod:hello;\n\nfunc:main = int32() { exit 0i32; };\n", target.read_text()
    assert stat.S_IMODE(target.stat().st_mode) == 0o640 and target.stat().st_ino != before
    assert (home / "hello.npk").read_text().startswith("mod:hello")
    assert b.find("text box", "Name")["value"] == "kept.npk" and not b.has("button", "Replace")
    assert c.has("button", "Replace") and c.has("label", "There is a file with this name already. Saving replaces it.")
    print("a file is saved under another name, one that is there only when it is said twice, and who may read it stays as it was")


def desktop(home: Path) -> None:
    wishes = [program.folder / f"wishes{i}" for i in range(3)]
    a, b = play(home, f"""
        desk 1
        key Ctrl+O
        tree
        wishes {wishes[0]}
        answer 0 {home}/file2.txt
        until file2.txt
        key Ctrl+Shift+S
        wishes {wishes[1]}
        answer 1
        key Ctrl+O
        wishes {wishes[2]}
        answer 2
        until hello.npk
        tree
        """)
    texts = [w.read_text() for w in wishes]
    assert not a.has("dialog")
    first = texts[0].splitlines()
    assert first[0].split(" ")[2] == "0" and first[0].endswith(" Open a file") and first[1] == str(home) and first[2] == "", first
    second = texts[1].splitlines()
    assert second[0].split(" ")[2] == "1" and second[0].endswith(" Save as") and second[1] == str(home) and second[2] == "file2.txt", second
    assert b.find("dialog", "Open a file") and "hello.npk" in names(b)
    print("where the desktop has a dialog it is asked, and when it has none after all, ours comes")


def main() -> None:
    home = make_home()
    opens(home)
    by_keyboard(home)
    saves(home)
    desktop(home)
    print("WP-TK-40 PASS: files with a dialog")


if __name__ == "__main__":
    main()
