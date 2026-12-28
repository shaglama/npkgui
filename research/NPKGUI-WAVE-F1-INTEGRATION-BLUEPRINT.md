Model: Neon
Date: 2026-12-27
Project: Nitpick GUI Wave `F1` (`npkbus` + `npksvg` + `npkshader`) 12-Repository Cross-Integration Blueprint
Wave-F1 Repositories Integrated: `npkbus` (`b0e6b5c`), `npksvg` (`2afffbb`), `npkshader` (`d73e5f1`)
Core 9-Repository GUI Stack Integrated: `npkcompress` (`e934f11`), `npkimg` (`91ed846`), `npktext-bidi` (`389a115`), `npktext-shape` (`c7bd6c3`), `npkvulkan` (`8c9b515`), `npkrender-gpu` (`3b3d9c0`), `npkrender-fb` (`c6fadab`), `npkrender-scene` (`c3dab1e`), `npkgui` (`80aed38`)
Mandate: `safety > correctness > performance > all else` (`100% --extra-picky=no-wildx`, 100% pure-Nitpick Wave `F1` additions, zero-reparse live portal->theme->SVG->shader pipeline, AT-SPI2 screen-reader & rootless `logind` KMS wiring, Z3/`npkprove` + NIKOS `SAFE`)

# Nitpick GUI Wave `F1` (`npkbus` + `npksvg` + `npkshader`) & 12-Repository Master Integration Blueprint

## 1. Executive Synthesis: The Complete 12-Repository Pure-Nitpick Desktop & Graphics Stack

With the creation of **`shaglama/npkbus`** (`b0e6b5c`), **`shaglama/npksvg`** (`2afffbb`), and **`shaglama/npkshader`** (`d73e5f1`), every single pure-Nitpick (`100% --extra-picky=no-wildx`, zero-C) library required for a complete, accessible, theme-reactive, hardware-accelerated Linux & embedded desktop application platform—and **`npkforge` (Anvil)**—now exists as a dedicated repository with frozen contracts!

Across all **12 live GitHub repositories** and **15 standalone master blueprints** in `RESEARCH`, the full stack totals **`412` granular Work Packages, `176` frozen Ports, and `358` machine-checkable Acceptance Gates**:

| Wave / Tier | GitHub Repository (skeleton commit) | Master Blueprint in `RESEARCH` | WPs | Ports | Gates | Primary Cross-Repo Role |
| :--- | :--- | :--- | :-: | :---: | :---: | :--- |
| **Core T1–T2** | `npkcompress` (`e934f11`), `npktext-bidi` (`389a115`), `npkimg` (`91ed846`), `npktext-shape` (`c7bd6c3`) | 4 Foundation Blueprints + `NPKGUI-FONTS-*` (`18` WPs) | `122` | `53` | `110` | Compression (`zlib`/`Brotli`/`Zstd`/`LZ4`/`gzip`), UAX #9/`HL4` BiDi, images/LUTs/atlases, OpenType shaping & `COLRv1`. |
| **Core T3–T4** | `npkvulkan` (`8c9b515`), `npkrender-gpu` (`3b3d9c0`), `npkrender-fb` (`c6fadab`), `npkrender-scene` (`c3dab1e`) | 4 Render Blueprints + `NPKRENDER-INTEGRATION-*` (`20` WPs) | `138` | `55` | `121` | Supervised `NPKDRV03` Vulkan 1.4 binding, the GPU renderer over it, zero-C DRM/KMS & SIMD tile framebuffer, the scene layer with unified `SceneIR` & `< 1`-frame hot failover. |
| **Core T5** | `npkgui` (`80aed38`, Phase 2 Toolkit) | `NPKGUI-MASTER-ARCHITECTURE-AND-FUTURE-ROADMAP.md` | `41` | `17` | `33` | Pure-wire Wayland/X11/KMS `epoll` host, `EntityArena`, `Q26.6` Flexbox/Grid, `1M`-line `CodeEditorAnvil`, `AccessTree`. |
| **Wave `F1-A`** | `shaglama/npkbus` (`b0e6b5c`) | `NPKBUS-MASTER-BLUEPRINT.md` | `29` | `13` | `23` | Pure-wire D-Bus v0.43 + `SCM_RIGHTS`: **AT-SPI2** screen readers, **XDG Desktop Portals** (`Settings`, `FileChooser`), **`logind`** rootless KMS! |
| **Wave `F1-B`** | `shaglama/npksvg` (`2afffbb`) | `NPKSVG-MASTER-BLUEPRINT.md` | `30` | `14` | `26` | Bomb-immune SVG 2 / `.svgz` compiler, stroke expander, **`O(1)` `currentColor`/`var(--*)` theme slots** -> Slug 2026 & `4xN` strips. |
| **Wave `F1-C`** | `shaglama/npkshader` (`d73e5f1`) | `NPKSHADER-MASTER-BLUEPRINT.md` | `34` | `15` | `27` | AOT `NpkSL`/WGSL compiler -> SPIR-V 1.6, `.npk` reflection structs and the `@gui_fragment` `Q16.16` `simd<int32,4>` CPU kernels (MSL and HLSL output deferred to Wave `F2`) |
| **Wave `F1-INT`** | *12-Repo Wave-F1 Integration* | **This Document** | `18` | `9` | `18` | End-to-end wiring (`F1-M1..M4`) of `npkbus`, `npksvg`, and `npkshader` into `npkgui`, `npkrender-scene`, `npkrender-gpu` and `npkrender-fb`. |
| **GRAND TOTAL** | **12 Live GitHub Repositories** | **15 Blueprints in `RESEARCH`** | **`412`** | **`176`** | **`358`** | **Complete verified pure-Nitpick v1.1 GUI, Vector, Shader & Desktop OS Stack** |

