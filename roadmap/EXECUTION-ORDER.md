# Execution Order: the 18-Repository Nitpick GUI Stack

This is the order to build the stack in, as a list to tick off. It has `639` work packages from the 23 blueprints. The blueprints stay the source of truth: when this file and a blueprint disagree, the blueprint is right and this file is regenerated with `scripts/roadmap/regen.sh`. Ticks are kept by hand, so regenerate before work starts or carry the ticks over; text changes go in `scripts/roadmap/order_template.md`, because this file is overwritten. Counts and seed numbers are in `roadmap/STACK-MANIFEST.md`.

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

- [x] Three rendering repositories, one job each. `npkvulkan` is the Vulkan binding and holds no shader. `npkrender-gpu` is the GPU renderer, the twin of `npkrender-fb`: instance records, the built-in shaders, the closed pipeline set, pages, targets. `npkrender-scene` is the scene layer over the two: scene, batching, glyph and asset caches, lowering to each renderer, failover. A later Metal, Direct3D 12 or OpenGL path is a device inside `npkrender-gpu`, and nothing above it changes. The alternative, folding the scene layer into `npkrender-gpu`, was not taken: a repository named for the GPU would then hold the CPU failover and the scene layer. Recommended: keep. The scene layer was named `npkrender-gui` until 2026-12-27; it was renamed because that name was confused with `npkgui`. Its identifiers keep the `RGUI` prefix.
- [x] Glyph rasterization, colour-glyph compositing, the Slug packer and the glyph cache live in `npkrender-scene` (`WP-RGUI-29..36`), and `npkgui` Phase 1 is text layout only. This was a restructuring made in the third review pass, because a renderer in a lower tier could not import a rasterizer from `npkgui`. Recommended: keep.
- [x] Threads: one UI thread owns all toolkit state, and a `WorkPool` built from thread functions and channels (`npkgui` master blueprint, section 2.5) takes file reads, decoding and scanning. Libraries export thread bodies and the application starts them. Recommended: keep. The framebuffer renderer stays on one thread until its benchmark exists.
- [x] Reference machine for every timing gate. Recommended: one sentence used everywhere ("x86-64 desktop core of 2020 or later, `-O2`, median of five runs"), recorded with the machine's name in `roadmap/PERF-BASELINE.md` by the first work package that measures anything; CI compares against its own recorded baseline with a 25% allowance.
- [ ] Bundled fonts (`WP-25`): pick one UI sans and one monospace family under the SIL Open Font License, and STIX Two Math for `npkdocview` (needs CFF outlines in `npktext-shape`). The embedded fallback is a Latin subset of the UI sans of at most `96 KiB`.
- [ ] Slug GPU text: the patent owner states the patent was dedicated to the public on March 17, 2026 and the reference shaders are MIT. Before the Slug tier ships, record the terminal disclaimer as it appears in the USPTO file (`WP-RGUI-34`).
- [ ] Citations: several CVE, GHSA and issue numbers in the first draft could not be verified and are marked "(unverified id)". Nothing in a gate depends on one. Either verify them or delete them before publishing the blueprints more widely.

Foundations (`npkcompress`, `npkimg`, `npktext-bidi`, `npktext-shape`):

- [x] Deferred in `npkcompress`: the LZW encoder (`WP-12`), the Brotli encoder (`WP-17`) and formatted Zstd dictionaries. Recommended: accept; nothing in the first release needs them.
- [x] The reproducible tar writer for the release bundle lives in `npkcompress` (`WP-24`). Recommended: keep.
- [x] Colour in `npkimg`: images with ICC profiles, `gAMA` or HDR transfer functions are returned unconverted and flagged. Recommended: accept for the first release.
- [x] Throughput floors (`AT-CMP-23`, `AT-IMG-24`, `AT-SHP-25`) are first guesses relative to reference libraries. Recommended: keep, and raise them to half the measured ratio once numbers exist.
- [x] Complex-script shapers (Indic, Universal Shaping Engine, Myanmar, Khmer, Thai) do not block the first release: consumers integrate at `npktext-shape` `WP-27` with a flagged default fallback. Recommended: yes.
- [x] Shaping and font-data references are fontTools and a pinned `hb-shape` build; font files are read onto the heap (no mapping); `avar` version 2 is deferred. Recommended: yes to all three.

Rendering (`npkvulkan`, `npkrender-gpu`, `npkrender-fb`, `npkrender-scene`):

- [x] Driver watchdog deadlines of `2 s` / `10 s` / `30 s` instead of `50 ms`, so a first shader compile cannot kill the driver. The cost is slower failover after a hang (a crash is still immediate). Recommended: keep.
- [x] Explicit sync (`linux-drm-syncobj-v1`) deferred; the retained shadow frame on by default in `npkrender-fb` (`7.9 MiB` at 1080p, `31.6 MiB` at 4K per window). Recommended: accept both.
- [x] Built-in shaders: the plan hand-assembles them in `npkrender-gpu` with `npkvulkan`'s `SpirvBuilder` until `npkshader` is ready (`PORT-F1I-01`). The alternative is to generate them from `npkshader` from the start; that makes `npkshader` a prerequisite of `npkrender-gpu`'s shader work (`WP-GPU-06..09`).
- [x] GPU bring-up is sliced: the first frames are drawn by the framebuffer, then one device creation and one pipeline compile per call run between frames until the GPU renderer is ready. A compile thread inside the C driver would remove the remaining hitch (one compile on a cold cache) and is deferred until a measurement asks for it. Recommended: accept.
- [x] On a software Vulkan device (`lavapipe`) or an X11 present path that copies, the renderer stays on the framebuffer unless forced. Recommended: keep.
- [x] Gradients on both renderers read one 1,024-entry ramp, so smooth gradients agree across renderers and hard stops are checked per renderer. Luminance masks are deferred: an SVG luminance mask is drawn as an alpha mask and reported. Recommended: accept both.
- [x] Lowest priority, candidates to cut: the fbdev backend (`WP-FB-13`) and VP9.

Vector assets and shaders (`npksvg`, `npkshader`):

- [x] One SPIR-V validator, kept in `npkvulkan`; `npkshader`'s emitter checks a subset of it on its own output. Recommended: keep.
- [x] Custom-shader CPU kernels are `Q16.16` fixed point, with a parity bound stated per shader class instead of one bound for all. Recommended: keep.
- [x] `npkshader` bundles default to the `scalar` block layout (needs `scalarBlockLayout`), with `--layout=std` for devices without it. MSL and HLSL output are deferred to Wave F2. Recommended: accept.
- [x] `npksvg` refuses internal DTD subsets and supports markers in the first release (`WP-SVG-28`). Recommended: keep.

Desktop services and media (`npkbus`, `npkaudio`, `npkvideo`):

- [x] X11 input methods through the IBus and Fcitx bus clients (`PORT-BUS-13`), with XIM deferred. Recommended: yes.
- [x] Deferred in `npkbus`: ScreenCast, GlobalShortcuts and the tray. Recommended: accept.
- [ ] AAC-LC audio (`WP-AUD-31`) in the first release. Recommended: yes if playing ordinary MP4 files matters; otherwise say that MP4 means FLAC, Opus or PCM audio.
- [x] No software decoder for interframe video: machines without Vulkan Video play only QOI-Stream and MJPEG. Recommended: accept.
- [ ] Shipping H.264 and HEVC header parsers is a patent question for the owner; the code is isolated so it can be left out. AV1 and VP9 need no decision.
- [x] Video decode runs inside the renderer's driver process; HDR sources play dim and flagged. Recommended: accept both for the first release.

Applications (`npkterm`, `npkdocview`, `npktest-ui`, `npkforge`):

- [x] The terminal starts its child through a small trampoline executable (`npkterm-ptyexec`), which needs no runtime change. Ask the compiler team for an opt-out of `NO_NEW_PRIVS` in `clone_exec` for terminal children; without it `sudo` and `su` fail inside the terminal.
- [x] `npkdocview` takes media through host hooks and no longer depends on `npkvideo`; `npktest-ui` depends on neither `npkvideo` nor `npkdocview`. Recommended: keep. This is why Step 8 can come before Step 9.
- [x] Golden frames are stored from the framebuffer backend and compared exactly; the GPU backend is compared against the framebuffer, never stored. Recommended: keep.
- [x] IDE proof data comes from `nitpickd` (the language server serves the proof methods), not from a second runner built into the IDE. Recommended: yes; it is a request to the `npkide` maintainers.
- [x] UI tests are run from the IDE by a separate tool (`ide.test.run_ui`) that asks a human, not through the gated build action. Lexers live in `npkdocview`. An untrusted workspace starts no child process. Machine-driven reads of dotfiles and ignored files need a human grant. Recommended: yes to all four.

### 0.2 Requests outside the 18 repositories

Work in the stack waits on these. Each is named where it blocks something.

- [ ] Compiler and runtime: `spawn_driver` cannot pass an environment; `recv_fd` does not set close-on-exec; no `clz`/`ctz` builtins; `simd` has no lane-wise min, max or select; `clone_exec` has no `setsid`/controlling-terminal step and always sets `NO_NEW_PRIVS`; no debug information is emitted (blocks source-level debugging and `WP-IDE-20`); `[dependencies]` in `nitpick.toml` resolves nothing yet, so packages import siblings by relative path; `nsys` has no `mmap` wrapper; a pointer to an `atomic<T>` cannot cross a spawn, which the audio ring design needs over shared memory; and `D-180` (borrows across a spawn) is open, which decides whether a renderer may lend a slice of its frame to band workers.
- [ ] Toolchain: the twelve prerequisites `EXT-IDE-01..12` in the `npkforge` blueprint, section 1.1 (the linker, assembler and prover are research notes today; `npkmake` has one-job rules; the language server does not serve the proof methods).
- [ ] CI image: `lavapipe`, `VK_LAYER_KHRONOS_validation`, `spirv-val`, a headless Wayland compositor, `Xvfb`, `vkms`, `uinput`, a D-Bus daemon, fontTools, a pinned HarfBuzz build and the reference C libraries the throughput gates compare against. Gates that need one print `SKIPPED` without it.

### 0.3 Baseline

- [x] `scripts/verify_seed.sh --require-nikos` passes in all 18 repositories (24 seeds). It did on 2026-12-27 with `npkc` `2ab8d2c`, LLVM 20.1 and NIKOS.
- [ ] Every repository's `WP-00` / `WP-xxx-01` and `-02` (manifest, build script, contracts) is done before other work in that repository starts. These are the first rounds below.

## Step 1. Foundations without dependencies (side by side)

`npkcompress`, `npktext-bidi` and `npkshader` need nothing else in the stack.

### npkcompress

`WP-02` and `WP-03` share `AT-CMP-04`. The first checks byte access and bit I/O. The second checks history bounds and overlapping matches. The full gate needs both. `WP-04` and `WP-05` share `AT-CMP-05`. The first checks Adler-32, CRC-32 and CRC-16. The second checks XXH32 and XXH64. The full gate needs both. `WP-08` and `WP-09` share `AT-CMP-08`. The first checks levels `0..3` and `FastPng`. The second checks levels `4..9` and the level `6` Silesia size bound. The full gate needs both. `WP-15` and `WP-16` share `AT-CMP-13`. The first checks stream and meta-block headers, uncompressed and metadata blocks, literal-only compressed blocks and 3-category block switches. The second checks the 4-distance ring, `NPOSTFIX`/`NDIRECT` distances, static-dictionary transforms and full `google/brotli` corpus parity. The full gate needs both. `WP-19` and `WP-20` share `AT-CMP-16`. The first checks frame, skippable and block headers, the window and block-size caps, Raw/RLE blocks, all four literals sections, and the content size, checksum and dictionary ID checks. The second checks sequences, repeat offsets, raw-content dictionaries and full `decodecorpus` parity. The full gate needs both. `WP-22` and `WP-23` share `AT-CMP-18`. The first checks the Block format against `liblz4` in both directions, with damaged blocks. The second checks the Frame format in both directions, with damaged frames. The full gate needs both. `WP-16` times the Brotli decode row of `AT-CMP-23` in its own test, `WP-20` the Zstd decode row, `WP-21` the Zstd encode row, `WP-22` the two LZ4 Block rows, and `WP-23` the LZ4 Frame decode row. The full throughput gate is part of `WP-25`.

Stage 0 (tracks can run side by side; within a track, in the order listed):
- [x] `WP-00` `nitpick.toml`, `scripts/build.sh` (+3) — `AT-CMP-01`, `AT-CMP-02`
- [x] `WP-01` `src/contracts/handles.npk`, `src/contracts/stream_types.npk` (+3) — `AT-CMP-01..03`
- [x] `WP-02` `src/session/bit_io.npk` — `AT-CMP-04`
- [x] `WP-03` `src/session/ring_window.npk` — `AT-CMP-04`

Stage 1 (tracks can run side by side; within a track, in the order listed):
- [x] `WP-04` `src/checksum/adler_crc32.npk` (Track A) — `AT-CMP-05`
- [x] `WP-05` `src/checksum/xxhash.npk` (Track A) — `AT-CMP-05`
- [x] `WP-06` `src/deflate/huff_tables.npk` (Track B) — `AT-CMP-06`
- [x] `WP-07` `src/deflate/inflate.npk` (Track B) — `AT-CMP-06`, `AT-CMP-07`
- [x] `WP-11` `src/lzw/lzw_codec.npk` (Track C) — `AT-CMP-10`
- [ ] `WP-12` `src/lzw/lzw_codec.npk` (Track C; deferred: skip for the first release) — `AT-CMP-10`
- [x] `WP-13` `tools/gen_brotli_static_dict.py`, `src/brotli/static_dict.npk` (Track D) — `AT-CMP-11`

