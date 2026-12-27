Model: Neon
Date: 2026-12-27
Project: `NPKGUI-WAVE-F4-CAPSTONE-INTEGRATION` (Master 17-Repository, 22-Blueprint Linux Ecosystem Capstone Uniting `npktest-ui` and `nitpick-ide` Across the Complete Pure-Nitpick GUI, Multimedia, Terminal, Rich-Doc & Native Compiler/Prover Stack)
Target Repositories: `shaglama/npktest-ui` (`8aabfed`) & `shaglama/nitpick-ide` (`9c67a7e`) integrated across `npkgui` (`80aed38`), `npkrender-gui` (`c3dab1e`), `npkrender-fb` (`c6fadab`), `npkvulkan` (`8c9b515`), `npkbus` (`b0e6b5c`), `npksvg` (`2afffbb`), `npkshader` (`d73e5f1`), `npkaudio` (`ee13f39`), `npkvideo` (`bcd6a8d`), `npkterm` (`35ef4e3`), `npkdocview` (`44b2d8c`), `npktext-shape` (`c7bd6c3`), `npktext-bidi` (`389a115`), `npkimg` (`91ed846`), and `npkcompress` (`e934f11`) — plus Native Toolchain (`npkc`, `ncc`/`npkcee`, `npkasm`, `npkld`, `npkmake`, `npkprove`, `NIKOS`)
Platform Scope: **100% Linux-Focused** (`Wave F2` Windows/macOS parked; zero Electron/WebView/C-GUI dependencies; complete self-hosting Linux GUI & IDE ecosystem!)
Mandate: `safety > correctness > performance > all else` (`100% --extra-picky=no-wildx`, `612` WPs, `258` Ports, `523` Gates, `23` live NIKOS `SAFE` Phase-0 seeds, closed-loop self-hosting verification where `npktest-ui` tests `nitpick-ide` and `nitpick-ide` embeds `npktest-ui`!)

# Nitpick GUI Wave `F4` Capstone Integration Blueprint (Complete `17`-Repository, `22`-Blueprint Linux Architecture)

## 1. Executive Summary: The Complete 17-Repository Pure-Nitpick Linux Stack

Wave `F4` completes the **entire Linux-native Nitpick GUI, Desktop, Multimedia, Terminal, Rich-Document, Automated UI Testing, and Turnkey Formal-Verification IDE ecosystem**. With **`shaglama/npktest-ui`** (`8aabfed`) and **`shaglama/nitpick-ide`** (`9c67a7e`) live on GitHub, every layer from raw DEFLATE/LZ4/Zstd bitstreams and UAX #9 BiDi shaping up to 120 Hz Vulkan/Framebuffer rendering, PipeWire/ALSA real-time audio, Vulkan Video/V4L2 zero-copy media, escape-hardened `TIOCGPTPEER` terminals, OpenType `MATH` + Sugiyama-BK Proof-DAG viewers, WCAG 2.2 perceptual UI testing, and a `< 35 MiB` zero-Electron IDE workbench is now blueprinted with **zero in-process C GUI/media libraries** and **23 live `npkc --extra-picky=no-wildx` + NIKOS `SAFE` Phase-0 seeds**.