---

## 2. Four End-to-End Wave `F1` Cross-Repository Integration Loops

Where this code lives and how it attaches. Every path in this document that starts with `integration_f1/` is a directory of the `npkgui` repository, and the bridges in it are compiled into the `npkgui` library. The toolkit core never imports them. It calls the hook traits of `PORT-TK-15` (`DesktopServices`, `AccessSink`, `SeatDevices`, `IconSource`), and each bridge here is an implementation that the application installs with `app_install_hooks`:

| Hook (`PORT-TK-15`) | Implemented here by | Over |
| :--- | :--- | :--- |
| `DesktopServices` | `bridges/portal_theme_dialog_adapter.npk` (`WP-F1I-10`) | `npkbus::PortalClient` |
| `AccessSink` | `bridges/epoll_bus_a11y_adapter.npk` (`WP-F1I-09`) | `npkbus::Atspi2Bridge` |
| `SeatDevices` | `bridges/logind_kms_evdev_boot.npk` (`WP-F1I-12`) | `npkbus::LogindSession` |
| `IconSource` | `bridges/svg_asset_icon_widget.npk` (`WP-F1I-06`) | `npksvg` + `AssetLedger` |

So no toolkit work package waits for a wave-F1 work package, the toolkit's gates run with the null hooks (`AT-TK-29`), and every bridge can be tested against a recording toolkit. When a service is absent at run time (no session bus, no portal, no accessibility bus, no `logind`), the bridge reports `Unavailable` and the null behaviour applies: fixed theme defaults, the built-in file chooser, no accessibility export, devices opened directly.

### 2.1 Loop 1 — Live OS Appearance -> `npkgui` Theme -> `O(1)` `npksvg` + `COLRv1` + `npkshader` Recolor

1. The user toggles system dark/light mode or accent color in GNOME, KDE Plasma, or COSMIC.
2. **`npkbus::PortalClient` (`PORT-BUS-10`)** receives `org.freedesktop.portal.Settings::SettingChanged("org.freedesktop.appearance", "color-scheme" | "accent-color", val)` on the `epoll`-multiplexed session bus fd (`0` polling threads!).
3. The `DesktopServices` implementation reports the change, and **`npkgui::Application` (`PORT-TK-14`)** maps `portal_u32` via `map_portal_color_scheme` (`1 -> AnvilDark`, `2 -> AnvilLight`) and updates `ThemeTokens` (`PORT-TK-10`).
4. **Zero-Re-Parse Visual Cascade (`< 0.3 ms` total!)**:
   - All **`npksvg`** toolbar/file-tree icons (`CompiledSvgAsset` in `npkrender-scene::AssetLedger`) resolve their paint slots from the `ThemeSlotPalette` that `bind_svg_theme` fills and `emit_compiled_svg_to_scene` takes (`PORT-SVG-10`), by the rule `resolve_svg_paint_slot` (`f1_bridge_types.npk`) states, in `O(1)`, with no XML parsing and no stroke re-expansion. A slot's kind is `Literal` (`0`), `CurrentColor` (`1`), `ThemeVar` (`2`) or `None` (`3`, paints nothing). `npksvg`'s slots are general `var(--name)` slots: kind `2` indexes any theme variable through the slot's `var_index` (at most `64` interned names per asset, one shared table per pack), not only the accent, and an unbound variable takes the slot's fallback.
   - **`COLRv1`** glyphs whose layers use only the `0xFFFF` foreground entry are coverage masks tinted at draw time, so they recolour with no upload; a glyph that mixes the foreground with palette colours is rasterized once more under the new colour. Nothing is re-shaped or laid out again.
   - All **`npkshader` `@gui_fragment`** custom widgets receive the updated `ThemeUniforms` struct generated by `emit_npk_reflection.npk` (`PORT-SHD-09`)!

### 2.2 Loop 2 — Incremental `npkgui` `AccessTree` -> `npkbus` AT-SPI2 -> Orca Screen Reader & Assistive Actions

1. After each `Layout -> Prepaint -> Paint` tick where at least one widget changed focus, text selection, bounds, or checked state, `npkgui::diff_access_tree` (`PORT-TK-09`) produces a compact `AccessTreeUpdate`.
2. The update goes to the installed `AccessSink`. Its wave-F1 implementation, over **`npkbus::Atspi2Bridge` (`PORT-BUS-09`)**, translates new/removed nodes into `org.a11y.atspi.Cache::AddAccessible` / `RemoveAccessible` and changed states/caret offsets into `org.a11y.atspi.Event.Object` (`StateChanged`, `TextCaretMoved`, `BoundsChanged`) signals over the private `$XDG_RUNTIME_DIR` accessibility bus.
3. Conversely, when Orca or a switch-access tool invokes `org.a11y.atspi.Action::DoAction(0)` or `Component::GrabFocus()`, `npkbus` enqueues `DesktopBusEvent::A11yActionInvoked(node_id, action)` directly into `npkgui`'s `EventReactor`!

### 2.3 Loop 3 — Rootless Bare-Metal Fullscreen KMS Console (`npkbus` `logind` -> `npkrender-fb` + `npkgui`)