Stage 2 (tracks can run side by side; within a track, in the order listed):
- [x] `WP-08` `src/deflate/deflate_enc.npk` (Track B) — `AT-CMP-08`
- [x] `WP-09` `src/deflate/deflate_enc.npk` (Track B) — `AT-CMP-08`
- [x] `WP-10` `src/deflate/zlib_gzip.npk` (Track B) — `AT-CMP-09`
- [x] `WP-14` `src/brotli/brotli_prefix_ctx.npk` (Track D) — `AT-CMP-12`
- [x] `WP-15` `src/brotli/brotli_dec.npk` (Track D) — `AT-CMP-12`, `AT-CMP-13`
- [x] `WP-18` `src/zstd/fse_huf.npk` (Track E) — `AT-CMP-15`
- [x] `WP-19` `src/zstd/zstd_dec.npk` (Track E) — `AT-CMP-15`, `AT-CMP-16`
- [x] `WP-22` `src/lz4/lz4_codec.npk` (Track C) — `AT-CMP-18`, `AT-CMP-23`
- [x] `WP-23` `src/lz4/lz4_codec.npk` (Track C) — `AT-CMP-18`, `AT-CMP-23`

Stage 3 (tracks can run side by side; within a track, in the order listed):
- [x] `WP-16` `src/brotli/brotli_dec.npk` (Track D) — `AT-CMP-13`, `AT-CMP-23`
- [ ] `WP-17` `src/brotli/brotli_enc.npk` (Track D; deferred: skip for the first release) — `AT-CMP-14`
- [x] `WP-20` `src/zstd/zstd_dec.npk` (Track E) — `AT-CMP-16`, `AT-CMP-23`
- [x] `WP-21` `src/zstd/zstd_enc.npk` (Track E) — `AT-CMP-17`, `AT-CMP-23`

Stage 4 (tracks can run side by side; within a track, in the order listed):
- [x] `WP-24` `src/api/npkcompress_api.npk`, `src/api/tar_ustar.npk` (+2) — `AT-CMP-19`, `AT-CMP-20`, `AT-CMP-24`
- [x] `WP-25` `tests/differential_corpus_oracle.py`, `tests/cve_zipbomb_fuzzer.py` (+4) — `AT-CMP-21`, `AT-CMP-22`, `AT-CMP-23`


### npktext-bidi

Stage 0 (tracks can run side by side; within a track, in the order listed):
- [x] `WP-00` `nitpick.toml`, `scripts/build.sh` (+8) — `AT-BIDI-01`, `AT-BIDI-02`
- [x] `WP-01` `src/contracts/handles.npk`, `src/contracts/bidi_types.npk` (+3) — `AT-BIDI-01..03`
- [x] `WP-02` `src/session/utf8_fastpath.npk` — `AT-BIDI-04`

Stage 1 (tracks can run side by side; within a track, in the order listed):
- [x] `WP-03` `tools/gen_ucd_bidi_tables.py`, `tests/uax9_reference.py` (Track A) — `AT-BIDI-07..12`, `AT-BIDI-18`, `AT-BIDI-05`
- [x] `WP-04` `src/ucd/tables_u18.npk`, `src/ucd/ucd_lookup.npk` (Track A) — `AT-BIDI-05`
- [x] `WP-05` `src/core/paragraph_p1_p3.npk` (Track B) — `AT-BIDI-06`
- [x] `WP-06` `src/core/explicit_x1_x8.npk` (Track B) — `AT-BIDI-07`
- [x] `WP-07` `src/core/isolating_runs_x9_x10.npk` (Track B) — `AT-BIDI-08`
- [x] `WP-08` `src/core/weak_w1_w7.npk` (Track B) — `AT-BIDI-09`
- [x] `WP-15` `src/security/trojan_hl4.npk`, `tests/trojan_source_suite.py` (Track D) — `AT-BIDI-15`

Stage 2 (tracks can run side by side; within a track, in the order listed):
- [x] `WP-09` `src/core/brackets_n0_n2.npk` (Track B) — `AT-BIDI-10`
- [x] `WP-10` `src/core/implicit_i1_i2.npk` (Track B) — `AT-BIDI-11`
- [x] `WP-11` `src/layout/reorder_l1_l4.npk` (Track C) — `AT-BIDI-12`
- [x] `WP-12` `src/layout/reorder_l1_l4.npk` (Track C) — `AT-BIDI-13`
- [x] `WP-13` `src/layout/caret_selection.npk` (Track C) — `AT-BIDI-14`
- [x] `WP-14` `src/layout/caret_selection.npk` (Track C) — `AT-BIDI-14`
- [x] `WP-16` `src/security/trojan_hl4.npk` (Track D) — `AT-BIDI-15`

Stage 3:
- [x] `WP-17` `src/api/npktext_bidi_api.npk`, `src/bin/bidi_conformance_runner.npk` (+2) — `AT-BIDI-16..19`


### npkshader

Round 1:
- [x] `WP-SHD-01` `nitpick.toml`, `src/contracts/ast_types.npk` — `AT-SHD-01`

Round 2 (these can run side by side):
- [x] `WP-SHD-02` `src/contracts/shader_ir.npk` — `AT-SHD-02`
- [x] `WP-SHD-04` `src/frontend/lexer_wgsl.npk` — `AT-SHD-04`
- [x] `WP-SHD-33` `src/rt/q16_rt.npk`, `tests/test_q16_rt.npk` (+2) — `AT-SHD-25`

Round 3 (these can run side by side):
- [x] `WP-SHD-03` `scripts/build.sh`, `scripts/verify_seed.sh` (+1) — `AT-SHD-03`
- [x] `WP-SHD-05` `src/frontend/parser_ast.npk` — `AT-SHD-04`, `AT-SHD-05`
- [x] `WP-SHD-08` `src/sema_safety/uniformity_loops.npk` — `AT-SHD-07`, `AT-SHD-08`
- [x] `WP-SHD-09` `src/sema_safety/bounds_arith_sanitize.npk` — `AT-SHD-09`, `AT-SHD-10`
- [x] `WP-SHD-10` `src/sema_safety/layout_solver.npk` — `AT-SHD-11`, `AT-SHD-22`

Round 4 (these can run side by side):
- [x] `WP-SHD-06` `tests/test_frontend_parser.npk`, `tests/corpus/*.npksl` — `AT-SHD-04`, `AT-SHD-05`
- [x] `WP-SHD-07` `src/sema_safety/typechecker.npk` — `AT-SHD-06`
- [x] `WP-SHD-11` `src/backends/emit_spirv_1_6.npk` — `AT-SHD-12`
- [ ] `WP-SHD-12` `src/backends/emit_msl.npk` (deferred: skip for the first release) — `AT-SHD-14`
- [ ] `WP-SHD-13` `src/backends/emit_hlsl_sm6.npk` (deferred: skip for the first release) — `AT-SHD-15`
- [x] `WP-SHD-14` `src/backends/emit_npk_reflection.npk` — `AT-SHD-16`
- [x] `WP-SHD-15` `src/backends/emit_cpu_simd_fb.npk` — `AT-SHD-17`, `AT-SHD-26`

Round 5 (these can run side by side):
- [x] `WP-SHD-16` `src/api_cli/stdlib_ui_sdf.npk` — `AT-SHD-06`, `AT-SHD-18`, `AT-SHD-26`
- [x] `WP-SHD-17` `tests/test_darthshader_ast_ir_fuzz.npk` — `AT-SHD-23`
- [x] `WP-SHD-23` `src/backends/spirv_disasm_debug.npk` — `AT-SHD-12`
- [x] `WP-SHD-24` `src/sema_safety/const_fold_q16.npk` — `AT-SHD-20`, `AT-SHD-25`
- [x] `WP-SHD-25` `src/sema_safety/dead_binding_elim.npk` — `AT-SHD-12`
- [ ] `WP-SHD-26` `tests/test_msl_hlsl_golden_syntax.npk` (deferred: skip for the first release) — `AT-SHD-14`, `AT-SHD-15`
- [x] `WP-SHD-29` `src/api_cli/ide_lsp_diagnostics.npk` — `AT-SHD-04`, `AT-SHD-27`

Round 6:
- [x] `WP-SHD-18` `src/api_cli/compiler_driver.npk` — `AT-SHD-19`

Round 7 (these can run side by side):
- [x] `WP-SHD-19` `src/api_cli/npkshaderc_main.npk` — `AT-SHD-19`, `AT-SHD-20`
- [ ] `WP-SHD-20` `tests/test_safety_passes_cve.npk`, `tests/test_safety_lavapipe.npk` — `AT-SHD-07..10`, `AT-SHD-13` (the first program is done; the second needs `npkvulkan`)
- [ ] `WP-SHD-21` `tests/test_layout_cross_api.npk`, `tests/test_layout_lavapipe_roundtrip.npk` — `AT-SHD-11`, `AT-SHD-16` (the first program is done; the second needs `npkvulkan`)
- [ ] `WP-SHD-22` `tests/test_gui_frag_vk_fb_parity.npk`, `scripts/run_cross_target_ci.sh` — `AT-SHD-13`, `AT-SHD-18`, `AT-SHD-21` (needs `npkvulkan`)

Round 8 (these can run side by side):
- [x] `WP-SHD-27` `tests/test_generated_npk_nikos.sh` — `AT-SHD-17`, `AT-SHD-24`
- [x] `WP-SHD-28` `tests/test_reproducible_aot_builds.npk` — `AT-SHD-20`
- [x] `WP-SHD-30` `tests/bench_compile_throughput.npk`, `roadmap/PERF-BASELINE.md` — `AT-SHD-27`
- [x] `WP-SHD-34` `src/backends/interp_q16.npk`, `tests/test_interp_kernel_bitexact.npk` — `AT-SHD-26`

Round 9:
- [ ] `WP-SHD-31` `roadmap/MILESTONES.md` — `AT-SHD-01..27` (written; its last rows come with `WP-SHD-22`)

Round 10:
- [x] `WP-SHD-32` `README.md` — `AT-SHD-19`


## Step 2. Foundations that use them (side by side)

`npkcompress` is finished, so `npkimg` uses it from the start and needs no stand-in.

### npkimg

Stage 0 (tracks can run side by side; within a track, in the order listed):
- [x] `WP-00` `nitpick.toml`, `scripts/build.sh` (+2) — `AT-IMG-01`
- [x] `WP-01` `src/contracts/handles.npk`, `src/session/img_session.npk` — `AT-IMG-01`, `AT-IMG-02`
- [x] `WP-02` `src/contracts/pixel_types.npk`, `src/contracts/errors.npk` (+2) — `AT-IMG-01..03`
- [x] `WP-03` `src/contracts/compress_port.npk` — `AT-IMG-04`, `AT-IMG-23`

Stage 1 (tracks can run side by side; within a track, in the order listed):
- [x] `WP-04` `src/color/srgb_lut.npk`, `tools/gen_srgb_lut.py` (Track A) — `AT-IMG-05`
- [x] `WP-05` `src/color/premul_swizzle.npk` (Track A) — `AT-IMG-05`
- [x] `WP-06` `src/color/cicp_ycbcr.npk` (Track A) — `AT-IMG-05`
- [x] `WP-07` `src/codecs/probe.npk` (Track B) — `AT-IMG-06`
- [x] `WP-08` `src/codecs/netpbm_tga.npk` (Track B) — `AT-IMG-06`
- [x] `WP-09` `src/codecs/qoi.npk` (Track B) — `AT-IMG-07`
- [x] `WP-10` `src/codecs/bmp_ico_cur.npk` (Track B) — `AT-IMG-08`
- [x] `WP-12` `src/codecs/png_filters.npk` (Track C) — `AT-IMG-09`
- [x] `WP-15` `src/codecs/gif.npk` (Track D) — `AT-IMG-12`
- [x] `WP-17` `src/codecs/jpeg_huff_idct.npk` (Track D) — `AT-IMG-13`

Stage 2 (tracks can run side by side; within a track, in the order listed):
- [x] `WP-11` `src/codecs/bmp_ico_cur.npk` (Track B) — `AT-IMG-08`
- [x] `WP-13` `src/codecs/png_apng.npk` (Track C) — `AT-IMG-09`, `AT-IMG-10`
- [x] `WP-14` `src/codecs/png_apng.npk` (Track C) — `AT-IMG-11`
- [x] `WP-16` `src/codecs/gif.npk` (Track D) — `AT-IMG-12`
- [x] `WP-18` `src/codecs/jpeg_exif.npk` (Track D) — `AT-IMG-13`, `AT-IMG-14`
- [x] `WP-19` `src/codecs/jpeg_exif.npk` (Track D) — `AT-IMG-14`
- [x] `WP-20` `src/codecs/webp_vp8l.npk` (Track E) — `AT-IMG-15`
- [x] `WP-23` `src/ops/resample.npk` (Track F) — `AT-IMG-17`
- [x] `WP-24` `src/ops/transform_blit.npk` (Track F) — `AT-IMG-18`
- [x] `WP-25` `src/ops/atlas_packer.npk` (Track F) — `AT-IMG-19`

Stage 3 (tracks can run side by side; within a track, in the order listed):
- [x] `WP-21` `src/codecs/webp_vp8_riff.npk` (Track E) — `AT-IMG-16`
- [x] `WP-22` `src/codecs/webp_vp8_riff.npk` (Track E) — `AT-IMG-15`, `AT-IMG-16`

Stage 4 (tracks can run side by side; within a track, in the order listed):
- [x] `WP-26` `src/api/npkimg_api.npk`, `src/bin/npkimg_cli.npk` (+1) — `AT-IMG-20`
- [x] `WP-27` `tests/check_npkimg_plan.py`, `tests/differential_oracle.py` (+3) — `AT-IMG-21`, `AT-IMG-22`, `AT-IMG-24`


### npktext-shape

Stage 0 (tracks can run side by side; within a track, in the order listed):
- [x] `WP-00` `nitpick.toml`, `scripts/build.sh` (+6) — `AT-SHP-01`, `AT-SHP-02`
- [x] `WP-01` `src/contracts/handles.npk`, `src/contracts/ot_types.npk` (+2) — `AT-SHP-01..03`
- [x] `WP-02` `src/contracts/buffer_types.npk`, `src/buffer/hb_buffer.npk` — `AT-SHP-04`
- [x] `WP-03` `src/contracts/outline_paint_sink.npk`, `src/contracts/ext_ports.npk` — `AT-SHP-04`