| # | Repository (`shaglama/*`) | Skeleton Commit SHA | Blueprint Filename in Drive `RESEARCH` | WPs | Ports | Gates | Ecosystem Tier & Linux Role |
| :---: | :--- | :---: | :--- | :---: | :---: | :---: | :--- |
| 1 | `npkcompress` | `e934f11` | `NPKCOMPRESS-MASTER-BLUEPRINT.md` | `26` | `11` | `24` | Tier 0: Pure-Nitpick DEFLATE/zlib, Zstd, LZ4, Brotli |
| 2 | `npkimg` | `91ed846` | `NPKIMG-MASTER-BLUEPRINT.md` | `28` | `12` | `24` | Tier 0: Hardened PNG, JPEG (Loeffler IDCT), WebP, QOI |
| 3 | `npktext-bidi` | `389a115` | `NPKTEXT-BIDI-MASTER-BLUEPRINT.md` | `18` | `9` | `19` | Tier 0: Unicode UAX #9 BiDi + `HL4` Trojan-Source guard |
| 4 | `npktext-shape` | `c7bd6c3` | `NPKTEXT-SHAPE-MASTER-BLUEPRINT.md` | `32` | `15` | `26` | Tier 0: OpenType GSUB/GPOS/var + `'math'`/`'ssty'` shaper |
| — | *(Fonts & Text Integration)* | — | `NPKGUI-FONTS-RENDERING-AND-INTEGRATION-BLUEPRINT.md` | `18` | `6` | `17` | Tier 0–2: Linux font discovery, Slug GPU & `4xN` CPU strips |
| 5 | `npksvg` | `2afffbb` | `NPKSVG-MASTER-BLUEPRINT.md` | `26` | `11` | `22` | Tier 0: Zero-DTD SVG2 vector icon & asset engine |
| 6 | `npkshader` | `d73e5f1` | `NPKSHADER-MASTER-BLUEPRINT.md` | `34` | `13` | `27` | Tier 0: AOT `NpkSL`/WGSL -> SPIR-V 1.6 + SIMD CPU failover |
| 7 | `npkbus` | `b0e6b5c` | `NPKBUS-MASTER-BLUEPRINT.md` | `29` | `13` | `23` | Tier 1: Zero-C `epoll` D-Bus v0.43, AT-SPI2, Portals, `logind` |
| 8 | `npkvulkan` | `8c9b515` | `NPKVULKAN-MASTER-BLUEPRINT.md` | `33` | `12` | `26` | Tier 1: `D-149` `NPKDRV03` Vulkan 1.4/1.3 + Vulkan Video + YCbCr |
| 9 | `npkrender-fb` | `c6fadab` | `NPKRENDER-FB-MASTER-BLUEPRINT.md` | `26` | `11` | `22` | Tier 1: Zero-GPU SIMD tile rasterizer (X11/Wayland/DRM/headless) |
| 10 | `npkrender-gui` | `c3dab1e` | `NPKRENDER-GUI-MASTER-BLUEPRINT.md` | `36` | `12` | `30` | Tier 2: Scene graph, `ExternalSurface` & GPU->FB hot failover |
| — | *(Render Integration)* | — | `NPKRENDER-INTEGRATION-BLUEPRINT.md` (in `npkrender-gui/research/`) | `20` | `10` | `20` | Tier 1–2: `DMA-BUF` / `nbridge::Shm` pacing & crash recovery |
| 11 | `npkgui` | `80aed38` | `NPKGUI-MASTER-ARCHITECTURE-AND-FUTURE-ROADMAP.md` | `41` | `17` | `33` | Tier 3: Retained/reactive `Anvil` toolkit & Linux window host |
| — | *(Wave `F1` Integration)* | — | `NPKGUI-WAVE-F1-INTEGRATION-BLUEPRINT.md` | `18` | `9` | `18` | Tier 1–3: Unites `npkbus` + `npksvg` + `npkshader` into `npkgui` |
| 12 | `npkaudio` | `ee13f39` | `NPKAUDIO-MASTER-BLUEPRINT.md` | `31` | `13` | `23` | Tier 2: `D-149` PipeWire `Shm` + Linux ALSA `ioctl`, DSP, FLAC/Opus |
| 13 | `npkvideo` | `bcd6a8d` | `NPKVIDEO-MASTER-BLUEPRINT.md` | `35` | `12` | `27` | Tier 3: MP4/WebM + DPB quarantine, VkVideo/V4L2/SIMD + QOI-LZ4 |
| 14 | `npkterm` | `35ef4e3` | `NPKTERM-MASTER-BLUEPRINT.md` | `28` | `11` | `24` | Tier 3: `TIOCGPTPEER` + `pidfd_open` PTY, VT/Kitty firewall, `OSC 133` |
| 15 | `npkdocview` | `44b2d8c` | `NPKDOCVIEW-MASTER-BLUEPRINT.md` | `29` | `13` | `24` | Tier 3: `O(N)` CommonMark, OpenType `MATH`, Proof-DAG & `1M`-pt plots |
| — | *(Wave `F3` Integration)* | — | `NPKGUI-WAVE-F3-INTEGRATION-BLUEPRINT.md` | `18` | `9` | `18` | Tier 2–3: Lip-sync media, `OSC 133` console & rich-doc bridges |
| 16 | **`npktest-ui`** | `8aabfed` | **`NPKTEST-UI-MASTER-BLUEPRINT.md`** | **`28`** | **`12`** | **`25`** | **Tier 4: `FakeAsync` headless driver, YIQ/AA golden, WCAG 2.2 & shrinker** |
| 17 | **`nitpick-ide`** | `9c67a7e` | **`NITPICK-IDE-MASTER-BLUEPRINT.md`** | **`40`** | **`17`** | **`33`** | **Tier 5: `SumTree` IDE, `inotify`, LSP/Yama-DAP, `SO_PEERCRED` MCP & Proof Gutter** |
| — | *(Wave `F4` Capstone)* | — | **`NPKGUI-WAVE-F4-CAPSTONE-INTEGRATION-BLUEPRINT.md`** | **`18`** | **`10`** | **`18`** | **Tier 4–5: Closed-loop IDE<->UI-Test dogfooding & Toolchain Cutover!** |
| **Total** | **17 Live Linux Repos** | — | **22 Master Blueprints in Drive `RESEARCH`** | **`612`** | **`258`** | **`523`** | **`100% --extra-picky=no-wildx` + `23` Live NIKOS `SAFE` Phase-0 Seeds** |

## 2. The Closed-Loop Verification Cycle (`npktest-ui` <-> `nitpick-ide` <-> Native Toolchain)

Wave `F4` creates a **mutually reinforcing closed verification loop** unique in systems software:

```
┌──────────────────────────────────────────────────────────────────────────────────────────┐
│                     CLOSED-LOOP SELF-HOSTING LINUX VERIFICATION                          │
│                                                                                          │
│   ┌──────────────────────┐   Drives 4-pane workbench headlessly    ┌───────────────────┐ │
│   │                      │   (FB + lavapipe, WCAG 2.2 AA, Chaos)   │                   │ │
│   │      npktest-ui      │ ──────────────────────────────────────► │    nitpick-ide    │ │
│   │  (FakeAsync, YIQ/AA, │                                         │ (Editing, Proof   │ │
│   │   AT-SPI2, Shrinker) │ ◄────────────────────────────────────── │  Gutter, Yama DAP,│ │
│   └──────────┬───────────┘   Embeds live Visual Test & .npkreplay  │  SO_PEERCRED MCP) │ │
│              │               Pane + runs it over the MCP socket!   └─────────┬─────────┘ │
│              │                                                               │           │
│              │ Emits shrunk `.npk` regression tests & QOI+LZ4 replays        │ Invokes   │
│              ▼                                                               ▼           │
│   ┌────────────────────────────────────────────────────────────────────────────────────┐ │
│   │   Nitpick Native Toolchain (`npkmake` + `npkc` + `npkcee` + `npkasm` + `npkld`     │ │
│   │                             + `npkprove`/`npkprove-kernel` + `NIKOS`)              │ │
│   └────────────────────────────────────────────────────────────────────────────────────┘ │
└──────────────────────────────────────────────────────────────────────────────────────────┘
```

