# Execution Order: the 18-Repository Nitpick GUI Stack

This is the order to build the stack in, as a list to tick off. It has `@@TOTAL@@` work packages from the 23 blueprints. The blueprints stay the source of truth: when this file and a blueprint disagree, the blueprint is right and this file is regenerated with `scripts/roadmap/regen.sh`. Ticks are kept by hand, so regenerate before work starts or carry the ticks over; text changes go in `scripts/roadmap/order_template.md`, because this file is overwritten. Counts and seed numbers are in `roadmap/STACK-MANIFEST.md`.

How to use it:

- Work from the top. A step may start when the steps it names as prerequisites are done; steps that say "side by side" can be given to different agents at the same time.
- Inside a repository the work packages are grouped in rounds. Every work package in a round has its prerequisites in earlier rounds, and no two work packages of a round write the same file, so a round can be split among agents. Rows that share a file ("part 1", "part 2") are in different rounds.
- Tick a work package when the gates named on its line pass on the machine, not when the code is written. A gate that prints `SKIPPED: <tool>` because a tool or device is missing is not a pass: note it and come back.
- Give an agent one work package, the blueprint it comes from, and the rule that it writes only the files its row names.
- A line marked "deferred" is not part of the first Linux release. A line marked "waits on" or "needs" names something outside its own repository that must exist first.

## Step 0. Before any agent starts

### 0.1 Decisions for the owner

The plans assume the recommended choices. A check here records owner approval of the approach. Track implementation, measurements and external requests separately. If a decision changes, update the corresponding blueprint.

Stack-wide:

- [ ] Three rendering repositories, one job each. `npkvulkan` is the Vulkan binding and holds no shader. `npkrender-gpu` is the GPU renderer, the twin of `npkrender-fb`: instance records, the built-in shaders, the closed pipeline set, pages, targets. `npkrender-scene` is the scene layer over the two: scene, batching, glyph and asset caches, lowering to each renderer, failover. A later Metal, Direct3D 12 or OpenGL path is a device inside `npkrender-gpu`, and nothing above it changes. The alternative, folding the scene layer into `npkrender-gpu`, was not taken: a repository named for the GPU would then hold the CPU failover and the scene layer. Recommended: keep. The scene layer was named `npkrender-gui` until 2026-12-27; it was renamed because that name was confused with `npkgui`. Its identifiers keep the `RGUI` prefix.
- [ ] Glyph rasterization, colour-glyph compositing, the Slug packer and the glyph cache live in `npkrender-scene` (`WP-RGUI-29..36`), and `npkgui` Phase 1 is text layout only. This was a restructuring made in the third review pass, because a renderer in a lower tier could not import a rasterizer from `npkgui`. Recommended: keep.
- [ ] Threads: one UI thread owns all toolkit state, and a `WorkPool` built from thread functions and channels (`npkgui` master blueprint, section 2.5) takes file reads, decoding and scanning. Libraries export thread bodies and the application starts them. Recommended: keep. The framebuffer renderer stays on one thread until its benchmark exists.
- [ ] Reference machine for every timing gate. Recommended: one sentence used everywhere ("x86-64 desktop core of 2020 or later, `-O2`, median of five runs"), recorded with the machine's name in `roadmap/PERF-BASELINE.md` by the first work package that measures anything; CI compares against its own recorded baseline with a 25% allowance.
- [ ] Bundled fonts (`WP-25`): pick one UI sans and one monospace family under the SIL Open Font License, and STIX Two Math for `npkdocview` (needs CFF outlines in `npktext-shape`). The embedded fallback is a Latin subset of the UI sans of at most `96 KiB`.
- [ ] Slug GPU text: the patent owner states the patent was dedicated to the public on March 17, 2026 and the reference shaders are MIT. Before the Slug tier ships, record the terminal disclaimer as it appears in the USPTO file (`WP-RGUI-34`).
- [ ] Citations: several CVE, GHSA and issue numbers in the first draft could not be verified and are marked "(unverified id)". Nothing in a gate depends on one. Either verify them or delete them before publishing the blueprints more widely.

Foundations (`npkcompress`, `npkimg`, `npktext-bidi`, `npktext-shape`):

