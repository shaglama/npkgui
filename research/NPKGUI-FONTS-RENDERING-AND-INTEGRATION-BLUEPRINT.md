Model: Neon
Date: 2026-12-27
Project: `npkgui` (Phase 1: Fonts, Layout, Rasterization & 5-Repo Master Integration Blueprint)
Target Repository: `https://github.com/shaglama/npkgui` (initial commit `80aed381ba3041943b40c06ec264bff1e59d4cfc`, `Apache-2.0`)
Foundation Repositories Integrated: `npkcompress` (`e934f11`), `npkimg` (`91ed846`), `npktext-bidi` (`389a115`), `npktext-shape` (`c7bd6c3`)
Mandate: `safety > correctness > performance > all else` (`100% --extra-picky=no-wildx`, zero-libc, zero-float deterministic `Q26.6`/`Q16.16` CPU rasterizer + public-domain Slug 2026 GPU curve compiler, Z3/`npkprove` + NIKOS `SAFE`)

# `npkgui` Fonts, Rendering & 5-Repository Integration Master Blueprint

## 1. Executive Architectural Mandate & 5-Repository Ecosystem Map

This document is the master integration and execution blueprint tying Nitpick's four GUI foundation libraries—**`npkcompress`**, **`npkimg`**, **`npktext-bidi`**, and **`npktext-shape`**—into Phase 1 (Typography, Rich-Text Paragraph Layout, Analytical & GPU Vector Rasterization, Linear-Light Compositing, and Zero-Libc Display Surfaces) of **`shaglama/npkgui`** (initial commit `80aed381ba3041943b40c06ec264bff1e59d4cfc`, `Apache-2.0`).

Together, the five repositories comprise **`128` granular Work Packages, `56` frozen cross-module Ports, and `106` machine-checkable Acceptance Gates** authored 100% in `--extra-picky=no-wildx` Nitpick with zero C/C++ runtime dependencies (`runtime/npkrt.ll` only):

