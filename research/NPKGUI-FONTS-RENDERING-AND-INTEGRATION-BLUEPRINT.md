Model: Neon
Date: 2026-12-27
Project: `npkgui` (Phase 1: Fonts, Text Layout & 5-Repo Master Integration Blueprint)
Target Repository: `https://github.com/shaglama/npkgui` (initial commit `80aed381ba3041943b40c06ec264bff1e59d4cfc`, `Apache-2.0`)
Foundation Repositories Integrated: `npkcompress` (`e934f11`), `npkimg` (`91ed846`), `npktext-bidi` (`389a115`), `npktext-shape` (`c7bd6c3`)
Mandate: `safety > correctness > performance > all else` (`100% --extra-picky=no-wildx`, zero-libc, zero-float deterministic `Q26.6` text layout, Z3/`npkprove` + NIKOS `SAFE`)
Scope: `18` Work Packages (`WP-00..10`, `WP-23..29`), `6` Ports (`PORT-GUI-01..05`, `PORT-GUI-11`), `17` Acceptance Gates (`AT-GUI-01..09`, `AT-GUI-19..26`)

# `npkgui` Fonts, Rendering & 5-Repository Integration Master Blueprint

What changed in the third review pass. Phase 1 of `npkgui` is now text only: fonts, segmentation, shaping, line layout, and handing laid-out text to the renderer. The glyph rasterizer, colour-glyph compositor, Slug compiler and glyph cache that this document first planned (`WP-11..WP-18`, `PORT-GUI-06..09`) are built in `npkrender-scene` (`src/glyph/`, `WP-RGUI-29..36`, behind `PORT-RGUI-06`): both render backends consume them, and `npkrender-scene` is built before `npkgui` and cannot import it. The Phase-1 blitter, headless surface and window presenter (`WP-19..WP-22`, `PORT-GUI-10`) are dropped, because `npkrender-fb` already owns the pixel blitters (`PORT-FB-06`), the headless target and the shared-memory swap pools, and the toolkit's hosts (`WP-TK-03`, `WP-TK-05`) own the Wayland and X11 connections. A retired id is never reused; section 6.2 says where each went. Six work packages are new (`WP-24..WP-29`): system font discovery, bundled default fonts, the line-layout features a toolkit needs on its first day, a fast path for plain text, word boundaries, and paragraph painting.

## 1. Executive Architectural Mandate & 5-Repository Ecosystem Map

This document is the integration and execution blueprint tying Nitpick's four GUI foundation libraries (`npkcompress`, `npkimg`, `npktext-bidi` and `npktext-shape`) into Phase 1 (typography and rich-text paragraph layout) of `shaglama/npkgui` (initial commit `80aed381ba3041943b40c06ec264bff1e59d4cfc`, `Apache-2.0`).

Together, the five repositories comprise **`122` granular Work Packages, `53` frozen cross-module Ports, and `110` machine-checkable Acceptance Gates** authored 100% in `--extra-picky=no-wildx` Nitpick with zero C/C++ runtime dependencies (`runtime/npkrt.ll` only). `roadmap/STACK-MANIFEST.md` is the ledger of record for these counts; the table repeats them for convenience.