- [ ] Deferred in `npkcompress`: the LZW encoder (`WP-12`), the Brotli encoder (`WP-17`) and formatted Zstd dictionaries. Recommended: accept; nothing in the first release needs them.
- [ ] The reproducible tar writer for the release bundle lives in `npkcompress` (`WP-24`). Recommended: keep.
- [ ] Colour in `npkimg`: images with ICC profiles, `gAMA` or HDR transfer functions are returned unconverted and flagged. Recommended: accept for the first release.
- [ ] Throughput floors (`AT-CMP-23`, `AT-IMG-24`, `AT-SHP-25`) are first guesses relative to reference libraries. Recommended: keep, and raise them to half the measured ratio once numbers exist.
- [ ] Complex-script shapers (Indic, Universal Shaping Engine, Myanmar, Khmer, Thai) do not block the first release: consumers integrate at `npktext-shape` `WP-27` with a flagged default fallback. Recommended: yes.
- [ ] Shaping and font-data references are fontTools and a pinned `hb-shape` build; font files are read onto the heap (no mapping); `avar` version 2 is deferred. Recommended: yes to all three.

Rendering (`npkvulkan`, `npkrender-gpu`, `npkrender-fb`, `npkrender-scene`):

- [ ] Driver watchdog deadlines of `2 s` / `10 s` / `30 s` instead of `50 ms`, so a first shader compile cannot kill the driver. The cost is slower failover after a hang (a crash is still immediate). Recommended: keep.
- [ ] Explicit sync (`linux-drm-syncobj-v1`) deferred; the retained shadow frame on by default in `npkrender-fb` (`7.9 MiB` at 1080p, `31.6 MiB` at 4K per window). Recommended: accept both.
- [ ] Built-in shaders: the plan hand-assembles them in `npkrender-gpu` with `npkvulkan`'s `SpirvBuilder` until `npkshader` is ready (`PORT-F1I-01`). The alternative is to generate them from `npkshader` from the start; that makes `npkshader` a prerequisite of `npkrender-gpu`'s shader work (`WP-GPU-06..09`).
- [ ] GPU bring-up is sliced: the first frames are drawn by the framebuffer, then one device creation and one pipeline compile per call run between frames until the GPU renderer is ready. A compile thread inside the C driver would remove the remaining hitch (one compile on a cold cache) and is deferred until a measurement asks for it. Recommended: accept.
- [ ] On a software Vulkan device (`lavapipe`) or an X11 present path that copies, the renderer stays on the framebuffer unless forced. Recommended: keep.
- [ ] Gradients on both renderers read one 1,024-entry ramp, so smooth gradients agree across renderers and hard stops are checked per renderer. Luminance masks are deferred: an SVG luminance mask is drawn as an alpha mask and reported. Recommended: accept both.
- [ ] Lowest priority, candidates to cut: the fbdev backend (`WP-FB-13`) and VP9.

Vector assets and shaders (`npksvg`, `npkshader`):

- [ ] One SPIR-V validator, kept in `npkvulkan`; `npkshader`'s emitter checks a subset of it on its own output. Recommended: keep.
- [ ] Custom-shader CPU kernels are `Q16.16` fixed point, with a parity bound stated per shader class instead of one bound for all. Recommended: keep.
- [ ] `npkshader` bundles default to the `scalar` block layout (needs `scalarBlockLayout`), with `--layout=std` for devices without it. MSL and HLSL output are deferred to Wave F2. Recommended: accept.
- [ ] `npksvg` refuses internal DTD subsets and supports markers in the first release (`WP-SVG-28`). Recommended: keep.

Desktop services and media (`npkbus`, `npkaudio`, `npkvideo`):

- [ ] X11 input methods through the IBus and Fcitx bus clients (`PORT-BUS-13`), with XIM deferred. Recommended: yes.
- [ ] Deferred in `npkbus`: ScreenCast, GlobalShortcuts and the tray. Recommended: accept.
- [ ] AAC-LC audio (`WP-AUD-31`) in the first release. Recommended: yes if playing ordinary MP4 files matters; otherwise say that MP4 means FLAC, Opus or PCM audio.
- [ ] No software decoder for interframe video: machines without Vulkan Video play only QOI-Stream and MJPEG. Recommended: accept.
- [ ] Shipping H.264 and HEVC header parsers is a patent question for the owner; the code is isolated so it can be left out. AV1 and VP9 need no decision.
- [ ] Video decode runs inside the renderer's driver process; HDR sources play dim and flagged. Recommended: accept both for the first release.

Applications (`npkterm`, `npkdocview`, `npktest-ui`, `npkforge`):