| Tier | Live GitHub Repository (`HEAD` SHA) | Blueprint in `RESEARCH` | WPs / Ports / Gates | Core Responsibility & Exported Cross-Repo Ports |
| :--- | :--- | :--- | :--- | :--- |
| **Tier 1A** | [`shaglama/npkcompress`](https://github.com/shaglama/npkcompress) (`e934f11`) | `NPKCOMPRESS-MASTER-BLUEPRINT.md` | `26` WPs / `11` Ports / `22` Gates | Sans-I/O `DEFLATE`/`zlib`/`gzip`, `LZW`, `Brotli` (`122,784`-B RFC 7932 dict), `Zstd` (RFC 8878), `LZ4`, `CRC-32`/`Adler-32`/`XXH32`/`XXH64`. Exports **`PORT-CMP-11`** -> wires directly into `PORT-IMG-03` & `PORT-SHAPE-03`. |
| **Tier 1B** | [`shaglama/npktext-bidi`](https://github.com/shaglama/npktext-bidi) (`389a115`) | `NPKTEXT-BIDI-MASTER-BLUEPRINT.md` | `18` WPs / `9` Ports / `18` Gates | Unicode 18.0.0 UAX #9 Rev 52 (`<22 KiB` RODATA trie, `O(N)` isolates, 63-slot `BD16` brackets, `L1..L4` line reorder, split caret, Trojan Source `CVE-2021-42574` & `HL4` code mode). Exports **`PORT-BIDI-01..09`**. |
| **Tier 2A** | [`shaglama/npkimg`](https://github.com/shaglama/npkimg) (`91ed846`) | `NPKIMG-MASTER-BLUEPRINT.md` | `28` WPs / `12` Ports / `22` Gates | `PNG` 3rd Ed/`APNG`/`cICP`, `WebP` (RFC 9649), `JPEG` (integer Loeffler IDCT + Exif), `GIF`, `BMP`/`ICO`/`CUR` (hotspots), `QOI`, `Netpbm`/`TGA`, `sRGB<->Q16.16 Linear` LUTs, resampler, Shelf/Guillotine `AtlasPacker`. Exports **`PORT-IMG-01..12`**. |
| **Tier 2B** | [`shaglama/npktext-shape`](https://github.com/shaglama/npktext-shape) (`c7bd6c3`) | `NPKTEXT-SHAPE-MASTER-BLUEPRINT.md` | `32` WPs / `14` Ports / `24` Gates | Zero-copy SFNT/TTC/WOFF1/WOFF2 parser, integer `F2Dot14` variable fonts, `GSUB`/`GPOS`/`GDEF`, Ragel-free Indic2/USE/Arabic/SEA/Emoji DFAs, `glyf`/`CFF2` `OutlineCmd` & cycle-safe `COLRv1` `ColorPaintCmd`. Exports **`PORT-SHAPE-01..14`**. |
| **Tier 3** | [`shaglama/npkgui`](https://github.com/shaglama/npkgui) (`80aed38`) | **This Document** | `24` WPs / `10` Ports / `20` Gates | `FontCollection` fallback, Unicode 18.0.0 **UAX #14** line breaking + **UAX #29** graphemes, two-tier unwrapped/wrapped layout cache, zero-float `Q26.6` `ftgrays` analytical + LCD rasterizer, `COLRv1` compositor, **Slug 2026** GPU curve packer, epoch-pinned glyph atlas, linear-light `Bgra8Premul` blitter, Wayland `wl_shm` / X11 `MIT-SHM` & headless golden-frame harness. |

### Parallel Multi-Agent Dispatch Topology Across All 5 Repositories

Because `npkimg` (`PORT-IMG-03`), `npktext-shape` (`PORT-SHAPE-03`), and `npkgui` (`PORT-GUI-01`) define thin Stage-0 mock/seed contract adapters, **you do NOT have to build these 5 repositories sequentially**! Up to **5 repo-level seats** (`one writer per repo`) can execute simultaneously from Day 1, locking together across four clean integration milestones (`G1..G4`):

- **Milestone `G1` (Compression Cutover)**: `npkcompress` reaches `WP-24` (`PORT-CMP-11`, the facade that exports the `npkimg` and `npktext-shape` adapters) -> `npkimg` swaps its `PORT-IMG-03` seed for `npkcompress`, and `npktext-shape` swaps its `PORT-SHAPE-03` `WOFF1`/`WOFF2`/`SVG ` hook for `npkcompress` (`AT-CMP-19`, `AT-CMP-20`).
- **Milestone `G2` (Color-Bitmap Strike Cutover)**: `npkimg` reaches `WP-26` (`PORT-IMG-12` facade over the PNG, JPEG and resampler ports) -> `npktext-shape` wires `CBDT`/`CBLC` and `sbix` embedded PNG/JPEG strikes directly into `npkimg::decode_font_bitmap_strike` (`AT-IMG-20`).
- **Milestone `G3` (Rich-Text Paragraph Cutover)**: `npktext-bidi` reaches `WP-16` (`PORT-BIDI-07..09`) and `npktext-shape` reaches `WP-30` (`PORT-SHAPE-13..14`) -> `npkgui`'s `ParagraphEngine` wires live UAX #9 + `HL4` + UAX #14/`UNSAFE_TO_BREAK` scissor-cutting + multi-script shaping.
- **Milestone `G4` (Golden-Frame & Live Wayland/X11 Signoff)**: `npkgui` renders deterministic `-O0 == -O2` SHA-256-verified `Bgra8Premul` golden frames (serialized to `.png`/`.qoi` via `npkimg` + `npkcompress`) and opens live zero-libc Wayland (`wl_shm` `memfd_create`) & X11 (`MIT-SHM`) smoke-test windows.

---

## 2. Mandatory Nitpick Language, Build & Keyword Guardrails (All 5 Repos)

In addition to the Nitpick rules documented in the four foundation blueprints (`mod:<name>;`, `=` + `;` on `struct`/`enum`/`trait`/`impl`, `;` on every `enum` variant, `#[derive(Copy)]` on nested enums per `D-327`, `NIL` instead of `void`, no explicit `Result<T>` return wrappers, `raw` vs `relay`, `(*)` `pick` wildcard, exhaustive 14-arm `failsafe` per `D-179`, `exit` only in `main`/`failsafe`, zero recursion, mandatory `decreases` on loops, and `SROA -> ikos-pp -> ikos-analyzer` for NIKOS), **live compiler verification against `npkc` (`3f8b455`, `LEXICAL_REFERENCE.md` §4's 170-word keyword table) surfaced an extra high-value guardrail for typography/GUI code**:

- **Strict 170-Keyword Identifier Ban (`DEF-235` / `NITPICK-PARSE-001`)**: In Nitpick, **kernel & collection/type keywords cannot be used as variable, parameter, struct-field, function, or module names anywhere**! In typography and graphics code, agents routinely reach for `gid` (glyph ID), `buffer`, `range`, `result`, `end`, `old`, `limit`, `unit`, `fd`, `uid`, `pid`, `tid`, `drop`, `stack`, or `error`:
  - **FORBIDDEN IDENTIFIERS**: `gid` (POSIX group-ID keyword!), `uid`, `pid`, `tid`, `fd`, `buffer`, `range`, `array`, `simd`, `complex`, `result`, `old`, `end`, `when`, `then`, `till`, `fall`, `where`, `give`, `defaults`, `discard`, `move`, `relay`, `limit`, `unit`, `opaque`, `assoc`, `sealed`, `hidden`, `in`, `is`, `is_err`, `any`, `trit`, `nit`, `drop`, `stack`, `error`.
  - **MANDATORY SAFE SPELLINGS**: Use `glyph_id` or `gl_id` (never `gid`), `glyph_buf` or `buf` (never `buffer`), `span` or `byte_range` (never `range`), `out_val` or `res` (never `result`), `end_off` or `hi` (never `end`), `prev` (never `old`), `max_ticks` or `limits` (never `limit`).
- **Signed-to-Unsigned Casts (`NITPICK-TYPE-009`)**: Converting `int64` to `uint64` (even after clamping `>= 0`) requires explicit `x =>! uint64` because `int64`'s static type domain includes negative numbers.

---

## 3. Five Practitioner Integration Traps Solved by Design in `npkgui`

Drawing directly on 2025–2026 field postmortems across **Linebender (`Parley` + `Fontations`/`Skrifa` + `HarfRust` + `Vello`/`Glifo`)**, **`cosmic-text`**, and **Zed (`gpui`)**:

1. **Monotonic Font Registry & Variation-Keyed `ShapePlan` Cache**:
   - *The Trap*: Unloading/replacing a `FontId` or mutating variable-font (`wght`/`opsz`) coordinates without keying `ShapePlan` by normalized `F2Dot14` coordinates causes stale `FeatureVariations` (`rvrn`) lookups or dangling table views (`HarfRust` `ShapePlanKey` invariant); continuous spring-zoom animations fold float scale into `font_size` and allocate 60+ distinct atlas glyphs per frame (`vello/glifo` scale-thrash bug).
   - *`npkgui` Rule*: `FontCollection` is **append-only monotonic** per epoch (`FontId`s are never recycled mid-session). `ShapePlanKey` hashes `(font_id, script_tag, lang_tag, dir, feature_hash, f2dot14_coords_hash)`. Animated scale transforms scale quad vertices (or switch to the **Slug 2026** direct curve shader) rather than re-rasterizing fractional `ppem` every frame.
2. **Epoch-Locked Current-Frame Atlas Pinning (Lessons of `Vello #2156` / `#2157`)**:
   - *The Trap*: Rendering a dense CJK + Emoji paragraph overflows the glyph atlas mid-frame; naive LRU evicts glyphs queued earlier in the *same* unsubmitted frame, corrupting the top of the screen with wrong glyphs! Vello hit a related bug: only *encoding* a scene marked its glyphs as used, so a scene encoded once and rendered repeatedly lost its glyphs to age-based eviction.
   - *`npkgui` Rule*: Every `AtlasEntry` records `last_used_epoch: int64`, updated in **every frame that draws the glyph**, including frames that replay a cached layout or draw list without rebuilding it. During frame `E`, `can_evict_atlas_slot(slot.last_used_epoch, E)` returns `true` **iff `slot.last_used_epoch + 1 < E`** (live-verified `SAFE` in Section 8!). If all slots on existing pages are pinned by frame `E` (`>= E - 1`), `npkgui` allocates an overflow `AtlasPage` (up to `GuiLimits.max_atlas_pages`) or blits oversized glyphs (`> 256 px`) directly via scanline scratch without touching the atlas.
3. **Subpixel Phase Cache Cap (`4 x 1` Quarter-Pixel Bins, Collapsed `> 48 px`)**:
   - *The Trap*: `4 x 4` X/Y subpixel bins (`cosmic-text`) bloat atlas RAM by `16x`, even on large `72 px` headings where `0.25 px` phase shifts are imperceptible.
   - *`npkgui` Rule*: Horizontal UI text aligns baselines to integer rows (`1` Y phase) and quantizes fractional X positions into **`4` quarter-pixel phases (`0, 0.25, 0.50, 0.75 px`)** for `font_px <= 48`, automatically collapsing `eff_phase = 0` when `size_q6 > 48 * 64` (`3072`), packed into a single collision-free `uint64` `GlyphCacheKey` (`pack_glyph_cache_key` in Section 8). The key's `16`-bit `font_id` field has no room for variation coordinates, so it holds an id interned per `(FontId, normalized F2Dot14 coordinates)`; two instances of one variable font never share it.
4. **Single Canonical Y-Up -> Y-Down Boundary Matrix (`COLRv1` & Outline Consistency)**:
   - *The Trap*: OpenType `glyf`/`CFF`/`COLRv1`, `CBDT` `bearingY`, and `sbix` `originOffsetY` are **Y-up**, whereas GUI screen coordinates (`Q26.6`) are **Y-down**. Flipping Y only on output vertices without conjugating `COLRv1` affine transforms inverts sweep-gradient angles, skews, and clip boxes.
   - *`npkgui` Rule*: Apply a **single root transform** `M_root = Translate(origin_x, baseline_y) * Scale(ppem / upem, -ppem / upem)` at `OutlineSink` / `ColorPaintSink` entry so every downstream flattener, `ftgrays` cell accumulator, `COLRv1` gradient vector, and atlas bounding box operates purely in top-down screen `Q26.6`.
5. **Color-Font Priority Waterfall, `0xFFFF` Foreground Palette & `sbix`/`CBDT` Origin Rules**:
   - *`npkgui` Waterfall*: (1) `COLRv1` -> (2) `COLRv0` -> (3) `SVG ` -> (4) `sbix` / `CBDT` bitmap strikes -> (5) Monochrome outline (`glyf` / `CFF` / `CFF2`).
   - In `COLRv0`/`v1`, `palette_index == 0xFFFFu16` resolves dynamically to the span's active `fg_color` (and keys the cached color-glyph entry by `fg_color` **only** when `uses_foreground_0xffff == true`!).
   - In `CBDT`, raw 32-bit bitmaps are BGRA premultiplied **in sRGB-encoded space**, which is what `Bgra8Premul` means across this stack, so a 1:1 strike blits as it is; PNG strikes decode via `npkimg` and downscale in linear light (`PORT-IMG-11` Mitchell-Netravali) from the smallest strike `>= target_ppem`. In `sbix`, honor the OpenType rule: if the glyph has a `glyf` contour, `(originOffsetX, originOffsetY)` is relative to `(xMin, yMin)`; if contourless, relative to the glyph origin `(0, 0)`.

---

## 4. `npkgui` Phase-1 Architecture & Frozen 10-Port Contract (`PORT-GUI-01..10`)

### 4.1 Repository Directory Tree (`shaglama/npkgui` — Fonts & Rendering Foundation)

```text
npkgui/
├── LICENSE                              # Existing Apache-2.0 (commit 80aed38) + Slug 2026 MIT/Apache attribution note
├── README.md                            # 5-repo integration map, rendering pipeline & headless golden tests
├── nitpick.toml                         # Dependencies: npkcompress, npkimg, npktext-bidi, npktext-shape; LLVM 20.1.8
├── tools/
│   └── gen_uax14_uax29_tables.py        # Offline generator: Unicode 18.0.0 LineBreak.txt (LB12a/BA/HH fixes), EastAsianWidth.txt, UnicodeData.txt, GraphemeBreakProperty.txt, emoji-data.txt & DerivedCoreProperties.txt (InCB, GB9c fix) -> src/text/uax_tables_u18.npk
├── scripts/
│   ├── build.sh                         # Out-of-tree --extra-picky=no-wildx 5-repo static builder
│   ├── verify_seed.sh                   # Phase-0 seed + -O0/-O2 parity + NIKOS SAFE gate
│   └── run_golden_frames.sh             # Headless Bgra8Premul -> PNG/QOI SHA-256 golden-frame regression runner
├── src/
│   ├── contracts/
│   │   ├── handles.npk                  # PORT-GUI-01: FontStackId, ParagraphId, GlyphCacheId, SurfaceId, WindowId (int64, 0 = NO_*)
│   │   ├── geom_color.npk               # PORT-GUI-01: PointQ26_6, RectQ26_6, RectPx, AffineQ16, ColorSrgb8, ColorLinearQ16, GuiLimits, TickBudget
│   │   └── foundation_bridge.npk        # PORT-GUI-02: Typed bindings to PORT-CMP-11, PORT-IMG-01..12, PORT-BIDI-01..09, PORT-SHAPE-01..14
│   ├── fonts/
│   │   ├── font_collection.npk          # PORT-GUI-03: Append-only FontCollection, CSS-style weight/width/slope matcher, WOFF/WOFF2/TTF/OTF/TTC loader
│   │   └── fallback_cascade.npk         # PORT-GUI-03: Script + cmap/UVS cascading fallback resolver + synthetic `[XXXX]` hex-tofu generator for `.notdef`
│   ├── text/
│   │   ├── uax_tables_u18.npk           # Unicode 18.0.0 <28 KiB RODATA tries for UAX #29 (GB1..GB999, revised GB9c InCB) & UAX #14 (revised LB12a)
│   │   ├── segmenter_uax14_29.npk       # PORT-GUI-04: Linear-time Extended Grapheme Cluster & UAX #14 Mandatory/Allowed/Emergency break iterator
│   │   ├── itemizer_shaper.npk          # PORT-GUI-05: Intersects `(BidiRun x ScriptRun x StyleSpan x FallbackFontId)` -> unwrapped ShapedPara + GPUI 2-epoch cache
│   │   └── line_breaker_bidi.npk        # PORT-GUI-05: Greedy + Knuth-Plass wrapper using `UNSAFE_TO_BREAK` O(1) scissor-cut + `npktext-bidi::reorder_line` (L1+L2) + SplitCaret/Selection/HL4!
│   ├── raster/
│   │   ├── bezier_flatten_q6.npk        # PORT-GUI-06: Y-up -> Y-down root matrix + iterative stack De Casteljau quad/cubic flattener (`0.25 px` integer flatness) + optional linear stem darkening
│   │   ├── ftgrays_aa.npk               # PORT-GUI-06: Zero-float `ftgrays`-class signed-trapezoid `cover`+`area` analytical `R8Unorm` rasterizer + active-span 5-tap FIR `[8,77,86,77,8]/256` LCD subpixel rasterizer!
│   │   ├── colr_compositor.npk          # PORT-GUI-07: Iterative depth-64 `COLRv0`/`COLRv1` `Q16.16` linear/radial/sweep (`atan2_q16`) gradient & Porter-Duff compositor + `CBDT`/`sbix` strike scaler
│   │   └── slug_gpu_compiler.npk        # PORT-GUI-08: Public-Domain **Slug 2026** GPU Bézier packer (`RGBA16I` curve texels + `RG16UI` 2-ch band tables + dynamic 0.5-px dilation vertex emitter + WGSL/GLSL shaders)
│   ├── cache_blit/
│   │   ├── glyph_atlas_cache.npk        # PORT-GUI-09: `uint64` `pack_glyph_cache_key` (`<=48px` 4x1 subpixel phase), separate `R8Unorm` & `Bgra8Premul` `npkimg` Shelf atlases, epoch-pinned LRU eviction (`slot_epoch + 1 < curr_epoch`)
│   │   └── linear_blitter.npk           # PORT-GUI-09: `simd<int32,4>` gamma-correct linear-light `R8Unorm` & RGB/BGR LCD text blitter, `Bgra8Premul` sprite/9-slice/rounded-rect compositor
│   ├── platform/
│   │   ├── headless_golden.npk          # PORT-GUI-10: Deterministic zero-display `Bgra8Premul` surface -> `npkimg` PNG/QOI exporter + `lib/nhash.npk` SHA-256 frame verifier
│   │   └── linux_wl_x11_shm.npk         # PORT-GUI-10: Zero-libc Linux Wayland (`memfd_create` + `wl_shm` `ARGB8888`) & X11 (`MIT-SHM`) live smoke-test window presenter
│   ├── seed/
│   │   └── npkgui_font_seed.npk            # Phase-0 executable contract & NIKOS proof harness
│   └── bin/
│       └── npkgui_font_demo.npk         # Headless golden-sheet generator & optional `--wayland`/`--x11` interactive multilingual typography showcase
└── tests/
    ├── check_npkgui_plan.py             # 5-repo port compatibility & zero-collision track verifier
    └── verify_golden_frames.py          # Runs `-O0` vs `-O2` SHA-256 bit-exactness across 12 multilingual / COLRv1 / Split-Caret / HL4 golden scenes
```

### 4.2 Frozen 10-Port Contract Table (`PORT-GUI-01..10`)

| Port ID | Subsystem Boundary | Owner WP | Contract Surface (`src/` Path) | Upstream / Downstream Wiring |
| :--- | :--- | :--- | :--- | :--- |
| `PORT-GUI-01` | Core `int64` Handles, `PointQ26_6`, `AffineQ16`, `ColorLinearQ16`, `GuiLimits`, `TickBudget` | `WP-01` | `src/contracts/{handles,geom_color}.npk` | All `npkgui` tracks |
| `PORT-GUI-02` | 5-Repo Foundation Bridge (`npkcompress`, `npkimg`, `npktext-bidi`, `npktext-shape` bindings) | `WP-02` | `src/contracts/foundation_bridge.npk` | Bridges `PORT-CMP-11`, `PORT-IMG-01..12`, `PORT-BIDI-01..09`, `PORT-SHAPE-01..14` |
| `PORT-GUI-03` | Append-Only `FontCollection` (`TTF`/`OTF`/`TTC`/`WOFF`/`WOFF2`) & Cascading Fallback + Hex Tofu | `WP-05` | `src/fonts/{font_collection,fallback_cascade}.npk` | Consumes `npkcompress` + `npktext-shape` |
| `PORT-GUI-04` | Unicode 18.0.0 **UAX #29** Extended Grapheme & **UAX #14** Line-Break Segmenter (`GB9c` & `LB12a` rev) | `WP-07` | `src/text/{uax_tables_u18,segmenter_uax14_29}.npk` | Feeds Paragraph Engine & Cursor Editing |
| `PORT-GUI-05` | Rich-Text Itemizer, `UNSAFE_TO_BREAK` Scissor-Cut Wrapper, `L1+L2` Visual Line Layout & Split Caret | `WP-10` | `src/text/{itemizer_shaper,line_breaker_bidi}.npk` | Consumes `PORT-BIDI-07..09` & `PORT-SHAPE-13..14` |
| `PORT-GUI-06` | Zero-Float `Q26.6` Bézier Flattener, `ftgrays` Analytical `R8Unorm` & 5-Tap FIR LCD Rasterizer | `WP-13` | `src/raster/{bezier_flatten_q6,ftgrays_aa}.npk` | Consumes `PORT-SHAPE-08` `OutlineCmd` |
| `PORT-GUI-07` | Iterative Depth-64 `COLRv0`/`v1` Linear-Light Gradient/Blend Compositor & `CBDT`/`sbix` Strike Scaler | `WP-15` | `src/raster/colr_compositor.npk` | Consumes `PORT-SHAPE-09` & `PORT-IMG-07/11` |
| `PORT-GUI-08` | Public-Domain **Slug 2026** Direct GPU Bézier Curve & 2-Ch Band Texture Compiler + Shaders | `WP-17` | `src/raster/slug_gpu_compiler.npk` | Optional resolution-independent GPU text tier |
| `PORT-GUI-09` | Epoch-Pinned `uint64`-Keyed Glyph Atlas (`PORT-IMG-12`) & `simd<int32,4>` Linear-Light `Bgra8Premul` Blitter | `WP-20` | `src/cache_blit/{glyph_atlas_cache,linear_blitter}.npk` | Consumes `PORT-IMG-04` & `PORT-IMG-12` |
| `PORT-GUI-10` | Headless SHA-256 Golden-Frame Exporter (`PNG`/`QOI`) & Zero-Libc Wayland `wl_shm` / X11 `MIT-SHM` Presenter | `WP-22` | `src/platform/{headless_golden,linux_wl_x11_shm}.npk` | Consumes `PORT-IMG-05/07`, `lib/nhash.npk`, raw `sys()` |

---

## 5. Deep Technical Specifications: Rasterization, Layout & GPU Slug 2026

### 5.1 Complete Rich-Text Paragraph Dataflow (`PORT-GUI-03..05`)

For every paragraph in `npkgui` (or `nitpick-ide`'s code editor):
1. **Bidi & Security Pass (`npktext-bidi`)**: Call `analyze_paragraph` (`P1..I2`, or `HL4` token-isolated code mode for source editors) once per paragraph edit, obtaining `ParaId` + `SpoofFlags` (`CVE-2021-42574` badge overlays).
2. **Unicode 18.0.0 Segmentation (`PORT-GUI-04`)**: Compute bitsets of **UAX #29** extended grapheme cluster boundaries (incorporating Unicode 18.0.0's revised context-free `GB9c` `InCB=Linker` rule and `Indic_Conjunct_Break`, read from `DerivedCoreProperties.txt`) and **UAX #14** break opportunities (incorporating Unicode 18.0.0's revised `LB12a` forbidding breaks between `BA` and `GL`, `EN DASH`/`FIGURE DASH -> BA`, and `SOFT HYPHEN -> HH`).
3. **Run Itemization & Cascading Font Fallback (`PORT-GUI-03`, `WP-08`)**:
   - Intersect logical `BidiLevel` spans × Unicode `Script` spans (resolving `Common`/`Inherited` against enclosing/preceding strong scripts while keeping paired punctuation matched!) × `TextStyleSpan` (`font_stack`, `size_q6`, `variation_coords`, `fg_color`, `features`).
   - Within each item, probe `FontCollection` (`cmap` Format 12/4 + Format 14 UVS) cluster-by-cluster so base + combining marks + variation selectors **always stay in the same fallback face**! Any unmapped scalar receives `ResolvedFont.SyntheticHexTofu` (a crisp procedural 4-hex-digit `[XXXX]` vector glyph so missing characters remain readable and debuggable).
4. **Unwrapped Shaping & Two-Tier Resize Cache (`WP-09..10`)**:
   - Shape each itemized run via `npktext-shape` (`ClusterLevel.MonotoneCharacters`), caching the **unwrapped `ShapedPara`** across container width resizes (Zed `gpui` two-tier cache architecture!).
   - When wrapping to `max_width_q6`: walk UAX #14 candidate break offsets. Whenever a chosen break cluster `b` lacks `GLYPH_FLAG_UNSAFE_TO_BREAK`, **scissor-cut** the cached `GlyphInfo[]`/`GlyphPos[]` slice in `O(1)` (`0` shaper invocations!). Only if `UNSAFE_TO_BREAK` is set at `b` does `line_breaker_bidi.npk` re-shape: from the nearest preceding cluster without the flag up to `b`, and from `b` to the nearest following cluster without the flag. Everything outside that span is reused.
   - Finally, call `npktext-bidi::reorder_line(session, para_id, line_byte_lo, line_byte_hi)` (`L1` + `L2`) to order the line's shaped runs visually left-to-right on screen and compute `CaretVisual` (split caret) and selection rectangles.

### 5.2 Zero-Float Analytical `ftgrays` + Active-Span 5-Tap LCD Rasterizer (`PORT-GUI-06`)

- **De Casteljau Integer Flattening (`bezier_flatten_q6.npk`)**:
  - Transforms `OutlineCmd` (`MoveTo`, `LineTo`, `QuadTo`, `CubicTo`, `Close`) through `M_root` (OpenType Y-up -> screen Y-down `Q26.6`, applying subpixel X phase offset `phase_x * 16` in `{0, 16, 32, 48}` `Q26.6` units and optional macOS/Skia-style linear-light stem dilation at `<= 24 ppem`).
  - Subdivides quadratics/cubics on an explicit `32`-level fixed stack (`0` recursion) on `24.8` coordinates (`Q26.6 << 2`, `256 == 1 px`, as `ftgrays` does):
    - Quadratics, until `max(|p0.x - 2*p1.x + p2.x|, |p0.y - 2*p1.y + p2.y|) <= 64i64` (`0.25 px`).
    - Cubics, until `|2*p0 - 3*p1 + p3| <= 128i64` and `|p0 - 3*p2 + 2*p3| <= 128i64` (`0.5 px`) hold for both x and y. The quadratic test does not bound a cubic's error.
- **Exact Signed-Trapezoid Cell Sweep (`ftgrays_aa.npk`)**:
  - Cells are `24.8` (`ONE_PIXEL = 256`), not `Q26.6`: with 64 steps per pixel, line/cell intersections round too coarsely and edge pixels differ from FreeType by up to `29/255`.
  - Accumulates `cover[x] += dy` and `area[x] += (fx0 + fx1) * dy` into pre-allocated band scratch inside `GuiSession` (`0` heap allocations per glyph!).
  - Sweeps left-to-right with `w = cover_acc * 512 - area[x]` and, for `NonZero`, `cov = (min(|w|, 131072) * 255 + 65536) >> 17` (a full cell is `2 * 256 * 256 = 131072`). This is the same formula as the seed's `winding_area_to_r8(cover_acc, area[x])`, whose full cell is `8192` (verified `SAFE` in Section 8 on `Q26.6` cells).
  - For **LCD Subpixel mode (`RgbStripe` / `BgrStripe`)**: scales X by `3x` (`3 * width` columns, each still `ONE_PIXEL = 256` wide) and applies FreeType's color-balanced 5-tap FIR filter **`[8, 77, 86, 77, 8] / 256`** (`FT_LCD_FILTER_DEFAULT`, `sum == 256` -> exact `>> 8` shift!) **only across non-zero active spans** (as FreeType does since 2.14.2, March 2026, for a speedup of more than 40% above 32 ppem!).

### 5.3 Dual-Tier GPU Readiness: Public-Domain **Slug 2026** Curve Compiler (`PORT-GUI-08`)

On **March 17, 2026**, Eric Lengyel filed USPTO Form SB/43 permanently dedicating the **Slug** GPU Bézier font-rendering patent (US Patent 10,373,352 B1) to the public domain and releasing reference shaders under MIT/Apache-2.0 (adopted by HarfBuzz 15.2.0's `hb-gpu`). `npkgui` skips fragile MSDF atlases completely and pairs its Day-1 CPU+Atlas path with a clean, self-contained **Slug 2026 GPU Buffer Compiler (`src/raster/slug_gpu_compiler.npk`)**:
- Converts `OutlineCmd` contours (splitting cubics into exact-endpoint quadratics in integer fixed-point) into Lengyel's simplified 2026 two-buffer GPU layout:
  1. **Curve Texture Buffer (`RGBA16I`, as in `hb-gpu`; the `EricLengyel/Slug` reference shader reads 16-bit floats, so the bundled shader fetches integers and scales them)**: `(x1, y1, x2, y2)` texels (`4096`-texel row stride; straight lines encoded as `{p1, p2, p2}`). A curve takes two consecutive texels, which must lie in the same row: the shader does not wrap between them.
  2. **2-Channel Band Buffer (`RG16UI`)**: Horizontal and vertical band headers, each `(curve count, offset of its curve list)`, + curve index lists (each list also within one `4096`-texel row) sorted descending by `max_x` / `max_y` (omitting degenerate axis-parallel lines), plus dynamic `0.5 px` screen-space dilation vertex attributes and bundled WGSL/GLSL Slug fragment shaders using `CalcRootCode` (`(0x2E74u >> shift) & 0x0101u`, verified in Section 8!).

### 5.4 Gamma-Correct Linear-Light `Bgra8Premul` Compositing (`PORT-GUI-09`)

Never blend text coverage `cov` directly in sRGB! Using `npkimg`'s `SRGB8_TO_LINEAR_Q16` (`PORT-IMG-04`), over `Bgra8Premul` destinations. The result is exact where the destination is opaque. Inside a translucent layer the stored bytes are premultiplied after encoding, so decoding them is an approximation; LCD subpixel text is never drawn there:
1. Pre-convert span foreground `(fg_r, fg_g, fg_b, fg_a)` once per text run into linear `Q16.16`.
2. For each active pixel (`cov > 0`, fast-pathing `cov == 255 && fg_a == 255` as a 1-instruction `uint32` BGRA store!):
   - Decode destination `dst_lin = SRGB8_TO_LINEAR_Q16[dst_c]` across B, G, R lanes (`simd<int32, 4>`).
   - Compute per-channel effective alpha `a_eff = (fg_a * cov_c + 127) / 255` (`cov_c` scalar for `R8Unorm`, or `(cov_b, cov_g, cov_r)` for LCD subpixel over opaque backgrounds!).
   - Blend in linear light: `out_lin = ((fg_lin_c * a_eff) + (dst_lin_c * (255 - a_eff)) + 127) / 255`, re-encode via `linear_q16_to_srgb8`, and update `out_a = a_max + ((dst_a * (255 - a_max) + 127) / 255)`.
3. Result: identical perceived stroke weight for dark-on-light and light-on-dark themes (avoiding Zed `gpui#241`'s Dec 2026 Linux dark-mode contrast defect!).

---

## 6. Master Granular Execution Plan for `npkgui` Phase 1 (`24` WPs, `10` Ports, `20` Gates)

### 6.1 Execution Topologies: 5-Way Parallel Swarm OR Single-Writer Linear Duet

- **Stage 0 (`WP-00..WP-02`, Sequential)**: 5-repo build/NIKOS scripts, frozen `PORT-GUI-01..02` contracts & foundation bridge adapters, and NIKOS-verified Phase-0 seed.
- **Stages 1–3 (`WP-03..WP-22`, 5 Zero-Collision Parallel Worker Tracks `A..E`)**:
  - **Track A (`src/fonts/*`)**: `WP-03..WP-05` (`PORT-GUI-03` `FontCollection` & cascading multi-script fallback + hex tofu).
  - **Track B (`tools/*`, `src/text/*`)**: `WP-06..WP-10` (`PORT-GUI-04..05` Unicode 18.0.0 UAX #14/#29 segmenter, itemizer, 2-tier layout cache, `UNSAFE_TO_BREAK` scissor-cut wrapper & `L1+L2` visual line builder).
  - **Track C (`src/raster/*`)**: `WP-11..WP-17` (`PORT-GUI-06..08` `Q26.6` Bézier flattener, `ftgrays` AA + active-span LCD rasterizer, `COLRv0/v1` compositor, and Slug 2026 GPU curve compiler).
  - **Track D (`src/cache_blit/*`)**: `WP-18..WP-20` (`PORT-GUI-09` epoch-pinned `uint64` glyph atlas cache & `simd<int32,4>` linear-light `Bgra8Premul` blitter).
  - **Track E (`src/platform/*`)**: `WP-21..WP-22` (`PORT-GUI-10` headless SHA-256 PNG/QOI golden-frame surface & zero-libc Linux Wayland `wl_shm` / X11 `MIT-SHM` window presenter).
- **Stage 4 (`WP-23`, 5-Repo Full-Stack Convergence)**: `npkgui_font_demo.npk`, `verify_golden_frames.py` (`12` multilingual/COLRv1/bidi/HL4/icon golden scenes bit-exact at `-O0 == -O2`), and full 5-repository `npkc --obligations` + NIKOS `SAFE` signoff.

### 6.2 Master Work-Package Table (`WP-00..WP-23`)

| WP ID | Stage / Track | Model Tier | Owned Paths (Zero Collision) | Ports (`Consumes -> Provides`) | Granular Deliverable & Verification Gate |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `WP-00` | `Stage 0` | `TIER-S` | `nitpick.toml`, `scripts/build.sh`, `scripts/verify_seed.sh`, `scripts/run_golden_frames.sh`, `tests/check_npkgui_plan.py` | `NONE -> NONE` | 5-repo out-of-tree `npkc --extra-picky=no-wildx` builder + SROA->`ikos-pp`->`ikos-analyzer` NIKOS runner + 5-repo plan checker (`AT-GUI-01`, `AT-GUI-02`). |
| `WP-01` | `Stage 0` | `TIER-M` | `src/contracts/handles.npk`, `src/contracts/geom_color.npk`, `src/seed/npkgui_font_seed.npk` | `NONE -> PORT-GUI-01` | Frozen `int64` handles, `PointQ26_6`, `AffineQ16`, `pack_glyph_cache_key`, `can_evict_atlas_slot`, and NIKOS-verified Phase-0 seed (`AT-GUI-01..03`). |
| `WP-02` | `Stage 0` | `TIER-M` | `src/contracts/foundation_bridge.npk` | `PORT-GUI-01 -> PORT-GUI-02` | Typed cross-repo adapter bindings to `npkcompress` (`PORT-CMP-11`), `npkimg` (`PORT-IMG-01..12`), `npktext-bidi` (`PORT-BIDI-01..09`), and `npktext-shape` (`PORT-SHAPE-01..14`) (`AT-GUI-02`). |
| `WP-03` | `Stage 1 / Track A` | `TIER-M` | `src/fonts/font_collection.npk` | `PORT-GUI-01, PORT-GUI-02 -> NONE` | Append-only `FontCollection` loading `.ttf`/`.otf`/`.ttc`/`.woff`/`.woff2` via `npkcompress` + `npktext-shape` with CSS-style weight/width/slope distance matching (`AT-GUI-04`). |
| `WP-04` | `Stage 1 / Track A` | `TIER-M` | `src/fonts/fallback_cascade.npk` (Part 1: Cascade) | `PORT-GUI-01, PORT-GUI-02 -> NONE` | Cluster-coherent (`base + marks + UVS`) script-aware font fallback resolver across UI Sans, Mono, Arabic, Indic, CJK & Color Emoji faces (`AT-GUI-04`, `AT-GUI-05`). |
| `WP-05` | `Stage 1 / Track A` | `TIER-S` | `src/fonts/fallback_cascade.npk` (Part 2: Hex Tofu) | `PORT-GUI-01, PORT-GUI-02 -> PORT-GUI-03` | Procedural crisp `[XXXX]` / `[XXXXXX]` vector `OutlineCmd` hex-tofu generator for unmapped `.notdef` codepoints (`AT-GUI-05`). |
| `WP-06` | `Stage 1 / Track B` | `TIER-H` | `tools/gen_uax14_uax29_tables.py`, `src/text/uax_tables_u18.npk` | `PORT-GUI-01 -> NONE` | Unicode 18.0.0 `<28 KiB` RODATA tries + state tables for UAX #29 (`GB9c` `InCB` rev) & UAX #14 (`LB12a` `BA`/`GL` & `HH` rev) (`AT-GUI-06`). |
| `WP-07` | `Stage 1 / Track B` | `TIER-H` | `src/text/segmenter_uax14_29.npk` | `PORT-GUI-01 -> PORT-GUI-04` | `O(N)` UAX #29 Extended Grapheme Cluster & UAX #14 Line-Break iterator passing official Unicode 18.0.0 `GraphemeBreakTest.txt` & `LineBreakTest.txt` (`AT-GUI-06`, `AT-GUI-07`). |
| `WP-08` | `Stage 2 / Track B` | `TIER-H` | `src/text/itemizer_shaper.npk` | `PORT-GUI-02..04 -> NONE` | Multi-run `(BidiLevel x Script x StyleSpan x FallbackFont)` itemizer + 2-epoch unwrapped `ShapedPara` cache (`AT-GUI-08`). |
| `WP-09` | `Stage 2 / Track B` | `TIER-H` | `src/text/line_breaker_bidi.npk` (Part 1: Wrap & Cut) | `PORT-GUI-02..04 -> NONE` | Greedy + Knuth-Plass line wrapper leveraging `npktext-shape` `UNSAFE_TO_BREAK` `O(1)` scissor-cutting + emergency grapheme wrap + `InlineBox` widget placeholders (`AT-GUI-08`, `AT-GUI-09`). |
| `WP-10` | `Stage 2 / Track B` | `TIER-M` | `src/text/line_breaker_bidi.npk` (Part 2: Visual Lines) | `PORT-GUI-02..04 -> PORT-GUI-05` | Per-line `npktext-bidi::reorder_line` (`L1+L2`), `GDEF` `LigCaretList` intra-ligature carets, split-caret/selection pixel rects, and `HL4` Trojan-Source warning badges (`AT-GUI-09`). |
| `WP-11` | `Stage 1 / Track C` | `TIER-M` | `src/raster/bezier_flatten_q6.npk` | `PORT-GUI-01, PORT-GUI-02 -> NONE` | Single root Y-up->Y-down `Q26.6` transform, quarter-pixel X-phase shift, optional `<=24ppem` stem darkening, and iterative 32-deep De Casteljau flattener (`AT-GUI-10`). |
| `WP-12` | `Stage 2 / Track C` | `TIER-H` | `src/raster/ftgrays_aa.npk` (Part 1: Grayscale AA) | `PORT-GUI-01 -> NONE` | Zero-float `ftgrays`-class signed-trapezoid `cover`+`area` banded `24.8`-cell analytical rasterizer (`NonZero` & `EvenOdd` winding -> `R8Unorm`) (`AT-GUI-10`, `AT-GUI-11`). |
| `WP-13` | `Stage 2 / Track C` | `TIER-H` | `src/raster/ftgrays_aa.npk` (Part 2: Active-Span LCD) | `PORT-GUI-01 -> PORT-GUI-06` | `3x` horizontal oversampled subpixel rasterizer with active-span-only `[8, 77, 86, 77, 8] / 256` color-balanced FIR filter (`RGB` & `BGR` panel modes) (`AT-GUI-11`). |
| `WP-14` | `Stage 2 / Track C` | `TIER-H` | `src/raster/colr_compositor.npk` (Part 1: Gradients) | `PORT-GUI-01, PORT-GUI-02, PORT-GUI-06 -> NONE` | `COLRv0` solid layers + `COLRv1` `Q16.16` premultiplied linear-light Linear, Radial (2-circle quadratic), and Sweep (`atan2_q16`) gradient evaluators (`Pad`/`Repeat`/`Reflect`) (`AT-GUI-12`). |
| `WP-15` | `Stage 3 / Track C` | `TIER-H` | `src/raster/colr_compositor.npk` (Part 2: Blend & Bitmaps) | `PORT-GUI-01, PORT-GUI-02, PORT-GUI-06 -> PORT-GUI-07` | Iterative depth-64 `PaintComposite` Porter-Duff/separable blend stack, `0xFFFF` dynamic foreground color binding, and `CBDT`/`sbix` strike resampler via `npkimg` (`AT-GUI-12`, `AT-GUI-13`). |
| `WP-16` | `Stage 2 / Track C` | `TIER-H` | `src/raster/slug_gpu_compiler.npk` (Part 1: Curve/Band Pack) | `PORT-GUI-01, PORT-GUI-02 -> NONE` | Public-domain **Slug 2026** cubic->quadratic converter, pure-integer `RGBA16I` curve packer & `RG16UI` 2-channel sorted band compiler (`AT-GUI-14`). |
| `WP-17` | `Stage 3 / Track C` | `TIER-M` | `src/raster/slug_gpu_compiler.npk` (Part 2: Dilation & Shaders) | `PORT-GUI-01, PORT-GUI-02 -> PORT-GUI-08` | Dynamic `0.5 px` screen-space dilation vertex builder + embedded WGSL & GLSL 450 Slug shaders (`CalcRootCode` `0x2E74` parity) (`AT-GUI-14`). |
| `WP-18` | `Stage 3 / Track D` | `TIER-H` | `src/cache_blit/glyph_atlas_cache.npk` | `PORT-GUI-01, PORT-GUI-02, PORT-GUI-06, PORT-GUI-07 -> NONE` | `uint64` `pack_glyph_cache_key` table, separate `R8Unorm` & `Bgra8Premul` `npkimg` Shelf atlas pages, and epoch-pinned eviction (`slot_epoch + 1 < curr_epoch`) (`AT-GUI-15`). |
| `WP-19` | `Stage 2 / Track D` | `TIER-H` | `src/cache_blit/linear_blitter.npk` (Part 1: Text Blit) | `PORT-GUI-01, PORT-GUI-02 -> NONE` | `simd<int32,4>` gamma-correct linear-light `R8Unorm` & RGB/BGR LCD subpixel blitter over `Bgra8Premul` destinations using `npkimg` `SRGB8_TO_LINEAR_Q16` (`AT-GUI-16`). |
| `WP-20` | `Stage 3 / Track D` | `TIER-M` | `src/cache_blit/linear_blitter.npk` (Part 2: UI Primitives) | `PORT-GUI-01, PORT-GUI-02 -> PORT-GUI-09` | Scissor-clipped `Bgra8Premul` icon/sprite blit, 9-slice border blit, crisp split-caret/selection rect fill, and analytical anti-aliased rounded-rect painter (`AT-GUI-16`). |
| `WP-21` | `Stage 2 / Track E` | `TIER-M` | `src/platform/headless_golden.npk` | `PORT-GUI-01, PORT-GUI-02 -> NONE` | Zero-display deterministic `Bgra8Premul` framebuffer, `npkimg` + `npkcompress` `.png`/`.qoi` snapshot writer, and `lib/nhash.npk` SHA-256 digest asserter (`AT-GUI-17`). |
| `WP-22` | `Stage 3 / Track E` | `TIER-H` | `src/platform/linux_wl_x11_shm.npk` | `PORT-GUI-01, PORT-GUI-02 -> PORT-GUI-10` | Zero-libc Linux Wayland (`memfd_create` + `SCM_RIGHTS` `wl_shm` `WL_SHM_FORMAT_ARGB8888`) & X11 (`MIT-SHM`) double-buffered window presenter + `ICO`/`CUR` cursor uploader (`AT-GUI-18`). |
| `WP-23` | `Stage 4` | `TIER-H` | `src/bin/npkgui_font_demo.npk`, `tests/verify_golden_frames.py` | `PORT-GUI-01..10 -> NONE` | Full 5-repo end-to-end showcase & 12-scene `-O0 == -O2` SHA-256 golden-frame verification suite + `npkc --obligations` & NIKOS `SAFE` signoff (`AT-GUI-19`, `AT-GUI-20`). |

---

## 7. Machine-Checkable Acceptance Gates (`AT-GUI-01..20`)

| Gate ID | Stage | Concrete Pass / Fail Verification Criterion |
| :--- | :--- | :--- |
| `AT-GUI-01` | `Stage 0` | `scripts/verify_seed.sh` compiles `src/seed/npkgui_font_seed.npk` (`--extra-picky=no-wildx`) to zero-libc static ELFs with `-O0 == -O2` exit `0`. |
| `AT-GUI-02` | `Stage 0` | `check_npkgui_plan.py` verifies `0` file collisions across Tracks `A..E` and 100% port signature compatibility across all 5 blueprints (`npkcompress`, `npkimg`, `npktext-bidi`, `npktext-shape`, `npkgui`). |
| `AT-GUI-03` | `Stage 0` | NIKOS (`SROA -> ikos-pp -> ikos-analyzer`) proves `npk.npkgui_font_seed.nikos_proof_harness` `SAFE` (`0` unsafe checks, `0` warnings). |
| `AT-GUI-04` | `Stage 1` | `FontCollection` loads bundled `.ttf`, `.otf`, `.ttc`, `.woff` (via `npkcompress` `zlib`), and `.woff2` (via `npkcompress` `Brotli`) with monotonic `FontId` stability. |
| `AT-GUI-05` | `Stage 1` | Fallback cascade keeps base + combining marks + UVS selectors on a single resolved face and renders legible `[XXXX]` vector hex-tofu for unmapped Private Use codepoints. |
| `AT-GUI-06` | `Stage 1` | **Unicode 18.0.0 UAX #29 Gate**: `segmenter_uax14_29.npk` passes **`100.00%`** of official Unicode 18.0.0 `GraphemeBreakTest.txt` (including revised `GB9c` `InCB` & Emoji ZWJ clusters). |
| `AT-GUI-07` | `Stage 1` | **Unicode 18.0.0 UAX #14 Gate**: `segmenter_uax14_29.npk` passes **`100.00%`** of official Unicode 18.0.0 `LineBreakTest.txt` (including revised `LB12a` `BA`/`GL` & `SOFT HYPHEN` rules). |
| `AT-GUI-08` | `Stage 2` | Resizing wrap width across 50 steps (`200 px .. 1200 px`) on a 10,000-word multi-script document re-runs `npktext-shape` **only** on `UNSAFE_TO_BREAK` split words (`>= 95%` scissor-cut cache hit rate, 0-pixel diff vs uncached full reshape!). |
| `AT-GUI-09` | `Stage 2` | Mixed English + Arabic + Hebrew + code lines wrap, reorder via `L1+L2`, place intra-ligature & split carets accurately, and render `HL4` Trojan-Source badges on `CVE-2021-42574` lines. |
| `AT-GUI-10` | `Stage 2` | `bezier_flatten_q6` + `ftgrays_aa` contain **`0` floating-point instructions** in emitted `.ll` and match FreeType `ftgrays.c` coverage within `<= 3/255` for the same unhinted `Q26.6` outline (2 from curve subdivision, 1 from the rounding formula) across 5,000 glyphs (`4..144 ppem`). |
| `AT-GUI-11` | `Stage 2` | Active-span 5-tap `[8,77,86,77,8]/256` LCD subpixel filter produces `0` color fringing on solid white/black fills (`R == G == B`) and matches full-buffer FIR output bit-for-bit. |
| `AT-GUI-12` | `Stage 3` | `COLRv0` & `COLRv1` compositor renders Noto Color Emoji v1 linear, radial, and sweep gradients + `PaintComposite` layers accurately, respecting `0xFFFF` foreground text color and painting `0` pixels on cyclic test graphs. |
| `AT-GUI-13` | `Stage 3` | `CBDT`/`CBLC` and `sbix` strikes decode via `npkimg`, apply exact `originOffsetY`/`bearingY` Y-up->Y-down baselines, and downscale cleanly via linear-light Mitchell-Netravali. |
| `AT-GUI-14` | `Stage 3` | Slug 2026 compiler packs `RGBA16I` curve texels & `RG16UI` 2-channel bands in the `EricLengyel/Slug` two-texture layout with valid `0.5 px` dynamic dilation quads. |
| `AT-GUI-15` | `Stage 3` | Flooding a single frame with `6,000` distinct CJK + Emoji glyphs triggers **0 mid-frame evictions** of current-frame glyphs (`can_evict_atlas_slot` invariant holds 100%). |
| `AT-GUI-16` | `Stage 3` | Linear-light `Bgra8Premul` blitter produces symmetric optical stem luminance between `#111111`-on-`#FAFAFA` (light mode) and `#FAFAFA`-on-`#111111` (dark mode). |
| `AT-GUI-17` | `Stage 3` | Headless surface exports valid `.png` (W3C PNG 3rd Ed via `npkimg`+`npkcompress`) and `.qoi` snapshots that round-trip **0-ULP exact** back through `npkimg`. |
| `AT-GUI-18` | `Stage 3` | `linux_wl_x11_shm.npk` compiles zero-libc (`ldd -> not a dynamic executable`) and presents double-buffered `Bgra8Premul` frames + `CUR` hotspot cursors cleanly when a Wayland/X11 socket is present, skipping gracefully in headless CI. |
| `AT-GUI-19` | `Stage 4` | **12-Scene `-O0 == -O2` Golden-Frame SHA-256 Gate**: `verify_golden_frames.py` renders all 12 canonical scenes (Latin VF, Arabic Nastaliq, Hebrew, Devanagari, CJK wrap, `COLRv1` emoji, `CBDT` emoji, Split Caret + Selection, `HL4` Trojan Source code, Resampled `WebP`/`PNG`/`ICO` icons, LCD Subpixel, Dark-vs-Light theme) at `-O0` and `-O2` with **100% identical `lib/nhash.npk` SHA-256 digests**. |
| `AT-GUI-20` | `Stage 4` | Full 5-repository stack (`npkcompress` + `npkimg` + `npktext-bidi` + `npktext-shape` + `npkgui`) compiles `--extra-picky=no-wildx` with `0` NIKOS definite unsafe checks/warnings and discharged `npkc --obligations`. |

---

## 8. Live-Verified Phase-0 Seed (`src/seed/npkgui_font_seed.npk`)

The following Phase-0 seed was compiled and verified live against `npkc` (`--extra-picky=no-wildx`, `32` obligation rows emitted, static zero-libc ELFs at `-O0` and `-O2` both exiting `0`) and NIKOS-clean (`SROA -> ikos-pp -> ikos-analyzer` with `var-pack-dbm-congruence`: **`89` checks: `47` ok, `42` unreachable, `0` errors, `0` warnings**). This covers the calls the harness makes with fixed arguments, not every input, and NIKOS does not model Nitpick traps such as `IntOverflow`; discharge `npkc --obligations` for those.

```nitpick
// Phase-0 Executable Seed & NIKOS Formal Soundness Harness for npkgui Fonts, Rasterization & Integration (shaglama/npkgui).
mod:npkgui_font_seed;

pub fixed int64:Q26_6_ONE_PIXEL      = 64i64;
pub fixed int64:Q26_6_FULL_CELL_AREA = 8192i64; // 2 * 64 * 64
pub fixed int64:SUBPIXEL_SIZE_CAP_PX = 48i64;

#[derive(Copy)] pub struct:FontStackId = { int64:i; };
#[derive(Copy)] pub struct:ParagraphId = { int64:i; };
#[derive(Copy)] pub struct:SurfaceId   = { int64:i; };

pub fixed FontStackId:NO_FONT_STACK = FontStackId{ i: 0i64 };
pub fixed ParagraphId:NO_PARAGRAPH  = ParagraphId{ i: 0i64 };
pub fixed SurfaceId:NO_SURFACE      = SurfaceId{ i: 0i64 };

// Packs `(font_id:16, glyph_id:16, size_q6:20, x_phase_2bit:2, render_mode:2)` into a deterministic 64-bit GlyphCacheKey.
// Automatically forces `x_phase = 0` when `size_q6 > 48 * 64` (3072) to eliminate subpixel atlas bloat on large headings!
pub func:pack_glyph_cache_key = uint64(int64:font_id, int64:glyph_id, int64:size_q6, int64:subpx_x_q6, int64:mode) pure never fails {
    uint64:fid = ((is (font_id < 0i64) : 0i64 : font_id) =>! uint64) & 65535u64;
    uint64:gl_id = ((is (glyph_id < 0i64) : 0i64 : glyph_id) =>! uint64) & 65535u64;
    int64:clamped_sz = is (size_q6 < 64i64) : 64i64 : (is (size_q6 > 1048575i64) : 1048575i64 : size_q6);
    int64:raw_phase = ((is (subpx_x_q6 < 0i64) : 0i64 : subpx_x_q6) & 63i64) >> 4i64; // 0..3 quarter-pixel bin
    int64:eff_phase = is (clamped_sz > 3072i64) : 0i64 : raw_phase;
    uint64:m = ((is (mode < 0i64) : 0i64 : mode) =>! uint64) & 3u64;
    pass ((fid << 40u64) | (gl_id << 24u64) | ((clamped_sz =>! uint64) << 4u64) | ((eff_phase =>! uint64) << 2u64) | m);
};

// Epoch-locked current-frame atlas pin invariant (Vello #2156 lesson):
// An atlas slot may ONLY be evicted when `slot_last_epoch + 1 < current_frame_epoch` (never mid-frame!).
pub func:can_evict_atlas_slot = bool(int64:slot_last_epoch, int64:current_frame_epoch) pure never fails {
    if ((slot_last_epoch < 0i64) || (current_frame_epoch <= 1i64)) { pass false; }
    if (slot_last_epoch > 4611686018427387900i64) { pass false; }
    pass ((slot_last_epoch + 1i64) < current_frame_epoch);
};

// OpenType Y-Up design units -> GUI Y-Down `Q26.6` screen pixel coordinate transform (single canonical boundary flip!).
#[derive(Copy)]
pub struct:PointQ26_6 = {
    int64:x_q6;
    int64:y_q6;
};

pub func:design_yup_to_screen_q6 = PointQ26_6(int64:dx_du, int64:dy_du, int64:ppem_q6, int64:upem, int64:origin_x_q6, int64:baseline_y_q6) pure never fails {
    if ((upem <= 0i64) || (upem > 32768i64)) {
        pass PointQ26_6{ x_q6: origin_x_q6, y_q6: baseline_y_q6 };
    }
    int64:cx = is (dx_du < (0i64 - 65536i64)) : (0i64 - 65536i64) : (is (dx_du > 65536i64) : 65536i64 : dx_du);
    int64:cy = is (dy_du < (0i64 - 65536i64)) : (0i64 - 65536i64) : (is (dy_du > 65536i64) : 65536i64 : dy_du);
    int64:cp = is (ppem_q6 < 0i64) : 0i64 : (is (ppem_q6 > 262144i64) : 262144i64 : ppem_q6);
    int64:ox = is (origin_x_q6 < (0i64 - 1073741824i64)) : (0i64 - 1073741824i64) : (is (origin_x_q6 > 1073741824i64) : 1073741824i64 : origin_x_q6);
    int64:by = is (baseline_y_q6 < (0i64 - 1073741824i64)) : (0i64 - 1073741824i64) : (is (baseline_y_q6 > 1073741824i64) : 1073741824i64 : baseline_y_q6);
    // Round half away from zero, as FreeType's `FT_MulFix` does; `/` alone truncates and loses up to 1/64 px.
    int64:half = upem >> 1i64;
    int64:nx = cx * cp;
    int64:ny = cy * cp;
    int64:sx = is (nx < 0i64) : ((nx - half) / upem) : ((nx + half) / upem);
    int64:sy = is (ny < 0i64) : ((ny - half) / upem) : ((ny + half) / upem);
    // Notice Y negation: +dy_du above baseline maps to `baseline_y_q6 - sy` in top-down GUI pixels!
    pass PointQ26_6{ x_q6: ox + sx, y_q6: by - sy };
};

// FreeType `ftgrays.c` pure-integer `Q26.6` non-zero winding cell area -> `R8Unorm` (`0..255`) exact coverage converter.
// Full pixel coverage corresponds to `|w| == 2 * 64 * 64 = 8192`.
pub func:winding_area_to_r8 = uint8(int64:cover_acc, int64:cell_area) pure never fails {
    int64:ca = is (cover_acc < (0i64 - 1048576i64)) : (0i64 - 1048576i64) : (is (cover_acc > 1048576i64) : 1048576i64 : cover_acc);
    int64:ar = is (cell_area < (0i64 - 134217728i64)) : (0i64 - 134217728i64) : (is (cell_area > 134217728i64) : 134217728i64 : cell_area);
    int64:w = (ca * 128i64) - ar;
    int64:mag = is (w < 0i64) : (0i64 - w) : w;
    int64:clamped = is (mag > 8192i64) : 8192i64 : mag;
    int64:cov255 = ((clamped * 255i64) + 4096i64) >> 13i64;
    pass (cov255 =>! uint8);
};

// Slug 2026 (public domain, US Patent 10,373,352 B1 disclaimed March 17, 2026) quadratic root-eligibility bitcode (`0x2E74`).
pub func:slug_calc_root_code = uint32(int64:y1, int64:y2, int64:y3) pure never fails {
    uint32:b1 = is (y1 < 0i64) : 1u32 : 0u32;
    uint32:b2 = is (y2 < 0i64) : 2u32 : 0u32;
    uint32:b3 = is (y3 < 0i64) : 4u32 : 0u32;
    uint32:shift = b1 | b2 | b3;
    pass ((11892u32 >> shift) & 257u32); // 0x2E74 = 11892, 0x0101 = 257
};

pub func:nikos_proof_harness = int32() never fails {
    // 1. Subpixel phase preserved at 14px (`14 * 64 = 896`), collapsed to phase 0 at 64px (`64 * 64 = 4096 > 3072`)
    uint64:k_small_p2 = raw pack_glyph_cache_key(1i64, 42i64, 896i64, 32i64, 0i64);
    uint64:k_small_p0 = raw pack_glyph_cache_key(1i64, 42i64, 896i64, 0i64, 0i64);
    if (k_small_p2 == k_small_p0) { pass 1i32; }
    uint64:k_large_p2 = raw pack_glyph_cache_key(1i64, 42i64, 4096i64, 32i64, 0i64);
    uint64:k_large_p0 = raw pack_glyph_cache_key(1i64, 42i64, 4096i64, 0i64, 0i64);
    if (k_large_p2 != k_large_p0) { pass 2i32; }

    // 2. Current-frame & previous-frame epoch pin check
    if (raw can_evict_atlas_slot(10i64, 10i64)) { pass 3i32; }
    if (raw can_evict_atlas_slot(9i64, 10i64)) { pass 4i32; }
    if (!(raw can_evict_atlas_slot(8i64, 10i64))) { pass 5i32; }

    // 3. Y-up (ascent +500/1000 upem at 16px = 1024 Q26.6, baseline y=200px=12800) -> y = 12800 - 512 = 12288 (192px)
    PointQ26_6:pt = raw design_yup_to_screen_q6(0i64, 500i64, 1024i64, 1000i64, 640i64, 12800i64);
    if ((pt.x_q6 != 640i64) || (pt.y_q6 != 12288i64)) { pass 6i32; }

    // 4. Analytical winding area: full cover (`cover_acc=64, area=0 -> w=8192 -> 255`), half cover (`cover_acc=64, area=4096 -> 128`)
    if ((raw winding_area_to_r8(64i64, 0i64)) != 255u8) { pass 7i32; }
    uint8:half = raw winding_area_to_r8(64i64, 4096i64);
    if ((half < 127u8) || (half > 128u8)) { pass 8i32; }

    // 5. Slug root eligibility code when curve crosses y=0 upward (`y1=-10, y2=0, y3=+10 -> shift=1 -> (0x2E74 >> 1) & 0x0101 = 0x0100 = 256`)
    if ((raw slug_calc_root_code(0i64 - 10i64, 0i64, 10i64)) != 256u32) { pass 9i32; }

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

---

## 9. Primary Standards & Reference Citations

- **Eric Lengyel — *A Decade of Slug* (Public-Domain Dedication of US Patent 10,373,352 B1, March 17, 2026) & Reference Shaders**: [https://terathon.com/blog/decade-slug.html](https://terathon.com/blog/decade-slug.html) & [https://github.com/EricLengyel/Slug](https://github.com/EricLengyel/Slug)
- **FreeType Analytical Rasterizer (`ftgrays.c`), Subpixel Rendering & Linear-Light Stem Darkening**: [http://freetype.org/freetype2/docs/reference/ft2-computations.html](http://freetype.org/freetype2/docs/reference/ft2-computations.html), [ft2-lcd_rendering.html](http://freetype.org/freetype2/docs/reference/ft2-lcd_rendering.html), & [text-rendering-general.html](https://freetype.org/freetype2/docs/hinting/text-rendering-general.html)
- **Unicode 18.0.0 (`2026-09-16`) UAX #14 (`LB12a` rev) & UAX #29 (`GB9c` `InCB` rev)**: [https://www.unicode.org/versions/Unicode18.0.0/](https://www.unicode.org/versions/Unicode18.0.0/), [UAX #14](http://www.unicode.org/reports/tr14/), & [UAX #29](http://www.unicode.org/reports/tr29/)
- **OpenType 1.9.1 `COLRv1`, `CBDT`/`CBLC` & `sbix` Specifications**: [COLR](https://learn.microsoft.com/en-us/typography/opentype/spec/colr), [CBDT](https://learn.microsoft.com/en-us/typography/opentype/spec/cbdt), & [sbix](https://learn.microsoft.com/en-us/typography/opentype/spec/sbix)
- **2025–2026 Multi-Crate GUI Typography References**: [Linebender `Parley`](https://github.com/linebender/parley), [`Vello` Glyph Atlas Pinning PRs](https://github.com/linebender/vello/pulls), [HarfBuzz 15.2.0 `hb-raster` / `hb-gpu`](https://github.com/harfbuzz/harfbuzz/blob/main/NEWS), & [Wayland Shared Memory (`wl_shm`)](https://wayland-book.com/surfaces/shared-memory.html)