1. On a Wayland-free / X11-free Linux workstation or embedded appliance, `npkgui`'s `kms_evdev_host.npk` (`PORT-TK-03`) asks its `SeatDevices` hook for its devices; the wave-F1 implementation calls **`npkbus::LogindSession` (`PORT-BUS-11`)**: `TakeControl(false)` -> `TakeDevice(226, N)` (`/dev/dri/cardN`) and `TakeDevice(13, M)` (`/dev/input/event*`). Take each major and minor from the node's `st_rdev`: `/dev/input/eventN` is minor `64 + N` for `N < 32` and dynamic above that, and the display card is not always `card0`.
2. `npkbus` receives the privileged kernel descriptors via `SCM_RIGHTS` and hands the DRM fd directly to **`npkrender-fb::DrmKmsTarget` (`PORT-FB-10`)** through the pre-opened-fd constructor `fb_open_drm_kms_from_fd` of `linux_drm_atomic_flip.npk` (`WP-FB-15`).
3. `TakeControl` puts the VT keyboard in `K_OFF`, so the kernel no longer acts on `Ctrl+Alt+F2`: `kms_evdev_host` recognises the chord and calls `org.freedesktop.login1.Seat.SwitchTo(2)` (`logind_switch_to`, `PORT-BUS-11`). `systemd-logind` then sends `PauseDevice(226, N, "pause")`. `npkbus` is host-driven: it calls no renderer and reads no clock. The host registers the descriptors `hub_descriptors` returns in its `epoll` loop, passes `now_ns` into every call, wakes no later than `hub_next_deadline_ns`, and polls events with `hub_poll_events`. On `VtDevicePaused` the host calls `npkrender-fb`'s `fb_drm_pause`, which stops commits and forgets a pending flip, and then itself calls `logind_ack_pause_device`, which sends `PauseDeviceComplete(226, N)`; the acknowledgement is never sent before scanout has stopped. On `VtDeviceResumed` the host calls `fb_drm_resume` and closes the duplicate DRM descriptor that came with `ResumeDevice`; the next present is a first commit again.

### 2.4 Loop 4 — AOT Dual-Compiled Custom Shaders (`npkshader` -> `npkrender-gpu` SPIR-V 1.6 + `npkrender-fb` CPU SIMD Failover)