- [ ] The terminal starts its child through a small trampoline executable (`npkterm-ptyexec`), which needs no runtime change. Ask the compiler team for an opt-out of `NO_NEW_PRIVS` in `clone_exec` for terminal children; without it `sudo` and `su` fail inside the terminal.
- [ ] `npkdocview` takes media through host hooks and no longer depends on `npkvideo`; `npktest-ui` depends on neither `npkvideo` nor `npkdocview`. Recommended: keep. This is why Step 8 can come before Step 9.
- [ ] Golden frames are stored from the framebuffer backend and compared exactly; the GPU backend is compared against the framebuffer, never stored. Recommended: keep.
- [ ] IDE proof data comes from `nitpickd` (the language server serves the proof methods), not from a second runner built into the IDE. Recommended: yes; it is a request to the `npkide` maintainers.
- [ ] UI tests are run from the IDE by a separate tool (`ide.test.run_ui`) that asks a human, not through the gated build action. Lexers live in `npkdocview`. An untrusted workspace starts no child process. Machine-driven reads of dotfiles and ignored files need a human grant. Recommended: yes to all four.

### 0.2 Requests outside the 18 repositories

Work in the stack waits on these. Each is named where it blocks something.

- [ ] Compiler and runtime: `spawn_driver` cannot pass an environment; `recv_fd` does not set close-on-exec; no `clz`/`ctz` builtins; `simd` has no lane-wise min, max or select; `clone_exec` has no `setsid`/controlling-terminal step and always sets `NO_NEW_PRIVS`; no debug information is emitted (blocks source-level debugging and `WP-IDE-20`); `[dependencies]` in `nitpick.toml` resolves nothing yet, so packages import siblings by relative path; `nsys` has no `mmap` wrapper; a pointer to an `atomic<T>` cannot cross a spawn, which the audio ring design needs over shared memory; and `D-180` (borrows across a spawn) is open, which decides whether a renderer may lend a slice of its frame to band workers.
- [ ] Toolchain: the twelve prerequisites `EXT-IDE-01..12` in the `npkforge` blueprint, section 1.1 (the linker, assembler and prover are research notes today; `npkmake` has one-job rules; the language server does not serve the proof methods).
- [ ] CI image: `lavapipe`, `VK_LAYER_KHRONOS_validation`, `spirv-val`, a headless Wayland compositor, `Xvfb`, `vkms`, `uinput`, a D-Bus daemon, fontTools, a pinned HarfBuzz build and the reference C libraries the throughput gates compare against. Gates that need one print `SKIPPED` without it.

### 0.3 Baseline

- [ ] `scripts/verify_seed.sh --require-nikos` passes in all 18 repositories (24 seeds). It did on 2026-12-27 with `npkc` `2ab8d2c`, LLVM 20.1 and NIKOS.
- [ ] Every repository's `WP-00` / `WP-xxx-01` and `-02` (manifest, build script, contracts) is done before other work in that repository starts. These are the first rounds below.

## Step 1. Foundations without dependencies (side by side)

`npkcompress`, `npktext-bidi` and `npkshader` need nothing else in the stack.

### npkcompress

`WP-02` and `WP-03` share `AT-CMP-04`. The first checks byte access and bit I/O. The second checks history bounds and overlapping matches. The full gate needs both. `WP-04` and `WP-05` share `AT-CMP-05`. The first checks Adler-32, CRC-32 and CRC-16. The second checks XXH32 and XXH64. The full gate needs both. `WP-08` and `WP-09` share `AT-CMP-08`. The first checks levels `0..3` and `FastPng`. The second checks levels `4..9` and the level `6` Silesia size bound. The full gate needs both. `WP-15` and `WP-16` share `AT-CMP-13`. The first checks stream and meta-block headers, uncompressed and metadata blocks, literal-only compressed blocks and 3-category block switches. The second checks the 4-distance ring, `NPOSTFIX`/`NDIRECT` distances, static-dictionary transforms and full `google/brotli` corpus parity. The full gate needs both. `WP-19` and `WP-20` share `AT-CMP-16`. The first checks frame, skippable and block headers, the window and block-size caps, Raw/RLE blocks, all four literals sections, and the content size, checksum and dictionary ID checks. The second checks sequences, repeat offsets, raw-content dictionaries and full `decodecorpus` parity. The full gate needs both. `WP-22` and `WP-23` share `AT-CMP-18`. The first checks the Block format against `liblz4` in both directions, with damaged blocks. The second checks the Frame format in both directions, with damaged frames. The full gate needs both. `WP-16` times the Brotli decode row of `AT-CMP-23` in its own test, `WP-20` the Zstd decode row, `WP-21` the Zstd encode row, `WP-22` the two LZ4 Block rows, and `WP-23` the LZ4 Frame decode row. The full throughput gate is part of `WP-25`.