Stage 1 (tracks can run side by side; within a track, in the order listed):
- [x] `WP-04` `src/session/sfnt_cursor.npk` (Track A) — `AT-SHP-05`
- [x] `WP-05` `src/sfnt/directory_woff.npk` (Track A) — `AT-SHP-05`
- [x] `WP-06` `tools/gen_unicode_shaping_tables.py`, `tools/gen_syllable_dfas.py` (Track B) — `AT-SHP-06`
- [x] `WP-07` `src/ucd/norm_tables_u18.npk`, `src/ucd/script_join_tables_u18.npk` (+1) (Track B) — `AT-SHP-06`
- [x] `WP-08` `src/sfnt/metrics_cmap.npk` (Track A) — `AT-SHP-07`
- [x] `WP-09` `src/sfnt/metrics_cmap.npk` (Track A) — `AT-SHP-07`
- [x] `WP-10` `src/sfnt/variations.npk` (Track A) — `AT-SHP-08`
- [x] `WP-11` `src/sfnt/variations.npk` (Track A) — `AT-SHP-08`
- [x] `WP-17` `src/layout/gdef_common.npk` (Track D) — `AT-SHP-12`
- [x] `WP-18` `src/layout/gdef_common.npk` (Track D) — `AT-SHP-12`

Stage 2 (tracks can run side by side; within a track, in the order listed):
- [x] `WP-12` `src/sfnt/outlines_glyf.npk` (Track C) — `AT-SHP-09`
- [x] `WP-13` `src/sfnt/outlines_glyf.npk` (Track C) — `AT-SHP-09`
- [x] `WP-14` `src/sfnt/outlines_cff.npk` (Track C) — `AT-SHP-10`
- [x] `WP-15` `src/sfnt/color_emoji.npk` (Track C) — `AT-SHP-11`
- [x] `WP-16` `src/sfnt/color_emoji.npk` (Track C) — `AT-SHP-11`
- [x] `WP-19` `src/layout/gsub_engine.npk` (Track D) — `AT-SHP-13`
- [x] `WP-20` `src/layout/gsub_engine.npk` (Track D) — `AT-SHP-13`, `AT-SHP-14`
- [x] `WP-21` `src/layout/gsub_engine.npk` (Track D) — `AT-SHP-14`
- [x] `WP-22` `src/layout/gpos_engine.npk` (Track E) — `AT-SHP-15`
- [x] `WP-23` `src/layout/gpos_engine.npk` (Track E) — `AT-SHP-15`, `AT-SHP-16`
- [x] `WP-24` `src/layout/gpos_engine.npk` (Track E) — `AT-SHP-16`
- [x] `WP-25` `src/buffer/normalize.npk` (Track F) — `AT-SHP-17`

Stage 3 (tracks can run side by side; within a track, in the order listed):
- [x] `WP-26` `src/shapers/plan_compiler.npk`, `src/shapers/default_hangul_hebrew.npk` (+3) (Track F) — `AT-SHP-18`, `AT-SHP-25`
- [x] `WP-27` `src/shapers/arabic_joining.npk` (Track F) — `AT-SHP-19`
- [x] `WP-28` `src/shapers/indic2_shaper.npk` (Track F) — `AT-SHP-20`
- [x] `WP-29` `src/shapers/use_sea_emoji.npk` (Track F) — `AT-SHP-21`
- [x] `WP-30` `src/shapers/use_sea_emoji.npk` (Track F) — `AT-SHP-21`

Stage 4:
- [x] `WP-31` `src/api/npktext_shape_api.npk`, `tests/malicious_font_fuzzer.py` (+1) — `AT-SHP-22..24`, `AT-SHP-26`


Checkpoints:

- [ ] `G1` compression: `npkimg` runs on `npkcompress` (done, `AT-IMG-23`), and `npktext-shape` reads WOFF through it.
- [ ] `G2` bitmap strikes: `npkimg::decode_font_bitmap_strike` decodes the strike bytes `npktext-shape` returns (`AT-IMG-20`).

## Step 3. npksvg

Needs `npkcompress` and `npkimg`; its `<text>` support needs `npktext-shape`.

Round 1:
- [x] `WP-SVG-01` `nitpick.toml`, `src/contracts/svg_types.npk` (+1) — `AT-SVG-01`

Round 2 (these can run side by side):
- [x] `WP-SVG-02` `scripts/build.sh`, `scripts/verify_seed.sh` (+1) — `AT-SVG-02`
- [x] `WP-SVG-03` `src/xml/svgz_inflate.npk` — `AT-SVG-03`
- [x] `WP-SVG-15` `src/lower/text_image_hooks.npk` — `AT-SVG-17`
- [x] `WP-SVG-30` `src/geom/fixed_math.npk`, `tests/test_fixed_math.npk` (+2) — `AT-SVG-26`

Round 3 (these can run side by side):
- [x] `WP-SVG-04` `src/xml/xml_tokenizer.npk` — `AT-SVG-04`, `AT-SVG-05`
- [x] `WP-SVG-06` `src/style/css_color_vars.npk` — `AT-SVG-07`
- [x] `WP-SVG-08` `src/geom/path_arc_parser.npk` — `AT-SVG-09`, `AT-SVG-10`
- [x] `WP-SVG-09` `src/geom/viewbox_affine.npk` — `AT-SVG-11`

Round 4 (these can run side by side):
- [x] `WP-SVG-05` `tests/test_xml_use_bombs_cve.npk` — `AT-SVG-03..05`
- [x] `WP-SVG-07` `src/style/cascade_defs.npk` — `AT-SVG-06`, `AT-SVG-08`
- [x] `WP-SVG-10` `tests/test_path_arc_w3c.npk` — `AT-SVG-09..11`
- [x] `WP-SVG-11` `src/geom/dash_stepper.npk` — `AT-SVG-12`
- [x] `WP-SVG-14` `src/lower/gradient_clip_mask.npk` — `AT-SVG-15`, `AT-SVG-16`
- [x] `WP-SVG-24` `tests/test_nikos_svg_proofs.sh` — `AT-SVG-02`
- [x] `WP-SVG-28` `src/lower/marker_expand.npk`, `tests/test_markers.npk` — `AT-SVG-24`

Round 5:
- [x] `WP-SVG-12` `src/geom/stroke_dash_expand.npk` — `AT-SVG-13`, `AT-SVG-14`

Round 6:
- [x] `WP-SVG-16` `src/lower/scene_emitter.npk`, `src/lower/asset_space.npk` — `AT-SVG-16`, `AT-SVG-18`, `AT-SVG-23`

Round 7 (these can run side by side):
- [x] `WP-SVG-17` `src/lower/binary_svg_cache.npk` — `AT-SVG-20`
- [x] `WP-SVG-19` `tests/test_nested_data_uri_bomb.npk` — `AT-SVG-06`, `AT-SVG-17`
- [x] `WP-SVG-22` `src/lower/hit_test_svg.npk` — `AT-SVG-21`
- [x] `WP-SVG-27` `tests/support/ref_coverage_raster.npk`, `tests/corpus/` (+4) — `AT-SVG-23`

Round 8 (these can run side by side):
- [x] `WP-SVG-13` `tests/test_stroke_dash_joins.npk` — `AT-SVG-12..14`
- [ ] `WP-SVG-18` `tests/test_lucide_tabler_theme_golden.npk`, `scripts/run_resvg_corpus.sh` — `AT-SVG-19`
- [x] `WP-SVG-20` `tests/test_svg_zoom_invariance.npk` — `AT-SVG-14`, `AT-SVG-23`
- [x] `WP-SVG-21` `tests/test_svg_fuzz_50k.npk` — `AT-SVG-20`, `AT-SVG-22`
- [x] `WP-SVG-23` `tools/npksvgc_cli.npk` — `AT-SVG-20`
- [x] `WP-SVG-29` `tests/bench_svg_compile.npk`, `roadmap/PERF-BASELINE.md` — `AT-SVG-18`, `AT-SVG-25`

Round 9:
- [x] `WP-SVG-25` `roadmap/MILESTONES.md` — `AT-SVG-01..26`

Round 10:
- [x] `WP-SVG-26` `README.md` — `AT-SVG-23`


## Step 4. Transports, the Vulkan binding and the two renderers

`npkrender-fb`, `npkvulkan` and `npkbus` do not depend on one another and run side by side. `npkrender-gpu` needs `npkvulkan`, but its first rounds (contracts, the frame plan and validation) need nothing from it and can start at once. `npkrender-fb` is on the shortest path to pixels on a screen; start it first if agents are scarce.

### npkrender-fb

Round 1:
- [x] `WP-FB-01` `nitpick.toml`, `src/contracts/pixel_scanout.npk` (+1) — `AT-FB-01`, `AT-FB-02`

Round 2 (these can run side by side):
- [x] `WP-FB-02` `scripts/build.sh`, `scripts/verify_seed.sh` — `AT-FB-03`
- [x] `WP-FB-03` `src/damage/dirty_region.npk` — `AT-FB-04`, `AT-FB-05`
- [x] `WP-FB-06` `src/kernels/sdf_shadow_q6.npk` — `AT-FB-07`, `AT-FB-08`
- [x] `WP-FB-08` `src/kernels/gradient_blend_simd.npk`, `tests/test_blend_gradient_parity.npk` — `AT-FB-09`, `AT-FB-10`
- [x] `WP-FB-09` `src/kernels/sparse_strips.npk`, `tests/test_sparse_strips_clamp.npk` — `AT-FB-11`
- [x] `WP-FB-10` `src/kernels/scanout_convert.npk`, `tests/test_scanout_convert.npk` — `AT-FB-12`, `AT-FB-13`

Round 3 (these can run side by side):
- [x] `WP-FB-04` `src/damage/tile_binner.npk` — `AT-FB-06`
- [x] `WP-FB-07` `tests/test_sdf_shadow_parity.npk` — `AT-FB-07`, `AT-FB-08`
- [x] `WP-FB-11` `src/backends/headless_mem.npk` — `AT-FB-14`, `AT-FB-15`
- [x] `WP-FB-13` `src/backends/linux_fbdev.npk` — `AT-FB-16`
- [x] `WP-FB-14` `src/backends/linux_drm_kms.npk` — `AT-FB-17`, `AT-FB-18`

Round 4 (these can run side by side):
- [x] `WP-FB-05` `tests/test_damage_occlusion.npk` — `AT-FB-04..06`
- [x] `WP-FB-12` `tests/test_scanout_cve_bounds.npk` — `AT-FB-02`, `AT-FB-15`
- [x] `WP-FB-15` `src/backends/linux_drm_atomic_flip.npk` — `AT-FB-18`, `AT-FB-19`

Round 5 (these can run side by side):
- [x] `WP-FB-16` `src/api/fb_renderer.npk` — `AT-FB-20`
- [x] `WP-FB-21` `tests/test_drm_struct_abi.npk`, `tests/support/kms_mock.npk` — `AT-FB-16..18`

Round 6 (these can run side by side):
- [x] `WP-FB-17` `src/api/atlas_shelf_fb.npk` — `AT-FB-20`
- [x] `WP-FB-18` `src/api/blur_filter_fb.npk` — `AT-FB-21`
- [x] `WP-FB-19` `src/api/cursor_overlay_fb.npk` — `AT-FB-19`
- [x] `WP-FB-22` `tests/test_vt_switch_restore.npk` — `AT-FB-18`, `AT-FB-19`
- [x] `WP-FB-23` `src/api/perf_counters_fb.npk` — `AT-FB-20`

Round 7:
- [x] `WP-FB-20` `tests/test_golden_scenes.npk`, `scripts/run_headless_golden.sh` — `AT-FB-20..22`

Round 8:
- [x] `WP-FB-24` `tests/bench_1080p_ide_frame.npk` — `AT-FB-22`

Round 9:
- [x] `WP-FB-25` `roadmap/MILESTONES.md` — `AT-FB-01..22`

Round 10:
- [x] `WP-FB-26` `README.md` — `AT-FB-22`


### npkvulkan

Round 1:
- [x] `WP-VK-01` `nitpick.toml`, `src/contracts/handles.npk` (+1) — `AT-VK-01`

Round 2 (these can run side by side):
- [x] `WP-VK-02` `src/contracts/wire_opcodes.npk`, `driver/npkvk_wire_abi.h` — `AT-VK-02`
- [x] `WP-VK-08` `src/memory/tlsf_allocator.npk` — `AT-VK-08`, `AT-VK-09`
- [x] `WP-VK-11` `src/spirv/spirv_builder.npk` — `AT-VK-11`
- [x] `WP-VK-15` `src/sync_graph/hazard_tracker.npk` — `AT-VK-14`

Round 3 (these can run side by side):
- [x] `WP-VK-03` `scripts/verify_seed.sh`, `scripts/build_npk.sh` — `AT-VK-03`
- [x] `WP-VK-04` `driver/vk_dispatch_min.h`, `driver/third_party/vulkan/**` — `AT-VK-04`
- [x] `WP-VK-06` `src/bridge/driver_supervisor.npk` — `AT-VK-06`
- [x] `WP-VK-12` `src/spirv/spirv_validator.npk` — `AT-VK-12`
- [x] `WP-VK-18` `src/encode/cmd_stream.npk` — `AT-VK-16`

Round 4 (these can run side by side):
- [x] `WP-VK-05` `driver/npkvk_drv.c`, `scripts/build_driver.sh` — `AT-VK-05`, `AT-VK-06`
- [x] `WP-VK-07` `src/bridge/shm_arena.npk` — `AT-VK-07`
- [x] `WP-VK-14` `tests/test_spirv_val.npk`, `tests/fixtures_spv.npk` — `AT-VK-11`, `AT-VK-12`, `AT-VK-13`
- [x] `WP-VK-16` `src/sync_graph/render_graph.npk` — `AT-VK-15`
- [x] `WP-VK-19` `src/encode/pipeline_cache.npk` — `AT-VK-17`
- [x] `WP-VK-20` `src/encode/descriptor_table.npk` — `AT-VK-18`
- [x] `WP-VK-28` `src/bridge/telemetry_fault.npk` — `AT-VK-24`

Round 5 (these can run side by side):
- [x] `WP-VK-09` `src/memory/upload_ring.npk` — `AT-VK-10`
- [x] `WP-VK-17` `tests/test_sync2_barriers.npk` — `AT-VK-14`, `AT-VK-15`
- [ ] `WP-VK-31` `src/contracts/video_opcodes.npk`, `driver/npkvk_video_abi.h` (+5) — `AT-VK-26`
- [x] `WP-VK-33` `driver/npkvk_wsi.c` — `AT-VK-19`, `AT-VK-20`, `AT-VK-21`