1. **Forward Direction (`npktest-ui` Certifying Every Repository & `nitpick-ide`)**:
   - Every visual component across `npksvg`, `npkrender-fb`, `npkvulkan`, `npkrender-gui`, `npkgui`, `npkvideo`, `npkterm`, `npkdocview`, and the complete 4-pane `nitpick-ide` workbench runs inside `npktest-ui`'s compositor-free dual-backend harness (`HeadlessFbHost` + `HeadlessLavapipeVkHost`) on every `npkmake` CI build—asserting `< 2 ms` YIQ + Vyšniauskas AA perceptual parity, **zero WCAG 2.2 AA / AT-SPI2 violations**, and zero data/state loss under mid-frame `EDriverFault` chaos!
2. **Reverse Direction (`nitpick-ide` Embedding `npktest-ui` for Humans & AI Agents)**:
   - `nitpick-ide` embeds `npktest-ui` directly as a dockable **Visual & Accessibility Test Pane** (`PORT-IDE-13` / `PORT-F4I-03`). When a developer (or an external AI harness calling the IDE's own MCP tool `ide.test.run_ui` over the `0600` `SO_PEERCRED` `AF_UNIX` socket; `nitpick.build.run_gated` accepts only `check`, `fmt_check` and `verify`, and running a test executes workspace code, so each call waits for a human confirmation unless the user allowed test runs for the session) modifies an `Anvil` widget or `NpkSL` shader (`npkshader`), `nitpick-ide` runs the test in the headless runner, highlights any WCAG 2.2 SC 2.5.8 target-size collision or YIQ pixel regression inline, and plays back any shrunk `.npkreplay` `QOI+LZ4` failure trace step-by-step!
3. **Bottom-Up Native Toolchain Cutover (`npkmake` Building All 17 Repositories)**:
   - All 17 repositories share a clean 6-tier acyclic build DAG (`Tier 0 -> Tier 5`).
   - What the toolchain is today (checked 2026-12-27; `nitpick-ide`'s blueprint lists the same facts as `EXT-IDE-01..12`): `npkc` compiles and emits proof obligations (`--obligations`, `--elide` are `npkc` flags); LLVM 20 `opt`, `llc` and `ld.lld` optimize and link; `npkmake` runs an `Npkfile` of `run` rules one job at a time, with no jobserver and no proof cache; `npkcee` (the C compiler) is under development; `npkld`, `npkasm` and `npkprove` hold research notes and no source; `npkc` emits no debug information.
   - So the capstone is built in two steps. Step one uses what exists: `npkmake` `run` rules call each repository's build script, `ld.lld` links, the system C compiler builds the `D-149` helpers (`npkpw_drv.c`, `< 750` LOC; `npkvk_drv.c` + `npkvk_video.c`, `< 1,400` + `< 900` LOC), and proofs are `npkc --obligations` discharged with Z3 plus NIKOS. Step two swaps in `npkcee`, `npkld`, the `npkmake` proof cache and `npkprove-kernel` certificates as each becomes real. A gate that needs a step-two tool is skipped with a printed `SKIPPED: <tool>` line that the CI summary counts; it is not reported as passed.

## 3. Ten Frozen Wave `F4` Capstone Integration Ports (`PORT-F4I-01..10`)

`IdeCodeEditorAnvil` is `nitpick-ide`'s composition of `npkgui`'s `CodeEditorAnvil` (`PORT-TK-13`, the only editor widget and text buffer in the stack) with the IDE's document store, markers and providers; `CodeEditorAnvil` always means the `npkgui` widget. `src/f4_bridge/` is built last, as a separate package from the `npkgui` library: no module of the library, `npktest-ui` or `nitpick-ide` imports it, so it adds no cycle.

| Port ID | Capstone Module (`npkgui/src/f4_bridge/*`) | Connected Repositories | Exact Contract & Guarantee |
| :--- | :--- | :--- | :--- |
| **`PORT-F4I-01`** | `tier_dag_npkfile.npk` | All 17 GUI/IDE repos + `npkmake` | Acyclic 6-tier `Npkfile` workspace manifest (`0` cycles). Its rules are `npkmake` `run` rules that call each repository's build script; a shared proof cache waits for `npkmake` to grow one. |
| **`PORT-F4I-02`** | `clock_pump_unifier.npk` | `npktest-ui` -> `npkgui`, `npkterm`, `npkaudio`, `npkvideo` | `virtual_clock_advance_us` lockstep hook overriding `CLOCK_MONOTONIC` across animations, `DECSET 2026`, & A/V sync. |
| **`PORT-F4I-03`** | `ide_visual_test_runner.npk` | `npktest-ui` <-> `nitpick-ide` + `npkdocview` + `npkvideo` | Live in-IDE visual diff heatmap, WCAG 2.2 SC 2.5.8 overlay, `.npkreplay` scrubber & one-click golden promotion. |
| **`PORT-F4I-04`** | `mcp_visual_proof_loop.npk` | `nitpick-ide` (`SO_PEERCRED` MCP) -> `npktest-ui` + `npkprove` | Allows MCP clients to query obligations (`nitpick.verify.z3`, when the proof service exists) and run headless UI/WCAG checks through `ide.test.run_ui`, with file writes and test runs human-gated. |
| **`PORT-F4I-05`** | `dap_failsafe_bridge.npk` | `npkc`/`npkrt` + `npkterm` <-> `nitpick-ide` (`PORT-IDE-09`) | Breakpoint on `failsafe` entry, `classify_dap_failsafe_exit` as a post-mortem hint (PLAYBOOK codes `91..99`, `103`, `106..110`, `115..117`) + Yama `PR_SET_PTRACER` + `OSC 133` terminal-to-debugger frame jump. `npkc` emits no debug information today, so a stop is at `npk_trap` with a function-level stack; expression-level positions wait for DWARF line tables. |
| **`PORT-F4I-06`** | `proof_ledger_ide_bridge.npk` | `npkmake` + `npkprove` + `NIKOS` <-> `nitpick-ide` + `npkdocview` | Obligation status (`npkc --obligations` + Z3) and NIKOS reports, served by `nitpickd` once it answers the proof methods over `--lsp`, -> `LiveProofGutter` & Sugiyama-BK Proof-DAG. `LRAT`/`Alethe-NPK` kernel certificates are deferred with `npkprove`. |
| **`PORT-F4I-07`** | `ncc_drv_builder_bridge.npk` | `npkcee` (`ncc`) + `npkld` -> `npkvulkan` & `npkaudio` | Builds the `npkvk_drv.c` & `npkpw_drv.c` `D-149` `NPKDRV03` companions with `npkcee` when it can compile them and with the system C compiler until then, linked with `ld.lld` (`npkld` has no source yet). The helper sources and the supervision tests are the same either way. |
| **`PORT-F4I-08`** | `ecosystem_wcag_gate.npk` | `npktest-ui` + `npkbus` -> `npkgui`, `npkterm`, `npkdocview`, `nitpick-ide` | Shared CI gate enforcing `0` WCAG 2.2 AA or AT-SPI2 violations across every standard `Anvil` widget and IDE theme. |
| **`PORT-F4I-09`** | `chaos_shrink_matrix.npk` | `npktest-ui` (`PORT-TUI-11`) -> All Tier 1–5 repos | `next_shrunk_pair_count` paired-event shrinker + multi-daemon (`npkvk_drv` + `npkpw_drv` + `nitpickd`) `SIGKILL` matrix. |
| **`PORT-F4I-10`** | `selfhost_release_bundle.npk` | All 17 GUI/IDE repos + 7 Native Toolchain pillars | Reproducible Linux static/self-contained distribution (`nitpick-ide`, `npkterm-app`, `npkdocview-app`, `npktest-ui`). |

## 4. Master 6-Tier Parallel Build Order & 18 Capstone Work Packages (`WP-F4I-01..18`)

### 4.1 Acyclic 6-Tier Build & Parallel Verification Schedule Across All 17 Repositories

1. **Tier 0 (6 Pure Sans-I/O Libraries)**: `npkcompress`, `npktext-bidi` and `npkshader` in parallel from day 1, then `npkimg` (needs `npkcompress`) and `npktext-shape` (needs `npkcompress` and `npktext-bidi`), then `npksvg` (needs `npkcompress` and `npkimg`).
2. **Tier 1 (3 Linux OS / Driver Transports — 100% Parallel)**: `npkbus` (`epoll` D-Bus/AT-SPI2/Portals), `npkvulkan` (`NPKDRV03` GPU + Vulkan Video), `npkrender-fb` (zero-GPU SIMD tile rasterizer).
3. **Tier 2 (2 Scene & Real-Time Audio Engines — Parallel)**: `npkrender-gui` (unified scene graph + `Vulkan -> FB` hot failover) and `npkaudio` (`NPKDRV03` PipeWire `Shm` + zero-C Linux ALSA PCM `ioctl`).
4. **Tier 3 (4 Core Toolkit, Media, Terminal & Document Engines)**: `npkgui` (`Anvil` toolkit + X11/Wayland/DRM host) and `npkvideo` in parallel, then `npkterm` (needs `npkgui`) and `npkdocview` (needs `npkgui` and `npkvideo`).
5. **Tier 4 (Automated Headless Verification Engine)**: `npktest-ui` (unlocks automated `npkrender-fb` + `lavapipe` perceptual golden, WCAG 2.2 AA, AT-SPI2, and chaos shrinking CI across Tiers 0–3!).
6. **Tier 5 (Self-Hosting Formal-Verification Workbench)**: `nitpick-ide` (uniting all 16 libraries + `npkprove` / `NIKOS` / `npkmake`, certified end-to-end by `npktest-ui`!).

### 4.2 Wave `F4` Capstone Work Packages (`WP-F4I-01..18`, Milestones `F4-M1..M4`)

The `Prerequisites` column lists capstone WPs only: a WP also needs the WPs that provide the ports it uses (section 3) in the other repositories.

A WP writes only the files its row names (paths are in `npkgui`), plus a unit test of its own at `tests/unit/<WP ID>.npk`. Where rows share a file (`part 1`, `part 2`, ...), each part depends on the one before it, so two of them never run at the same time.

| WP ID | Milestone | Work Package Title | Exclusive Writable File(s) | Primary Deliverables | Prerequisites | Verification Gate |
| :--- | :---: | :--- | :--- | :--- | :--- | :--- |
| **`WP-F4I-01`** | `F4-M1` | 17-Repository Root `Npkfile` & `nitpick.toml` Lockstep Manifest (`PORT-F4I-01`) | `src/f4_bridge/nitpick.toml`, `src/f4_bridge/Npkfile`, `src/f4_bridge/tier_dag_npkfile.npk` | Acyclic Tier 0–5 dependency graph as `npkmake` `run` rules and a pinned commit ledger | All 17 skeleton repos | `AT-F4I-01` |
| **`WP-F4I-02`** | `F4-M1` | Unified `FakeAsync` Clock Hook Across `npkgui`, `npkterm` & Media (`PORT-F4I-02`) | `src/f4_bridge/clock_pump_unifier.npk` | `virtual_clock_advance_us` injection point replacing wall-clock reads when driven by `npktest-ui` | `WP-F4I-01` | `AT-F4I-02` |
| **`WP-F4I-03`** | `F4-M1` | Cross-Repo Perceptual Golden Suite (`npksvg`, `npkdocview` `MATH`, `npkterm` Glyphs) | `tests/f4/test_cross_repo_golden.npk` | Dual-backend (`npkrender-fb` vs `lavapipe` `npkvulkan`) YIQ + Vyšniauskas AA golden baselines across all widgets | `WP-F4I-02` | `AT-F4I-03`, `AT-F4I-04` |
| **`WP-F4I-04`** | `F4-M1` | Ecosystem-Wide WCAG 2.2 AA & AT-SPI2 Gate (`PORT-F4I-08`) | `src/f4_bridge/ecosystem_wcag_gate.npk` | Automated `npktest-ui` audit enforcing SC 1.4.3/1.4.11 contrast, SC 2.5.8 `24px` targets, SC 2.4.11 focus & finite Tab rings | `WP-F4I-03` | `AT-F4I-05` |
| **`WP-F4I-05`** | `F4-M2` | Embedded `npktest-ui` Visual & `.npkreplay` Pane Inside `nitpick-ide` (`PORT-F4I-03`) | `src/f4_bridge/ide_visual_test_runner.npk` | Interactive YIQ/AA heatmap toggle, WCAG violation overlay, `QOI+LZ4` frame stepper & 1-click golden update in `nitpick-ide` | `WP-F4I-03` | `AT-F4I-06` |
| **`WP-F4I-06`** | `F4-M2` | MCP `ide.test.run_ui`, `nitpick.build.run_gated` & `nitpick.verify.z3` Closed Loop (`PORT-F4I-04`) | `src/f4_bridge/mcp_visual_proof_loop.npk` | Lets `SO_PEERCRED`-verified AI harnesses run headless visual/WCAG tests & inspect solver counterexamples safely | `WP-F4I-05` | `AT-F4I-07`, `AT-F4I-08` |
| **`WP-F4I-07`** | `F4-M2` | `npkc`/`npkrt` `failsafe` -> Yama DAP -> `IdeCodeEditorAnvil` Bridge (`PORT-F4I-05`) | `src/f4_bridge/dap_failsafe_bridge.npk` | Breakpoint on `failsafe` entry, `classify_dap_failsafe_exit` post-mortem hint, `PR_SET_PTRACER` called by the debuggee side, `npkterm` `runInTerminal`, and a function-level stop position (expression highlight once `npkc` emits line tables) | `WP-F4I-01` | `AT-F4I-09` |
| **`WP-F4I-08`** | `F4-M2` | Streaming `npkmake` + `npkprove-kernel` + `NIKOS` -> `nitpick-ide` Bridge (`PORT-F4I-06`) | `src/f4_bridge/proof_ledger_ide_bridge.npk` | Obligation progress, witness ghosts & `npkdocview` Sugiyama-BK Proof-DAG sync; the `LRAT`/`Alethe-NPK` kernel badge is deferred with `npkprove` | `WP-F4I-01` | `AT-F4I-10` |
| **`WP-F4I-09`** | `F4-M3` | `npkcee` (`ncc`) + `npkld` Compilation of `npkvk_drv.c` & `npkpw_drv.c` (`PORT-F4I-07`) | `src/f4_bridge/ncc_drv_builder_bridge.npk` | Builds both `D-149` `NPKDRV03` C11 helpers (`npkpw_drv.c` `< 750` LOC, `npkvk_drv.c` `< 1,400` LOC, `npkvk_video.c` `< 900` LOC) with a selectable C compiler: `npkcee` when it compiles them, the system compiler otherwise | `WP-F4I-01` | `AT-F4I-11` |
| **`WP-F4I-10`** | `F4-M3` | `npkshader` AOT Build Integration in `npkmake` & Live Shader Hot-Reload in `nitpick-ide` | `src/f4_bridge/shader_hot_reload.npk` | Editing `.npksl` inside `nitpick-ide` recompiles SPIR-V 1.6 + `@gui_fragment` SIMD CPU fallback and previews via `npktest-ui` | `WP-F4I-05` | `AT-F4I-12` |
| **`WP-F4I-11`** | `F4-M3` | `npktest-ui` Full-Workbench E2E Suite Driving `nitpick-ide` | `tests/f4/test_workbench_e2e.npk` | Automated headless test typing `.npk` code, fixing a counterexample, clicking `OSC 133` errors, debugging a trap & checking WCAG | `WP-F4I-05..08` | `AT-F4I-13` |
| **`WP-F4I-12`** | `F4-M3` | Paired-Event Stateful UI Fuzzing & Multi-Daemon `SIGKILL` Chaos Matrix (`PORT-F4I-09`) | `src/f4_bridge/chaos_shrink_matrix.npk` | `10,000` stateful `UiStateMachine` steps across `nitpick-ide` with random `npkvk_drv` + `npkpw_drv` + `nitpickd` kills (`next_shrunk_pair_count`) | `WP-F4I-11` | `AT-F4I-14`, `AT-F4I-15` |
| **`WP-F4I-13`** | `F4-M3` | End-to-End 2025–2026 Security Red-Team Corpus Across All 17 Repos | `tests/f4/test_security_corpus.npk` | Automated exploit harness testing container/codec/SVG/D-Bus/VT500/Markdown/MCP/Archive CVEs (`0` RCEs, `0` OOB, `0` escapes!) | `WP-F4I-06`, `WP-F4I-11` | `AT-F4I-08`, `AT-F4I-16` |
| **`WP-F4I-14`** | `F4-M4` | 17-Repository Memory, FD (`DMA-BUF`/`memfd`/`pidfd`/`inotify`) & `64 MiB` `/dev/shm` Leak Audit | `tests/f4/test_leak_audit.npk` | Verifies flat `/proc/self/fd` and RSS across `1,000` workspace open/close, video playback, PTY spawn, and GPU failover cycles | `WP-F4I-12` | `AT-F4I-15` |
| **`WP-F4I-15`** | `F4-M4` | `120 Hz` Full-Stack Latency & `< 35 MiB` Footprint Benchmark Gate | `tests/f4/bench_latency_footprint.npk` | Certifies `< 35 MiB` idle IDE RSS under the conditions `AT-IDE-06` states, `< 1.5 ms` keystroke paint, `< 2.0 ms` 1080p YIQ diff, and `npkterm` throughput as `AT-TRM-03` sets it (parser `>= 500 MiB/s` from memory, live PTY `>= 80%` of a read-and-discard loop) | `WP-F4I-11` | `AT-F4I-13` |
| **`WP-F4I-16`** | `F4-M4` | 22-Blueprint / 17-Repo NIKOS & `npkprove` Formal Soundness Gate | `scripts/verify_all_17_nikos.sh` | `SROA -> ikos-pp -> ikos-analyzer` (`0` errors, `0` warnings — `SAFE`) + `npkprove-kernel` discharge across all 17 repositories | `WP-F4I-01..15` | `AT-F4I-17` |
| **`WP-F4I-17`** | `F4-M4` | Reproducible Linux Desktop Packaging (`.tar.zst` via `npkcompress`, XDG `.desktop` & Icons via `npksvg`, `PORT-F4I-10`) | `src/f4_bridge/selfhost_release_bundle.npk` | Self-contained zero-Electron Linux release bundle (`nitpick-ide`, `npkterm-app`, `npkdocview-app`, `npktest-ui`, `nitpick-mcp-stdio`) | `WP-F4I-09`, `WP-F4I-16` | `AT-F4I-18` |
| **`WP-F4I-18`** | `F4-M4` | Master `run_all_17_repos_linux_capstone_ci.sh` Gate & Self-Hosting Signoff | `scripts/run_all_17_repos_linux_capstone_ci.sh` | Single-command container CI building & testing all `17` repositories (every gate in the ledger of `roadmap/STACK-MANIFEST.md`) with zero X11/Wayland/GPU hardware | `WP-F4I-17` | `AT-F4I-18` |

## 5. Verbatim Live-Verified Phase-0 Seed (`src/seed/npkf4_capstone_seed.npk`)

Compiled directly on **2026-12-27** with live `npkc --extra-picky=no-wildx` (`3f8b455` and `2ab8d2c`, static zero-libc Linux ELF `-O0` exit `0` == `-O2` exit `0`) and is NIKOS-clean (`opt -passes=sroa -> ikos-pp -opt=basic -> ikos-analyzer`: **`12` checks: `11` ok, `1` unreachable, `0` errors, `0` warnings**). This covers the calls the harness makes with fixed arguments, not every input, and NIKOS does not model Nitpick traps such as `IntOverflow`; discharge `npkc --obligations` for those.

```nitpick
// Phase-0 Executable Seed & NIKOS Formal Soundness Harness for Wave-F4 Capstone (npktest-ui + nitpick-ide across all 17 Linux repos).
mod:npkf4_capstone_seed;

pub fixed int64:DAP_TRAP_NONE       = 0i64; // not a failsafe exit code
pub fixed int64:DAP_TRAP_ARITHMETIC = 1i64; // IntOverflow(93), DivByZero(97), DivOverflow(98), ShiftRange(115)
pub fixed int64:DAP_TRAP_BOUNDS     = 2i64; // OutOfBounds(94)
pub fixed int64:DAP_TRAP_CONTRACT   = 3i64; // Unreachable(95), DecreasesViolated(108), LimitViolated(109), RequiresViolated(116), EnsuresViolated(117)
pub fixed int64:DAP_TRAP_MEMORY_DRV = 4i64; // HeapBadRequest(91), HeapOom(92), WildLeak(96), DriverLeak(103), StackExhausted(106), MachineFault(107), StaleHandle(110)
pub fixed int64:DAP_TRAP_OTHER      = 5i64; // wildcard arm(99): trapped, but the exit code does not say how

// 1. Deterministic `FakeAsync` Virtual-Clock Stepper (`0` sleep() calls; advances UI animations, terminal watchdogs & A/V sync lockstep!).
pub func:virtual_clock_advance_us = int64(int64:now_us, int64:delta_us) pure never fails {
    int64:cur = is (now_us < 0i64) : 0i64 : (is (now_us > 86400000000i64) : 86400000000i64 : now_us);
    int64:step = is (delta_us < 0i64) : 0i64 : (is (delta_us > 60000000i64) : 60000000i64 : delta_us);
    pass (cur + step);
};

// 2. Nitpick `failsafe` Exit Status -> `nitpick-ide` DAP Exception Category Classifier.
// The codes are the nitpick-libs PLAYBOOK section 3 convention, not a runtime guarantee: each program writes its own `failsafe`.
// Use this only as a post-mortem hint; a live debugger breaks in `failsafe` and reads the `Error` value itself.
pub func:classify_dap_failsafe_exit = int64(int32:exit_code) pure never fails {
    if ((exit_code == 93i32) || (exit_code == 97i32) || (exit_code == 98i32) || (exit_code == 115i32)) {
        pass 1i64;
    }
    if (exit_code == 94i32) {
        pass 2i64;
    }
    if ((exit_code == 95i32) || (exit_code == 108i32) || (exit_code == 109i32) || (exit_code == 116i32) || (exit_code == 117i32)) {
        pass 3i64;
    }
    if ((exit_code == 91i32) || (exit_code == 92i32) || (exit_code == 96i32) || (exit_code == 103i32) || (exit_code == 106i32) || (exit_code == 107i32) || (exit_code == 110i32)) {
        pass 4i64;
    }
    if (exit_code == 99i32) {
        pass 5i64;
    }
    pass 0i64;
};

// 3. Paired-Event UI Trace Shrinker Step (`proptest #671` 0-underflow safe; preserves MouseDown/MouseUp balance!).
pub func:next_shrunk_pair_count = int64(int64:current_pairs) pure never fails {
    if (current_pairs <= 1i64) { pass 0i64; }
    int64:clamped = is (current_pairs > 1048576i64) : 1048576i64 : current_pairs;
    pass (clamped / 2i64);
};

pub func:nikos_proof_harness = int32() never fails {
    // 1. Virtual clock advances 16,667 us (60 Hz frame) deterministically without wall-clock jitter
    if ((raw virtual_clock_advance_us(1000000i64, 16667i64)) != 1016667i64) { pass 1i32; }

    // 2. Exit 93 (IntOverflow) -> Arithmetic(1); 94 (OutOfBounds) -> Bounds(2); 103 (DriverLeak) -> Memory/Drv(4); 108 (DecreasesViolated) and 99 (wildcard) stay distinct
    if ((raw classify_dap_failsafe_exit(93i32)) != 1i64) { pass 2i32; }
    if ((raw classify_dap_failsafe_exit(94i32)) != 2i64) { pass 3i32; }
    if ((raw classify_dap_failsafe_exit(103i32)) != 4i64) { pass 4i32; }
    if ((raw classify_dap_failsafe_exit(108i32)) != 3i64) { pass 7i32; }
    if ((raw classify_dap_failsafe_exit(99i32)) != 5i64) { pass 8i32; }

    // 3. Shrinking 1 pair yields 0 cleanly (no `max_size - 1` unsigned wrap per proptest #671!)
    if ((raw next_shrunk_pair_count(1i64)) != 0i64) { pass 5i32; }
    if ((raw next_shrunk_pair_count(100i64)) != 50i64) { pass 6i32; }

    pass 0i32;
};

func:main = int32(cstring[]:argv) {
    if (argv.len < 0i64) { exit 2i32; }
    exit (raw nikos_proof_harness());
};

// Exit codes: nitpick-libs/PLAYBOOK.md section 3 (DriverLeak = 103 is this stack's own; the PLAYBOOK assigns none).
func:failsafe = int32(Error:e) {
    pick (e) {
        (OutOfBounds)       { exit 94i32; },
        (IntOverflow)       { exit 93i32; },
        (DivByZero)         { exit 97i32; },
        (DivOverflow)       { exit 98i32; },
        (ShiftRange)        { exit 115i32; },
        (LimitViolated)     { exit 109i32; },
        (DecreasesViolated) { exit 108i32; },
        (HeapOom)           { exit 92i32; },
        (HeapBadRequest)    { exit 91i32; },
        (StackExhausted)    { exit 106i32; },
        (MachineFault)      { exit 107i32; },
        (Unreachable)       { exit 95i32; },
        (WildLeak)          { exit 96i32; },
        (DriverLeak)        { exit 103i32; },
        (*)                 { exit 99i32; }
    }
    exit 9i32;
};
```

## 6. 18 Wave `F4` Capstone Acceptance Gates (`AT-F4I-01..18`)

A time or size threshold holds on the reference machine and under the conditions recorded in `roadmap/PERF-BASELINE.md`; CI on other hardware compares against its own recorded baseline with a `25%` allowance. A gate that needs a tool which does not exist yet prints `SKIPPED: <tool>` and is counted as skipped.

1. **`AT-F4I-01` (Acyclic 17-Repository `npkmake` `--extra-picky=no-wildx` Build)**: All `17` Linux repositories compile cleanly from Tier 0 to Tier 5 under `npkmake` (`run` rules) and `npkc --extra-picky=no-wildx` with `0` circular dependencies and `0` in-process C `.so` dependencies in any Nitpick host binary.
2. **`AT-F4I-02` (Full-Stack `FakeAsync` Clock Determinism)**: Stepping `npktest-ui` across `npkgui` springs, `npkterm` `DECSET 2026` watchdogs, and `npkaudio`/`npkvideo` lip-sync produces `100%` reproducible frame states across `100` consecutive runs with `0` `sleep()` calls.
3. **`AT-F4I-03` (Dual-Backend `npkrender-fb` <-> `lavapipe` `npkvulkan` Visual Parity)**: All standard `Anvil` widgets, `npksvg` icons, `npkterm` procedural glyphs, and `npkdocview` OpenType `MATH` equations pass `npktest-ui` YIQ + Vyšniauskas AA comparison across CPU and Vulkan backends.
4. **`AT-F4I-04` (`64 MiB` `/dev/shm` & Zero-Fontconfig Container Portability)**: The entire 17-repo visual golden suite passes identically across Alpine, Debian, Ubuntu, and Fedora containers with `/etc/fonts` unmounted, no system font directory, and `/dev/shm` capped at `64 MiB`. The suite runs with `FontSourcePolicy::BundledOnly`, so the result does not depend on which fonts a distribution installs.
5. **`AT-F4I-05` (Zero WCAG 2.2 Level AA or AT-SPI2 Violations Across All 17 Repos)**: `npktest-ui` certifies `0` contrast, SC 2.5.8 `24x24` target-size, SC 2.4.11 focus-occlusion, AT-SPI2 bitset, or `Tab`-ring violations across every shipped widget and `nitpick-ide` theme.
6. **`AT-F4I-06` (Live In-IDE `npktest-ui` Heatmap & `.npkreplay` Scrubbing)**: Failing a widget assertion inside `nitpick-ide` displays the 3-panel YIQ/AA diff heatmap and plays the `QOI+LZ4` `.npkreplay` recording at `60/120 Hz` inside the Visual Test Pane.
7. **`AT-F4I-07` (Closed-Loop MCP Agent Visual & Proof Verification)**: An external MCP client connected over `$XDG_RUNTIME_DIR` `AF_UNIX` (`SO_PEERCRED` verified) can propose a human-gated widget fix, run `nitpick.build.run_gated` (`action: "check"`), `ide.test.run_ui` (after the human confirmation) and, where the proof service exists, `nitpick.verify.z3`, and read back green visual and solver status without any HTTP/WebSocket listener.
8. **`AT-F4I-08` (Unified 2025–2026 Ecosystem CVE Red-Team Gate)**: Automated red-team suite verifies `100%` rejection of the attack inputs of the cataloged CVEs across `npkcompress`/`npkimg`, `npksvg` (`CVE-2026-92987`), `npkbus` (`CVE-2026-143951`), `npkaudio` (`CVE-2026-157456`/`37555`), `npkvideo` (`CVE-2026-97575`/`89882`/`96611`), `npkterm` (`CVE-2026-26982`/`GHSA-mhff-mv4q-fp63`), `npkdocview` (`RUSTSEC-2026-0433`/`CVE-2021-42574`), `npktest-ui` (`CVE-2026-114126`), and `nitpick-ide` (`CVE-2025-54135`/`54136`, `CVE-2026-44465`/`82217`/`11624`).
9. **`AT-F4I-09` (End-to-End `failsafe` Yama DAP Trap Catch)**: Running a target binary that hits any Nitpick `failsafe` trap inside `nitpick-ide` halts `gdb`/`lldb-dap` (via `PR_SET_PTRACER`) at `npk_trap`, shows the function-level stack and names the trap from the `Error` value (the exact `.npk` expression once `npkc` emits line tables); after an undebugged run, `classify_dap_failsafe_exit` gives the category as a hint from the PLAYBOOK exit code (`5`, other, for the wildcard `99`).
10. **`AT-F4I-10` (Live Proof Gutter-to-DAG Round-Trip)**: Editing a Nitpick function updates the `LiveProofGutter`, inline counterexample ghosts and the `npkdocview` Sugiyama-BK Proof-DAG when the proof run for that function ends, with no manual refresh, and within one frame of the result arriving. Run against the scripted proof service everywhere; live when `nitpickd` serves the proof methods. The `npkprove-kernel` certificate badge is skipped until `npkprove` exists.
11. **`AT-F4I-11` (Driver Helper Compilation, Self-Hosted When Possible)**: `npkvk_drv.c` and `npkpw_drv.c` build with the system C compiler and `ld.lld` and pass all `NPKDRV03` supervision tests; the same build with `npkcee` passes the same tests, or prints `SKIPPED: npkcee` while `npkcee` cannot compile them.
12. **`AT-F4I-12` (Live `npkshader` Hot-Reload & CPU Failover Parity)**: Modifying a `@gui_fragment` `.npksl` shader inside `nitpick-ide` hot-reloads both its SPIR-V 1.6 GPU pipeline and its `Q16.16` SIMD CPU failover kernel with verified perceptual parity in `npktest-ui`.
13. **`AT-F4I-13` (`npktest-ui` Full-Workbench Dogfood E2E & `< 35 MiB` Performance)**: `npktest-ui` drives a complete edit -> format -> prove -> build (`OSC 133`) -> debug -> docview session in `nitpick-ide` while idle RSS stays `< 35 MiB` under the conditions of `AT-IDE-06` and P99 UI frame time stays `<= 8.33 ms` (`120 Hz`).
14. **`AT-F4I-14` (Stateful UI Fuzzer Shrinking Convergence)**: Any injected UI assertion failure across the 4-pane workbench shrinks deterministically via `next_shrunk_pair_count` into a minimal standalone `.npk` regression test + `.npkreplay` bundle.
15. **`AT-F4I-15` (Triple-Daemon `SIGKILL` & `1,000`-Cycle Zero-Leak Stability)**: `1,000` cycles of workspace reloads, video/audio streams, PTY spawns, and simultaneous `SIGKILL`s of `npkvk_drv`, `npkpw_drv`, and `nitpickd` exhibit `0` crashes, `0` data loss, and `0` leaked `/proc/self/fd` descriptors.
16. **`AT-F4I-16` (Zero Unsolicited Network Egress Guarantee)**: Running the entire 17-repository suite (`nitpick-ide`, `npkdocview`, `npkterm`, `npktest-ui`) inside a `CLONE_NEWNET` loopback-only network namespace succeeds with `0` failed external connection attempts.
17. **`AT-F4I-17` (22-Blueprint NIKOS `SAFE` & `npkprove-kernel` Soundness Gate)**: `npkf4_capstone_seed.npk` (`12` checks) and all `23` Phase-0 seeds / contract ports pass `ikos-analyzer` (`0` errors, `0` warnings — `SAFE`).
18. **`AT-F4I-18` (Reproducible `.tar.zst` Release & 1-Command Linux Capstone CI)**: `run_all_17_repos_linux_capstone_ci.sh` builds the reproducible `.tar.zst` Linux desktop distribution (compressed by `npkcompress`!) and runs every acceptance gate in the ledger of `roadmap/STACK-MANIFEST.md` in a clean container, with `0` failures and a printed list of the gates skipped for a missing tool.