{{npkcompress/research/NPKCOMPRESS-MASTER-BLUEPRINT.md}}

### npktext-bidi

{{npktext-bidi/research/NPKTEXT-BIDI-MASTER-BLUEPRINT.md}}

### npkshader

{{npkshader/research/NPKSHADER-MASTER-BLUEPRINT.md}}

## Step 2. Foundations that use them (side by side)

`npkimg` and `npktext-shape` can start at once on their stand-in inflater and stub hooks; they finish after `npkcompress` exports its facade.

### npkimg

{{npkimg/research/NPKIMG-MASTER-BLUEPRINT.md}}

### npktext-shape

{{npktext-shape/research/NPKTEXT-SHAPE-MASTER-BLUEPRINT.md}}

Checkpoints:

- [ ] `G1` compression cutover: `npkimg` runs on `npkcompress` instead of its stand-in (`AT-IMG-23`), and `npktext-shape` reads WOFF through it.
- [ ] `G2` bitmap strikes: `npkimg::decode_font_bitmap_strike` decodes the strike bytes `npktext-shape` returns (`AT-IMG-20`).

## Step 3. npksvg

Needs `npkcompress` and `npkimg`; its `<text>` support needs `npktext-shape`.

{{npksvg/research/NPKSVG-MASTER-BLUEPRINT.md}}

## Step 4. Transports, the Vulkan binding and the two renderers

`npkrender-fb`, `npkvulkan` and `npkbus` do not depend on one another and run side by side. `npkrender-gpu` needs `npkvulkan`, but its first rounds (contracts, the frame plan and validation) need nothing from it and can start at once. `npkrender-fb` is on the shortest path to pixels on a screen; start it first if agents are scarce.

### npkrender-fb

{{npkrender-fb/research/NPKRENDER-FB-MASTER-BLUEPRINT.md}}

### npkvulkan

{{npkvulkan/research/NPKVULKAN-MASTER-BLUEPRINT.md}}

### npkrender-gpu

The GPU renderer. Its shader, pipeline, resource and frame rounds need `npkvulkan`'s facade (`WP-VK-23`).

{{npkrender-gpu/research/NPKRENDER-GPU-MASTER-BLUEPRINT.md}}

### npkbus

{{npkbus/research/NPKBUS-MASTER-BLUEPRINT.md}}

Checkpoints:

- [ ] `R1` framebuffer cutover: headless `FbRenderer` renders the 16 reference scenes and writes PNG and QOI snapshots through `npkimg` and `npkcompress`.
- [ ] `R2` GPU cutover: `VulkanContext` starts its driver, and `npkrender-gpu` renders its 16 golden scenes offscreen on `lavapipe` and exports snapshots.

## Step 5. The scene layer and audio (side by side)

### npkrender-scene

Needs Step 4's two renderers, `npkrender-gpu` and `npkrender-fb`. Its framebuffer path does not wait for the GPU renderer. The glyph work packages (`WP-RGUI-29..36`) need `npktext-shape`'s outline and colour ports and `npkimg`.

{{npkrender-scene/research/NPKRENDER-SCENE-MASTER-BLUEPRINT.md}}

### npkrender-scene integration (eight repositories)

Runs alongside the later rounds above.

{{npkrender-scene/research/NPKRENDER-INTEGRATION-BLUEPRINT.md}}

Checkpoints:

- [ ] `R3` typography on both backends: shaped multi-script text and colour glyphs render through the glyph bridge on the GPU renderer and on the framebuffer.
- [ ] `R4` parity and failover: the 16-scene GPU-against-framebuffer comparison passes, and killing the driver in mid-animation loses no frame.
- [ ] `R5` surface handoff: every transport switch passes against the recording mock `SurfaceTransport`; the live Wayland, X11 and KMS checks are the toolkit's (`AT-TK-04`, `AT-TK-07`, `AT-TK-08`).

### npkaudio