Round 6 (these can run side by side):
- [x] `WP-VK-10` `tests/test_tlsf_granularity.npk` — `AT-VK-08..10`
- [x] `WP-VK-21` `src/wsi/swapchain_wsi.npk` — `AT-VK-19`, `AT-VK-20`

Round 7:
- [x] `WP-VK-22` `src/wsi/dmabuf_export.npk` — `AT-VK-21`

Round 8:
- [x] `WP-VK-23` `src/api/vulkan_ctx.npk` — `AT-VK-22`

Round 9 (these can run side by side):
- [x] `WP-VK-24` `tests/test_lavapipe_golden.npk`, `tests/bench_ipc_roundtrip.npk` (+1) — `AT-VK-22`, `AT-VK-23`
- [x] `WP-VK-25` `tests/test_driver_fault_survival.npk` — `AT-VK-24`
- [x] `WP-VK-26` `src/spirv/compute_helpers.npk` — `AT-VK-13`
- [x] `WP-VK-32` `src/encode/ycbcr_sampler.npk`, `tests/test_video_ycbcr.npk` — `AT-VK-25`, `AT-VK-26`

Round 10:
- [x] `WP-VK-29` `roadmap/MILESTONES.md` — `AT-VK-01..26`

Round 11:
- [x] `WP-VK-30` `README.md` — `AT-VK-24`


### npkrender-gpu

The GPU renderer. Its shader, pipeline, resource and frame rounds need `npkvulkan`'s facade (`WP-VK-23`).

Round 1:
- [x] `WP-GPU-01` `nitpick.toml`, `src/contracts/gpu_types.npk` (+2) — `AT-GPU-01`, `AT-GPU-02`

Round 2 (these can run side by side):
- [x] `WP-GPU-02` `scripts/build.sh`, `scripts/verify_seed.sh` (+1) — `AT-GPU-02`, `AT-GPU-19`
- [x] `WP-GPU-03` `src/plan/frame_validate.npk` — `AT-GPU-05`
- [x] `WP-GPU-06` `src/vulkan/shaders` (rectangles, gradients, pictures, video, coverage) — `AT-GPU-03`, `AT-GPU-04`
- [x] `WP-GPU-07` `src/vulkan/shaders` (shadows, layers, masks, blurs) — `AT-GPU-03`, `AT-GPU-04`
- [x] `WP-GPU-08` `src/vulkan/shaders` (glyphs) — `AT-GPU-03`, `AT-GPU-04`, `AT-GPU-11`
- [x] `WP-GPU-09` `src/vulkan/shaders` (outlines from their curves) — `AT-GPU-03`, `AT-GPU-04`, `AT-GPU-10`

Round 3 (these can run side by side):
- [x] `WP-GPU-04` `src/plan/frame_plan.npk` — `AT-GPU-06`
- [x] `WP-GPU-10` `src/vulkan/spirv`, `scripts/shaders.sh`, `tests/wp10_shaders.py` — `AT-GPU-03`, `AT-GPU-04`
- [x] `WP-GPU-11` `src/vulkan/pipelines.npk` — `AT-GPU-08`
- [x] `WP-GPU-12` `src/vulkan/pipelines.npk` (text) — `AT-GPU-11`
- [x] `WP-GPU-14` `src/vulkan/pages.npk` — `AT-GPU-09`
- [x] `WP-GPU-17` `src/vulkan/targets.npk` — `AT-GPU-14`, `AT-GPU-15`
- [ ] `WP-GPU-25` `src/device/future_devices.npk` (deferred: skip for the first release) — `AT-GPU-19`

Round 4 (these can run side by side):
- [x] `WP-GPU-05` `tests/wp05_plan.npk` (+1) — `AT-GPU-05`, `AT-GPU-06`
- [x] `WP-GPU-13` `src/vulkan/pipelines.npk` (shaders of widgets) — `AT-GPU-08`, `AT-GPU-12`
- [ ] `WP-GPU-16` `src/vulkan/pages.npk` (external images, done; the decode relay needs `WP-VK-31` and `npkvideo`) — `AT-GPU-16`
- [x] `WP-GPU-18` `src/vulkan/frame_encode.npk` — `AT-GPU-07`, `AT-GPU-08`, `AT-GPU-15`

Round 5 (these can run side by side):
- [x] `WP-GPU-19` `src/plan/blur_plan.npk`, `src/vulkan/frame_encode.npk` (layers) — `AT-GPU-12`, `AT-GPU-13`
- [x] `WP-GPU-20` `src/vulkan/vulkan_device.npk` — `AT-GPU-17`, `AT-GPU-20`

Round 6:
- [x] `WP-GPU-21` `src/api/gpu_renderer.npk` — `AT-GPU-17`, `AT-GPU-19`

Round 7 (these can run side by side):
- [x] `WP-GPU-15` `tests/wp15_pages.py` — `AT-GPU-09`
- [x] `WP-GPU-22` `tests/wp22_pictures.py` — `AT-GPU-07`, `AT-GPU-10..16`, `AT-GPU-18`
- [x] `WP-GPU-23` `tests/wp23_loss.py` — `AT-GPU-17`
- [x] `WP-GPU-24` `tests/wp24_bench.py`, `roadmap/PERF-BASELINE.md` — `AT-GPU-20`

Round 8:
- [x] `WP-GPU-26` `roadmap/MILESTONES.md`, `README.md` — `AT-GPU-01..20`


### npkbus

Round 1:
- [x] `WP-BUS-01` `src/contracts/types_errors.npk` — `AT-BUS-01`

Round 2 (these can run side by side):
- [x] `WP-BUS-02` `scripts/build.sh`, `scripts/verify_seed.sh` (+4) — `AT-BUS-02`
- [x] `WP-BUS-03` `src/wire/signature_align.npk` — `AT-BUS-03`
- [x] `WP-BUS-07` `src/transport/address_sasl.npk` — `AT-BUS-07`
- [x] `WP-BUS-08` `src/transport/scm_socket.npk` — `AT-BUS-08`
- [x] `WP-BUS-23` `src/wire/introspect_xml_gen.npk` — `AT-BUS-12`

Round 3 (these can run side by side):
- [x] `WP-BUS-04` `src/wire/marshaler.npk`, `src/wire/doubles.npk` — `AT-BUS-04`
- [x] `WP-BUS-05` `src/wire/demarshaler.npk`, `src/wire/values.npk` — `AT-BUS-05`, `AT-BUS-06`

Round 4 (these can run side by side):
- [x] `WP-BUS-06` `tests/wp05_wire.npk`, `tests/wp05_wire.py` — `AT-BUS-03..06`, `AT-BUS-22`
- [x] `WP-BUS-09` `src/transport/bus_connection.npk` — `AT-BUS-09`, `AT-BUS-10`
- [x] `WP-BUS-11` `src/desktop/atspi2_types_cache.npk`, `src/desktop/atspi2_text.npk` (+2) — `AT-BUS-11`
- [x] `WP-BUS-17` `tests/player.py`, `tests/desktop.py` (+2) — `AT-BUS-20`
- [x] `WP-BUS-24` (in `wp05_wire` and `wp09_connection`) — `AT-BUS-05`, `AT-BUS-22`
- [x] `WP-BUS-26` (in `wp05_wire` and `wp11_parts`) — `AT-BUS-02`

Round 5 (these can run side by side):
- [x] `WP-BUS-10` `tests/wp09_player.npk`, `tests/wp09_connection.py` (+1) — `AT-BUS-08..10`
- [x] `WP-BUS-12` `src/desktop/atspi2_bridge.npk` — `AT-BUS-12`, `AT-BUS-13`
- [x] `WP-BUS-14` `src/desktop/portal_request_core.npk`, `src/desktop/desktop_events.npk` — `AT-BUS-14`
- [x] `WP-BUS-16` `src/desktop/logind_session.npk` — `AT-BUS-18`, `AT-BUS-19`
- [ ] `WP-BUS-21` `src/desktop/dbus_menu_tray.npk` (deferred: skip for the first release) — `AT-BUS-17`
- [x] `WP-BUS-29` `src/desktop/ime_bus_clients.npk` — `AT-BUS-23`

Round 6 (these can run side by side):
- [x] `WP-BUS-13` `tests/wp12_desktop.npk`, `tests/wp12_atspi.py` (+1) — `AT-BUS-11..13`
- [x] `WP-BUS-15` `src/desktop/xdg_portals.npk`, `src/desktop/notifications.npk` — `AT-BUS-15`, `AT-BUS-16`

Round 7 (these can run side by side):
- [x] `WP-BUS-19` `src/api/npkbus_facade.npk` — `AT-BUS-21`
- [x] `WP-BUS-22` `src/desktop/mpris_inhibit.npk` — `AT-BUS-15`

Round 8 (these can run side by side):
- [x] `WP-BUS-18` `tests/wp15_services.py`, `tests/wp16_real.py` (+1) — `AT-BUS-14..20`
- [x] `WP-BUS-20` `src/api/graceful_degrade.npk` — `AT-BUS-21`
- [x] `WP-BUS-25` `tests/wp25_bench.py`, `roadmap/PERF-BASELINE.md` — `AT-BUS-13`, `AT-BUS-22`

Round 9:
- [x] `WP-BUS-27` `roadmap/MILESTONES.md`, `tests/check_npkbus_plan.py` — `AT-BUS-01..23`

Round 10:
- [x] `WP-BUS-28` `README.md`, `tests/wp28_readme.py` — `AT-BUS-22`


Checkpoints:

- [ ] `R1` framebuffer cutover: headless `FbRenderer` renders the 16 reference scenes and writes PNG and QOI snapshots through `npkimg` and `npkcompress`.
- [ ] `R2` GPU cutover: `VulkanContext` starts its driver, and `npkrender-gpu` renders its 16 golden scenes offscreen on `lavapipe` and exports snapshots.

## Step 5. The scene layer and audio (side by side)

### npkrender-scene

Needs Step 4's two renderers, `npkrender-gpu` and `npkrender-fb`. Its framebuffer path does not wait for the GPU renderer. The glyph work packages (`WP-RGUI-29..36`) need `npktext-shape`'s outline and colour ports and `npkimg`.

Round 1:
- [ ] `WP-RGUI-01` `nitpick.toml`, `src/contracts/ids_caps.npk` (+1) — `AT-RGUI-01`, `AT-RGUI-02`, `AT-RGUI-30`

Round 2 (these can run side by side):
- [ ] `WP-RGUI-02` `scripts/build.sh`, `scripts/verify_seed.sh` (+1) — `AT-RGUI-03`, `AT-RGUI-17`
- [ ] `WP-RGUI-03` `src/scene/scene_builder.npk` — `AT-RGUI-04`, `AT-RGUI-05`
- [ ] `WP-RGUI-04` `src/scene/bounds_rtree.npk` — `AT-RGUI-06`
- [ ] `WP-RGUI-06` `src/assets/asset_ledger.npk` — `AT-RGUI-07`
- [ ] `WP-RGUI-15` `src/api/golden_diff.npk` — `AT-RGUI-18`
- [ ] `WP-RGUI-16` `src/api/frame_pacing_stats.npk` — `AT-RGUI-19`
- [ ] `WP-RGUI-29` `src/glyph/bezier_flatten_q6.npk` — `AT-RGUI-23`

Round 3 (these can run side by side):
- [ ] `WP-RGUI-05` `tests/test_hidpi_edge_snap.npk`, `tests/test_rtree_batching.npk` — `AT-RGUI-02`, `AT-RGUI-06`
- [ ] `WP-RGUI-09` `src/adapters/gpu_lowering.npk` — `AT-RGUI-10`
- [ ] `WP-RGUI-11` `src/adapters/fb_lowering.npk` — `AT-RGUI-13`
- [ ] `WP-RGUI-13` `src/supervisor/failover_engine.npk` — `AT-RGUI-15`, `AT-RGUI-16`
- [ ] `WP-RGUI-30` `src/glyph/ftgrays_aa.npk`, `tools/gen_ft_reference.py` (+1) — `AT-RGUI-23`
- [ ] `WP-RGUI-34` `src/glyph/slug_gpu_compiler.npk` — `AT-RGUI-27`

Round 4 (these can run side by side):
- [ ] `WP-RGUI-31` `src/glyph/ftgrays_aa.npk` — `AT-RGUI-24`
- [ ] `WP-RGUI-32` `src/glyph/colr_compositor.npk` — `AT-RGUI-25`
- [ ] `WP-RGUI-36` `src/glyph/glyph_cache.npk` — `AT-RGUI-08`, `AT-RGUI-28`

Round 5:
- [ ] `WP-RGUI-33` `src/glyph/colr_compositor.npk` — `AT-RGUI-25`, `AT-RGUI-26`

Round 6:
- [ ] `WP-RGUI-07` `src/assets/glyph_bridge.npk` — `AT-RGUI-08`, `AT-RGUI-09`

Round 7 (these can run side by side):
- [ ] `WP-RGUI-08` `src/assets/svg_icon_path.npk` — `AT-RGUI-09`
- [ ] `WP-RGUI-10` `src/adapters/gpu_backend.npk` — `AT-RGUI-11`, `AT-RGUI-12`
- [ ] `WP-RGUI-12` `src/adapters/fb_backend.npk` — `AT-RGUI-14`

Round 8:
- [ ] `WP-RGUI-17` `src/api/gui_renderer.npk` — `AT-RGUI-19`, `AT-RGUI-29`

Round 9 (these can run side by side):
- [ ] `WP-RGUI-18` `src/api/external_surface_mux.npk` — `AT-RGUI-31`
- [ ] `WP-RGUI-19` `src/api/theme_lut_cache.npk` — `AT-RGUI-09`
- [ ] `WP-RGUI-20` `tests/test_gpu_fb_parity.npk`, `scripts/run_backend_parity.sh` — `AT-RGUI-18`, `AT-RGUI-20`
- [ ] `WP-RGUI-22` `tests/test_no_gpu_graceful_boot.npk` — `AT-RGUI-15`
- [ ] `WP-RGUI-23` `tests/test_timed_transform_idle.npk` — `AT-RGUI-05`, `AT-RGUI-22`
- [ ] `WP-RGUI-24` `tests/test_atlas_thrash_pinning.npk` — `AT-RGUI-08`
- [ ] `WP-RGUI-25` `tests/test_window_alpha_caps.npk` — `AT-RGUI-32`
- [ ] `WP-RGUI-26` `tests/bench_ide_workspace_scene.npk` — `AT-RGUI-06`, `AT-RGUI-22`
- [ ] `WP-RGUI-37` `src/api/custom_shader_mux.npk` — `AT-RGUI-33`