| Tier | Live GitHub Repository (`HEAD` SHA) | Blueprint in `RESEARCH` | WPs / Ports / Gates | Core Responsibility & Exported Cross-Repo Ports |
| :--- | :--- | :--- | :--- | :--- |
| **Tier 1A** | [`shaglama/npkcompress`](https://github.com/shaglama/npkcompress) (`e934f11`) | `NPKCOMPRESS-MASTER-BLUEPRINT.md` | `26` WPs / `11` Ports / `24` Gates | Sans-I/O `DEFLATE`/`zlib`/`gzip`, `LZW`, `Brotli` (`122,784`-B RFC 7932 dict), `Zstd` (RFC 8878), `LZ4`, `CRC-32`/`Adler-32`/`XXH32`/`XXH64`. Exports **`PORT-CMP-11`** -> wires directly into `PORT-IMG-03` & `PORT-SHAPE-03`. |
| **Tier 1B** | [`shaglama/npktext-bidi`](https://github.com/shaglama/npktext-bidi) (`389a115`) | `NPKTEXT-BIDI-MASTER-BLUEPRINT.md` | `18` WPs / `9` Ports / `19` Gates | Unicode 18.0.0 UAX #9 Rev 52 (`<22 KiB` RODATA trie, `O(N)` isolates, 63-slot `BD16` brackets, `L1..L4` line reorder, split caret, Trojan Source `CVE-2021-42574` & `HL4` code mode). Exports **`PORT-BIDI-01..09`**. |
| **Tier 2A** | [`shaglama/npkimg`](https://github.com/shaglama/npkimg) (`91ed846`) | `NPKIMG-MASTER-BLUEPRINT.md` | `28` WPs / `12` Ports / `24` Gates | `PNG` 3rd Ed/`APNG`/`cICP`, `WebP` (RFC 9649), `JPEG` (integer Loeffler IDCT + Exif), `GIF`, `BMP`/`ICO`/`CUR` (hotspots), `QOI`, `Netpbm`/`TGA`, `sRGB<->Q16.16 Linear` LUTs, resampler, Shelf/Guillotine `AtlasPacker`. Exports **`PORT-IMG-01..12`**. |
| **Tier 2B** | [`shaglama/npktext-shape`](https://github.com/shaglama/npktext-shape) (`c7bd6c3`) | `NPKTEXT-SHAPE-MASTER-BLUEPRINT.md` | `32` WPs / `15` Ports / `26` Gates | Zero-copy SFNT/TTC/WOFF1/WOFF2 parser, integer `F2Dot14` variable fonts, `GSUB`/`GPOS`/`GDEF`, Ragel-free Indic2/USE/Arabic/SEA/Emoji DFAs, `glyf`/`CFF2` `OutlineCmd` & cycle-safe `COLRv1` `ColorPaintCmd`. Exports **`PORT-SHAPE-01..15`**. |
| **Tier 3** | [`shaglama/npkgui`](https://github.com/shaglama/npkgui) (`80aed38`) | **This Document** | `18` WPs / `6` Ports / `17` Gates | `FontCollection`, system font index without fontconfig, bundled default fonts, cascading fallback, Unicode 18.0.0 **UAX #14** line breaking + **UAX #29** graphemes and words, two-tier unwrapped/wrapped layout cache, tabs, alignment, justification, ellipsis, hit testing, plain-text fast path, and `paragraph_paint` into `npkrender-scene`'s `SceneBuilder`. Pixels are `npkrender-scene`'s. |

### Parallel Multi-Agent Dispatch Topology Across All 5 Repositories

Because `npkimg` (`PORT-IMG-03`), `npktext-shape` (`PORT-SHAPE-03`), and `npkgui` (`PORT-GUI-01`) define thin Stage-0 mock/seed contract adapters, the five repositories do not have to be built one after another. Up to **5 repo-level seats** (`one writer per repo`) can work from the first day, locking together across four integration milestones (`G1..G4`):

- **Milestone `G1` (Compression Cutover)**: `npkcompress` reaches `WP-24` (`PORT-CMP-11`, the facade that exports the `npkimg` and `npktext-shape` adapters) -> `npkimg` swaps its `PORT-IMG-03` seed for `npkcompress`, and `npktext-shape` swaps its `PORT-SHAPE-03` `WOFF1`/`WOFF2`/`SVG ` hook for `npkcompress`. The cross-repository cutover gate is `npkimg`'s `AT-IMG-23`. `AT-CMP-19` and `AT-CMP-20` are facade gates on the `PORT-IMG-03` and `PORT-SHAPE-03` usage patterns and are self-contained inside `npkcompress`, which is built before either consumer.
- **Milestone `G2` (Color-Bitmap Strike Cutover)**: `npkimg` reaches `WP-26` (`PORT-IMG-12` facade over the PNG, JPEG and resampler ports) -> bitmap strikes arrive as bytes: `npktext-shape`'s `glyph_bitmap` returns the byte range, format and metrics of a `CBDT`/`CBLC` or `sbix` image (read with `face_bytes`) and decodes nothing, and the caller passes those bytes with a `StrikeKind` (`Png`, `Jpeg` or `Tiff`) to `npkimg::decode_font_bitmap_strike` (`AT-IMG-20`). `npktext-shape` does not import `npkimg`. The caller is `npkrender-scene`'s colour-glyph compositor (`WP-RGUI-33`), not this repository.
- **Milestone `G3` (Rich-Text Paragraph Cutover)**: `npktext-bidi` reaches `WP-16` (`PORT-BIDI-07..09`) and `npktext-shape` reaches `WP-27` (`PORT-SHAPE-13` complete: `shape` with the Default, Hangul, Hebrew, Arabic and Syriac shapers; any other script uses the Default shaper until `WP-28..30` add `PORT-SHAPE-14`, which changes no signature) -> `npkgui`'s `ParagraphEngine` wires live UAX #9 + `HL4` + UAX #14/`UNSAFE_TO_BREAK` scissor-cutting + multi-script shaping. Every layout gate (`AT-GUI-04..09`, `AT-GUI-21..25`) compares numbers (glyph ids, positions, break offsets, rectangles) and needs no renderer.
- **Milestone `G4` (Golden Frames)**: `paragraph_paint` (`WP-29`) hands the laid-out scenes to `npkrender-scene`, whose `FramebufferBackend` renders them on a `HeadlessTarget`; `npkgui` checks deterministic `-O0 == -O2` SHA-256-verified `Bgra8Premul` golden frames (`AT-GUI-19`, `AT-GUI-26`). `G4` needs `npkrender-scene`'s milestone `R1` and its glyph work packages (`WP-RGUI-29..36`). Live Wayland and X11 windows are a toolkit milestone (`WP-TK-03`, `WP-TK-05`), not a Phase-1 one.

---

## 2. Mandatory Nitpick Language, Build & Keyword Guardrails (All 5 Repos)

In addition to the Nitpick rules documented in the four foundation blueprints (`mod:<name>;`, `=` + `;` on `struct`/`enum`/`trait`/`impl`, `;` on every `enum` variant, `#[derive(Copy)]` on nested enums per `D-327`, `NIL` instead of `void`, no explicit `Result<T>` return wrappers, `raw` vs `relay`, `(*)` `pick` wildcard, exhaustive 14-arm `failsafe` per `D-179`, `exit` only in `main`/`failsafe`, zero recursion, mandatory `decreases` on loops, and `SROA -> ikos-pp -> ikos-analyzer` for NIKOS), **live compiler verification against `npkc` (`3f8b455`, `LEXICAL_REFERENCE.md` §4's 170-word keyword table) surfaced an extra high-value guardrail for typography/GUI code**:

- **Strict 170-Keyword Identifier Ban (`DEF-235` / `NITPICK-PARSE-001`)**: In Nitpick, **kernel & collection/type keywords cannot be used as variable, parameter, struct-field, function, or module names anywhere**! In typography and graphics code, agents routinely reach for `gid` (glyph ID), `buffer`, `range`, `result`, `end`, `old`, `limit`, `unit`, `fd`, `uid`, `pid`, `tid`, `drop`, `stack`, or `error`:
  - **FORBIDDEN IDENTIFIERS**: `gid` (POSIX group-ID keyword!), `uid`, `pid`, `tid`, `fd`, `buffer`, `range`, `array`, `simd`, `complex`, `result`, `old`, `end`, `when`, `then`, `till`, `fall`, `where`, `give`, `defaults`, `discard`, `move`, `relay`, `limit`, `unit`, `opaque`, `assoc`, `sealed`, `hidden`, `in`, `is`, `is_err`, `any`, `trit`, `nit`, `drop`, `stack`, `error`.
  - **MANDATORY SAFE SPELLINGS**: Use `glyph_id` or `gl_id` (never `gid`), `glyph_buf` or `buf` (never `buffer`), `span` or `byte_range` (never `range`), `out_val` or `res` (never `result`), `end_off` or `hi` (never `end`), `prev` (never `old`), `max_ticks` or `limits` (never `limit`).
- **Signed-to-Unsigned Casts (`NITPICK-TYPE-009`)**: Converting `int64` to `uint64` (even after clamping `>= 0`) requires explicit `x =>! uint64` because `int64`'s static type domain includes negative numbers.

---

## 3. Five Practitioner Integration Traps Solved by Design in `npkgui`

Drawing on field reports from **Linebender (`Parley` + `Fontations`/`Skrifa` + `HarfRust` + `Vello`/`Glifo`)**, **`cosmic-text`**, and **Zed (`gpui`)**. Traps 2 to 5 concern the rasterizer and the glyph cache, which are implemented in `npkrender-scene` (`src/glyph/`; section 3.4 of its master blueprint is the specification). They stay listed here because layout must keep its half of each rule: it supplies font instance ids, whole-pixel baselines, quarter-pixel X positions and the run's foreground colour.

1. **Monotonic Font Registry & Variation-Keyed `ShapePlan` Cache**:
   - *The Trap*: Unloading/replacing a `FontId` or mutating variable-font (`wght`/`opsz`) coordinates without keying `ShapePlan` by normalized `F2Dot14` coordinates causes stale `FeatureVariations` (`rvrn`) lookups or dangling table views; continuous spring-zoom animations that fold a float scale into `font_size` allocate 60+ distinct atlas glyphs per frame.
   - *`npkgui` Rule*: `FontCollection` is **append-only monotonic** per epoch (`FontId`s are never recycled mid-session). `ShapePlanKey` hashes `(font_id, script_tag, lang_tag, dir, feature_hash, f2dot14_coords_hash)`. Variation coordinates are snapped with `quantize_var_coord_f2dot14` (`npkrender-scene`'s glyph seed: multiples of `512`, at most 65 values per axis) before a font instance is interned, and the shaper uses the snapped coordinates too, so advances and outlines always agree and an animated axis cannot create an unbounded number of instances. Animated scale transforms scale quad vertices (or use the Slug curve tier) rather than re-rasterizing fractional `ppem` every frame.
2. **Epoch-Locked Current-Frame Atlas Pinning**:
   - *The Trap*: Rendering a dense CJK + Emoji paragraph overflows the glyph atlas mid-frame; naive LRU evicts glyphs queued earlier in the *same* unsubmitted frame, corrupting the top of the screen with wrong glyphs. A related failure: if only *encoding* a scene marks its glyphs as used, a scene encoded once and rendered repeatedly loses its glyphs to age-based eviction.
   - *Rule (`npkrender-scene` `glyph_cache.npk`)*: Every entry records `last_used_epoch: int64`, updated in **every frame that draws the glyph**, including frames that replay a cached layout or draw list without rebuilding it. During frame `E`, `can_evict_atlas_slot(slot.last_used_epoch, E)` returns `true` **iff `slot.last_used_epoch + 1 < E`**. If all slots are pinned the cache opens an overflow page (up to `GuiLimits.max_atlas_pages`); glyphs larger than `256 px` bypass the atlas.
3. **Subpixel Phase Cache Cap (`4 x 1` Quarter-Pixel Bins, Collapsed `> 48 px`)**:
   - *The Trap*: `4 x 4` X/Y subpixel bins bloat atlas RAM by `16x`, even on large `72 px` headings where `0.25 px` phase shifts are imperceptible.
   - *Rule*: Horizontal UI text aligns baselines to integer rows (`1` Y phase; `resolve_line_box_q6` in this repository's seed returns whole-pixel baselines) and quantizes fractional X positions into **`4` quarter-pixel phases** for `font_px <= 48`, collapsing to one phase above that, packed into a `uint64` `GlyphCacheKey` (`pack_glyph_cache_key`). The key's `16`-bit font field holds a font instance id interned per `(FontId, snapped F2Dot14 coordinates)`; two instances of one variable font never share it.
4. **Single Canonical Y-Up -> Y-Down Boundary Matrix (`COLRv1` & Outline Consistency)**:
   - *The Trap*: OpenType `glyf`/`CFF`/`COLRv1`, `CBDT` `bearingY`, and `sbix` `originOffsetY` are **Y-up**, whereas GUI screen coordinates (`Q26.6`) are **Y-down**. Flipping Y only on output vertices without conjugating `COLRv1` affine transforms inverts sweep-gradient angles, skews, and clip boxes.
   - *Rule*: A **single root transform** `M_root = Translate(origin_x, baseline_y) * Scale(ppem / upem, -ppem / upem)` at `OutlineSink` / `ColorPaintSink` entry. Layout works in Y-down `Q26.6` throughout: ascent is a positive distance above the baseline, and nothing in this repository sees a Y-up coordinate except the font metrics it converts on load.
5. **Color-Font Priority Waterfall, `0xFFFF` Foreground Palette & `sbix`/`CBDT` Origin Rules**:
   - *Waterfall*: (1) `COLRv1` -> (2) `COLRv0` -> (3) `SVG ` -> (4) `sbix` / `CBDT` bitmap strikes -> (5) Monochrome outline (`glyf` / `CFF` / `CFF2`).
   - Layout's half: every `GlyphRunCmd` carries the span's resolved foreground colour, so a `palette_index == 0xFFFFu16` layer can take it, and a colour-emoji cluster is itemized to one font so the whole cluster comes from the same table.

---

## 4. `npkgui` Phase-1 Architecture & Port Contract (`PORT-GUI-01..05`, `PORT-GUI-11`)

### 4.1 Repository Directory Tree (`shaglama/npkgui`, Fonts & Text Layout Foundation)

```text
npkgui/
├── LICENSE                              # Existing Apache-2.0 (commit 80aed38)
├── README.md                            # 5-repo integration map, text pipeline & golden tests
├── nitpick.toml                         # Dependencies: npkcompress, npkimg, npktext-bidi, npktext-shape, npkrender-scene; LLVM 20.1.8
├── assets/
│   └── fonts/                           # WP-25: the bundled default fonts, each with its licence file beside it (section 5.2)
├── tools/
│   ├── gen_uax14_uax29_tables.py        # Offline generator: Unicode 18.0.0 LineBreak.txt, EastAsianWidth.txt, UnicodeData.txt, GraphemeBreakProperty.txt, WordBreakProperty.txt, emoji-data.txt & DerivedCoreProperties.txt -> src/text/uax_tables_u18.npk, src/text/uax29_word_tables_u18.npk
│   └── gen_embedded_font.py             # WP-25: subsets the default UI face and writes src/fonts/embedded_latin_font.npk
├── scripts/
│   ├── build.sh                         # Out-of-tree --extra-picky=no-wildx static builder
│   ├── verify_seed.sh                   # Phase-0 seed + -O0/-O2 parity + NIKOS SAFE gate
│   └── run_golden_frames.sh             # Layout dumps, and golden frames rendered through npkrender-scene's FramebufferBackend on a HeadlessTarget
├── src/
│   ├── contracts/
│   │   ├── handles.npk                  # PORT-GUI-01: FontStackId, ParagraphId, FontId, WindowId (int64, 0 = NO_*)
│   │   ├── geom_color.npk               # PORT-GUI-01: re-exports npkrender-scene's PointQ26_6, RectQ26_6, RectPx, AffineQ16, ColorSrgb8, ColorLinearQ16 (PORT-RGUI-01) and defines GuiLimits, TickBudget
│   │   └── foundation_bridge.npk        # PORT-GUI-02: Typed bindings to PORT-CMP-11, PORT-IMG-01..12, PORT-BIDI-01..09, PORT-SHAPE-01..15
│   ├── fonts/
│   │   ├── font_collection.npk          # PORT-GUI-03: Append-only FontCollection, CSS-style weight/width/slope matcher, WOFF/WOFF2/TTF/OTF/TTC loader, font instances
│   │   ├── fallback_cascade.npk         # PORT-GUI-03: Script + cmap/UVS cascading fallback resolver + synthetic `[XXXX]` hex-tofu generator for `.notdef`
│   │   ├── system_fonts.npk             # PORT-GUI-03 (WP-24): font directory scan, name / OS/2 index, on-disk index cache, generic families, per-script fallback lists
│   │   ├── default_fonts.npk            # PORT-GUI-03 (WP-25): registers the bundled families; the last links of every fallback chain
│   │   └── embedded_latin_font.npk      # WP-25 (generated): a subsetted Latin face as a RODATA byte array, so text appears with no font file at all
│   ├── text/
│   │   ├── uax_tables_u18.npk           # Unicode 18.0.0 <28 KiB RODATA tries for UAX #29 graphemes & UAX #14
│   │   ├── uax29_word_tables_u18.npk    # WP-28 (generated): UAX #29 Word_Break property trie
│   │   ├── segmenter_uax14_29.npk       # PORT-GUI-04: Linear-time Extended Grapheme Cluster & UAX #14 Mandatory/Allowed/Emergency break iterator
│   │   ├── segmenter_words.npk          # PORT-GUI-04 (WP-28): UAX #29 word boundaries for caret movement and double-click selection
│   │   ├── itemizer_shaper.npk          # PORT-GUI-05: Intersects `(BidiRun x ScriptRun x StyleSpan x FallbackFontId)` -> unwrapped ShapedPara + 2-epoch cache
│   │   ├── fast_path.npk                # PORT-GUI-05 (WP-27): plain-ASCII paragraph path that skips bidi, itemization and, for simple fonts, the shaper
│   │   ├── shape_cache.npk              # PORT-GUI-05 (WP-27): byte-bounded cache of shaped runs keyed by text hash and ShapePlanKey
│   │   ├── line_breaker_bidi.npk        # PORT-GUI-05: wrap and cut (part 1), visual lines, carets and selection (part 2), tabs, alignment, justification, ellipsis, spacing and hit testing (part 3)
│   │   └── paragraph_paint.npk          # PORT-GUI-11 (WP-29): a laid-out paragraph -> GlyphRunCmds, decoration, selection and caret quads on a SceneBuilder
│   ├── seed/
│   │   └── npkgui_font_seed.npk         # Phase-0 executable contract & NIKOS proof harness (text layout contracts)
│   └── bin/
│       └── npkgui_font_demo.npk         # Headless: writes layout dumps and the golden-sheet scenes
└── tests/
    ├── check_npkgui_plan.py             # 5-repo port compatibility & zero-collision track verifier
    └── verify_golden_frames.py          # Runs `-O0` vs `-O2` SHA-256 bit-exactness across the 12 golden scenes
```

### 4.2 Port Contract Table

| Port ID | Subsystem Boundary | Owner WP | Contract Surface (`src/` Path) | Upstream / Downstream Wiring |
| :--- | :--- | :--- | :--- | :--- |
| `PORT-GUI-01` | Core `int64` handles, `GuiLimits`, `TickBudget`; geometry and colour types re-exported from `PORT-RGUI-01` (this port defines no geometry type of its own, so a `RectQ26_6` from layout is the renderer's `RectQ26_6`) | `WP-01` | `src/contracts/{handles,geom_color}.npk` | All `npkgui` tracks |
| `PORT-GUI-02` | 5-Repo Foundation Bridge (`npkcompress`, `npkimg`, `npktext-bidi`, `npktext-shape` bindings) | `WP-02` | `src/contracts/foundation_bridge.npk` | Bridges `PORT-CMP-11`, `PORT-IMG-01..12`, `PORT-BIDI-01..09`, `PORT-SHAPE-01..15` |
| `PORT-GUI-03` | Append-only `FontCollection` (`TTF`/`OTF`/`TTC`/`WOFF`/`WOFF2`), font instances, system font index, bundled defaults, cascading fallback + hex tofu: `font_collection_new(FontSourcePolicy)`, `add_font_bytes`, `add_font_file`, `resolve_family`, `resolve_fallback(cluster, style, lang)`, `font_instance(FontId, coords)`, `font_metrics(instance, size_q6)`, `font_epoch()` | `WP-05` (`WP-24`, `WP-25` extend it) | `src/fonts/*.npk` | Consumes `npkcompress` + `npktext-shape`; registers each loaded face with the renderer's `AssetLedger` (`ledger_add_font`, `PORT-RGUI-05`) |
| `PORT-GUI-04` | Unicode 18.0.0 **UAX #29** grapheme and word boundaries & **UAX #14** line-break segmenter. It also exports a per-scalar grapheme-break step function, `(state, scalar) -> (state, boundary)`, which needs no paragraph: `npkterm` calls it one scalar at a time to decide cell boundaries | `WP-07` (`WP-28` adds words) | `src/text/{uax_tables_u18,uax29_word_tables_u18,segmenter_uax14_29,segmenter_words}.npk` | Feeds the paragraph engine and cursor editing; `npkterm` uses the per-scalar step |
| `PORT-GUI-05` | `ParagraphEngine`: rich-text itemizer, `UNSAFE_TO_BREAK` scissor-cut wrapper, `L1+L2` visual line layout, split caret, `ParagraphStyle` (alignment, tabs, spacing, line height, overflow), hit testing and caret movement (section 5.3). An `InlineBox` placeholder carries a width, an ascent and a descent, not only a height, so that a consumer such as `npkdocview` can place inline math and images on the baseline | `WP-10` (`WP-26`, `WP-27` extend it) | `src/text/{itemizer_shaper,fast_path,shape_cache,line_breaker_bidi}.npk` | Consumes `PORT-BIDI-07..09` & `PORT-SHAPE-13..14`, plus `PORT-SHAPE-05` (`lookup_script`, `script_extensions`) for itemization and `PORT-SHAPE-07` (`font_metrics`, `glyph_h_advance`) for metrics and advances |
| `PORT-GUI-06` | Moved: flattener and `ftgrays` rasterizer | | `npkrender-scene/src/glyph/{bezier_flatten_q6,ftgrays_aa}.npk` | Now part of `PORT-RGUI-06` (`WP-RGUI-29..31`) |
| `PORT-GUI-07` | Moved: `COLRv0`/`v1` compositor and strike scaler | | `npkrender-scene/src/glyph/colr_compositor.npk` | Now part of `PORT-RGUI-06` (`WP-RGUI-32..33`) |
| `PORT-GUI-08` | Moved: Slug curve and band compiler | | `npkrender-scene/src/glyph/slug_gpu_compiler.npk` | Now part of `PORT-RGUI-06` (`WP-RGUI-34`, the packer); the Slug shaders are `npkrender-gpu`'s `WP-GPU-09` |
| `PORT-GUI-09` | Moved (glyph cache) and retired (blitter) | | `npkrender-scene/src/glyph/glyph_cache.npk`; blitting is `npkrender-fb` `PORT-FB-06` | `PORT-RGUI-06` (`WP-RGUI-36`) |
| `PORT-GUI-10` | Retired: headless surface and window presenter | | | `npkrender-fb` `HeadlessTarget` and `renderer_capture_png` (`PORT-RGUI-11`); windows are `PORT-TK-03` |
| `PORT-GUI-11` | `paragraph_paint(layout, first_line, last_line, origin_px, scale_120, PaintTextOpts, SceneBuilder)`: emits `GlyphRunCmd`s, decoration, selection and caret quads for the requested lines (section 5.5) | `WP-29` | `src/text/paragraph_paint.npk` | Consumes `PORT-GUI-05`, `PORT-RGUI-01..03`; used by `PORT-TK-14` and every text widget |

---

## 5. Deep Technical Specifications: Fonts, Layout & Painting

### 5.1 Complete Rich-Text Paragraph Dataflow (`PORT-GUI-03..05`)

For every paragraph in `npkgui` (or `npkforge`'s code editor):
1. **Bidi & Security Pass (`npktext-bidi`)**: Call `analyze_paragraph` (`P1..I2`, or `HL4` token-isolated code mode for source editors) once per paragraph edit, obtaining `ParaId` + `SpoofFlags` (`CVE-2021-42574` badge overlays). There is no incremental bidi: an edit releases the old `ParaId` and re-analyses its paragraph. A paragraph that is not pure left-to-right and is longer than `max_para_bytes` (`4 MiB`) is refused with `BidiParaTooLong`; `npkgui` then lays it out left to right and marks it as not bidi-resolved.
2. **Unicode 18.0.0 Segmentation (`PORT-GUI-04`)**: Compute bitsets of **UAX #29** extended grapheme cluster boundaries (including the `GB9c` `InCB` conjunct rule, read from `DerivedCoreProperties.txt`) and **UAX #14** break opportunities. The tables are generated from the Unicode 18.0.0 data files and the gates are the official test files. Where this document's summary of a rule and `GraphemeBreakTest.txt`, `WordBreakTest.txt` or `LineBreakTest.txt` disagree, the test file is right.
3. **Run Itemization & Cascading Font Fallback (`PORT-GUI-03`, `WP-08`)**:
   - Intersect the logical level runs that `npktext-bidi`'s `paragraph_level_runs` returns × Unicode `Script` spans (resolving `Common`/`Inherited` against enclosing/preceding strong scripts while keeping paired punctuation matched) × `TextStyleSpan` (`font_stack`, `size_q6`, `variation_coords`, `fg_color`, `features`, `lang`).
   - The script of a character comes from `npktext-shape`'s `lookup_script` and `script_extensions` (`PORT-SHAPE-05`). `npkgui` generates no Script table of its own; `WP-06` and `WP-28` generate only the UAX #14 and UAX #29 tables.
   - Within each item, probe `FontCollection` (`cmap` Format 12/4 + Format 14 UVS) cluster-by-cluster so base + combining marks + variation selectors **always stay in the same fallback face**. The chain is: the span's `font_stack` families in order, then the system fallback list for the cluster's script and the span's language (section 5.2), then the bundled default fonts, then `ResolvedFont.SyntheticHexTofu` (a procedural `[XXXX]` vector glyph, so a missing character stays readable and debuggable).
4. **Unwrapped Shaping & Two-Tier Resize Cache (`WP-08..10`)**:
   - Shape each itemized run via `npktext-shape` (`ClusterLevel.MonotoneCharacters`). Shaped output is in font design units, since `shape` does no scaling, and `npkgui` scales it: `px_q6 = (units * ppem_q6 + upem / 2) / upem`, in `int64`. Font-wide metrics and single-glyph advances come from `font_metrics` and `glyph_h_advance` (`PORT-SHAPE-07`), in design units as well. The engine caches the **unwrapped `ShapedPara`** across container width resizes (a two-tier cache: shaping survives a resize, only line building repeats).
   - When wrapping to `max_width_q6`: walk UAX #14 candidate break offsets. Whenever a chosen break cluster `b` lacks `GLYPH_FLAG_UNSAFE_TO_BREAK`, **scissor-cut** the cached `GlyphInfo[]`/`GlyphPos[]` slice in `O(1)` (`0` shaper invocations). Only if `UNSAFE_TO_BREAK` is set at `b` does `line_breaker_bidi.npk` re-shape: from the nearest preceding cluster without the flag up to `b`, and from `b` to the nearest following cluster without the flag. Everything outside that span is reused.
   - Line breaking is greedy (first fit). A Knuth-Plass total-fit breaker is deferred: no consumer in the stack needs it for the first release, and it would double the wrap code that every gate has to cover.
   - Call `npktext-bidi::reorder_line(session, para_id, line_byte_lo, line_byte_hi)` (`L1` + `L2`) to order the line's shaped runs visually. Carets use the `CaretVisual` edges that `caret_edges` returns (`PORT-BIDI-08`; a split caret has a primary and a secondary edge), and selection rectangles come from `selection_spans`. `npkgui` supplies its own caret stops to `caret_step_visual`: the UAX #29 grapheme boundaries of the line, restricted to cluster boundaries.
5. **Line placement (`WP-26`)**: apply tab stops, spacing, alignment or justification, truncation and the line box rules of section 5.3.
6. **Paint (`WP-29`)**: section 5.5.

Units. The engine lays text out in physical pixels. The caller passes the window's `scale_120`; a span of `size_q6` logical pixels is laid out at `ppem = size_q6 * scale_120 / 120`: the shaper's design-unit output is scaled to that size by `npkgui`, and every `Q26.6` result (advances, line boxes, caret rectangles) is physical. Widgets get sizes back in logical units, rounded up so the text always fits. The unwrapped shaping cache is keyed by physical size, so moving a window to an output with another scale re-shapes its visible paragraphs once.

Offsets. The engine speaks UTF-8 byte offsets into the paragraph text. Conversions to UTF-16 code units (IME, LSP) and to line/column belong to the toolkit's text buffer, not to layout.

### 5.2 Fonts Without Fontconfig (`WP-24`, `WP-25`, `PORT-GUI-03`)

The stack links no C library, so it cannot ask fontconfig which fonts exist. Without a replacement an application could draw only the fonts it ships and every other script would be tofu.

**System font index (`system_fonts.npk`).**
- Directories: `$XDG_DATA_HOME/fonts` (default `~/.local/share/fonts`), `~/.fonts`, `<dir>/fonts` for each entry of `$XDG_DATA_DIRS` (default `/usr/local/share` and `/usr/share`), and `/run/host/fonts` and `/run/host/user-fonts` when they exist (sandboxed applications). The walk is recursive to depth `8`, visits each `(device, inode)` directory once (symlink loops end), and stops at `GuiLimits.max_system_font_files` (default `20,000`).
- Per face of each `.ttf`, `.otf`, `.ttc` and `.otc` file it reads only the table directory, `name` (family and typographic family and subfamily, ids 1, 2, 16, 17), `OS/2` (weight, width, italic and oblique bits, Unicode ranges), `post.isFixedPitch`, `fvar` axis ranges, and a coverage summary: one bit per 256-codepoint block that has any `cmap` mapping (`544` bytes per face). Every offset and length is bounds-checked: these files are untrusted input, and a malformed one is skipped and remembered as bad.
- Cache: the index is written to `$XDG_CACHE_HOME/npkgui/fonts-v1.idx` (default `~/.cache/npkgui/`) with a format version, a checksum, and per directory `(path, mtime, entry count)` and per file `(size, mtime)`. It is written to a temporary name and renamed into place. A cache that is missing, from another version, fails its checksum or fails any bounds check is ignored and rebuilt; it is never trusted further than a font file is.
- Scheduling: start-up reads only the cache. Checking directory times and rescanning what changed runs in `TickBudget` slices on the event loop after the first frame, and a full first scan on a machine with no cache runs the same way, so the first window never waits for it. When the index changes, `font_epoch()` increases and paragraphs whose fallback could change are laid out again (cached layouts are keyed by the epoch).
- Loading: a system face becomes a `FontId` only when a family match or a fallback selects it. Files are mapped read-only. Package managers replace files by rename, which leaves an existing mapping valid, but a file truncated in place would fault the process, so files under the user's own directories are copied into memory instead when they are at most `GuiLimits.max_copied_font_bytes` (default `32 MiB`).
- Generic families (`system-ui`, `sans-serif`, `serif`, `monospace`, `emoji`, `math`) resolve through built-in preference lists of well-known family names, then through any indexed face with the right properties (`isFixedPitch` for `monospace`). When the desktop settings bridge (`DesktopServices`, wave F1) reports a UI font, it is first in `system-ui`. Fontconfig's own configuration files are not read, so a user's substitution rules there are not honoured; this is a stated limitation.
- Fallback by script: for a cluster the span's own fonts do not cover, candidates are ordered by a built-in list for the cluster's script, then by any face whose block bit is set, and each candidate is confirmed with a real `cmap` lookup before use. Han is ordered by the span's language, then the locale (`zh-Hans`, `zh-Hant`, `ja`, `ko`), because the same code points need different glyphs. The result is cached per `(script, block, language, style bucket)`.
- `FontSourcePolicy::BundledOnly` turns the system index off. Tests and golden frames use it, so they render the same on every machine.

**Bundled default fonts (`default_fonts.npk`).**
- `embedded_latin_font.npk` holds a subset of the default UI face (Basic Latin, Latin-1, general punctuation and the arrows and geometric shapes the stock widgets draw; target at most `96 KiB`) as a RODATA byte array, generated by `tools/gen_embedded_font.py` the same way `npkcompress` carries its Brotli dictionary. With no font file, no data directory and no home directory, text still appears.
- The full default families are files in `assets/fonts/`, installed into a data directory found in this order: `$NPKGUI_DATA_DIR`, `<directory of /proc/self/exe>/../share/npkgui`, `<dir>/npkgui` for each `$XDG_DATA_DIRS` entry. First release: one UI sans family and one monospace family. A colour emoji font is not bundled by default (it is several megabytes); the system one is used when present and an optional asset package can supply one.
- Which families to bundle is the owner's choice. Each must be under a licence that allows redistribution and embedding (for example OFL-1.1), with its licence file committed beside it.

### 5.3 Line Layout Features (`WP-26`, part 3 of `line_breaker_bidi.npk`)

`ParagraphStyle` carries what a toolkit's labels, buttons, inputs and editors need on the first day:

- **Alignment**: `Start`, `End`, `Left`, `Right`, `Center`, `Justify`. `Start` and `End` follow the paragraph direction, and a line wider than its box is start-aligned and overflows the end edge (`resolve_align_offset_q6` in the seed). `Justify` widens the gaps at word spaces only; the last line and a line ending in a mandatory break are not justified; the shares come from `justify_gap_extra_q6`, so a justified line ends exactly on the box edge. Kashida and inter-character justification are deferred.
- **Tabs**: a tab character is its own item, never shaped. Its advance runs to the next multiple of `tab_width` (in space advances of the paragraph's first font; default `8`) from the line's start edge (`next_tab_stop_q6`).
- **White space and wrapping**: `Normal` (collapse, wrap), `Pre` (keep, no wrap), `PreWrap` (keep, wrap), `NoWrap`. `wrap` is `Word` or `Anywhere` (grapheme clusters). Spaces at the end of a wrapped line hang: they do not count toward the line's width when breaking and still have caret positions. `wrap_indent_q6` indents continuation lines (the editor uses it to keep wrapped code under its own indentation).
- **Overflow**: `max_lines` and `overflow` = `Clip`, `EllipsisEnd`, `EllipsisStart` or `EllipsisMiddle`. The ellipsis is U+2026 shaped in the run's font (three full stops when the font lacks it). Text is removed whole grapheme clusters at a time until the line plus the ellipsis fits. Truncation removes text at the logical end (or start) and the ellipsis takes the paragraph's direction and is reordered with the line; `EllipsisMiddle` (file paths) applies to lines of one bidi level and falls back to `EllipsisEnd` on mixed-direction lines. The untruncated text stays available for tooltips and accessibility.
- **Spacing**: `letter_spacing_q6` and `word_spacing_q6` are added after shaping, per cluster. Letter spacing switches off optional ligatures (`liga`, `clig`) for the run, as CSS requires, and is not applied between cursively joined glyphs.
- **Line height**: `Normal`, `Fixed(q6)` or `Multiple(q16)` of the first font's size. `resolve_line_box_q6` gives every line a whole-pixel height and baseline; with a fixed or multiple height a fallback font with taller metrics cannot change the line pitch, which an editor and a terminal both rely on. `first_baseline()` and `last_baseline()` are exported for baseline alignment between widgets.
- **Features and language**: OpenType feature settings per span (`calt`, `liga`, `tnum`, `ss01`, ...) and a BCP 47 language (selects `locl` forms and the Han fallback order).
- **Decoration data**: underline, strike-through, dotted and wavy (diagnostics) with position and thickness from `post` and `OS/2`. Layout only records them; painting draws them (section 5.5). Skipping descenders is deferred.
- **Hit testing and movement**: `hit_test_point(x, y) -> (byte offset, affinity)`, `caret_rects(offset, affinity)`, `selection_rects(lo, hi)`, `line_count()`, `line_metrics(i)`, `line_of_offset(offset)`, and `move_caret(offset, affinity, Left | Right | Up | Down | WordLeft | WordRight | LineStart | LineEnd, visual: bool)`. Left and right move by grapheme cluster, in visual or logical order; word movement uses the UAX #29 word boundaries of `WP-28`; up and down keep the caret's remembered X.

Deferred, and stated so nobody assumes them: hyphenation dictionaries, vertical writing, ruby, text on a path, optical margins.

### 5.4 Plain-Text Fast Path and Shape Cache (`WP-27`)

Most of the text a toolkit and an IDE lay out is ASCII: labels, menus, logs, source code. Running bidi analysis, script itemization, cluster-by-cluster fallback and the shaper on it is correct and wasteful.

- **Level A (ASCII paragraph)**: when every byte of the paragraph is below `0x80` (one SIMD `or`-reduction over the bytes) and the base direction is left-to-right, the engine skips bidi analysis (everything is level `0`), script itemization (one Latin run per style span), per-cluster fallback (a 96-entry glyph table per font instance answers coverage), and the segmentation tries (every byte is a cluster except CR LF; line-break classes come from a 128-entry table). The shaper still runs, because fonts kern and substitute ASCII.
- **Level B (simple font)**: a font is flagged `simple_ascii` when it is loaded if no `GSUB` or `GPOS` lookup reachable from the default features of `latn` or `DFLT` covers a printable-ASCII glyph, and it has no `kern` table. For such a font (most monospace fonts with ligatures off) the glyph ids and advances come from two 96-entry tables per `(font instance, size)` and the shaper is not called. `is_simple_text_scalar` in the seed is the per-scalar test: tab is not simple (it needs a tab stop) and nothing at or above `0x7F` is.
- The fast path must be unobservable: `AT-GUI-24` requires its glyphs, positions, clusters and break offsets to equal the general path's exactly.
- **Shape cache (`shape_cache.npk`)**: shaped runs are cached under `(ShapePlanKey, size, XXH64 of the run's bytes, length)`, bounded by `GuiLimits.max_shape_cache_bytes` (default `16 MiB`) with least-recently-used eviction. Menu items, labels and repeated source lines hit it. Splitting runs at spaces to cache single words is not done: it is only exact for fonts with no contextual lookups across a space, and the run cache already covers the common cases.

### 5.5 Painting a Paragraph (`WP-29`, `PORT-GUI-11`)

`paragraph_paint` is the only place text meets the renderer, and it emits commands; it draws no pixel.

- Only lines `first_line..last_line` are emitted, so a long document costs what is on screen. `lines_in_rect(clip)` gives the range.
- One `GlyphRunCmd` per visual run and font instance, glyph positions relative to the run origin. The origin's Y is a whole physical pixel (the line box guarantees it once `origin_px` is whole); X positions keep their fraction and the glyph cache quantizes them to quarter pixels.
- `PaintTextOpts.opaque_background` says the run sits on a solid opaque colour; only then is `subpixel_lcd` requested. The scene builder clears it again inside a translucent layer.
- Selection rectangles go behind the glyphs and carets in front, as quads snapped to physical pixels. Underlines and strike-throughs are quads at least one physical pixel thick. A wavy underline is one cached path per `(thickness, wavelength)`, repeated along the run with a clip.
- Hex tofu is emitted as `VectorPathCmd`s from the `OutlineCmd`s of `WP-05`. Inline boxes are left empty for the widget that owns them. Trojan Source badges are quads plus an icon id.
- Text colour is the span's; `PaintTextOpts` may override it for selected text.

### 5.6 Where Rasterization Went

Sections 5.2 to 5.4 of the first edition of this document (the `ftgrays` rasterizer and LCD filter, the Slug curve and band layout, and linear-light blending) are now section 3.4 of `npkrender-scene/research/NPKRENDER-SCENE-MASTER-BLUEPRINT.md`, with the same formulas. The five rasterizer contracts of the old seed are in `npkrender-scene/src/seed/npkrender_glyph_seed.npk`.

---

## 6. Master Granular Execution Plan for `npkgui` Phase 1 (`18` WPs, `6` Ports, `17` Gates)

### 6.1 Execution Topologies

- **Stage 0 (`WP-00..WP-02`, sequential)**: build and NIKOS scripts, `PORT-GUI-01..02` contracts and foundation bridge adapters, and the NIKOS-verified Phase-0 seed.
- **Stages 1 to 3 (three tracks with no shared files)**:
  - **Track A (`src/fonts/*`, `assets/fonts/*`)**: `WP-03..WP-05`, then `WP-25` (bundled fonts) and `WP-24` (system font index).
  - **Track B (`tools/gen_uax14_uax29_tables.py`, `src/text/*` except `paragraph_paint.npk`)**: `WP-06..WP-10`, then `WP-28` (words), `WP-26` (layout features) and `WP-27` (fast path and shape cache). `WP-09`, `WP-10` and `WP-26` are parts 1, 2 and 3 of one file and run in that order.
  - **Track C (`src/text/paragraph_paint.npk`)**: `WP-29`, after `WP-10` and after `npkrender-scene`'s contracts (`WP-RGUI-01`, `WP-RGUI-04`) exist.
- **Stage 4 (`WP-23`)**: `npkgui_font_demo.npk`, `verify_golden_frames.py` (`12` golden scenes bit-exact at `-O0 == -O2`), and the `npkc --obligations` + NIKOS `SAFE` signoff.

`nitpick.toml` and `scripts/verify_seed.sh` are created by `WP-00`. The toolkit's `WP-TK-01` and `WP-TK-02` later extend the same two files; they depend on `WP-00` and never run beside it.

### 6.2 Master Work-Package Table (`WP-00..WP-29`)

| WP ID | Stage / Track | Model Tier | Owned Paths (Zero Collision) | Ports (`Consumes -> Provides`) | Granular Deliverable & Verification Gate |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `WP-00` | `Stage 0` | `TIER-S` | `nitpick.toml`, `scripts/build.sh`, `scripts/verify_seed.sh`, `scripts/run_golden_frames.sh`, `tests/check_npkgui_plan.py` | `NONE -> NONE` | Out-of-tree `npkc --extra-picky=no-wildx` builder + SROA->`ikos-pp`->`ikos-analyzer` NIKOS runner + 5-repo plan checker (`AT-GUI-01`, `AT-GUI-02`). |
| `WP-01` | `Stage 0` | `TIER-M` | `src/contracts/handles.npk`, `src/contracts/geom_color.npk`, `src/seed/npkgui_font_seed.npk` | `PORT-RGUI-01 -> PORT-GUI-01` | `int64` handles, `GuiLimits`, `TickBudget`, re-exports of the renderer's geometry and colour types, and the NIKOS-verified Phase-0 seed (`AT-GUI-01..03`). Until `npkrender-scene`'s `WP-RGUI-01` lands, `geom_color.npk` holds stand-in definitions with the same fields. |
| `WP-02` | `Stage 0` | `TIER-M` | `src/contracts/foundation_bridge.npk` | `PORT-GUI-01 -> PORT-GUI-02` | Typed cross-repo adapter bindings to `npkcompress` (`PORT-CMP-11`), `npkimg` (`PORT-IMG-01..12`), `npktext-bidi` (`PORT-BIDI-01..09`), and `npktext-shape` (`PORT-SHAPE-01..15`) (`AT-GUI-02`). |
| `WP-03` | `Stage 1 / Track A` | `TIER-M` | `src/fonts/font_collection.npk` | `PORT-GUI-01, PORT-GUI-02 -> NONE` | Append-only `FontCollection` loading `.ttf`/`.otf`/`.ttc`/`.woff`/`.woff2` via `npkcompress` + `npktext-shape` with CSS-style weight/width/slope distance matching, font instances with snapped variation coordinates, and the `simple_ascii` flag computed on load (`AT-GUI-04`). |
| `WP-04` | `Stage 1 / Track A` | `TIER-M` | `src/fonts/fallback_cascade.npk` (Part 1: Cascade) | `PORT-GUI-01, PORT-GUI-02 -> NONE` | Cluster-coherent (`base + marks + UVS`) script-aware font fallback resolver across UI Sans, Mono, Arabic, Indic, CJK & Color Emoji faces (`AT-GUI-04`, `AT-GUI-05`). |
| `WP-05` | `Stage 1 / Track A` | `TIER-S` | `src/fonts/fallback_cascade.npk` (Part 2: Hex Tofu) | `PORT-GUI-01, PORT-GUI-02 -> PORT-GUI-03` | Procedural `[XXXX]` / `[XXXXXX]` vector `OutlineCmd` hex-tofu generator for unmapped codepoints (`AT-GUI-05`). |
| `WP-06` | `Stage 1 / Track B` | `TIER-H` | `tools/gen_uax14_uax29_tables.py` (part 1), `src/text/uax_tables_u18.npk` | `PORT-GUI-01 -> NONE` | Unicode 18.0.0 `<28 KiB` RODATA tries + state tables for UAX #29 graphemes & UAX #14 (`AT-GUI-06`). |
| `WP-07` | `Stage 1 / Track B` | `TIER-H` | `src/text/segmenter_uax14_29.npk` | `PORT-GUI-01 -> PORT-GUI-04` | `O(N)` UAX #29 Extended Grapheme Cluster & UAX #14 Line-Break iterator passing official Unicode 18.0.0 `GraphemeBreakTest.txt` & `LineBreakTest.txt`, and the per-scalar grapheme-break step function of `PORT-GUI-04` (`AT-GUI-06`, `AT-GUI-07`). |
| `WP-08` | `Stage 2 / Track B` | `TIER-H` | `src/text/itemizer_shaper.npk` | `PORT-GUI-02..04 -> NONE` | Multi-run `(BidiLevel x Script x StyleSpan x FallbackFont)` itemizer + 2-epoch unwrapped `ShapedPara` cache (`AT-GUI-08`). |
| `WP-09` | `Stage 2 / Track B` | `TIER-H` | `src/text/line_breaker_bidi.npk` (Part 1: Wrap & Cut) | `PORT-GUI-02..04 -> NONE` | Greedy line wrapper using `npktext-shape` `UNSAFE_TO_BREAK` `O(1)` scissor-cutting + emergency grapheme wrap + `InlineBox` widget placeholders, each with a width, an ascent and a descent (`AT-GUI-08`, `AT-GUI-09`). |
| `WP-10` | `Stage 2 / Track B` | `TIER-M` | `src/text/line_breaker_bidi.npk` (Part 2: Visual Lines) | `PORT-GUI-02..04 -> PORT-GUI-05` | Per-line `npktext-bidi::reorder_line` (`L1+L2`), `GDEF` `LigCaretList` intra-ligature carets, split-caret/selection rects, and `HL4` Trojan-Source warning badges (`AT-GUI-09`). |
| `WP-11` | moved | | `npkrender-scene/src/glyph/bezier_flatten_q6.npk` | | Now `WP-RGUI-29` (gate `AT-RGUI-23`). |
| `WP-12` | moved | | `npkrender-scene/src/glyph/ftgrays_aa.npk` (part 1) | | Now `WP-RGUI-30` (gate `AT-RGUI-23`). |
| `WP-13` | moved | | `npkrender-scene/src/glyph/ftgrays_aa.npk` (part 2) | | Now `WP-RGUI-31` (gate `AT-RGUI-24`). |
| `WP-14` | moved | | `npkrender-scene/src/glyph/colr_compositor.npk` (part 1) | | Now `WP-RGUI-32` (gate `AT-RGUI-25`). |
| `WP-15` | moved | | `npkrender-scene/src/glyph/colr_compositor.npk` (part 2) | | Now `WP-RGUI-33` (gates `AT-RGUI-25`, `AT-RGUI-26`). |
| `WP-16` | moved | | `npkrender-scene/src/glyph/slug_gpu_compiler.npk` (part 1) | | Now `WP-RGUI-34` (gate `AT-RGUI-27`). |
| `WP-17` | moved | | `npkrender-scene/src/glyph/slug_gpu_compiler.npk` (part 2) | | Now `WP-GPU-09` in `npkrender-gpu` (`src/vulkan/shaders_slug.npk`; gates `AT-GPU-03`, `AT-GPU-04`, `AT-GPU-10`). It was `WP-RGUI-35` for one revision. |
| `WP-18` | moved | | `npkrender-scene/src/glyph/glyph_cache.npk` | | Now `WP-RGUI-36` (gates `AT-RGUI-08`, `AT-RGUI-28`). |
| `WP-19` | retired | | | | The text blitter is `npkrender-fb`'s (`PORT-FB-06`); its blend rule is restated in `npkrender-scene` section 3.4 and checked by `AT-RGUI-28`. |
| `WP-20` | retired | | | | Sprites, 9-slice, rectangle and rounded-rectangle painting are `npkrender-fb` primitives (`PORT-FB-02`, `PORT-FB-05`) reached through `SceneBuilder`. |
| `WP-21` | retired | | | | Headless frames come from `npkrender-fb`'s `HeadlessTarget` through `renderer_capture_png` (`AT-RGUI-18`). |
| `WP-22` | retired | | | | Wayland and X11 presentation is the toolkit hosts' (`WP-TK-03`, `WP-TK-05`) over `npkrender-scene`'s `SurfaceTransport`. |
| `WP-23` | `Stage 4` | `TIER-H` | `src/bin/npkgui_font_demo.npk`, `tests/verify_golden_frames.py`, `tests/data/golden/` | `PORT-GUI-01..05, PORT-GUI-11, PORT-RGUI-11 -> NONE` | End-to-end showcase & 12-scene `-O0 == -O2` SHA-256 golden-frame verification through `GuiRenderer` on the framebuffer backend + `npkc --obligations` & NIKOS `SAFE` signoff (`AT-GUI-19`, `AT-GUI-20`). |
| `WP-24` | `Stage 2 / Track A` | `TIER-H` | `src/fonts/system_fonts.npk` | `PORT-GUI-01, PORT-GUI-02 -> PORT-GUI-03` (extends; after `WP-05`) | System font index of section 5.2: bounded directory walk, per-face name / `OS/2` / coverage summary, checksummed on-disk cache with atomic replace, `TickBudget`-sliced scan and revalidation, lazy loading, generic families, per-script and per-language fallback order, `FontSourcePolicy::BundledOnly` (`AT-GUI-21`). |
| `WP-25` | `Stage 1 / Track A` | `TIER-M` | `assets/fonts/*`, `tools/gen_embedded_font.py`, `src/fonts/embedded_latin_font.npk`, `src/fonts/default_fonts.npk` | `PORT-GUI-01, PORT-GUI-02 -> PORT-GUI-03` (extends; after `WP-03`) | Bundled default UI sans and monospace families with licence files, data-directory lookup, and the embedded subsetted Latin face (`AT-GUI-22`). |
| `WP-26` | `Stage 3 / Track B` | `TIER-H` | `src/text/line_breaker_bidi.npk` (Part 3: Layout Features) | `PORT-GUI-02..04 -> PORT-GUI-05` (extends; after `WP-10` and `WP-28`) | `ParagraphStyle` of section 5.3: alignment and justification, tabs, white-space and wrap modes, hanging spaces, wrap indent, `max_lines` and the three ellipsis modes, letter and word spacing, line-height modes with whole-pixel line boxes, decoration records, hit testing and caret movement (`AT-GUI-23`). |
| `WP-27` | `Stage 3 / Track B` | `TIER-H` | `src/text/fast_path.npk`, `src/text/shape_cache.npk` | `PORT-GUI-02..04 -> PORT-GUI-05` (extends; after `WP-08`) | Level A and Level B plain-ASCII paths and the byte-bounded shaped-run cache of section 5.4 (`AT-GUI-24`). |
| `WP-28` | `Stage 2 / Track B` | `TIER-M` | `tools/gen_uax14_uax29_tables.py` (part 2; after `WP-06`), `src/text/uax29_word_tables_u18.npk`, `src/text/segmenter_words.npk` | `PORT-GUI-01 -> PORT-GUI-04` (extends) | UAX #29 word boundaries passing the official `WordBreakTest.txt`, with `word_range_at(offset)` and `next_word_boundary` / `prev_word_boundary` (`AT-GUI-25`). |
| `WP-29` | `Stage 3 / Track C` | `TIER-M` | `src/text/paragraph_paint.npk` | `PORT-GUI-05, PORT-RGUI-01..03 -> PORT-GUI-11` (after `WP-10`) | `paragraph_paint` of section 5.5: visible-line emission, `GlyphRunCmd`s per run and font instance, LCD eligibility, selection, caret and decoration quads, tofu paths (`AT-GUI-26`). |

---

## 7. Machine-Checkable Acceptance Gates (`AT-GUI-01..09`, `AT-GUI-19..26`)

Layout gates compare numbers and need no renderer. Rendered gates use only the bundled fonts (`FontSourcePolicy::BundledOnly`), so they give the same result on every machine. A timing threshold is a ratio between two runs of the same binary on the same machine, or an absolute figure recorded for the reference machine in `roadmap/PERF-BASELINE.md`.

| Gate ID | Stage | Concrete Pass / Fail Verification Criterion |
| :--- | :--- | :--- |
| `AT-GUI-01` | `Stage 0` | `scripts/verify_seed.sh` compiles `src/seed/npkgui_font_seed.npk` (`--extra-picky=no-wildx`) to zero-libc static ELFs with `-O0 == -O2` exit `0`. |
| `AT-GUI-02` | `Stage 0` | `check_npkgui_plan.py` verifies `0` file collisions across Tracks `A..C` and that every port this blueprint consumes exists under that number in its owner's blueprint (`npkcompress`, `npkimg`, `npktext-bidi`, `npktext-shape`, `npkrender-scene`). |
| `AT-GUI-03` | `Stage 0` | NIKOS (`SROA -> ikos-pp -> ikos-analyzer`) proves `npk.npkgui_font_seed.nikos_proof_harness` `SAFE` (`0` unsafe checks, `0` warnings). |
| `AT-GUI-04` | `Stage 1` | `FontCollection` loads the bundled `.ttf`, `.otf`, `.ttc`, `.woff` (via `npkcompress` `zlib`), and `.woff2` (via `npkcompress` `Brotli`) test fonts with monotonic `FontId` stability, and a truncated or bit-flipped font file is rejected with an error and no fault (1,000 mutations per format). |
| `AT-GUI-05` | `Stage 1` | Fallback cascade keeps base + combining marks + UVS selectors on a single resolved face, and for an unmapped Private Use codepoint emits the `[XXXX]` hex-tofu outline whose digits equal the codepoint. |
| `AT-GUI-06` | `Stage 1` | **Unicode 18.0.0 UAX #29 Gate**: `segmenter_uax14_29.npk` passes **`100.00%`** of official Unicode 18.0.0 `GraphemeBreakTest.txt`. |
| `AT-GUI-07` | `Stage 1` | **Unicode 18.0.0 UAX #14 Gate**: `segmenter_uax14_29.npk` passes **`100.00%`** of official Unicode 18.0.0 `LineBreakTest.txt`. |
| `AT-GUI-08` | `Stage 2` | Resizing wrap width across 50 steps (`200 px .. 1200 px`) on a 10,000-word multi-script document re-runs `npktext-shape` **only** on `UNSAFE_TO_BREAK` split words (`>= 95%` scissor-cut cache hit rate), and at every step the glyph ids, clusters and positions equal those of an uncached full reshape. |
| `AT-GUI-09` | `Stage 2` | For the committed mixed English + Arabic + Hebrew + code cases (at least 40, under `tests/data/bidi_layout/`), line breaks, visual run order, intra-ligature and split caret rectangles and selection rectangles equal the expected values, and `HL4` Trojan-Source badges are reported on exactly the lines that contain the `CVE-2021-42574` controls. |
| `AT-GUI-10..15` | moved | Now `AT-RGUI-23` (coverage vs FreeType), `AT-RGUI-24` (LCD filter), `AT-RGUI-25` (`COLR`), `AT-RGUI-26` (bitmap strikes), `AT-RGUI-27` (Slug buffers), `AT-RGUI-08` and `AT-RGUI-28` (glyph cache pinning). |
| `AT-GUI-16` | moved | Light and dark stem weight is `AT-RGUI-28`. |
| `AT-GUI-17` | moved | Headless PNG and QOI round trip is part of `AT-RGUI-18`. |
| `AT-GUI-18` | retired | Live Wayland and X11 presentation is gated in the toolkit blueprint (`AT-TK-04`, `AT-TK-07`). |
| `AT-GUI-19` | `Stage 4` | **12-Scene `-O0 == -O2` Golden-Frame SHA-256 Gate**: `verify_golden_frames.py` renders all 12 canonical scenes (Latin VF, Arabic Nastaliq, Hebrew, Devanagari, CJK wrap, `COLRv1` emoji, `CBDT` emoji, Split Caret + Selection, `HL4` Trojan Source code, tabs + justification + ellipsis, LCD Subpixel, Dark-vs-Light theme) through `GuiRenderer` with `ForceFramebuffer` at `-O0` and `-O2` with **100% identical SHA-256 digests**, equal to the committed digests. |
| `AT-GUI-20` | `Stage 4` | The Phase-1 stack (`npkcompress` + `npkimg` + `npktext-bidi` + `npktext-shape` + `npkgui`'s Phase-1 modules) compiles `--extra-picky=no-wildx` with `0` NIKOS definite unsafe checks/warnings and discharged `npkc --obligations`. |
| `AT-GUI-21` | `Stage 2` | **System fonts**: over a fixture tree in a temporary `XDG_DATA_HOME` (valid faces, a symlink loop, a zero-length file, a truncated file, a file with a `name` offset past its end), the index holds exactly the valid faces and the walk ends; a second start reads the cache and opens `0` font files; flipping any single byte of the cache (500 positions) leads to a rebuild or a correct index, never a fault or a wrong face; with `BundledOnly` no file outside the data directory is opened; reading a cached 2,000-face index costs less than `5 ms` on the reference machine. |
| `AT-GUI-22` | `Stage 1` | **Zero-font start**: with `HOME` and every `XDG_*` variable unset, no data directory and an empty `/usr/share/fonts`, a Basic Latin and Latin-1 paragraph lays out from the embedded face with `0` tofu glyphs; with the data directory present both default families resolve; every file under `assets/fonts/` has a licence file beside it; `embedded_latin_font.npk` equals the generator's output for the committed source font byte for byte. |
| `AT-GUI-23` | `Stage 3` | **Layout features**: committed expectation files cover tab stops; each alignment in left-to-right and right-to-left paragraphs including overflowing lines; justification (the gap shares sum to the slack exactly, last line not justified); the three ellipsis modes (no grapheme cluster split, resulting width `<=` the box, mixed-direction fallback); `max_lines`; letter spacing (ligatures off, no gap inside Arabic joins); fixed line height with a taller fallback font (all baselines equally spaced, all on whole pixels); the four white-space modes, hanging spaces and wrap indent; hit testing and every `move_caret` direction in both visual and logical order. All compare equal. |
| `AT-GUI-24` | `Stage 3` | **Fast path**: for each bundled font, Level A and Level B output (glyph ids, advances, clusters, break offsets, line boxes) equals the general path's on a `1 MiB` ASCII corpus of source code and prose; one non-ASCII byte anywhere sends the paragraph down the general path; Level B lays the corpus out at least `10x` faster than the general path in the same run; the shape cache never exceeds `max_shape_cache_bytes`. |
| `AT-GUI-25` | `Stage 2` | **Words**: `segmenter_words.npk` passes **`100.00%`** of official Unicode 18.0.0 `WordBreakTest.txt`, and `word_range_at` and word-wise caret movement equal the committed cases (Latin with apostrophes and numbers, CJK, Thai as a single run, mixed scripts, emoji sequences). |
| `AT-GUI-26` | `Stage 3` | **Paint**: painting 50 visible lines of a 100,000-line paragraph emits commands for exactly those lines; every run origin's Y is a whole physical pixel at scales `120`, `150`, `180`, `210` and `240`; `subpixel_lcd` is set only with `opaque_background`; every decoration quad is at least one physical pixel thick; selection quads precede glyph runs and carets follow them in the command order. |

---

## 8. Live-Verified Phase-0 Seed (`src/seed/npkgui_font_seed.npk`)

The seed states the five line-layout contracts this phase adds (`next_tab_stop_q6`, `justify_gap_extra_q6`, `resolve_align_offset_q6`, `resolve_line_box_q6`, `is_simple_text_scalar`). It compiles with `npkc --extra-picky=no-wildx`, links to static zero-libc ELFs that exit `0` at `-O0` and `-O2`, and is NIKOS-clean (`SROA -> ikos-pp -> ikos-analyzer` with `var-pack-dbm-congruence`: **`200` checks: `116` ok, `84` unreachable, `0` errors, `0` warnings**). This covers the calls the harness makes with fixed arguments, not every input, and NIKOS does not model Nitpick traps such as `IntOverflow`; discharge `npkc --obligations` for those. The rasterizer contracts that the first edition's seed held are in `npkrender-scene/src/seed/npkrender_glyph_seed.npk`.

```nitpick
// Phase-0 Executable Seed & NIKOS Soundness Harness for npkgui Phase 1: fonts, shaping and line layout (shaglama/npkgui).
// The glyph rasterizer contracts that used to be here are in npkrender-scene/src/seed/npkrender_glyph_seed.npk.
mod:npkgui_font_seed;

pub fixed int64:Q26_6_ONE_PIXEL = 64i64;

#[derive(Copy)] pub struct:FontStackId = { int64:i; };
#[derive(Copy)] pub struct:ParagraphId = { int64:i; };

pub fixed FontStackId:NO_FONT_STACK = FontStackId{ i: 0i64 };
pub fixed ParagraphId:NO_PARAGRAPH  = ParagraphId{ i: 0i64 };

pub fixed int64:ALIGN_START  = 0i64;
pub fixed int64:ALIGN_END    = 1i64;
pub fixed int64:ALIGN_LEFT   = 2i64;
pub fixed int64:ALIGN_RIGHT  = 3i64;
pub fixed int64:ALIGN_CENTER = 4i64;

// The next tab stop strictly beyond `x_q6`, both measured from the line's start edge. A tab always advances: at a stop it
// moves to the following one. A tab width under one pixel means tabs are off and the position is returned unchanged.
pub func:next_tab_stop_q6 = int64(int64:x_q6, int64:tab_width_q6) pure never fails {
    int64:cx = is (x_q6 < 0i64) : 0i64 : (is (x_q6 > 1073741824i64) : 1073741824i64 : x_q6);
    if (tab_width_q6 < 64i64) { pass cx; }
    int64:tw = is (tab_width_q6 > 1048576i64) : 1048576i64 : tab_width_q6;
    pass (((cx / tw) + 1i64) * tw);
};

// Justification: the share of `extra_q6` that gap `gap_index` (0-based) of `gap_count` receives. The shares differ by at
// most one unit and sum to `extra_q6` exactly, so a justified line ends on the box edge with no accumulated rounding.
pub func:justify_gap_extra_q6 = int64(int64:extra_q6, int64:gap_count, int64:gap_index) pure never fails {
    if ((extra_q6 <= 0i64) || (gap_count <= 0i64) || (gap_index < 0i64) || (gap_index >= gap_count)) { pass 0i64; }
    int64:ex = is (extra_q6 > 1073741824i64) : 1073741824i64 : extra_q6;
    int64:gc = is (gap_count > 1048576i64) : 1048576i64 : gap_count;
    int64:base = ex / gc;
    int64:rem = ex - (base * gc);
    pass (is (gap_index < rem) : (base + 1i64) : base);
};

// Where a line's left edge sits inside the available width. `Start` and `End` follow the paragraph direction.
// A line wider than the box is start-aligned whatever `align` says and overflows the end edge (CSS Text 3, section 7.1),
// so in a right-to-left paragraph the result is negative.
pub func:resolve_align_offset_q6 = int64(int64:line_width_q6, int64:avail_q6, int64:align, bool:rtl) pure never fails {
    int64:lw = is (line_width_q6 < 0i64) : 0i64 : (is (line_width_q6 > 1073741824i64) : 1073741824i64 : line_width_q6);
    int64:av = is (avail_q6 < 0i64) : 0i64 : (is (avail_q6 > 1073741824i64) : 1073741824i64 : avail_q6);
    int64:free = av - lw;
    if (free <= 0i64) { pass (is (rtl) : free : 0i64); }
    if (align == 4i64) { pass (free >> 1i64); }
    if (align == 3i64) { pass free; }
    if (align == 2i64) { pass 0i64; }
    if (align == 1i64) { pass (is (rtl) : 0i64 : free); }
    pass (is (rtl) : free : 0i64);
};

// One line box. Height and baseline are whole pixels, so every glyph row of a paragraph sits on the pixel grid (the glyph
// cache has one Y phase). With `fixed_height_q6 > 0` every line has that height and a fallback font with taller metrics
// cannot change the line pitch; with `0` the height is `ascent + descent + line_gap`, rounded up. The baseline is the
// ascent plus half of the leading, as in CSS.
#[derive(Copy)]
pub struct:LineBoxQ6 = {
    int64:height_q6;
    int64:baseline_q6;
};

pub func:resolve_line_box_q6 = LineBoxQ6(int64:ascent_q6, int64:descent_q6, int64:line_gap_q6, int64:fixed_height_q6) pure never fails {
    int64:asc = is (ascent_q6 < 0i64) : 0i64 : (is (ascent_q6 > 16777216i64) : 16777216i64 : ascent_q6);
    int64:desc = is (descent_q6 < 0i64) : 0i64 : (is (descent_q6 > 16777216i64) : 16777216i64 : descent_q6);
    int64:gap = is (line_gap_q6 < 0i64) : 0i64 : (is (line_gap_q6 > 16777216i64) : 16777216i64 : line_gap_q6);
    int64:fixed_h = is (fixed_height_q6 < 0i64) : 0i64 : (is (fixed_height_q6 > 16777216i64) : 16777216i64 : fixed_height_q6);
    int64:raw_h = is (fixed_h > 0i64) : fixed_h : (asc + desc + gap);
    int64:h = ((raw_h + 63i64) >> 6i64) << 6i64;
    // 2 * baseline = 2 * asc + (h - asc - desc); a fixed height below the content height gives negative leading.
    int64:two_b = is ((asc + h) < desc) : 0i64 : ((asc + h) - desc);
    pass LineBoxQ6{ height_q6: h, baseline_q6: ((two_b + 64i64) >> 7i64) << 6i64 };
};

// Simple-text fast path: a run made only of printable ASCII needs no bidi analysis, no script itemization and no cluster
// merging. Tab, other controls and DEL are excluded. Whether the font substitutes or kerns ASCII is a separate per-font
// flag computed when the font is loaded.
pub func:is_simple_text_scalar = bool(int64:scalar) pure never fails {
    pass ((scalar >= 32i64) && (scalar <= 126i64));
};

pub func:nikos_proof_harness = int32() never fails {
    // 1. Tab stops every 32 px (2048): from 0 and from 100/64 px to 2048, from a stop to the next one, tabs off returns x
    if ((raw next_tab_stop_q6(0i64, 2048i64)) != 2048i64) { pass 1i32; }
    if ((raw next_tab_stop_q6(100i64, 2048i64)) != 2048i64) { pass 2i32; }
    if ((raw next_tab_stop_q6(2048i64, 2048i64)) != 4096i64) { pass 3i32; }
    if ((raw next_tab_stop_q6(100i64, 0i64)) != 100i64) { pass 4i32; }

    // 2. Ten units over three gaps: 4, 3, 3, summing to ten; an index outside the gaps gets nothing
    int64:g0 = raw justify_gap_extra_q6(10i64, 3i64, 0i64);
    int64:g1 = raw justify_gap_extra_q6(10i64, 3i64, 1i64);
    int64:g2 = raw justify_gap_extra_q6(10i64, 3i64, 2i64);
    if ((g0 != 4i64) || (g1 != 3i64) || (g2 != 3i64)) { pass 5i32; }
    if ((g0 + g1 + g2) != 10i64) { pass 6i32; }
    if ((raw justify_gap_extra_q6(10i64, 3i64, 3i64)) != 0i64) { pass 7i32; }

    // 3. A 100 px line (6400) in 300 px (19200): Start is left in LTR and right in RTL, End the reverse, Center halves
    if ((raw resolve_align_offset_q6(6400i64, 19200i64, 0i64, false)) != 0i64) { pass 8i32; }
    if ((raw resolve_align_offset_q6(6400i64, 19200i64, 0i64, true)) != 12800i64) { pass 9i32; }
    if ((raw resolve_align_offset_q6(6400i64, 19200i64, 1i64, false)) != 12800i64) { pass 10i32; }
    if ((raw resolve_align_offset_q6(6400i64, 19200i64, 4i64, true)) != 6400i64) { pass 11i32; }
    // A 400 px line (25600) in 300 px overflows the end edge: 0 in LTR, -100 px in RTL, even when centred
    if ((raw resolve_align_offset_q6(25600i64, 19200i64, 4i64, false)) != 0i64) { pass 12i32; }
    if ((raw resolve_align_offset_q6(25600i64, 19200i64, 4i64, true)) != (0i64 - 6400i64)) { pass 13i32; }

    // 4. Ascent 12 px, descent 4 px: natural box 16 px with the baseline at 12 px; a fixed 20 px box puts it at 14 px
    LineBoxQ6:natural = raw resolve_line_box_q6(768i64, 256i64, 0i64, 0i64);
    if ((natural.height_q6 != 1024i64) || (natural.baseline_q6 != 768i64)) { pass 14i32; }
    LineBoxQ6:fixed_box = raw resolve_line_box_q6(768i64, 256i64, 0i64, 1280i64);
    if ((fixed_box.height_q6 != 1280i64) || (fixed_box.baseline_q6 != 896i64)) { pass 15i32; }
    // Fractional metrics (11.59 px + 3.09 px) still give whole pixels: 15 px tall, baseline at 12 px
    LineBoxQ6:frac = raw resolve_line_box_q6(742i64, 198i64, 0i64, 0i64);
    if ((frac.height_q6 != 960i64) || (frac.baseline_q6 != 768i64)) { pass 16i32; }

    // 5. 'A' is simple; tab, DEL and U+00E9 are not
    if (!(raw is_simple_text_scalar(65i64))) { pass 17i32; }
    if (raw is_simple_text_scalar(9i64)) { pass 18i32; }
    if (raw is_simple_text_scalar(127i64)) { pass 19i32; }
    if (raw is_simple_text_scalar(233i64)) { pass 20i32; }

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
- **CSS Text Module Level 3 (alignment of overflowing lines, white-space processing, letter spacing and ligatures)**: [https://www.w3.org/TR/css-text-3/](https://www.w3.org/TR/css-text-3/)
- **Unicode 18.0.0 UAX #29 word boundaries (`WordBreakTest.txt`)**: [https://www.unicode.org/reports/tr29/](https://www.unicode.org/reports/tr29/)
- **XDG Base Directory Specification (font, cache and data directories)**: [https://specifications.freedesktop.org/basedir-spec/latest/](https://specifications.freedesktop.org/basedir-spec/latest/)
- **2025–2026 Multi-Crate GUI Typography References**: [Linebender `Parley`](https://github.com/linebender/parley), [`Vello` Glyph Atlas Pinning PRs](https://github.com/linebender/vello/pulls), [HarfBuzz 15.2.0 `hb-raster` / `hb-gpu`](https://github.com/harfbuzz/harfbuzz/blob/main/NEWS), & [Wayland Shared Memory (`wl_shm`)](https://wayland-book.com/surfaces/shared-memory.html)
