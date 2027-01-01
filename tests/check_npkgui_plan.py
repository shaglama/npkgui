#!/usr/bin/env python3
"""The blueprints against the code (AT-GUI-02): every file belongs to one work package, each gate belongs to one, every port has what it offers; nothing works with floating point, and raw pointers are nowhere. And names: the compiler takes
two types of one name in lists for the same, and types of one name in two modules of one name as well, so none may be used twice in all thirteen repositories."""

from collections import defaultdict
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
PLANS = {"WP-": ROOT / "research/NPKGUI-FONTS-RENDERING-AND-INTEGRATION-BLUEPRINT.md"}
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


owner, files = {}, {str(p.relative_to(ROOT)) for folder in ("src", "tools", "scripts", "docs", "assets", "tests", ".github") for p in (ROOT / folder).rglob("*") if p.is_file() and not {"__pycache__", "roadmap"} & set(p.parts)} | {"README.md", "nitpick.toml"}
known = set()
for prefix, path in PLANS.items():
    text = path.read_text()
    gated = set()
    for wp, cells in rows(text, prefix).items():
        for name in re.findall(r"`([^`]+)`", cells[2]):
            for one in spelled(name):
                assert one not in owner, f"{one} belongs to {owner[one]} and {wp}"
                owner[one] = wp
        gated |= set(re.findall(r"AT-\w+-\d\d", cells[-1]))
    named = set(re.findall(r"^\d+\. \*\*`(AT-\w+-\d\d)`", text, re.M))
    assert named == gated, f"{path.name}: {sorted(named ^ gated)}"
    known |= named
    for port, cells in rows(text, "PORT-GUI-").items():
        code = "".join((ROOT / name).read_text() for name in re.findall(r"`(src/[^`]+)`", cells[1]))
        gone = [name for name in re.findall(r"`([A-Za-z_]\w*)`", cells[2]) if not re.search(rf"^pub (?:thread )?(?:async )?(?:func|struct|enum|trait|error|fixed \w+):{name}\b", code, re.M) and name != "failsafe"]
        assert not gone, f"{port} doesn't have {gone}"
later = {"src/seed/npkgui_seed.npk", "src/seed/npkf1_integration_seed.npk", "src/seed/npkf3_integration_seed.npk", "src/seed/npkf4_capstone_seed.npk"}
# The toolkit's blueprint still has the files that were planned. It is written anew when all of it is there
toolkit = (ROOT / "research/NPKGUI-MASTER-ARCHITECTURE-AND-FUTURE-ROADMAP.md").read_text()
known |= set(re.findall(r"^\d+\. \*\*`(AT-TK-\d\d)`", toolkit, re.M))
later |= {f for f in files if re.match(r"src/(ui|app|host)/|src/contracts/app_errors|assets/(keymaps|words)/|tools/(gen_keysym|gen_wayland|make_words)|tests/(tk|background_player|words_player|access_lines|test_desk|wayland_|x_side|x_mock|host_player|access_player|evdev_player|vm_console|packets_player|window_player|ui_player|typing_player|rope_player|editor_player|keymap_player|keymaps|layout_trees|boxes|golden_ui)", f)}
assert set(owner) == files - later, sorted(set(owner) ^ (files - later))
used = "".join(p.read_text() for p in [ROOT / "scripts/ci.sh", *(ROOT / "tests").glob("*.py")])
spoken = {f"{family}-{int(n):02}" for family, group in re.findall(r"(AT-(?:GUI|TK))-((?:\d\d(?:, )?)+)", used) for n in group.strip(", ").split(", ")}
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
            assert not re.search(r"\b(flt32|flt64|simd)\b", text), f"{path} works with floating point"
            # Windows share the engine for text, which stays where it is as long as they live; the borrow checker can't be told
            assert path.parent.name == "ui" and path.stem in ("ui", "ui_paint", "text_edit") or not re.search(r"\bwild\b|#wild", text), f"{path} has raw pointers"
twice = {name: sorted(repos) for name, repos in defined.items() if "npkgui" in repos and len(repos & held[name]) > 1}
twice |= {f"{module}.{name}": sorted(repos) for module, types in modules.items() for name, repos in types.items() if len(repos) > 1 and "npkgui" in repos}
assert not twice, f"two libraries have types of the same name: {twice}"
print(f"the plan agrees with {len(files)} files and {len(known)} gates, and {len(defined)} names of types in {len(STACK)} libraries are in nobody's way")
