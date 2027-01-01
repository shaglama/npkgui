#!/usr/bin/env python3
"""The example of the README compiles, and puts its heading into a scene, on two lines at most."""

import os
from pathlib import Path
import re
import subprocess
import tempfile

import suite
from suite import ROOT, SCRIPTS

TEXT = (ROOT / "README.md").read_text()
PLAYER = (ROOT / "tests/paint_player.npk").read_text()
[example] = re.findall(r"```nitpick\n(.*?)```", TEXT, re.S)
with tempfile.TemporaryDirectory(prefix="npkgui-readme-") as folder:
    here = os.path.relpath(ROOT.parent, folder)
    (Path(folder) / "example.npk").write_text(f"""mod:example;
{example.replace('"../../', f'"{here}/')}
use "{here}/npkrender-scene/src/api/npkrender_scene_api.npk".{{scene_renderer, RendererPolicy, DEFAULT_ASSET_LIMITS, new_scene, begin_scene, end_scene}};
use "{here}/npkgui/src/contracts/render_errors.npk".*;
func:main = int32(cstring[]:_~argv) {{
    SceneRenderer:r = raw scene_renderer(RendererPolicy.OnlyProcessor, DEFAULT_ASSET_LIMITS);
    TextEngine:text = raw text_engine(FontPolicy.BundledOnly);
    Scene:s = raw new_scene();
    drop begin_scene(@s, 300i64, 100i64, 120i64, 4294967295u32);
    int64:high = raw heading(@text, @r, @s, PointQ6{{ x: 0i64, y: 0i64 }}, raw px(200i64), string_bytes("A heading that is much too long for two lines of two hundred pixels each, as one can see"));
    discard(raw end_scene(@s));
    // Two lines of 24 pixels or so, with glyphs in both
    exit (is ((high > raw px(44i64)) && (high < raw px(54i64)) && (s.cmds.count >= 2i64)) : 0i32 : 1i32);
}};
{PLAYER[PLAYER.index("func:failsafe"):]}""")
    subprocess.run([SCRIPTS / "build.sh", "-o", folder, f"{folder}/example.npk"], check=True, stdout=subprocess.DEVNULL)
    for level in "O0", "O2":
        subprocess.run([f"{folder}/example.{level}"], check=True)
api = (ROOT / "src/api/npkgui_text_api.npk").read_text()
assert all(name in api for name in re.findall(r"`(look_for_fonts|text_engine)", TEXT))
print("WP-28 PASS: the example of the README puts two lines into a scene")
