#!/usr/bin/env python3
"""The blueprints against the code (AT-GUI-02, AT-TK-29): every file belongs to one work package, each gate belongs to one, every port has what it offers; nothing works with floating point but what goes to shaders, raw pointers are nowhere, and
only three files know the services of a desktop. And names: the compiler takes two types of one name in lists for the same, and types of one name in two modules of one name as well, so none may be used twice in all thirteen repositories."""

from collections import defaultdict
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
PLANS = {"WP-": ROOT / "research/NPKGUI-FONTS-RENDERING-AND-INTEGRATION-BLUEPRINT.md", "WP-TK-": ROOT / "research/NPKGUI-MASTER-ARCHITECTURE-AND-FUTURE-ROADMAP.md",
         "WP-F1I-": ROOT / "research/NPKGUI-WAVE-F1-INTEGRATION-BLUEPRINT.md"}
STACK = "npkcompress npkimg npktext-bidi npktext-shape npksvg npkrender-fb npkrender-gpu npkvulkan npkshader npkrender-scene npkbus npkaudio npkgui".split()


def rows(text: str, prefix: str) -> dict[str, list[str]]:
    """The cells of a table whose first one is `PREFIXnn`, without what is in brackets"""
    found = {}
    for line in text.splitlines():
        if m := re.match(rf"\| \*\*`({prefix}\d\d)`\*\* \|", line):
            assert m[1] not in found, f"{m[1]} is there twice"
            found[m[1]] = [re.sub(r"\([^)]*\)", "", cell).strip() for cell in line.split(" | ")]
    assert found, prefix
    return found


def spelled(name: str) -> list[str]:
    """a.{b,c} is a.b and a.c, as often as there are braces"""
    m = re.fullmatch(r"(.*?)\{([^}]*)\}(.*)", name)
    return [q for part in m[2].split(",") for q in spelled(m[1] + part + m[3])] if m else [name]


owner, files = {}, {str(p.relative_to(ROOT)) for folder in ("src", "tools", "scripts", "docs", "assets", "examples", "tests", ".github") for p in (ROOT / folder).rglob("*") if p.is_file() and not {"__pycache__", "roadmap"} & set(p.parts)} | {"README.md", "nitpick.toml"}
known = set()
for prefix, path in PLANS.items():
    text = path.read_text()
    gated = set()
    for wp, cells in rows(text, prefix).items():
        for name in re.findall(r"`([^`]+)`", cells[2]):
            for one in spelled(name):
                # A folder with all that is in it, or a file
                for file in [f for f in files if f.startswith(one)] if one.endswith("/") else [one]:
                    assert file not in owner, f"{file} belongs to {owner[file]} and {wp}"
                    owner[file] = wp
        gated |= set(re.findall(r"AT-\w+-\d\d", cells[-1]))
    named = set(re.findall(r"^\d+\. \*\*`(AT-\w+-\d\d)`", text, re.M))
    assert named == gated, f"{path.name}: {sorted(named ^ gated)}"
    known |= named
    for port, cells in rows(text, {"WP-": "PORT-GUI-", "WP-TK-": "PORT-TK-", "WP-F1I-": "PORT-F1I-"}[prefix]).items():
        gone = [name for cell in cells for name in re.findall(r"`((?:src|tests)/[^`]+)`", cell) if name not in files]
        assert not gone, f"{port} names {gone}"
        if prefix == "WP-F1I-":
            continue                                            # it says who brings what to whom
        code = "".join((ROOT / name).read_text() for name in re.findall(r"`(src/[^`]+)`", cells[1]))
        gone = [name for name in re.findall(r"`([A-Za-z_]\w*)`", cells[2]) if not re.search(rf"^pub (?:thread )?(?:async )?(?:func|struct|enum|trait|error|fixed \w+):{name}\b", code, re.M) and name != "failsafe"]
        assert not gone, f"{port} doesn't have {gone}"
later = {"src/seed/npkf3_integration_seed.npk", "src/seed/npkf4_capstone_seed.npk"}
records = {f for f in owner if f.startswith("roadmap/")}
assert all((ROOT / f).exists() for f in records), records
assert set(owner) - records == files - later, sorted((set(owner) - records) ^ (files - later))
used = "".join(p.read_text() for p in [ROOT / "scripts/ci.sh", *(ROOT / "tests").glob("*.py")])
spoken = {f"{family}-{int(n):02}" for family, group in re.findall(r"(AT-(?:GUI|TK|F1I))-((?:\d\d(?:, )?)+)", used) for n in group.strip(", ").split(", ")}
assert not spoken - known, f"nobody knows {sorted(spoken - known)}"

defined, held, modules = defaultdict(set), defaultdict(set), defaultdict(lambda: defaultdict(set))
for repo in STACK:
    for path in (ROOT.parent / repo / "src").rglob("*.npk"):
        if {"seed", "bin"} & set(path.parts):
            continue
        text = re.sub(r"//.*", "", path.read_text())
        types = re.findall(r"\b(?:struct|enum):(\w+)", text)
        for name in types:
            defined[name].add(repo)
            modules[re.search(r"^mod:(\w+);", text, re.M)[1]][name].add(repo)
        for name in re.findall(r"\b(?:List|list_init::)<(\w+)>", text):
            held[name].add(repo)
        if repo == "npkgui":
            text = re.sub(r'"[^"]*"', '""', text)
            assert path.parent.name == "shaders" or path.stem == "instruments" or not re.search(r"\b(flt32|flt64|simd)\b", text), f"{path} works with floating point"
            assert path.stem in ("bus_desk", "bus_files", "login_seat") or "/npkbus/src/api/" not in path.read_text(), f"{path} knows the services of a desktop"
            # Windows share the engine for text, which stays where it is as long as they live; the borrow checker can't be told. And a shader gets its parameters as bytes
            assert path.parent.name == "ui" and path.stem in ("ui", "ui_paint", "text_edit", "drawings", "instruments") or not re.search(r"\bwild\b|#wild", text), f"{path} has raw pointers"
twice = {name: sorted(repos) for name, repos in defined.items() if "npkgui" in repos and len(repos & held[name]) > 1}
twice |= {f"{module}.{name}": sorted(repos) for module, types in modules.items() for name, repos in types.items() if len(repos) > 1 and "npkgui" in repos}
assert not twice, f"two libraries have types of the same name: {twice}"
print(f"the plan agrees with {len(files)} files and {len(known)} gates, and {len(defined)} names of types in {len(STACK)} libraries are in nobody's way")