Needs `npkbus` only for real-time priority through rtkit.

{{npkaudio/research/NPKAUDIO-MASTER-BLUEPRINT.md}}

## Step 6. npkgui

### Phase 1: fonts and text layout

Needs `npktext-bidi`, `npktext-shape` (from its `WP-27`), `npkimg` and `npkcompress`. Golden frames (`WP-29`, `WP-23`) need `npkrender-scene`'s `R1` and glyph work packages.

{{npkgui/research/NPKGUI-FONTS-RENDERING-AND-INTEGRATION-BLUEPRINT.md}}

Checkpoints:

- [ ] `G3` paragraphs: `ParagraphEngine` lays out bidirectional, multi-script text; every layout gate compares numbers, not pixels.
- [ ] `G4` golden frames: laid-out scenes rendered by `npkrender-scene` on a headless target match their stored frames at `-O0` and `-O2`.

### Phase 2: the toolkit

`WP-TK-01` and `WP-TK-02` extend files that Phase 1's `WP-00` creates, so they come after it. Hosts, widgets and the editor can proceed while Phase 1's later stages finish.

{{npkgui/research/NPKGUI-MASTER-ARCHITECTURE-AND-FUTURE-ROADMAP.md}}

First thing on a real screen: a window with text needs `npktext-bidi`, `npktext-shape` to `WP-27`, `npkrender-fb` to `WP-FB-17`, `npkrender-scene`'s framebuffer path with its glyph work packages (`WP-RGUI-01..07`, `11..13`, `17`, `29..34`, `36`), Phase 1 above, and from this table the contracts, the reactor, one host (Wayland is the best specified) and one widget that shows text. Aim agents at that path before widening; it exercises almost every port between the repositories while little has been built on top of them.

## Step 7. Wave F1: desktop services, icons and shaders into the toolkit

Needs `npkbus`, `npksvg`, `npkshader` and the toolkit's hooks (`PORT-TK-15`, `WP-TK-39`).

{{npkgui/research/NPKGUI-WAVE-F1-INTEGRATION-BLUEPRINT.md}}

Checkpoints:

- [ ] `F1-M1` shaders compiled ahead of time for both backends.
- [ ] `F1-M2` vector icons from `npksvg` in the asset ledger.
- [ ] `F1-M3` portals, settings and the screen-reader tree over `npkbus`.
- [ ] `F1-M4` rootless KMS through logind, and the 12-repository failover test.

## Step 8. npkvideo and npktest-ui (side by side)

### npkvideo

Needs `npkrender-scene` (and through it `npkrender-gpu`'s decode relay), type definitions from `npkvulkan` and `npkaudio`, `npkimg` and `npkcompress`. It does not need `npkgui`.

{{npkvideo/research/NPKVIDEO-MASTER-BLUEPRINT.md}}

### npktest-ui

Needs `npkgui`'s `HeadlessTestHost` (`WP-TK-06`). Build it as soon as the toolkit has widgets to test, so the later repositories can use it.

{{npktest-ui/research/NPKTEST-UI-MASTER-BLUEPRINT.md}}

## Step 9. npkterm and npkdocview (side by side), then Wave F3

### npkterm

{{npkterm/research/NPKTERM-MASTER-BLUEPRINT.md}}

### npkdocview

Its math layout needs `npktext-shape`'s `PORT-SHAPE-15`.

{{npkdocview/research/NPKDOCVIEW-MASTER-BLUEPRINT.md}}

### Wave F3: media, terminal and documents into one workbench

Built after `npkdocview`, as a package of its own in `npkgui/src/f3_bridge/`.

{{npkgui/research/NPKGUI-WAVE-F3-INTEGRATION-BLUEPRINT.md}}

## Step 10. npkforge, then the Wave F4 capstone

### npkforge

Its editor work starts when `npkgui`'s `WP-TK-22` and `WP-TK-23` are done, so those two are worth doing early in Step 6. Lines marked "waits on" need a toolchain prerequisite from Step 0.2.

{{npkforge/research/NPKFORGE-MASTER-BLUEPRINT.md}}

### Wave F4 capstone

{{npkgui/research/NPKGUI-WAVE-F4-CAPSTONE-INTEGRATION-BLUEPRINT.md}}

## Done

- [ ] `scripts/run_capstone_linux_ci.sh` passes on a clean machine, and every `SKIPPED` line it prints is listed with the tool or device it needs.