Round 10:
- [ ] `WP-RGUI-21` `tests/test_live_hot_failover.npk` — `AT-RGUI-15`, `AT-RGUI-16`, `AT-RGUI-21`

Round 11:
- [ ] `WP-RGUI-27` `roadmap/MILESTONES.md` — `AT-RGUI-01..33`

Round 12:
- [ ] `WP-RGUI-28` `README.md` — `AT-RGUI-22`


### npkrender-scene integration (eight repositories)

Runs alongside the later rounds above.

Round 1:
- [ ] `WP-RINT-01` `integration/workspace_manifest.toml`, `scripts/build_render_stack.sh` — `AT-RINT-01`, `AT-RINT-02`

Round 2 (these can run side by side):
- [ ] `WP-RINT-02` `integration/contracts/golden_corpus_spec.npk` — `AT-RINT-03`
- [ ] `WP-RINT-03` `integration/bridges/pso_cache_zstd.npk` — `AT-RINT-04`
- [ ] `WP-RINT-04` `integration/bridges/img_ledger_upload.npk` — `AT-RINT-05`, `AT-RINT-06`
- [ ] `WP-RINT-06` `integration/bridges/text_slug_ft_bridge.npk` — `AT-RINT-08`, `AT-RINT-09`
- [ ] `WP-RINT-09` `integration/bridges/wayland_dmabuf_shm_mux.npk` — `AT-RINT-12`
- [ ] `WP-RINT-10` `integration/bridges/x11_kms_mux.npk` — `AT-RINT-13`

Round 3 (these can run side by side):
- [ ] `WP-RINT-05` `integration/tests/test_corrupt_media_quarantine.npk` — `AT-RINT-07`
- [ ] `WP-RINT-07` `integration/bridges/colrv1_dual_bridge.npk` — `AT-RINT-10`
- [ ] `WP-RINT-11` `integration/tests/test_chaos_driver_kill.npk` — `AT-RINT-12`, `AT-RINT-13`, `AT-RINT-18`
- [ ] `WP-RINT-12` `integration/parity/golden_16_runner.npk` — `AT-RINT-14..17`

Round 4 (these can run side by side):
- [ ] `WP-RINT-08` `integration/tests/test_multiscript_zoom_theme.npk` — `AT-RINT-09..11`
- [ ] `WP-RINT-13` `integration/parity/hidpi_fractional_audit.npk` — `AT-RINT-16`
- [ ] `WP-RINT-14` `integration/parity/memory_fd_audit.npk` — `AT-RINT-18`, `AT-RINT-19`
- [ ] `WP-RINT-17` `integration/bridges/npkgui_handoff_sdk.npk` — `AT-RINT-01`, `AT-RINT-20`

Round 5 (these can run side by side):
- [ ] `WP-RINT-15` `integration/bench/full_stack_ide_trace.npk` — `AT-RINT-20`
- [ ] `WP-RINT-16` `integration/tests/test_nikos_contracts_all.sh` — `AT-RINT-02`

Round 6:
- [ ] `WP-RINT-18` `scripts/run_r1_to_r5_ci.sh` — `AT-RINT-01..20`

Round 7:
- [ ] `WP-RINT-19` `roadmap/INTEGRATION-LEDGER.md` — `AT-RINT-01..20`

Round 8:
- [ ] `WP-RINT-20` `README-INTEGRATION.md` — `AT-RINT-20`


Checkpoints:

- [ ] `R3` typography on both backends: shaped multi-script text and colour glyphs render through the glyph bridge on the GPU renderer and on the framebuffer.
- [ ] `R4` parity and failover: the 16-scene GPU-against-framebuffer comparison passes, and killing the driver in mid-animation loses no frame.
- [ ] `R5` surface handoff: every transport switch passes against the recording mock `SurfaceTransport`; the live Wayland, X11 and KMS checks are the toolkit's (`AT-TK-04`, `AT-TK-07`, `AT-TK-08`).

### npkaudio

Needs `npkbus` only for real-time priority through rtkit.

Round 1:
- [ ] `WP-AUD-01` Skeleton Init & `PORT-AUD-01` Audio Contracts — `AT-AUD-01`

Round 2 (these can run side by side):
- [ ] `WP-AUD-02` `SpscPcmRing` & `SpscCmdRing` — `AT-AUD-02`, `AT-AUD-06`
- [ ] `WP-AUD-07` Linux Kernel ALSA `/dev/snd` Enumerator & `HW_REFINE`/`HW_PARAMS` — `AT-AUD-05`
- [ ] `WP-AUD-11` `fixed_math`, `Q2.30` Gain/Pan Rampers & `int64` Accumulator — `AT-AUD-09`
- [ ] `WP-AUD-16` Hardened WAV / RF64 Reader & Writer — `AT-AUD-12`
- [ ] `WP-AUD-17` `RFC 9639` FLAC Metadata, Sync, UTF-8 Index & CRC-8/CRC-16 Engine — `AT-AUD-13`
- [ ] `WP-AUD-20` `RFC 3533` Ogg Framing, Page CRC-32 & `RFC 7845` `OpusHead`/`OpusTags` — `AT-AUD-16`

Round 3 (these can run side by side):
- [ ] `WP-AUD-03` Lock-Free `SpscRetireQueue` & Pre-Allocated Voice Arena — `AT-AUD-06`
- [ ] `WP-AUD-04` `AudioClockPage`, Interpolated `MasterAudioClock` & `audible_pts_us` — `AT-AUD-03`
- [ ] `WP-AUD-05` `npkpw_drv.c` `D-149` `NPKDRV03` PipeWire Helper — `AT-AUD-04`
- [ ] `WP-AUD-12` `Q2.30` RBJ Audio-EQ-Cookbook Biquad Filter Bank — `AT-AUD-09`
- [ ] `WP-AUD-13` Optional `flt32` Voice Summer & Input Scrub — `AT-AUD-09`, `AT-AUD-10`
- [ ] `WP-AUD-14` `PolyphaseSrc147x160`, `PolyphaseSrcAny` & `HermiteFractionalSrc` — `AT-AUD-11`
- [ ] `WP-AUD-18` `RFC 9639` FLAC Subframe, `int64` LPC (`1..32`) & Rice/Rice2 Decoder — `AT-AUD-14`
- [ ] `WP-AUD-21` `RFC 6716` Opus Packet Framing, Range Decoder & CELT Decoder — `AT-AUD-17`
- [ ] `WP-AUD-31` AAC-LC Decoder — `AT-AUD-23`

Round 4 (these can run side by side):
- [ ] `WP-AUD-06` Pure-Nitpick `PipeWireShmBackend` — `AT-AUD-04`
- [ ] `WP-AUD-08` Linux ALSA `SW_PARAMS`, `mmap` / `SYNC_PTR` & `CVE-2026-157456` Guard — `AT-AUD-05`, `AT-AUD-07`
- [ ] `WP-AUD-15` 64-Sample Lookahead `TruePeakLimiter64` — `AT-AUD-10`
- [ ] `WP-AUD-19` `RFC 9639` FLAC MD5 Verifier, Sample-Exact Seek & `FlacFixedEncoder` — `AT-AUD-14`, `AT-AUD-15`
- [ ] `WP-AUD-29` `RFC 6716` SILK Decoder & Its Resampler — `AT-AUD-17`

Round 5 (these can run side by side):
- [ ] `WP-AUD-09` ALSA `-EPIPE` / `-ESTRPIPE` / `-ENODEV` Recovery & `WRITEI` Fallback — `AT-AUD-05`
- [ ] `WP-AUD-30` Opus Hybrid Frames, Mode Switching, Concealment, Multistream & Conformance — `AT-AUD-16`, `AT-AUD-17`

Round 6 (these can run side by side):
- [ ] `WP-AUD-10` `OfflineAudioSink` & `AudioBackendRouter` — `AT-AUD-08`
- [ ] `WP-AUD-22` Codec Adversarial Fuzz & Truncated-Stream Quarantine Suite — `AT-AUD-18`

Round 7:
- [ ] `WP-AUD-23` `AudioEngine`, Thread Bodies, Voices & Packet Streams — `AT-AUD-19`

Round 8 (these can run side by side):
- [ ] `WP-AUD-24` Real-Time Priority Request & Device Hot-Plug Events — `AT-AUD-20`
- [ ] `WP-AUD-25` `npkgui` Accessibility Earcons & `npkforge` Build/Test Notification Cues — `AT-AUD-20`

Round 9:
- [ ] `WP-AUD-26` NIKOS & `npkprove` Formal Soundness Gate Across All Ports — `AT-AUD-21`

Round 10:
- [ ] `WP-AUD-27` `-O0` vs `-O2` Deterministic Offline Render & Subnormal CPU Benchmark — `AT-AUD-09`, `AT-AUD-22`

Round 11:
- [ ] `WP-AUD-28` Release Packaging, API Guide & `run_headless_audio_ci.sh` Gate — `AT-AUD-22`


## Step 6. npkgui

### Phase 1: fonts and text layout

Needs `npktext-bidi`, `npktext-shape` (from its `WP-27`), `npkimg` and `npkcompress`. Golden frames (`WP-29`, `WP-23`) need `npkrender-scene`'s `R1` and glyph work packages.

Stage 0 (tracks can run side by side; within a track, in the order listed):
- [ ] `WP-00` `nitpick.toml`, `scripts/build.sh` (+3) — `AT-GUI-01`, `AT-GUI-02`
- [ ] `WP-01` `src/contracts/handles.npk`, `src/contracts/geom_color.npk` (+1) — `AT-GUI-01..03`
- [ ] `WP-02` `src/contracts/foundation_bridge.npk` — `AT-GUI-02`

Stage 1 (tracks can run side by side; within a track, in the order listed):
- [ ] `WP-03` `src/fonts/font_collection.npk` (Track A) — `AT-GUI-04`
- [ ] `WP-04` `src/fonts/fallback_cascade.npk` (Track A) — `AT-GUI-04`, `AT-GUI-05`
- [ ] `WP-05` `src/fonts/fallback_cascade.npk` (Track A) — `AT-GUI-05`
- [ ] `WP-06` `tools/gen_uax14_uax29_tables.py`, `src/text/uax_tables_u18.npk` (Track B) — `AT-GUI-06`
- [ ] `WP-07` `src/text/segmenter_uax14_29.npk` (Track B) — `AT-GUI-06`, `AT-GUI-07`
- [ ] `WP-25` `assets/fonts/*`, `tools/gen_embedded_font.py` (+2) (Track A) — `AT-GUI-22`

Stage 2 (tracks can run side by side; within a track, in the order listed):
- [ ] `WP-08` `src/text/itemizer_shaper.npk` (Track B) — `AT-GUI-08`
- [ ] `WP-09` `src/text/line_breaker_bidi.npk` (Track B) — `AT-GUI-08`, `AT-GUI-09`
- [ ] `WP-10` `src/text/line_breaker_bidi.npk` (Track B) — `AT-GUI-09`
- [ ] `WP-24` `src/fonts/system_fonts.npk` (Track A) — `AT-GUI-21`
- [ ] `WP-28` `tools/gen_uax14_uax29_tables.py`, `src/text/uax29_word_tables_u18.npk` (+1) (Track B) — `AT-GUI-25`

Stage 3 (tracks can run side by side; within a track, in the order listed):
- [ ] `WP-26` `src/text/line_breaker_bidi.npk` (Track B) — `AT-GUI-23`
- [ ] `WP-27` `src/text/fast_path.npk`, `src/text/shape_cache.npk` (Track B) — `AT-GUI-24`
- [ ] `WP-29` `src/text/paragraph_paint.npk` (Track C) — `AT-GUI-26`

Stage 4:
- [ ] `WP-23` `src/bin/npkgui_font_demo.npk`, `tests/verify_golden_frames.py` (+1) — `AT-GUI-19`, `AT-GUI-20`


Checkpoints:

- [ ] `G3` paragraphs: `ParagraphEngine` lays out bidirectional, multi-script text; every layout gate compares numbers, not pixels.
- [ ] `G4` golden frames: laid-out scenes rendered by `npkrender-scene` on a headless target match their stored frames at `-O0` and `-O2`.

### Phase 2: the toolkit

`WP-TK-01` and `WP-TK-02` extend files that Phase 1's `WP-00` creates, so they come after it. Hosts, widgets and the editor can proceed while Phase 1's later stages finish.

Round 1:
- [ ] `WP-TK-01` `nitpick.toml`, `src/contracts/toolkit_ids.npk` (+1) — `AT-TK-01`

Round 2 (these can run side by side):
- [ ] `WP-TK-02` `src/host/platform_trait.npk`, `scripts/verify_seed.sh` — `AT-TK-02`, `AT-TK-03`
- [ ] `WP-TK-07` `src/core/entity_arena.npk` — `AT-TK-09`
- [ ] `WP-TK-17` `src/theme_anim/theme_animator.npk` — `AT-TK-19`
- [ ] `WP-TK-39` `src/contracts/service_hooks.npk` — `AT-TK-29`

Round 3 (these can run side by side):
- [ ] `WP-TK-03` `src/host/wayland_wire.npk` — `AT-TK-04`, `AT-TK-05`, `AT-TK-31`
- [ ] `WP-TK-08` `src/core/view_tree.npk` — `AT-TK-10`
- [ ] `WP-TK-14` `src/input_a11y/ime_clipboard_dnd.npk` — `AT-TK-14`, `AT-TK-16`
- [ ] `WP-TK-33` `tests/test_wcag_contrast_audit.npk` — `AT-TK-19`
- [ ] `WP-TK-37` `src/host/xkb_keymap.npk`, `tools/gen_keysym_tables.py` (+3) — `AT-TK-27`
- [ ] `WP-TK-40` `src/core/bg_work.npk` — `AT-TK-30`

