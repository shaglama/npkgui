# npkgui

[![CI](https://github.com/shaglama/npkgui/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/shaglama/npkgui/actions/workflows/ci.yml)

A GUI toolkit for Linux, in [Nitpick](https://github.com/alternative-intelligence-cp/nitpick), without C libraries underneath: its own text, images, compositing, Vulkan binding and desktop
services. **In development.** The libraries it stands on are done, its text, its layout, its widgets and its windows are here; the services of a desktop come next. This repository also holds the plan for all of them.

What it's meant to be good at:

- **It doesn't go down with the driver.** Vulkan runs in a process of its own. If that dies, the same frame is drawn by the CPU, custom shaders included.
- **It doesn't trust what it reads.** Fonts, pictures, archives and shaders are untrusted input: every access is checked, every size has a limit, and damage is an answer, not a crash.
- **It shows what's checked.** Each library comes with its tests against reference implementations, proofs by NIKOS and Z3, and planted mistakes that the tests have to find.

## The libraries

| | | |
|---|---|---|
| [npkcompress](https://github.com/shaglama/npkcompress) | DEFLATE, gzip, Zstandard, Brotli, LZ4, LZW | Done |
| [npktext-bidi](https://github.com/shaglama/npktext-bidi) | Text from right to left, carets and selections | Done |
| [npkshader](https://github.com/shaglama/npkshader) | WGSL subset to SPIR-V, host structs and CPU kernels | Done, but for Metal and Direct3D |
| [npkimg](https://github.com/shaglama/npkimg) | PNG, JPEG, WebP, GIF, QOI, BMP and more; scaling, atlas packing | Done |
| [npktext-shape](https://github.com/shaglama/npktext-shape) | OpenType fonts, text shaping for every script | Done |
| [npksvg](https://github.com/shaglama/npksvg) | SVG as outlines and paints for any size and theme, icon packs | Done |
| [npkvulkan](https://github.com/shaglama/npkvulkan) | Vulkan from a process of its own, windows, uploads, frames as graphs | Done, but for decoding video |
| [npkrender-gpu](https://github.com/shaglama/npkrender-gpu) | GPU renderer: the same pictures as the CPU's, outlines from their curves, video, blurs | Done, but for decoding video |
| [npkrender-fb](https://github.com/shaglama/npkrender-fb) | CPU renderer: into memory, window buffers and screens | Done |
| [npkrender-scene](https://github.com/shaglama/npkrender-scene) | Scenes, glyph and picture pages, the choice of a renderer, and a frame also when a driver dies | Done |
| [npkbus](https://github.com/shaglama/npkbus) | Desktop services over D-Bus: screen readers, portals, notifications, media keys, input methods, logind | Done |
| [npkaudio](https://github.com/shaglama/npkaudio) | Sound: a mixer with PipeWire and ALSA, WAV, FLAC and Opus, and the clock for video | Done, but for AAC |
| [npkvideo](https://github.com/shaglama/npkvideo) | Video | Planned |
| **npkgui** | Fonts and text layout | Done |
| | Layout, widgets, input, themes, a code editor | Done |
| | Windows of Wayland and X11 and the bare console, clipboards, input methods, drag and drop | Done |
| | Screen readers and the other services of a desktop | Next |
| [npkterm](https://github.com/shaglama/npkterm), [npkdocview](https://github.com/shaglama/npkdocview), [npktest-ui](https://github.com/shaglama/npktest-ui), [npkforge](https://github.com/shaglama/npkforge) | Terminal, documents, UI tests, IDE parts | Planned |

## The plan

| | |
|---|---|
| [Execution order](roadmap/EXECUTION-ORDER.md) | The 639 work packages of all 18 repositories in the order they're built, ticked off as they're done |
| [Manifest](roadmap/STACK-MANIFEST.md) | One table for the whole stack: packages, interfaces, gates |
| [Architecture](research/NPKGUI-MASTER-ARCHITECTURE-AND-FUTURE-ROADMAP.md) | The toolkit, and why it's built this way |
| [Fonts and rendering](research/NPKGUI-FONTS-RENDERING-AND-INTEGRATION-BLUEPRINT.md) | How text gets onto the screen |
| Integration of [shaders and vectors](research/NPKGUI-WAVE-F1-INTEGRATION-BLUEPRINT.md), [media and desktop](research/NPKGUI-WAVE-F3-INTEGRATION-BLUEPRINT.md), [the IDE](research/NPKGUI-WAVE-F4-CAPSTONE-INTEGRATION-BLUEPRINT.md) | How the libraries meet |

Every library's own plan is in its `research` directory. A package is ticked when its tests pass, not when its code is written.

## Text

![Text in many weights and scripts, with a selection, emoji, source code, justified lines and decorations](docs/text.png)

What is here so far: everything between a string and glyphs at their places, for every script that [npktext-shape](https://github.com/shaglama/npktext-shape) knows, in both directions.

- **Fonts without fontconfig.** The system's fonts are found while the program already runs; the next time they are known in 2 ms. Families, weights, widths and slopes are matched as CSS Fonts 4 says, variable fonts included.
- **Somebody always has the letter.** What a font doesn't have comes from one for that script, a whole grapheme at a time; emoji from a font with colours. Without any font there is a small one in the program itself, and a character that
  no font has shows its number.
- **Lines** break by Unicode 18 (UAX #14), go in both directions, and are made anew for another width in a tenth of the time, for only letters that touch a cut are shaped again.
- **Everything an editor needs**: carets, also where directions meet, hits, selections, movement by sight and by words, tabs, and source code in which nobody can hide anything by turning directions.
- **Labels, too**: alignment, justified lines, a number of lines at most, ellipses at the end, the beginning or in the middle, decorations, features of fonts, boxes inside of the text.
- **Whole pixels** for every line at every scale, and the same glyphs at the same places on every machine, for nothing works with floating point.

```nitpick
use "../../npkgui/src/api/npkgui_text_api.npk".*;
use "../../npkrender-scene/src/api/npkrender_scene_api.npk".{SceneRenderer, Scene, PointQ6};

func:px = int64(int64:n) pure never fails { pass n << 6i64; };                                  // logical pixels have 6 fractional bits

// Puts a heading into a scene, as wide as `width` allows, and says how high it is
func:heading = int64(TextEngine->:text, SceneRenderer->:r, Scene->:s, PointQ6:at, int64:width, fixed uint8[]:utf8) never fails {
    SpanStyle:look = raw plain_style(raw font_families_in(text, "Inter, system-ui"), raw px(20i64), 4280032031u32);     // 0xFF1C1B1F
    look.weight = 600i64;
    StyleSpan[1]:spans = [StyleSpan{ from: 0i64, style: raw text_style(text, look) }];
    ParagraphStyle:how = raw paragraph_style();
    how.most_lines = 2i64;
    how.overflow = TextOverflow.EllipsisEnd;

    Paragraph:p = raw new_paragraph();                                                          // keep it: laying it out again costs nothing when nothing has changed
    drop set_text(@p, utf8, spans[0i64...1i64], how);
    drop lay_out(text, @r.assets.fonts, @p, width);
    drop paint_paragraph(text, @r.assets.fonts, @p, s, at, raw text_paint());
    pass p.height;
};
```

`TextEngine:text = raw text_engine(FontPolicy.Everything);` makes the engine, and `look_for_fonts(@text.fonts, until)` between two frames goes on looking for fonts.

## How it is tested

| | |
| :--- | :--- |
| Cuts | All 22,143 official tests of Unicode 18 for graphemes, words and lines, and 100,000 random texts next to the rules written down a second time |
| Layout | 1,800 random paragraphs in seven scripts, 10,700 lines and 86,900 glyphs, next to a model in Python that shapes every line with HarfBuzz |
| Carets | 38,000 places next to the same model: where they stand, and where they go |
| Fonts | 3,600 wishes next to CSS's rules; every font of a machine next to fontTools; 2,500 spoiled ones |
| Pictures | Twelve, to the last bit, at `-O0` and `-O2` |
| Boxes | 3,000 random trees of rows, columns and grids, where Chrome and Firefox have them |
| Typing | 98,000 events in 3,000 fields next to a model in Python, and everything taken back again |
| Code | 82,000 keys in 3,000 texts, at up to 19 carets at once, next to an editor in Python; a file with a million rows, where a key takes under 2 ms |
| Use | A gallery of all controls with the pointer and with the keyboard alone, seven pictures, and 30,000 random presses anywhere |
| Proofs | NIKOS: what reads font files and text of strangers reads nothing outside of them |

```sh
python3 tests/assets.py                 # fonts, and Unicode's files, into ~/.cache/npkgui
python3 tests/suite.py --references     # HarfBuzz, fontTools, numpy and Pillow
scripts/ci.sh                           # every gate
```

It needs Linux on x86-64, LLVM 20.1.8, a C compiler, Python 3.14, and [Nitpick](https://github.com/alternative-intelligence-cp/nitpick) and the libraries above next to this repository, at the commits in
[`.github/ci/pins.env`](.github/ci/pins.env). The proofs need NIKOS; without it `NPKGUI_ALLOW_NO_NIKOS=1` leaves them out.

## License

Apache-2.0. See [LICENSE](LICENSE). `assets/fonts` has Inter and JetBrains Mono, under the SIL Open Font License 1.1, which is beside them; a part of Inter is in the program itself (`src/fonts/embedded_font.npk`). `assets/keymaps/us.xkb` comes from xkeyboard-config, under the licenses of X11.