1. At build time (`npkmake` / `scripts/build_all.sh`), **`npkshaderc` (`PORT-SHD-13`)** compiles custom `.npksl` `@gui_fragment` shaders (such as `npkforge`'s live proof-obligation heatmap, OKLCH color picker, and frame-time sparkline) into:
   - Validated **SPIR-V 1.6** words (`PORT-SHD-06` -> registered with `renderer_custom_shader_create`, which `npkrender-scene` turns into a custom pipeline of `npkrender-gpu`, `PORT-GPU-06`; `npkvulkan` validates the module and keeps it in its `PipelineRegistry`),
   - **`*_refl.npk`** typed Nitpick uniform structs (`PORT-SHD-09` -> imported directly by `npkgui` widgets with compile-time byte-offset guarantees!), and
   - **`*_cpu_fb.npk`** deterministic `Q16.16` `simd<int32, 4>` tile functions (`PORT-SHD-10` -> compiled into the application and listed in the `custom_shader_widget_mux.npk` kernel table; the mux fills the shader's fallback page with the kernel).
2. During live execution, `route_custom_shader_backend` (`npkf1_integration_seed.npk`) draws through the SPIR-V 1.6 pipeline on `npkrender-gpu` (`1`) and, when the GPU renderer is lost (`npkvk_drv` crashed or timed out) or the pipeline is not ready, through the fallback page on `npkrender-fb` (`2`). The command carries both (`CustomShader`, `npkrender-scene` section 3.1 item 11), so the frame in which the switch happens still shows the widget: with the page's last contents in that frame, and exactly from the next.
3. Meanwhile, **`npkrender-gpu`'s built-in shaders** (`PORT-GPU-05`: Slug 2026 curve decoder, SDF rounded quad, Levien `erf7` shadow, dual-Kawase blur) migrate from hand-assembled `SpirvBuilder` calls to clean, maintainable `.npksl` sources compiled AOT by `npkshader`!

---

## 3. Staged Wave-F1 Cutover Milestones (`F1-M1..M4`) & Frozen Integration Ports (`PORT-F1I-01..09`)

- **Milestone `F1-M1` (`npkshader` AOT Pipeline & Built-In Shader Self-Hosting)**: `npkshaderc` compiles `npkrender-gpu`'s built-in UI shaders + `npkshader::stdlib_ui_sdf` into SPIR-V 1.6 + `*_refl.npk`, and the `@gui_fragment` shaders of `stdlib_ui_sdf` also into `*_cpu_fb.npk` SIMD kernels that pass `Lavapipe <-> Framebuffer` `PSNR >= 46 dB` parity (`AT-F1I-04..07`).
- **Milestone `F1-M2` (`npksvg` Vector Icon & Diagram Cutover)**: `npksvg` wires `npkcompress` (`.svgz`), `npktext-shape` (`<text>`), and `npkimg` (inline base64 PNG/WebP) into `npkrender-scene::AssetLedger`, replacing placeholder toolbar bitmaps in `npkforge` (Anvil) with `NPKSVGB1` pre-compiled theme-reactive vector icon packs (`AT-F1I-08..11`).
- **Milestone `F1-M3` (`npkbus` Desktop Portals & AT-SPI2 Screen-Reader Cutover)**: `npkbus::DesktopBusHub` attaches to `npkgui::EventReactor` (`epoll`), enabling live XDG `Settings` dark/light mode sync, native XDG `FileChooser` open/save dialogs in `npkforge`, and live Orca `AT-SPI2` screen-reader navigation (`AT-F1I-12..15`).
- **Milestone `F1-M4` (Rootless `logind` KMS & Full 12-Repo Chaos Failover Signoff)**: Rootless `logind` `TakeDevice` -> `npkrender-fb` KMS console execution + 12-repo `npkforge` chaos test (`SIGSEGV` kill of `npkvk_drv` while rendering SVG icons, custom `@gui_fragment` color picker, and active AT-SPI2 tree -> `< 1`-frame zero-loss failover!) (`AT-F1I-16..18`).

| Integration Port | Producer -> Consumer Boundary | Exact Contract & Verification Invariant |
| :--- | :--- | :--- |
| **`PORT-F1I-01`** | `npkshader::PORT-SHD-06,09` -> `npkrender-gpu::PORT-GPU-05,06` (validated by `npkvulkan::PORT-VK-05`) | AOT `.npksl` self-hosting of `npkrender-gpu`'s built-in shaders + `*_refl.npk` offset lockstep. The bundle's block layout is `scalar` or `std`. `scalar` is `npkshader`'s default and needs the device feature `scalarBlockLayout`; `std` (`--layout=std`: `std140` uniform blocks, `std430` storage and push-constant blocks) is valid on every Vulkan 1.3 device. The bundle header records the layout, and `npkvulkan` refuses a `scalar` bundle on a device without the feature. |
| **`PORT-F1I-02`** | `npkshader::PORT-SHD-09,10` -> `npkrender-scene` & `npkrender-fb` | A `CustomGuiShaderId` names a `VkPipelineId` for the GPU path, drawn through `ExternalSurface`, and a generated `*_cpu_fb.npk` tile kernel for the CPU path. The CPU path is not a registration with `npkrender-fb`, which has no hook for it. The generated kernel is ordinary Nitpick source compiled into the application; the toolkit (`custom_shader_widget_mux`) owns a page of `Bgra8Premul` pixels for the widget, calls `eval_<name>_tile_q16` to fill it, and submits the page to the renderer with an `AtlasBlit`. This is what carries a custom widget across GPU->FB failover. |
| **`PORT-F1I-03`** | `npkcompress::PORT-CMP-06` -> `npksvg::PORT-SVG-03` | Streaming `.svgz` gzip decompression with `16 MiB` & `100:1` ratio bomb abort. |
| **`PORT-F1I-04`** | `npktext-shape::PORT-SHAPE-08,13` + `npkimg::PORT-IMG-07,09,10` -> `npksvg::PORT-SVG-11` (`SvgExternalHooks`; `npksvg` does not import `npktext-shape`) | Zero-I/O SVG `<text>` outline shaping & shared-budget base64 raster `<image>` decoding. |
| **`PORT-F1I-05`** | `npksvg::PORT-SVG-10` -> `npkrender-scene::PORT-RGUI-05` & `npkgui::Icon` | `CompiledSvgAsset` (`NPKSVGB1`) caching in `AssetLedger` + `O(1)` `ThemeSlotPalette` dark/light recoloring. |
| **`PORT-F1I-06`** | `npkbus::PORT-BUS-12` <-> `npkgui::PORT-TK-02` (`EventReactor`) | `npkbus` is host-driven and reads no clock; the hub starts no task and owns no `epoll` instance. The host registers the descriptors and wanted events that `hub_descriptors` returns (session, optional system, and the accessibility bus while it is open) in `npkgui`'s single `epoll` loop, reads them again after an `A11yActivated`, `A11yDeactivated` or `BusDisconnected` event, passes `now_ns` into every call (`hub_dispatch_ready(descriptor, readable, writable, now_ns)`), wakes no later than `hub_next_deadline_ns`, and takes events from the non-blocking `hub_poll_events`. `npkbus` calls no renderer: on `VtDevicePaused` the host calls `npkrender-fb`'s `fb_drm_pause` and then itself calls `logind_ack_pause_device`; on `VtDeviceResumed` it calls `fb_drm_resume`. |
| **`PORT-F1I-07`** | `npkgui::PORT-TK-09` (`AccessTreeUpdate`) <-> `npkbus::PORT-BUS-09` (`Atspi2Bridge`) | Bi-directional `AccessTreeUpdate -> AT-SPI2 Cache/Event.Object` and `AT-SPI2 Action/Component -> PlatformEvent` bridge. |
| **`PORT-F1I-08`** | `npkbus::PORT-BUS-10` (`PortalClient`) <-> `npkgui::PORT-TK-10,14` | Live `org.freedesktop.appearance` -> `ThemeTokens` sync + non-blocking `FileChooser` `OpenFile`/`SaveFile` futures. |
| **`PORT-F1I-09`** | `npkbus::PORT-BUS-11` (`LogindSession`) -> `npkrender-fb::PORT-FB-10` & `npkgui` | Rootless `SCM_RIGHTS` DRM (`226`) & `evdev` (`13`) fd handoff + synchronous `PauseDeviceComplete` VT-switch coordination. |

---

## 4. Parallel Zero-Collision Wave-F1 Integration Work Packages (`18` WPs Across 4 Tracks)

The `Depends On` column lists integration WPs only: a WP also needs the WPs that provide the ports it uses (section 3) in the other repositories.

| WP ID | Track | Exclusive Writable File Path(s) | Exact Integration Deliverable & Invariants | Depends On | Gate(s) |
| :--- | :---: | :--- | :--- | :--- | :--- |
| **`WP-F1I-01`** | **Phase 0** | `integration_f1/workspace_f1.toml`, `scripts/build_f1_stack.sh` | Reproducible 12-repository DAG builder (`npkshaderc` & `npksvgc` host tools built first -> AOT compile `.npksl` & `.svg` -> compile full `npkgui` stack under `--extra-picky=no-wildx`). The script supplies the 12-repository order to `scripts/build.sh` (Phase-1 `WP-00`), which holds the only copy of the compile and link steps; it does not repeat them. | — | `AT-F1I-01`, `AT-F1I-02` |
| **`WP-F1I-02`** | **Phase 0** | `integration_f1/contracts/f1_bridge_types.npk` | `CustomGuiShaderDesc`, `CompiledIconPackRef`, `PortalDialogFuture`, `map_portal_color_scheme`, `resolve_svg_paint_slot`, `route_custom_shader_backend`. | `WP-F1I-01` | `AT-F1I-03` |
| **`WP-F1I-03`** | **Track A** *(Shader Wiring)* | `integration_f1/shaders/builtin_ui.npksl`, `scripts/gen_builtin_shaders.sh` | Ports `npkrender-gpu`'s built-in UI shaders (`WP-GPU-06..09`: quads and SDF rounded rectangles, Levien `erf7` shadow and dual-Kawase blur, text, Slug 2026 curves) to `NpkSL`, one module at a time, compiled AOT via `npkshaderc` with generated `*_refl.npk` offset checks. Each generated `*_spv.npk` replaces the hand-assembled module in `npkrender-gpu` only when it passes that repository's `AT-GPU-03`, `AT-GPU-04` and golden gates. | `WP-F1I-01` | `AT-F1I-04`, `AT-F1I-05` |
| **`WP-F1I-04`** | **Track A** *(Shader Wiring)* | `integration_f1/bridges/custom_shader_widget_mux.npk` | Draws each `CustomGuiShaderId` with a `CustomShader` scene command (`npkrender-scene` section 3.1 item 11, `WP-RGUI-37`): registers the bundle with `renderer_custom_shader_create`, owns the shader's `Bgra8Premul` fallback page, and fills it with the `npkshader`-generated `Q16.16` `simd<int32,4>` tile kernel when the shader is created and in every frame for which `renderer_custom_shader_ready` is false. The mux makes no Vulkan call and holds no pipeline. | `WP-F1I-02` | `AT-F1I-06`, `AT-F1I-07` |
| **`WP-F1I-05`** | **Track A** *(Shader Wiring)* | `integration_f1/tests/test_custom_shader_failover.npk` | Renders `npkgui` OKLCH color-picker & live sparkline widgets -> kills `npkvk_drv` mid-drag -> proves `< 1`-frame seamless switch to `*_cpu_fb.npk` SIMD kernel with `PSNR >= 46 dB`! | `WP-F1I-03`, `WP-F1I-04` | `AT-F1I-06`, `AT-F1I-07` |
| **`WP-F1I-06`** | **Track B** *(SVG Wiring)* | `integration_f1/bridges/svg_asset_icon_widget.npk` | Wires `npksvg` (`PORT-SVG-10,11` with `npkcompress`, `npktext-shape`, `npkimg`) into `npkrender-scene::AssetLedger` and `npkgui::Icon` / `SvgDiagram` widgets, replaying `SvgSceneSink` records into `SceneBuilder` (including `hit_test_svg` pointer hover!). | `WP-F1I-02` | `AT-F1I-08`, `AT-F1I-09` |
| **`WP-F1I-07`** | **Track B** *(SVG Wiring)* | `integration_f1/assets/build_anvil_icons.sh` | Compiles `npkforge` (Anvil) vector icon pack (file types, git graph, proof-check badges, debugger controls) via `npksvgc` into `XXH64`-verified `.rodata` `NPKSVGB1` bundle. | `WP-F1I-06` | `AT-F1I-10` |
| **`WP-F1I-08`** | **Track B** *(SVG Wiring)* | `integration_f1/tests/test_svg_zoom_theme_hit.npk` | Verifies `0`-parse dark/light theme swap across all Anvil icons, crisp `1.25x..4.0x` fractional HiDPI rendering on both `Vulkan` (Slug) and `FB` (sparse strips), and sub-pixel SVG diagram hit-testing. | `WP-F1I-07` | `AT-F1I-09..11` |
| **`WP-F1I-09`** | **Track C** *(D-Bus Desktop)* | `integration_f1/bridges/epoll_bus_a11y_adapter.npk` | Registers `npkbus::DesktopBusHub` fds into `npkgui::EventReactor` and wires `npkgui::AccessTreeUpdate` <-> `npkbus::Atspi2Bridge` (`Cache.GetItems`, `Event.Object`, `Action.DoAction`, `Text` caret bounds). This work package owns the conversion from the toolkit's `AccessTreeUpdate` to `npkbus`'s `AtspiTreeUpdate` (`AtspiNodeDesc` nodes), with the `AccessRole` to `AtspiRole` mapping, as a pure function that a test can call without a bus. Bounds are window-relative, in the surface's logical pixels. Editor text is paged: a text node holds at most `256 KiB` (`BusLimits.max_text_bytes`), given as a window of lines around the caret with its line start offsets, the caret rectangle and one rectangle per line, and a moved window is reported as a `TextChanged` `delete` and `insert`. While `npkbus` reports `A11yDeactivated` the tree is neither built nor diffed; on `A11yActivated` the bridge answers with a full `AtspiTreeUpdate`. | `WP-F1I-02` | `AT-F1I-12`, `AT-F1I-13` |
| **`WP-F1I-10`** | **Track C** *(D-Bus Desktop)* | `integration_f1/bridges/portal_theme_dialog_adapter.npk` | Wires `npkbus::PortalClient` (`Settings` `color-scheme`/`accent-color`/`contrast`/`reduced-motion` -> `npkgui::ThemeTokens` & spring-animation toggle; `FileChooser` -> `npkforge` Open/Save `.npk` file actions; `Inhibit` unsaved-buffer guard). | `WP-F1I-09` | `AT-F1I-14`, `AT-F1I-15` |
| **`WP-F1I-11`** | **Track C** *(D-Bus Desktop)* | `integration_f1/tests/test_portal_a11y_e2e.npk` | Headless `mock_dbus_broker` E2E test: fires `SettingChanged(color-scheme=2)` -> verifies instant IDE + SVG + `COLRv1` light-theme flip; invokes Orca `DoAction` on "Run NIKOS Proof" button -> verifies command execution; tests `FileChooser` `OpenFile` round-trip! | `WP-F1I-10` | `AT-F1I-12..15` |
| **`WP-F1I-12`** | **Track D** *(Rootless KMS & Chaos)* | `integration_f1/bridges/logind_kms_evdev_boot.npk` | Wires `npkbus::LogindSession` (`TakeControl` + `TakeDevice` DRM `226` & `evdev` `13` + `PauseDeviceComplete`) into `npkgui::kms_evdev_host` and `npkrender-fb::DrmKmsTarget`. | `WP-F1I-02` | `AT-F1I-16` |
| **`WP-F1I-13`** | **Track D** *(Rootless KMS & Chaos)* | `integration_f1/tests/test_logind_vt_switch_e2e.npk` | Simulates rootless `logind` `TakeDevice` (`memfd`/mock DRM fd via `SCM_RIGHTS`), active KMS rendering, `PauseDevice("pause")` VT switch away, synchronous `PauseDeviceComplete`, and `ResumeDevice` repaint with the fresh `evdev` fds it carries! | `WP-F1I-12` | `AT-F1I-16` |
| **`WP-F1I-14`** | **Track D** *(Rootless KMS & Chaos)* | `integration_f1/tests/test_f1_anvil_chaos.npk` | Ultimate 12-repository `npkforge` dogfood & chaos suite: exercises `CodeEditorAnvil` (`HL4` BiDi + `npktext-shape`), `npksvg` icons, `npkshader` `@gui_fragment` widgets, `npkbus` AT-SPI2 + Portals, and mid-frame `npkvk_drv` `SIGSEGV` -> `npkrender-fb` failover (`0` leaks, `0` lost keystrokes!). | `WP-F1I-05`, `WP-F1I-08`, `WP-F1I-11`, `WP-F1I-13` | `AT-F1I-17`, `AT-F1I-18` |
| **`WP-F1I-15`** | **Final Signoff** | `scripts/verify_f1_nikos.sh` | Batch formal verification sweep running `SROA -> ikos-pp -> ikos-analyzer` across all 12 repositories' contract/validator proof harnesses **including** `npkshader`-generated Nitpick modules (`0` errors, `0` warnings). It calls each repository's own `scripts/verify_seed.sh --require-nikos` and adds only the generated modules. | `WP-F1I-01..14` | `AT-F1I-02` |
| **`WP-F1I-16`** | **Final Signoff** | `scripts/run_f1_m1_to_m4_ci.sh` | Single-command turnkey 12-repository CI pipeline running every gate of the 12 repositories headlessly (`lavapipe` + `mock_dbus_broker` + NIKOS). | `WP-F1I-14`, `WP-F1I-15` | `AT-F1I-01..18` |
| **`WP-F1I-17`** | **Final Signoff** | `roadmap/WAVE-F1-LEDGER.md` | Master 12-repository SHA and signoff table (counts taken from `roadmap/STACK-MANIFEST.md`), PSNR ledger, and Wave `F2` (`npkmetal`, `npkd3d12`, Win32/macOS hosts) readiness checklist. | `WP-F1I-16` | `AT-F1I-01..18` |
| **`WP-F1I-18`** | **Final Signoff** | `README-WAVE-F1.md` | Operational & developer guide for the complete 12-repository pure-Nitpick v1.1 GUI & desktop stack. | `WP-F1I-17` | `AT-F1I-18` |

---

## 5. 18 Wave-F1 Cross-Repository Acceptance Gates (`AT-F1I-01..18`)

How the gates run. Desktop services are scripted: `mock_dbus_broker` plays the portal, the accessibility bus and `logind`, so every gate here runs in a container with no desktop. The same flows against a live GNOME or KDE session, Orca and a real VT are manual release checks recorded in `roadmap/WAVE-F1-LEDGER.md`. A time threshold holds on the reference machine of `roadmap/PERF-BASELINE.md`; CI on other hardware compares against its own recorded baseline with a `25%` allowance.

1. **`AT-F1I-01` (12-Repository Single-DAG `--extra-picky=no-wildx` Build)**: All 12 repositories (`npkcompress` through `npkshader`) compile cleanly in one deterministic build graph with `0` warnings and `0` circular imports.
2. **`AT-F1I-02` (12-Repository + Generated-Code NIKOS `SAFE` Sweep)**: Every Phase-0/contract harness across all 12 repositories plus `npkshader`-emitted `.npk` modules passes NIKOS with `0` errors and `0` warnings (`SAFE`).
3. **`AT-F1I-03` (Zero-Guesswork AOT Tool Bootstrap)**: `npkshaderc` and `npksvgc` build as static zero-libc Nitpick binaries and produce bit-identical `.npkshd` and `.npksvgb` artifacts at `-O0` and `-O2`.
4. **`AT-F1I-04` (`npkrender-gpu` Built-In Shaders Self-Hosted in `NpkSL`)**: Every built-in `npkrender-gpu` shader module compiles from `builtin_ui.npksl` via `npkshaderc`, and `npkrender-gpu`'s golden scenes rendered with the generated modules on `lavapipe` equal the frames of the hand-assembled modules bit for bit.
5. **`AT-F1I-05` (Compile-Time Host<->Shader ABI Lockstep)**: Any byte-offset edit to a uniform/instance struct in `.npksl` fails `npkc` compilation immediately via `*_refl.npk` type/offset mismatch.
6. **`AT-F1I-06` (`@gui_fragment` Dual-Backend Parity)**: Custom `@gui_fragment` widgets render within `PSNR >= 46.0 dB` across `npkrender-gpu` (SPIR-V 1.6 on `lavapipe`) and `npkrender-fb` (`Q16.16` `simd<int32, 4>`).
7. **`AT-F1I-07` (Custom-Shader Sub-Frame Failover)**: Killing `npkvk_drv` mid-interaction on a custom `@gui_fragment` color picker leaves the widget on screen in the frame of the fault (its fallback page, never a blank rectangle) and draws it from the `*_cpu_fb.npk` SIMD kernel with current parameters from the next frame on.
8. **`AT-F1I-08` (Bomb-Immune Multi-Repo SVG Ingestion)**: Malformed `.svgz`, `<text>`, and nested `data:image/*` inputs are quarantined cleanly across `npkcompress`, `npksvg`, `npktext-shape`, and `npkimg` under the single global `SvgBudget`.
9. **`AT-F1I-09` (Crisp Fractional-HiDPI Vector Icons on Both Backends)**: All Anvil IDE icons render seam-free and blur-free at `1.0x`, `1.25x`, `1.5x`, and `2.0x` (`scale_120 = 120..240`) on both Slug 2026 GPU and `4xN` CPU sparse strips.
10. **`AT-F1I-10` (Bounded `.rodata` Icon Pack Startup)**: `npkforge` opens its compiled `NPKSVGB1` icon bundle with `open_svg_pack` (`PORT-SVG-12`), which checks the header, the section table and the directory and nothing else when `verify_checksum` is false; with it set, the `XXH64` of the words after the header is verified as well. The cost of opening is that bounded read, not zero. Each asset is validated when `pack_get` first fetches it, in time linear in that asset. Start-up parses no XML and makes `0` XML parsing allocations.
11. **`AT-F1I-11` (`< 0.3 ms` Full-Stack Theme Cascade)**: Switching theme tokens updates all `npkgui` panels, `npksvg` `currentColor`/`var(--*)` icons and `npkshader` uniforms with `0` SVG re-parses, `0` stroke re-expansions, `0` re-shaped paragraphs and `0` layout passes; the CPU time from the `SettingChanged` signal to a rebuilt scene is `< 0.3 ms` for the `anvil_shell_demo` window (rasterizing the repainted frame is not part of this figure).
12. **`AT-F1I-12` (Single-`epoll` Non-Blocking D-Bus Multiplexing)**: `npkbus` session, system, and accessibility fds integrate into `npkgui::EventReactor` with `0` background threads and `0` UI-frame stalls.
13. **`AT-F1I-13` (End-to-End Orca `AT-SPI2` Screen-Reader Navigation & Action Execution)**: Mock/live AT-SPI2 client reads `CodeEditorAnvil` lines/caret bounds, navigates `VirtualTree`, and triggers `Button` actions via `DoAction`.
14. **`AT-F1I-14` (Live XDG `Settings` Appearance & Reduced-Motion Sync)**: `SettingChanged` signals for `color-scheme`, `accent-color`, `contrast`, and `reduced-motion` update `npkgui` live (`reduced-motion == 1` snaps spring animations immediately).
15. **`AT-F1I-15` (Zero-Race Native XDG `FileChooser` Open/Save)**: `OpenFile` and `SaveFile` portal flows complete under a mock portal that answers before the `Request` object path is subscribed to (the known race: the handle token and match rule are set up before the call is sent) and under one that never answers (cancelled by the user, no hang). With no portal on the bus the built-in file chooser opens instead.
16. **`AT-F1I-16` (Rootless `logind` KMS Console & Clean VT Switch)**: Against the scripted `logind`, `kms_evdev_host` acquires DRM/evdev fds via `TakeDevice` without root, answers `PauseDevice("pause")` with `PauseDeviceComplete` before touching the device again, stops page flips while paused, and repaints fully on `ResumeDevice` with the new descriptors. On a real VT (manual check, or a VM job with `vkms`) a switch away and back leaves no kernel warning and no stuck CRTC.
17. **`AT-F1I-17` (12-Repo `npkforge` Chaos Survival)**: Random `npkvk_drv` `SIGSEGV` + peer D-Bus disconnect + hostile clipboard `INCR` stream during active `CodeEditorAnvil` typing produces `0` crashes, `0` lost keystrokes, and `0` leaked fds.
18. **`AT-F1I-18` (120 Hz Full-Stack Performance Budget)**: Full 12-repository `npkforge` workbench maintains `< 1.5 ms` p99 typing latency and `< 0.5 ms` CPU scene+a11y+bus tick overhead at `-O2`.

---

## 6. Live-Verified Phase-0 Wave-F1 Integration Seed (`npkc --extra-picky=no-wildx` + NIKOS `SAFE`)

Compiled and formally verified live on **2026-12-27**:
- **`npkc --extra-picky=no-wildx`** (`3f8b455` and `2ab8d2c`) -> static zero-libc `-O0` and `-O2` ELFs both exited with **`0`**.
- **NIKOS (`opt SROA` -> `ikos-pp -opt=basic` -> `ikos-analyzer -d=var-pack-dbm-congruence -a=boa -a=dbz -a=nullity -a=prover`)** -> `13` checks: `13` ok, `0` unreachable, `0` errors, `0` warnings. This covers the calls the harness makes with fixed arguments, not every input, and NIKOS does not model Nitpick traps such as `IntOverflow`; discharge `npkc --obligations` for those.

```nitpick
// Phase-0 Executable Seed & NIKOS Formal Soundness Harness for Wave-F1 Integration (npkbus + npksvg + npkshader -> npkgui).
mod:npkf1_integration_seed;

pub fixed uint32:THEME_ANVIL_DARK   = 1u32;
pub fixed uint32:THEME_ANVIL_LIGHT  = 2u32;

// npksvg's `SvgPaintSlot.kind` numbers.
pub fixed uint8:SVG_PAINT_LITERAL       = 0u8;
pub fixed uint8:SVG_PAINT_CURRENT_COLOR = 1u8;
pub fixed uint8:SVG_PAINT_THEME_VAR     = 2u8; // any `var(--name)`: the slot's `var_index` picks the variable
pub fixed uint8:SVG_PAINT_NONE          = 3u8; // paints nothing

pub fixed int64:EXEC_VK_SPIRV_1_6   = 1i64;
pub fixed int64:EXEC_FB_CPU_SIMD    = 2i64;
pub fixed int64:EXEC_REJECT_NO_GPU  = 0i64;

// 1. Maps XDG Desktop Portal `org.freedesktop.appearance` `color-scheme` (`1=dark, 2=light, 0/other=no-pref`) to `npkgui` ThemeId.
pub func:map_portal_color_scheme = uint32(uint32:portal_u32, uint32:default_theme) pure never fails {
    if (portal_u32 == 1u32) { pass 1u32; }
    if (portal_u32 == 2u32) { pass 2u32; }
    pass default_theme;
};

// 2. `O(1)` Runtime Recoloring of Pre-Compiled `npksvg` Vector Assets (`currentColor` & `var(--name)`) Without Re-Parsing XML.
// `theme_var_bgra` is the colour the `ThemeSlotPalette` holds for the slot's `var_index`, for any custom property name and not
// only the accent; when the host left that variable unbound the caller passes the colour of the slot's fallback instead.
// Kind `3` (`None`) paints nothing, which in premultiplied BGRA is `0`.
pub func:resolve_svg_paint_slot = uint32(uint8:slot_kind, uint32:literal_bgra, uint32:theme_fg_bgra, uint32:theme_var_bgra) pure never fails {
    if (slot_kind == 1u8) { pass theme_fg_bgra; }
    if (slot_kind == 2u8) { pass theme_var_bgra; }
    if (slot_kind == 3u8) { pass 0u32; }
    pass literal_bgra;
};

// 3. Routes an `npkshader` custom shader: the GPU pipeline (`1`) when the GPU backend is active and the pipeline is ready,
//    otherwise the fallback page filled by the generated CPU kernel (`2`), otherwise nothing (`0`).
pub func:route_custom_shader_backend = int64(int64:active_render_backend, bool:pipeline_ready, bool:has_cpu_simd_kernel) pure never fails {
    if ((active_render_backend == 1i64) && pipeline_ready) {
        pass 1i64;
    }
    if (((active_render_backend == 1i64) || (active_render_backend == 2i64)) && has_cpu_simd_kernel) {
        pass 2i64;
    }
    pass 0i64;
};

pub func:nikos_proof_harness = int32() never fails {
    // 1. XDG Portal `color-scheme`: 1 -> Dark, 2 -> Light, unknown 99 -> fallback Dark (1)
    if ((raw map_portal_color_scheme(1u32, 2u32)) != 1u32) { pass 1i32; }
    if ((raw map_portal_color_scheme(2u32, 1u32)) != 2u32) { pass 2i32; }
    if ((raw map_portal_color_scheme(99u32, 1u32)) != 1u32) { pass 3i32; }

    // 2. SVG `currentColor` slot swaps dynamically when XDG Portal signals dark->light theme change
    if ((raw resolve_svg_paint_slot(1u8, 100u32, 4294967295u32, 255u32)) != 4294967295u32) { pass 4i32; }
    if ((raw resolve_svg_paint_slot(2u8, 100u32, 4294967295u32, 255u32)) != 255u32) { pass 5i32; }
    //    A literal slot (`0`) keeps its own colour, and a `None` slot (`3`) paints nothing whatever the theme holds
    if ((raw resolve_svg_paint_slot(0u8, 100u32, 4294967295u32, 255u32)) != 100u32) { pass 9i32; }
    if ((raw resolve_svg_paint_slot(3u8, 100u32, 4294967295u32, 255u32)) != 0u32) { pass 10i32; }

    // 3. A `@gui_fragment` shader draws through its pipeline (`1`) on the GPU backend once the pipeline is ready, and through
    //    the CPU kernel's page (`2`) on the framebuffer and while the pipeline is still being created
    if ((raw route_custom_shader_backend(1i64, true, true)) != 1i64) { pass 6i32; }
    if ((raw route_custom_shader_backend(2i64, true, true)) != 2i64) { pass 7i32; }
    if ((raw route_custom_shader_backend(2i64, false, false)) != 0i64) { pass 8i32; }
    if ((raw route_custom_shader_backend(1i64, false, true)) != 2i64) { pass 11i32; }
    if ((raw route_custom_shader_backend(1i64, false, false)) != 0i64) { pass 12i32; }
    if ((raw route_custom_shader_backend(3i64, true, true)) != 0i64) { pass 13i32; }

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