Round 4 (these can run side by side):
- [ ] `WP-TK-04` `src/host/wayland_ime_data.npk` — `AT-TK-06`, `AT-TK-14`
- [ ] `WP-TK-05` `src/host/x11_wire.npk` — `AT-TK-07`, `AT-TK-31`
- [ ] `WP-TK-06` `src/host/kms_evdev_host.npk`, `src/host/headless_host.npk` — `AT-TK-08`
- [ ] `WP-TK-09` `src/layout/flexbox_q6.npk` — `AT-TK-11`
- [ ] `WP-TK-13` `src/input_a11y/hit_focus_keymap.npk` — `AT-TK-15`
- [ ] `WP-TK-15` `src/input_a11y/access_tree.npk` — `AT-TK-17`, `AT-TK-18`

Round 5 (these can run side by side):
- [ ] `WP-TK-10` `src/layout/grid_q6.npk` — `AT-TK-12`
- [ ] `WP-TK-11` `src/layout/virtual_viewport.npk` — `AT-TK-13`, `AT-TK-33`
- [ ] `WP-TK-16` `tests/test_async_clipboard_dos.npk`, `tests/test_access_tree_diffs.npk` — `AT-TK-16..18`
- [ ] `WP-TK-18` `src/widgets/primitives_containers.npk` — `AT-TK-20`
- [ ] `WP-TK-30` `tests/test_wayland_x11_wire_fuzz.npk` — `AT-TK-03..07`
- [ ] `WP-TK-41` `src/widgets/text_edit_core.npk`, `src/widgets/text_area.npk` — `AT-TK-32`

Round 6 (these can run side by side):
- [ ] `WP-TK-12` `tests/test_flexbox_grid_taffy.npk` — `AT-TK-11..13`
- [ ] `WP-TK-19` `src/widgets/controls_forms.npk` — `AT-TK-20`, `AT-TK-32`
- [ ] `WP-TK-20` `src/widgets/nav_overlays.npk` — `AT-TK-21`, `AT-TK-31`
- [ ] `WP-TK-21` `src/widgets/data_views.npk` — `AT-TK-21`
- [ ] `WP-TK-22` `src/widgets/piece_table_rope.npk` — `AT-TK-22`, `AT-TK-33`
- [ ] `WP-TK-38` `src/widgets/window_frame.npk` — `AT-TK-28`

Round 7:
- [ ] `WP-TK-23` `src/widgets/code_editor_anvil.npk` — `AT-TK-22`, `AT-TK-23`, `AT-TK-32`

Round 8 (these can run side by side):
- [ ] `WP-TK-24` `tests/test_virtual_1m_editor.npk` — `AT-TK-13`, `AT-TK-22`, `AT-TK-23`, `AT-TK-33`
- [ ] `WP-TK-25` `src/app/render_bridge.npk` — `AT-TK-24`

Round 9:
- [ ] `WP-TK-26` `src/app/application.npk` — `AT-TK-24`, `AT-TK-25`, `AT-TK-31`

Round 10 (these can run side by side):
- [ ] `WP-TK-27` `src/app/inspector_hud.npk` — `AT-TK-18`, `AT-TK-24`
- [ ] `WP-TK-28` `src/app/anvil_shell_demo.npk` — `AT-TK-25`
- [ ] `WP-TK-31` `tests/test_occlusion_zero_spin.npk` — `AT-TK-05`

Round 11 (these can run side by side):
- [ ] `WP-TK-29` `tests/test_anvil_ide_dogfood.npk`, `scripts/run_ide_headless_suite.sh` — `AT-TK-24..26`
- [ ] `WP-TK-32` `tests/test_relayout_boundary_perf.npk` — `AT-TK-10`

Round 12:
- [ ] `WP-TK-34` `scripts/build_all.sh` — `AT-TK-01`, `AT-TK-26`

Round 13:
- [ ] `WP-TK-35` `roadmap/MILESTONES.md` — `AT-TK-01..33`

Round 14:
- [ ] `WP-TK-36` `README.md` — `AT-TK-26`


First thing on a real screen: a window with text needs `npktext-bidi`, `npktext-shape` to `WP-27`, `npkrender-fb` to `WP-FB-17`, `npkrender-scene`'s framebuffer path with its glyph work packages (`WP-RGUI-01..07`, `11..13`, `17`, `29..34`, `36`), Phase 1 above, and from this table the contracts, the reactor, one host (Wayland is the best specified) and one widget that shows text. Aim agents at that path before widening; it exercises almost every port between the repositories while little has been built on top of them.

## Step 7. Wave F1: desktop services, icons and shaders into the toolkit

Needs `npkbus`, `npksvg`, `npkshader` and the toolkit's hooks (`PORT-TK-15`, `WP-TK-39`).

Round 1:
- [ ] `WP-F1I-01` `integration_f1/workspace_f1.toml`, `scripts/build_f1_stack.sh` — `AT-F1I-01`, `AT-F1I-02`

Round 2 (these can run side by side):
- [ ] `WP-F1I-02` `integration_f1/contracts/f1_bridge_types.npk` — `AT-F1I-03`
- [ ] `WP-F1I-03` `integration_f1/shaders/builtin_ui.npksl`, `scripts/gen_builtin_shaders.sh` — `AT-F1I-04`, `AT-F1I-05`

Round 3 (these can run side by side):
- [ ] `WP-F1I-04` `integration_f1/bridges/custom_shader_widget_mux.npk` — `AT-F1I-06`, `AT-F1I-07`
- [ ] `WP-F1I-06` `integration_f1/bridges/svg_asset_icon_widget.npk` — `AT-F1I-08`, `AT-F1I-09`
- [ ] `WP-F1I-09` `integration_f1/bridges/epoll_bus_a11y_adapter.npk` — `AT-F1I-12`, `AT-F1I-13`
- [ ] `WP-F1I-12` `integration_f1/bridges/logind_kms_evdev_boot.npk` — `AT-F1I-16`

Round 4 (these can run side by side):
- [ ] `WP-F1I-05` `integration_f1/tests/test_custom_shader_failover.npk` — `AT-F1I-06`, `AT-F1I-07`
- [ ] `WP-F1I-07` `integration_f1/assets/build_anvil_icons.sh` — `AT-F1I-10`
- [ ] `WP-F1I-10` `integration_f1/bridges/portal_theme_dialog_adapter.npk` — `AT-F1I-14`, `AT-F1I-15`
- [ ] `WP-F1I-13` `integration_f1/tests/test_logind_vt_switch_e2e.npk` — `AT-F1I-16`

Round 5 (these can run side by side):
- [ ] `WP-F1I-08` `integration_f1/tests/test_svg_zoom_theme_hit.npk` — `AT-F1I-09..11`
- [ ] `WP-F1I-11` `integration_f1/tests/test_portal_a11y_e2e.npk` — `AT-F1I-12..15`

Round 6:
- [ ] `WP-F1I-14` `integration_f1/tests/test_f1_anvil_chaos.npk` — `AT-F1I-17`, `AT-F1I-18`

Round 7:
- [ ] `WP-F1I-15` `scripts/verify_f1_nikos.sh` — `AT-F1I-02`

Round 8:
- [ ] `WP-F1I-16` `scripts/run_f1_m1_to_m4_ci.sh` — `AT-F1I-01..18`

Round 9:
- [ ] `WP-F1I-17` `roadmap/WAVE-F1-LEDGER.md` — `AT-F1I-01..18`

Round 10:
- [ ] `WP-F1I-18` `README-WAVE-F1.md` — `AT-F1I-18`


Checkpoints:

- [ ] `F1-M1` shaders compiled ahead of time for both backends.
- [ ] `F1-M2` vector icons from `npksvg` in the asset ledger.
- [ ] `F1-M3` portals, settings and the screen-reader tree over `npkbus`.
- [ ] `F1-M4` rootless KMS through logind, and the 12-repository failover test.

## Step 8. npkvideo and npktest-ui (side by side)

### npkvideo

