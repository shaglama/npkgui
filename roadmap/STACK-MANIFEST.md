# Nitpick GUI Stack: 18-Repository Manifest

One table for the whole stack: `639` Work Packages, `273` Ports, `550` Acceptance Gates, `23` blueprints and `24` Phase-0 seeds. Each blueprint and seed lives in the repository named in its row (`research/`, `src/seed/`), with a `roadmap/PHASE0-CHECKLIST.md` and `scripts/verify_seed.sh` beside it. The build order is section 4.1 of `research/NPKGUI-WAVE-F4-CAPSTONE-INTEGRATION-BLUEPRINT.md`.

All `24` seeds compile under `npkc --extra-picky=no-wildx`, exit `0` at `-O0` and `-O2`, and give `3,033` NIKOS checks (`1,909` `Ok`, `1,124` `Unreachable`, `0` warnings, `0` errors). Those checks cover the fixed arguments of each seed's harness, not every input.

| # | Tier | Repository & Skeleton SHA | WPs / Ports / Gates | Phase-0 Seed(s) (NIKOS checks) | Blueprint(s) |
| :---: | :---: | :--- | :---: | :--- | :--- |
| 1 | `Tier 0` | `shaglama/npkcompress` (`e934f11`) | `26` / `11` / `24` | `npkcompress_seed.npk` (`69` chk) | `NPKCOMPRESS-MASTER-BLUEPRINT.md` |
| 2 | `Tier 0` | `shaglama/npkimg` (`91ed846`) | `28` / `12` / `24` | `npkimg_seed.npk` (`70` chk) | `NPKIMG-MASTER-BLUEPRINT.md` |
| 3 | `Tier 0` | `shaglama/npktext-bidi` (`389a115`) | `18` / `9` / `19` | `npktext_bidi_seed.npk` (`83` chk) | `NPKTEXT-BIDI-MASTER-BLUEPRINT.md` |
| 4 | `Tier 0` | `shaglama/npktext-shape` (`c7bd6c3`) | `32` / `15` / `26` | `npktext_shape_seed.npk` (`166` chk) | `NPKTEXT-SHAPE-MASTER-BLUEPRINT.md` |
| 5 | `Tier 0` | `shaglama/npksvg` (`2afffbb`) | `30` / `14` / `26` | `npksvg_seed.npk` (`116` chk) | `NPKSVG-MASTER-BLUEPRINT.md` |
| 6 | `Tier 0` | `shaglama/npkshader` (`d73e5f1`) | `34` / `15` / `27` | `npkshader_seed.npk` (`227` chk) | `NPKSHADER-MASTER-BLUEPRINT.md` |
| 7 | `Tier 1` | `shaglama/npkbus` (`b0e6b5c`) | `29` / `13` / `23` | `npkbus_seed.npk` (`186` chk) | `NPKBUS-MASTER-BLUEPRINT.md` |
| 8 | `Tier 1` | `shaglama/npkvulkan` (`8c9b515`) | `31` / `11` / `26` | `npkvulkan_seed.npk` (`63` chk) | `NPKVULKAN-MASTER-BLUEPRINT.md` |
| 9 | `Tier 1` | `shaglama/npkrender-gpu` (`3b3d9c0`) | `26` / `11` / `20` | `npkrender_gpu_seed.npk` (`105` chk) | `NPKRENDER-GPU-MASTER-BLUEPRINT.md` |
| 10 | `Tier 1` | `shaglama/npkrender-fb` (`c6fadab`) | `26` / `11` / `22` | `npkrender_fb_seed.npk` (`210` chk) | `NPKRENDER-FB-MASTER-BLUEPRINT.md` |
| 11 | `Tier 2` | `shaglama/npkrender-scene` (`c3dab1e`) | `55` / `22` / `53` | `npkrender_glyph_seed.npk` (`124` chk), `npkrender_integration_seed.npk` (`58` chk), `npkrender_scene_seed.npk` (`182` chk) | `NPKRENDER-SCENE-MASTER-BLUEPRINT.md`, `NPKRENDER-INTEGRATION-BLUEPRINT.md` |
| 12 | `Tier 2` | `shaglama/npkaudio` (`ee13f39`) | `31` / `13` / `23` | `npkaudio_seed.npk` (`48` chk) | `NPKAUDIO-MASTER-BLUEPRINT.md` |
| 13 | `Tier 3` | `shaglama/npkgui` (`80aed38`) | `113` / `51` / `104` | `npkf1_integration_seed.npk` (`13` chk), `npkf3_integration_seed.npk` (`32` chk), `npkf4_capstone_seed.npk` (`43` chk), `npkgui_font_seed.npk` (`200` chk), `npkgui_seed.npk` (`126` chk) | `NPKGUI-MASTER-ARCHITECTURE-AND-FUTURE-ROADMAP.md`, `NPKGUI-FONTS-RENDERING-AND-INTEGRATION-BLUEPRINT.md`, `NPKGUI-WAVE-F1-INTEGRATION-BLUEPRINT.md`, `NPKGUI-WAVE-F3-INTEGRATION-BLUEPRINT.md`, `NPKGUI-WAVE-F4-CAPSTONE-INTEGRATION-BLUEPRINT.md` |
| 14 | `Tier 3` | `shaglama/npkvideo` (`bcd6a8d`) | `35` / `12` / `27` | `npkvideo_seed.npk` (`88` chk) | `NPKVIDEO-MASTER-BLUEPRINT.md` |
| 15 | `Tier 3` | `shaglama/npkterm` (`35ef4e3`) | `28` / `11` / `24` | `npkterm_seed.npk` (`51` chk) | `NPKTERM-MASTER-BLUEPRINT.md` |
| 16 | `Tier 3` | `shaglama/npkdocview` (`44b2d8c`) | `29` / `13` / `24` | `npkdocview_seed.npk` (`70` chk) | `NPKDOCVIEW-MASTER-BLUEPRINT.md` |
| 17 | `Tier 4` | `shaglama/npktest-ui` (`8aabfed`) | `28` / `12` / `25` | `npktest_ui_seed.npk` (`656` chk) | `NPKTEST-UI-MASTER-BLUEPRINT.md` |
| 18 | `Tier 5` | `shaglama/npkforge` (`9c67a7e`) | `40` / `17` / `33` | `npkforge_seed.npk` (`47` chk) | `NPKFORGE-MASTER-BLUEPRINT.md` |
