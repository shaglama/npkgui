Model: Neon
Date: 2026-12-27

# `shaglama/npkgui` Phase-0 Bootstrap Checklist

- **Upstream Repository**: `https://github.com/shaglama/npkgui` (skeleton commit `80aed381ba3041943b40c06ec264bff1e59d4cfc`)
- **Ecosystem Build Tier**: `Tier 3` (Linux-only)
- **Scope**: `113` Work Packages | `51` Frozen Interface Ports | `104` Acceptance Gates

## Included Blueprints
- `research/NPKGUI-MASTER-ARCHITECTURE-AND-FUTURE-ROADMAP.md`
- `research/NPKGUI-FONTS-RENDERING-AND-INTEGRATION-BLUEPRINT.md`
- `research/NPKGUI-WAVE-F1-INTEGRATION-BLUEPRINT.md`
- `research/NPKGUI-WAVE-F3-INTEGRATION-BLUEPRINT.md`
- `research/NPKGUI-WAVE-F4-CAPSTONE-INTEGRATION-BLUEPRINT.md`

## Phase-0 Seeds

Each seed compiles with `npkc --extra-picky=no-wildx`, links and exits `0` at `-O0` and `-O2`. A NIKOS pass covers the calls the seed's harness makes with its fixed arguments; it does not cover every input or Nitpick's own traps (`IntOverflow`, `ShiftRange`, ...). See the header of `scripts/verify_seed.sh`.

- `src/seed/npkgui_seed.npk`: NIKOS `0` errors, `0` warnings (`126` checks: `76` `Ok`, `50` `Unreachable`)
- `src/seed/npkgui_font_seed.npk`: NIKOS `0` errors, `0` warnings (`200` checks: `116` `Ok`, `84` `Unreachable`). Rewritten in the third review pass: it now states the Phase-1 line-layout contracts; the glyph rasterizer contracts it used to hold are in `npkrender-scene/src/seed/npkrender_glyph_seed.npk`.
- `src/seed/npkf1_integration_seed.npk`: NIKOS `0` errors, `0` warnings (`13` checks: `13` `Ok`, `0` `Unreachable`)
- `src/seed/npkf3_integration_seed.npk`: NIKOS `0` errors, `0` warnings (`32` checks: `24` `Ok`, `8` `Unreachable`)
- `src/seed/npkf4_capstone_seed.npk`: NIKOS `0` errors, `0` warnings (`43` checks: `30` `Ok`, `13` `Unreachable`)

## Quick Verification Command
```bash
./scripts/verify_seed.sh                  # skips NIKOS, out loud, when it is not installed
./scripts/verify_seed.sh --require-nikos  # CI and before landing
```