Needs `npkrender-scene` (and through it `npkrender-gpu`'s decode relay), type definitions from `npkvulkan` and `npkaudio`, `npkimg` and `npkcompress`. It does not need `npkgui`.

Round 1:
- [ ] `WP-VID-01` `nitpick.toml`, `src/contracts/media_types.npk` — `AT-VID-01`

Round 2 (these can run side by side):
- [ ] `WP-VID-02` `src/contracts/frame_packet.npk` — `AT-VID-01`
- [ ] `WP-VID-18` `src/sync_api/subtitle_webvtt.npk` — `AT-VID-20`

Round 3 (these can run side by side):
- [ ] `WP-VID-03` `scripts/build.sh`, `scripts/verify_seed.sh` (+1) — `AT-VID-02`
- [ ] `WP-VID-04` `src/demux/isobmff_mp4.npk` — `AT-VID-03`, `AT-VID-04`
- [ ] `WP-VID-05` `src/demux/matroska_webm.npk` — `AT-VID-05`, `AT-VID-06`
- [ ] `WP-VID-07` `src/bitstream/h264_hevc_quarantine.npk` — `AT-VID-07`, `AT-VID-08`
- [ ] `WP-VID-08` `src/bitstream/av1_obu_quarantine.npk` — `AT-VID-09`, `AT-VID-10`
- [ ] `WP-VID-10` `src/decode_hw/vulkan_video_packets.npk` — `AT-VID-11`
- [ ] `WP-VID-14` `src/color_sw/yuv_simd_convert.npk` — `AT-VID-16`
- [ ] `WP-VID-17` `src/sync_api/av_clock_reorder.npk` — `AT-VID-18`, `AT-VID-19`
- [ ] `WP-VID-35` `src/sync_api/decode_recovery.npk`, `tests/test_decode_recovery.npk` — `AT-VID-22`

Round 4 (these can run side by side):
- [ ] `WP-VID-06` `tests/test_mp4_mkv_cve_corpus.npk` — `AT-VID-03..06`
- [ ] `WP-VID-09` `tests/test_dpb_rps_tile_quarantine.npk` — `AT-VID-07..10`
- [ ] `WP-VID-12` `src/decode_hw/linux_v4l2_m2m.npk` (deferred: skip for the first release) — `AT-VID-14`, `AT-VID-15`
- [ ] `WP-VID-15` `src/color_sw/sw_intra_fallback.npk` — `AT-VID-17`
- [ ] `WP-VID-22` `src/demux/streaming_ring_source.npk` — `AT-VID-04`
- [ ] `WP-VID-24` `src/sync_api/seek_keyframe_index.npk` — `AT-VID-27`
- [ ] `WP-VID-28` `tests/test_nikos_video_proofs.sh` — `AT-VID-02`
- [ ] `WP-VID-31` `src/bitstream/h264_slice_dpb.npk`, `tests/test_h264_picture_state.npk` (+1) — `AT-VID-25`
- [ ] `WP-VID-32` `src/bitstream/hevc_slice_rps.npk`, `tests/test_hevc_picture_state.npk` (+1) — `AT-VID-25`
- [ ] `WP-VID-33` `src/bitstream/av1_frame_state.npk`, `tests/test_av1_frame_state.npk` (+1) — `AT-VID-25`
- [ ] `WP-VID-34` `src/bitstream/vp9_frame_state.npk`, `tests/test_vp9_frame_state.npk` (+1) — `AT-VID-25`

Round 5 (these can run side by side):
- [ ] `WP-VID-11` `src/decode_hw/vulkan_video_client.npk`, `tests/test_vulkan_decode_md5.npk` — `AT-VID-12`, `AT-VID-13`, `AT-VID-26`
- [ ] `WP-VID-13` `tests/test_v4l2_ioctl_abi.npk` (deferred: skip for the first release) — `AT-VID-14`
- [ ] `WP-VID-16` `tests/test_bt709_bt2020_simd_parity.npk` — `AT-VID-16`, `AT-VID-17`
- [ ] `WP-VID-23` `src/color_sw/qoi_lz4_recorder.npk` — `AT-VID-17`
- [ ] `WP-VID-25` `tests/test_demux_bitstream_fuzz_50k.npk` — `AT-VID-24`
- [ ] `WP-VID-27` `tests/bench_1080p_4k_yuv_simd.npk` — `AT-VID-16`

Round 6:
- [ ] `WP-VID-19` `src/sync_api/video_player.npk` — `AT-VID-21`, `AT-VID-22`

Round 7 (these can run side by side):
- [ ] `WP-VID-20` `src/sync_api/dmabuf_cpu_mmap_fallback.npk` (deferred: skip for the first release) — `AT-VID-15`
- [ ] `WP-VID-21` `tests/test_av_sync_and_gpu_failover.npk`, `scripts/run_headless_media_ci.sh` — `AT-VID-18..23`

Round 8:
- [ ] `WP-VID-26` `tests/test_fd_dmabuf_leak_audit.npk` — `AT-VID-23`

Round 9:
- [ ] `WP-VID-29` `roadmap/MILESTONES.md` — `AT-VID-01..13`, `AT-VID-16..27`

Round 10:
- [ ] `WP-VID-30` `README.md` — `AT-VID-24`


### npktest-ui

Needs `npkgui`'s `HeadlessTestHost` (`WP-TK-06`). Build it as soon as the toolkit has widgets to test, so the later repositories can use it.

Round 1:
- [ ] `WP-TUI-01` Skeleton Init, Test Fonts & Contracts — `AT-TUI-01`

Round 2 (these can run side by side):
- [ ] `WP-TUI-02` `FakeAsync` Microsecond Virtual Clock & Ticker Registry — `AT-TUI-02`, `AT-TUI-23`
- [ ] `WP-TUI-10` `64x64` `u64x4` SIMD Tile Equality Cull & Active-Tile Dirty Map — `AT-TUI-09`

Round 3 (these can run side by side):
- [ ] `WP-TUI-03` Zero-`/dev/shm` Headless `npkrender-fb` Surface Host — `AT-TUI-03`, `AT-TUI-05`
- [ ] `WP-TUI-06` In-Process Access-Snapshot Semantic Tree Query — `AT-TUI-06`
- [ ] `WP-TUI-11` Integer Kotsarenko & Ramos YIQ Perceptual Metric — `AT-TUI-10`

Round 4 (these can run side by side):
- [ ] `WP-TUI-04` Headless Mesa `lavapipe` Offscreen `VkImage` Readback Host — `AT-TUI-04`
- [ ] `WP-TUI-07` Multi-Button Pointer, Smooth Drag, Wheel & Fractional HiDPI Injector — `AT-TUI-07`
- [ ] `WP-TUI-12` Vytautas Vyšniauskas (2009) `3x3` Anti-Aliased Slope Detector — `AT-TUI-11`
- [ ] `WP-TUI-15` W3C May-2021 (`0.04045`) `Q24` sRGB Luminance & Contrast Auditor — `AT-TUI-13`
- [ ] `WP-TUI-18` Per-Frame AT-SPI2 Bitset & Role-Naming Verifier — `AT-TUI-16`

Round 5 (these can run side by side):
- [ ] `WP-TUI-08` XKB Keyboard Chord, Paste & IME Preedit Driver — `AT-TUI-07`, `AT-TUI-08`
- [ ] `WP-TUI-13` `8x8` Sliding-Window Failure Density, Tile Mean & 8-Bit Wang SSIM — `AT-TUI-10`, `AT-TUI-11`
- [ ] `WP-TUI-16` WCAG 2.2 SC 2.5.8 (`24x24` + Circle Spacing) & SC 2.5.5 (`44x44`) Solver — `AT-TUI-14`

Round 6 (these can run side by side):
- [ ] `WP-TUI-05` Dual-Backend (`npkrender-fb` <-> `npkrender-gpu` on `lavapipe`) Lockstep Harness — `AT-TUI-04`, `AT-TUI-11`
- [ ] `WP-TUI-09` Declarative `(Locator, Action, Expect)` Scenario Step Builder — `AT-TUI-06`, `AT-TUI-19`
- [ ] `WP-TUI-14` `openat2` Confined Golden Store & 3-Panel Heatmap Writer — `AT-TUI-12`, `AT-TUI-19`, `AT-TUI-25`
- [ ] `WP-TUI-17` WCAG 2.2 SC 2.4.7 / 2.4.11 / 2.4.12 Focus Rules & SC 2.4.13 `2px`-Perimeter Auditor — `AT-TUI-15`
- [ ] `WP-TUI-19` Modal-Aware Finite `Tab` / `Shift+Tab` Focus-Ring Cycle Prover — `AT-TUI-16`
- [ ] `WP-TUI-20` Lockstep `UiStateMachine` & Deterministic PRNG Action Generator — `AT-TUI-17`

Round 7:
- [ ] `WP-TUI-21` Paired-Event Trace Shrinker — `AT-TUI-17`

Round 8 (these can run side by side):
- [ ] `WP-TUI-22` Mid-Frame Fault Injector (helper `SIGKILL` / `SIGSTOP`, bus-peer loss) — `AT-TUI-18`
- [ ] `WP-TUI-23` `.npkreplay` Failure Bundle & Reproducer Generator — `AT-TUI-18`, `AT-TUI-20`, `AT-TUI-24`

Round 9:
- [ ] `WP-TUI-24` Injection-Safe Markdown Report & `AF_UNIX`-Only Watch Stream — `AT-TUI-19`

Round 10:
- [ ] `WP-TUI-25` Parallel `npktest-ui` CLI Runner, Shard Balancer & JUnit/JSON Summary — `AT-TUI-20`, `AT-TUI-22`, `AT-TUI-25`

Round 11:
- [ ] `WP-TUI-26` NIKOS & `npkprove` Formal Soundness Gate Across All 12 Ports — `AT-TUI-21`

Round 12:
- [ ] `WP-TUI-27` Cross-Distro Determinism & `64 MiB` `/dev/shm` Container Stress Suite — `AT-TUI-03`, `AT-TUI-05`, `AT-TUI-22`

Round 13:
- [ ] `WP-TUI-28` Release Packaging, Authoring Guide & `run_headless_selftest_ci.sh` — `AT-TUI-22`


## Step 9. npkterm and npkdocview (side by side), then Wave F3

### npkterm

Round 1:
- [ ] `WP-TRM-01` Skeleton Init & `16`-Byte `TermCell` Contracts — `AT-TRM-01`

Round 2 (these can run side by side):
- [ ] `WP-TRM-05` Total-Function 14-State VT500 + UTF-8 DFA — `AT-TRM-04`
- [ ] `WP-TRM-20` Procedural Pixel-Exact Box-Drawing, Block, Braille & Powerline Synthesizer — `AT-TRM-16`
- [ ] `WP-TRM-27` PTY Exec Trampoline `npkterm-ptyexec` — `AT-TRM-23`

Round 3 (these can run side by side):
- [ ] `WP-TRM-02` Zero-Libc Linux `/dev/ptmx` + `TIOCGPTPEER` Spawner — `AT-TRM-02`, `AT-TRM-23`
- [ ] `WP-TRM-06` Bounded `CsiParams32` (`:` Subparams) & `64 KiB` OSC/DCS/APC Framing — `AT-TRM-04`
- [ ] `WP-TRM-07` `CVE-2026-26982` Paste/Drop Sanitizer & Multiline Confirm — `AT-TRM-05`

Round 4 (these can run side by side):
- [ ] `WP-TRM-03` pidfd Child Monitor, Session Teardown & `TIOCSWINSZ` Pixel/Cell Resizer — `AT-TRM-02`
- [ ] `WP-TRM-08` Zero-Reflection Query Firewall & `OSC 52` Write-Only Toast Policy — `AT-TRM-06`
- [ ] `WP-TRM-09` `CSI n b` (`REP`) Clamper & `DECSET 2026` `100 ms` Sync Watchdog — `AT-TRM-07`
- [ ] `WP-TRM-10` Primary + Alternate (`DECSET 1049`) Grids & Cursor/Scroll-Region Engine — `AT-TRM-08`

Round 5 (these can run side by side):
- [ ] `WP-TRM-04` `256 KiB` Coalesced Non-Blocking PTY Reader & Write Ring — `AT-TRM-03`
- [ ] `WP-TRM-11` Unicode 18 `wcwidth` & `RowClusterPool` UAX #29 Grapheme Side-Table — `AT-TRM-09`
- [ ] `WP-TRM-15` Kitty Keyboard Protocol (`CSI > flags u`) & Dual 16-Deep Stacks — `AT-TRM-12`
- [ ] `WP-TRM-17` `GHSA-mhff-mv4q-fp63` Pre-Alloc Kitty Graphics Validator & `npkimg` Atlas — `AT-TRM-13`
- [ ] `WP-TRM-18` `OSC 133` (`A/B/C/D`) Semantic Prompts & Zero-DNS `OSC 7` CWD — `AT-TRM-14`

Round 6 (these can run side by side):
- [ ] `WP-TRM-12` Logical-Line Soft-Wrap Reflow & Selection Anchor Preservation — `AT-TRM-10`
- [ ] `WP-TRM-16` SGR `1006` Cell/Pixel (`1016`) Mouse, `DECSET 2004` & `2048` In-Band Resize — `AT-TRM-12`
- [ ] `WP-TRM-19` Unspoofed `OSC 8` Hyperlinks & `npkc`/`NIKOS`/`npkprove` Diagnostic Scanner — `AT-TRM-15`
- [ ] `WP-TRM-21` Row-Dirty `npkrender-scene` Renderer & Cell Glyph Mapper — `AT-TRM-17`

Round 7 (these can run side by side):
- [ ] `WP-TRM-13` `Lz4ScrollbackRing` (`2,048` Hot + `100,000` `npkcompress` Cold Rows, `PORT-TRM-07`) — `AT-TRM-11`
- [ ] `WP-TRM-28` Selection Model & Copy-Text Extraction — `AT-TRM-10`, `AT-TRM-24`

Round 8:
- [ ] `WP-TRM-14` Incremental Scrollback Substring Search & Match Highlighter — `AT-TRM-11`

Round 9:
- [ ] `WP-TRM-22` `TerminalAnvil` (`npkgui` Widget, `PORT-TRM-11`), `TermEvent` & Accessibility Tree — `AT-TRM-18`, `AT-TRM-19`

Round 10:
- [ ] `WP-TRM-23` Standalone `npkterm-app` Binary & Live `npkrender-gpu -> npkrender-fb` Failover — `AT-TRM-20`

Round 11:
- [ ] `WP-TRM-24` NIKOS & `npkprove` Formal Soundness Gate Across All 11 Ports — `AT-TRM-21`

Round 12:
- [ ] `WP-TRM-25` `10,000,000`-Byte Adversarial Fuzz, Recorded `vttest` Replays & `-O0 == -O2` Gate — `AT-TRM-04`, `AT-TRM-08`, `AT-TRM-21`

Round 13:
- [ ] `WP-TRM-26` Release Packaging, `npkforge` Integration Guide & `run_headless_term_ci.sh` — `AT-TRM-14`, `AT-TRM-22`


### npkdocview

Its math layout needs `npktext-shape`'s `PORT-SHAPE-15`.

Round 1:
- [ ] `WP-DOC-01` Skeleton Init & AST Contracts — `AT-DOC-01`

Round 2 (these can run side by side):
- [ ] `WP-DOC-02` CommonMark `0.31.2` Phase-1 Open-Block Container & Leaf Parser — `AT-DOC-02`
- [ ] `WP-DOC-04` `O(N)` §6.2 Modulus-3 Inline Emphasis & `RUSTSEC-2026-0433` Guard — `AT-DOC-02`, `AT-DOC-03`
- [ ] `WP-DOC-06` Zero-Regex Nitpick-First Code Highlighter & `HL4` Trojan-Source Guard — `AT-DOC-06`
- [ ] `WP-DOC-07` Bounded TeX Math Lexer & Atom Parser — `AT-DOC-07`
- [ ] `WP-DOC-08` Zero-Copy OpenType 1.9.1 `MATH` (`0x4D415448`) Table Parser — `AT-DOC-08`
- [ ] `WP-DOC-13` Fenced ```` ```npkdag ```` / ```` ```mermaid ```` Subset Parser & `DagDelta` Interface — `AT-DOC-11`, `AT-DOC-24`
- [ ] `WP-DOC-16` `SeriesStore`, Min/Max Pyramid, `Q26.6` `LTTB` & `M4` (`first/min/max/last`) Downsamplers — `AT-DOC-13`

Round 3 (these can run side by side):
- [ ] `WP-DOC-03` GFM Extensions: Pipe Tables, Task Lists, Footnotes & `[!NOTE]` Alerts — `AT-DOC-02`
- [ ] `WP-DOC-09` `'math'` Script & `'ssty'` / `'flac'` / `'dtls'` GSUB Shaping Bridge — `AT-DOC-08`
- [ ] `WP-DOC-14` Sugiyama Passes 1–3: Cycle Breaker, Tight Ranker & 24-Sweep Barycenter — `AT-DOC-11`

Round 4 (these can run side by side):
- [ ] `WP-DOC-05` Incremental Re-Parse for Live `120 Hz` Markdown Preview — `AT-DOC-05`
- [ ] `WP-DOC-10` `Q26.6` Knuth/OpenType Box Solver: Fractions, Radicals & Scripts — `AT-DOC-09`
- [ ] `WP-DOC-15` Sugiyama Pass 4: Brandes-Köpf `O(\|V\|+\|E\|)` Alignment & Edge Router — `AT-DOC-12`
- [ ] `WP-DOC-29` Raw HTML Tag Mapper & Link/URL Policy — `AT-DOC-04`, `AT-DOC-23`

Round 5 (these can run side by side):
- [ ] `WP-DOC-11` Stretchy Delimiters, `GlyphAssembly` (`ot_math_extender_cycles_q6`) & Matrices — `AT-DOC-09`, `AT-DOC-10`
- [ ] `WP-DOC-17` Interactive Scientific Chart & `npkprove` Proof-DAG Pan/Zoom/Tooltip Renderer — `AT-DOC-12`, `AT-DOC-13`, `AT-DOC-24`
- [ ] `WP-DOC-20` Confined Local Images (`npksvg`, `npkimg`) & Host Embed Slots — `AT-DOC-04`, `AT-DOC-15`

Round 6 (these can run side by side):
- [ ] `WP-DOC-12` Resolution-Independent Math Display-List Emitter (`npkrender-gpu` Slug + `npkrender-fb`) — `AT-DOC-10`
- [ ] `WP-DOC-18` BiDi-Aware Paragraph + Inline Math/Code Line Wrapper — `AT-DOC-14`

Round 7:
- [ ] `WP-DOC-19` Two-Pass `Q26.6` Auto-Sizing GFM Table & Callout Card Layout — `AT-DOC-14`

Round 8:
- [ ] `WP-DOC-21` `50,000`-Block Virtualized Viewport Index — `AT-DOC-16`

Round 9 (these can run side by side):
- [ ] `WP-DOC-22` Semantic Light/Dark/High-Contrast Editorial Themes — `AT-DOC-15`
- [ ] `WP-DOC-23` Cross-Block Rich Selection (`Copy Plain / Copy Markdown / Copy TeX`) & Find-in-Doc — `AT-DOC-17`, `AT-DOC-18`

Round 10:
- [ ] `WP-DOC-24` `DocViewAnvil`, `ProofDagInspectorAnvil` & Outline Sidebar — `AT-DOC-18`, `AT-DOC-20`

Round 11:
- [ ] `WP-DOC-25` `Role.DocumentWeb`, `Role.Table` & Spoken `Role.Math` Accessibility Tree — `AT-DOC-19`

Round 12:
- [ ] `WP-DOC-26` NIKOS & `npkprove` Formal Soundness Gate Across All 13 Ports — `AT-DOC-21`

Round 13:
- [ ] `WP-DOC-27` `100,000`-Document Adversarial Fuzz & `-O0 == -O2` Layout Determinism Suite — `AT-DOC-02`, `AT-DOC-03`, `AT-DOC-21`

Round 14:
- [ ] `WP-DOC-28` Release Packaging, `npkforge` Guide & `run_headless_docview_ci.sh` Gate — `AT-DOC-04`, `AT-DOC-22`


### Wave F3: media, terminal and documents into one workbench

Built after `npkdocview`, as a package of its own in `npkgui/src/f3_bridge/`.

Round 1:
- [ ] `WP-F3I-01` 16-Repo Workspace `nitpick.toml` & Unified `epoll` Mux — `AT-F3I-01`, `AT-F3I-02`

Round 2 (these can run side by side):
- [ ] `WP-F3I-02` Container Audio Feeder & `audio_master_clock_us` Lip-Sync — `AT-F3I-03`
- [ ] `WP-F3I-06` `TerminalAnvil` `epoll` Host, X11/Wayland Clipboard & IME Bridge — `AT-F3I-08`
- [ ] `WP-F3I-10` `CodeEditorAnvil` <-> `DocViewAnvil` Live `120 Hz` Spec & `MATH` Split Preview — `AT-F3I-12`

Round 3 (these can run side by side):
- [ ] `WP-F3I-03` Zero-Copy `ExternalSurface` Binding & `route_video_present_path` — `AT-F3I-04`, `AT-F3I-05`
- [ ] `WP-F3I-07` `OSC 133` Build Task Runner & `resolve_diag_target_line` IDE Jump — `AT-F3I-09`
- [ ] `WP-F3I-09` Inline Terminal `npkimg` Asset & Plot Inspector (`Kitty Graphics`) — `AT-F3I-11`
- [ ] `WP-F3I-12` `1,000,000`-Point `LTTB`/`M4` Live Audio, Frame-Time & Memory Telemetry Pane — `AT-F3I-14`

Round 4 (these can run side by side):
- [ ] `WP-F3I-04` `VideoViewAnvil` Controls, BiDi `WebVTT` Overlay & `npksvg` Transport Icons — `AT-F3I-06`
- [ ] `WP-F3I-11` Interactive `npkprove` / NIKOS Proof-DAG Inspector — `AT-F3I-13`

Round 5 (these can run side by side):
- [ ] `WP-F3I-05` `npkbus` MPRIS2 Media Controls & XDG `org.freedesktop.portal.Inhibit` — `AT-F3I-07`
- [ ] `WP-F3I-13` Deterministic `QOI-Stream + LZ4` UI Replay Recorder & `DocView` Inline Player — `AT-F3I-15`
- [ ] `WP-F3I-15` Unified `npkbus` AT-SPI2 Accessibility Tree — `AT-F3I-16`

Round 6 (these can run side by side):
- [ ] `WP-F3I-08` Safe `OSC 8` -> `npkbus` `OpenURI` Portal & Build Completion Earcons — `AT-F3I-10`
- [ ] `WP-F3I-14` Global Theme Synchronization (`npkbus` XDG `color-scheme` Across All 16 Repos) — `AT-F3I-12`

Round 7:
- [ ] `WP-F3I-16` Turnkey 4-Pane `npkworkbench-demo` & Simultaneous Dual-Daemon Chaos Test — `AT-F3I-05`, `AT-F3I-17`

Round 8:
- [ ] `WP-F3I-17` Cross-Repo NIKOS & `npkprove` Formal Contract Verification Suite — `AT-F3I-18`

Round 9:
- [ ] `WP-F3I-18` Master 16-Repository Headless Linux CI Runner & Wave `F4` Handoff Guide — `AT-F3I-18`


## Step 10. npkforge, then the Wave F4 capstone

### npkforge

Its editor work starts when `npkgui`'s `WP-TK-22` and `WP-TK-23` are done, so those two are worth doing early in Step 6. Lines marked "waits on" need a toolchain prerequisite from Step 0.2.

Round 1:
- [ ] `WP-IDE-01` Skeleton Init & Protocol Contracts — `AT-IDE-01`

Round 2 (these can run side by side):
- [ ] `WP-IDE-02` Document Model, Markers & Summary Conformance (needs `WP-TK-22`) — `AT-IDE-02`, `AT-IDE-03`
- [ ] `WP-IDE-07` `SYS_getdents64` (`217`) `.gitignore`-Pruned Scanner — `AT-IDE-07`
- [ ] `WP-IDE-37` Bounded JSON Reader/Writer & TOML Reader — `AT-IDE-29`

Round 3 (these can run side by side):
- [ ] `WP-IDE-03` Decoration, Inlay, Block, Gutter & Fold Providers (needs `WP-TK-23`) — `AT-IDE-04`
- [ ] `WP-IDE-05` Restartable Lexers (Nitpick, C, TOML, JSON From `npkdocview`; Markdown, LLVM IR Here) &… (needs `WP-DOC-06`) — `AT-IDE-05`
- [ ] `WP-IDE-08` Parent-Dir `SYS_inotify_init1` (`294`) Watcher — `AT-IDE-08`

Round 4 (these can run side by side):
- [ ] `WP-IDE-04` Language-Aware Editing Commands & Cross-Buffer Transactions — `AT-IDE-04`
- [ ] `WP-IDE-09` Pure-Nitpick Read-Only `.git` Index/HEAD Reader & Gutter Diff Bars — `AT-IDE-09`
- [ ] `WP-IDE-10` `100,000`-File Fuzzy Picker & Workspace Symbol Switcher — `AT-IDE-10`
- [ ] `WP-IDE-38` Document Store: Load, Save, Encodings, Large Files, Change on Disk & Recovery Journal — `AT-IDE-30`, `AT-IDE-31`

Round 5 (these can run side by side):
- [ ] `WP-IDE-06` `IdeCodeEditorAnvil`: Composition on `CodeEditorAnvil` & Diff Review View — `AT-IDE-06`
- [ ] `WP-IDE-11` Project-Wide Search & Transactional Multi-File Replace Preview (waits on `EXT-IDE-10`) — `AT-IDE-10`
- [ ] `WP-IDE-22` SHA-256 Hash-Pinned `WorkspaceTrustLedger` & Untrusted Safe Mode — `AT-IDE-16`
- [ ] `WP-IDE-39` Settings, Key Bindings, Command Registry & Session Restore — `AT-IDE-32`

Round 6:
- [ ] `WP-IDE-23` Allowlisted-`envp` `execve(2)` Tool Runner, `spawn_piped` & Task Runner — `AT-IDE-17`, `AT-IDE-24`

Round 7 (these can run side by side):
- [ ] `WP-IDE-12` Byte-Exact `Content-Length` LSP 3.17 Transport, Lifecycle & Encoding Negotiator — `AT-IDE-11`
- [ ] `WP-IDE-17` Race-Free DAP State Machine & `threads` Compliance (waits on `EXT-IDE-06`) — `AT-IDE-14`

Round 8 (these can run side by side):
- [ ] `WP-IDE-13` Capability-Driven Document Sync, Semantic Tokens & Language Features (waits on `EXT-IDE-01`) — `AT-IDE-11`
- [ ] `WP-IDE-18` Rootless Linux Yama `PR_SET_PTRACER` (`0x59616D61`) & `gdb`/`lldb-dap` Driver — `AT-IDE-14`

Round 9 (these can run side by side):
- [ ] `WP-IDE-14` `openat2`-Confined Transactional `workspace/applyEdit` — `AT-IDE-12`
- [ ] `WP-IDE-15` `12` Custom `nitpick/*` LSP Extensions & Live `npkdocview` Hover Cards (waits on `EXT-IDE-02`) — `AT-IDE-12`
- [ ] `WP-IDE-16` Format on Save Through the Language Server — `AT-IDE-13`
- [ ] `WP-IDE-19` `failsafe` Trap Catcher & `.npk` Source Mapping (waits on `EXT-IDE-05`) — `AT-IDE-15`
- [ ] `WP-IDE-40` File Explorer & Editor Chrome — `AT-IDE-33`

Round 10 (these can run side by side):
- [ ] `WP-IDE-20` Nitpick Slice, Algebraic `pick`/`enum` & Fixed-Point Watch Variable Inspector (deferred) (deferred: skip for the first release; waits on `EXT-IDE-05`) — `AT-IDE-15`
- [ ] `WP-IDE-21` Call-Stack, Function-Breakpoint, Register, Memory Hex & Disassembly Panes — `AT-IDE-15`
- [ ] `WP-IDE-24` `$XDG_RUNTIME_DIR` `0600` `AF_UNIX` + `SO_PEERCRED` (`0x11`) MCP Server (waits on `EXT-IDE-02`, `EXT-IDE-03`) — `AT-IDE-18`
- [ ] `WP-IDE-27` Content-Addressed `LiveProofGutter` (`can_elide_proof_obligation`, `PORT-IDE-12`) (waits on `EXT-IDE-02`) — `AT-IDE-20`

Round 11 (these can run side by side):
- [ ] `WP-IDE-25` Human-Gated Virtual Diff Review & Dotfile/Root Jail (`mcp_uds_request_allowed`) — `AT-IDE-19`
- [ ] `WP-IDE-28` Inline Counterexample Valuation Ghosts & `rlimit` Budget Bars — `AT-IDE-21`

Round 12 (these can run side by side):
- [ ] `WP-IDE-26` MCP Chat & Session Audit Pane for External Harnesses (`agy`/`codex`/`claude`) — `AT-IDE-18`, `AT-IDE-19`
- [ ] `WP-IDE-29` Streaming `npkprove-kernel` (`LRAT` / `Alethe-NPK`) & NIKOS Domain Inspector (deferred) (deferred: skip for the first release; waits on `EXT-IDE-07`, `EXT-IDE-05`, `EXT-IDE-02`) — `AT-IDE-21`
- [ ] `WP-IDE-30` Bidirectional `IdeCodeEditorAnvil` <-> `npkdocview` Sugiyama-BK Proof-DAG Sync — `AT-IDE-22`

Round 13:
- [ ] `WP-IDE-31` Embedded `npktest-ui` Visual Golden, WCAG 2.2 & `.npkreplay` Scrubber Pane — `AT-IDE-23`

Round 14:
- [ ] `WP-IDE-32` `120 Hz` Docking Workbench Shell, Command Palette & Start-Up — `AT-IDE-06`, `AT-IDE-24`, `AT-IDE-25`

Round 15 (these can run side by side):
- [ ] `WP-IDE-33` Full-Workbench Linux `Orca` AT-SPI2 & `npkaudio` Accessibility Earcons — `AT-IDE-25`
- [ ] `WP-IDE-34` Simultaneous `SIGKILL` (`npkvk_drv` + `npkpw_drv` + `nitpickd`) Crash-Recovery Gate — `AT-IDE-26`

Round 16:
- [ ] `WP-IDE-35` NIKOS Soundness Gate, Security-Class Regression Suite & Performance Baseline — `AT-IDE-27`

Round 17:
- [ ] `WP-IDE-36` Self-Hosting Dogfood Release (`npkforge` Editing & Checking Itself) & Headless CI — `AT-IDE-28`


### Wave F4 capstone

Round 1:
- [ ] `WP-F4I-01` 18-Repository Root `Npkfile` & `nitpick.toml` Lockstep Manifest — `AT-F4I-01`

Round 2 (these can run side by side):
- [ ] `WP-F4I-02` Unified `FakeAsync` Clock Hook Across `npkgui`, `npkterm` & Media — `AT-F4I-02`
- [ ] `WP-F4I-07` `npkc`/`npkrt` `failsafe` -> Yama DAP -> `IdeCodeEditorAnvil` Bridge — `AT-F4I-09`
- [ ] `WP-F4I-08` Streaming `npkmake` + `npkprove-kernel` + `NIKOS` -> `npkforge` Bridge — `AT-F4I-10`
- [ ] `WP-F4I-09` `npkcee` (`ncc`) + `npkld` Compilation of `npkvk_drv.c` & `npkpw_drv.c` — `AT-F4I-11`

Round 3:
- [ ] `WP-F4I-03` Cross-Repo Perceptual Golden Suite (`npksvg`, `npkdocview` `MATH`, `npkterm` Glyphs) — `AT-F4I-03`, `AT-F4I-04`

Round 4 (these can run side by side):
- [ ] `WP-F4I-04` Ecosystem-Wide WCAG 2.2 AA & AT-SPI2 Gate — `AT-F4I-05`
- [ ] `WP-F4I-05` Embedded `npktest-ui` Visual & `.npkreplay` Pane Inside `npkforge` — `AT-F4I-06`

Round 5 (these can run side by side):
- [ ] `WP-F4I-06` MCP `ide.test.run_ui`, `nitpick.build.run_gated` & `nitpick.verify.z3` Closed Loop — `AT-F4I-07`, `AT-F4I-08`
- [ ] `WP-F4I-10` `npkshader` AOT Build Integration in `npkmake` & Live Shader Hot-Reload in `npkforge` — `AT-F4I-12`

Round 6:
- [ ] `WP-F4I-11` `npktest-ui` Full-Workbench E2E Suite Driving `npkforge` — `AT-F4I-13`

Round 7 (these can run side by side):
- [ ] `WP-F4I-12` Paired-Event Stateful UI Fuzzing & Multi-Daemon `SIGKILL` Chaos Matrix — `AT-F4I-14`, `AT-F4I-15`
- [ ] `WP-F4I-13` End-to-End 2025–2026 Security Red-Team Corpus Across All 18 Repos — `AT-F4I-08`, `AT-F4I-16`
- [ ] `WP-F4I-15` `120 Hz` Full-Stack Latency & `< 35 MiB` Footprint Benchmark Gate — `AT-F4I-13`

Round 8:
- [ ] `WP-F4I-14` 18-Repository Memory, FD (`DMA-BUF`/`memfd`/`pidfd`/`inotify`) & `64 MiB` `/dev/shm` Lea… — `AT-F4I-15`

Round 9:
- [ ] `WP-F4I-16` 23-Blueprint / 18-Repo NIKOS & `npkprove` Formal Soundness Gate — `AT-F4I-17`

Round 10:
- [ ] `WP-F4I-17` Reproducible Linux Desktop Packaging (`.tar.zst` via `npkcompress`, XDG `.desktop` & Ico… — `AT-F4I-18`

Round 11:
- [ ] `WP-F4I-18` Master `run_capstone_linux_ci.sh` Gate & Self-Hosting Signoff — `AT-F4I-18`


## Done

- [ ] `scripts/run_capstone_linux_ci.sh` passes on a clean machine, and every `SKIPPED` line it prints is listed with the tool or device it needs.
