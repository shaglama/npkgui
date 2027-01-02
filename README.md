# npkgui

[![CI](https://github.com/shaglama/npkgui/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/shaglama/npkgui/actions/workflows/ci.yml)

A GUI toolkit for Linux, in [Nitpick](https://github.com/alternative-intelligence-cp/nitpick), without C libraries underneath: its own windows, text, layout, images, compositing, Vulkan binding and desktop services.
This repository has the toolkit, and the plan for the eighteen libraries of the whole stack.

| | |
|---|---|
| ![Buttons, check boxes, sliders, fields and icons in the light theme](docs/controls.png) | ![A code editor in the dark theme, with colours, marks and a map of the file](docs/code.png) |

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
| [npkvideo](https://github.com/shaglama/npkvideo) | Films: MP4, Matroska and WebM in step with their sound, subtitles, recordings of a screen | Done, but for the GPU's decoder |
| **npkgui** | The toolkit: windows of Wayland and X11 and the bare console, layout, widgets, a code editor, screen readers, dialogs, input methods, drawings, shaders | Done |
| [npktest-ui](https://github.com/shaglama/npktest-ui) | Tests for windows without a screen: a clock of their own, golden pictures, rules of accessibility, random use | Done |
| [npkterm](https://github.com/shaglama/npkterm), [npkdocview](https://github.com/shaglama/npkdocview), [npkforge](https://github.com/shaglama/npkforge) | Terminal, documents, IDE parts | Planned |

## The plan

| | |
|---|---|
| [Execution order](roadmap/EXECUTION-ORDER.md) | The 639 work packages of all 18 repositories in the order they're built, ticked off as they're done |
| [Manifest](roadmap/STACK-MANIFEST.md) | One table for the whole stack: packages, interfaces, gates |
| [Architecture](research/NPKGUI-MASTER-ARCHITECTURE-AND-FUTURE-ROADMAP.md) | The toolkit, and why it's built this way |
| [Fonts and text](research/NPKGUI-FONTS-RENDERING-AND-INTEGRATION-BLUEPRINT.md) | How text gets onto the screen |
| [Desktop services, drawings and shaders](research/NPKGUI-WAVE-F1-INTEGRATION-BLUEPRINT.md) | How three more libraries came in |
| [What was measured](roadmap/MILESTONES.md) | The numbers behind every gate, and [those of the integration](roadmap/WAVE-F1-LEDGER.md) |
| Integration of [media and desktop](research/NPKGUI-WAVE-F3-INTEGRATION-BLUEPRINT.md), [the IDE](research/NPKGUI-WAVE-F4-CAPSTONE-INTEGRATION-BLUEPRINT.md) | How the libraries to come meet |

Every library's own plan is in its `research` directory. A package is ticked when its tests pass, not when its code is written.

## A program

```nitpick
use "../src/api/npkgui_api.npk".*;

struct:Counter = { int64:n; };
impl:Counter:Program = {
    func:view = NIL(Counter->:self, Ui->:ui) never fails {
        drop title_bar(ui, "Counter", raw frame_of(ui));
        discard(raw scroll_area(ui, 16i64, 24i64));
            drop heading(ui, `&{self.n}`, 1i64);
            drop row(ui, 8i64);
                if (raw main_button(ui, "One more")) { self.n = self.n + 1i64; }
                if (raw button_if(ui, "From the beginning", self.n != 0i64)) { self.n = 0i64; }
            drop close_box(ui);
        drop close_box(ui);
        pass NIL;
    };
};
async func:main = int32(cstring[]:_~argv) {
    AppDesc:d = raw app_desc("Counter", "org.example.counter");
    d.width = 360i64;
    d.height = 200i64;
    Counter:c = Counter{ n: 0i64 };
    Result<AppEnd>:e = await run_app(@c, @d);
    if (e.is_error) { exit 1i32; }
    if (string_bytes(e.value.trouble).len > 0i64) { drop tell_trouble("counter", e.value.trouble); exit 2i32; }
    exit 0i32;
};
```

That is [`examples/counter.npk`](examples/counter.npk), but for its `failsafe`, which every program in Nitpick has. `scripts/build.sh -o build examples/counter.npk` makes `build/counter.O2`, one static file, which finds out by itself
whether there is Wayland, X11 or nothing but a console. `examples/show_gallery.npk` shows every control, and is the program of the pictures above.

- **A view says what there is, each time.** There are no objects to keep in step: a button that isn't called isn't there, and what it shows belongs to the program. What a box needs from one time to the next, as how far it is scrolled, is
  known by its key.
- **Little is done again.** Text that is the same isn't shaped again, and only pixels that are different are drawn. A key in a file of 100,000 lines costs 1.1 to 1.5 ms, from the event to the picture, the longer time
  with a screen reader that listens.
- **Everybody can use it.** Each control has a name and a role for screen readers, can be used with the keyboard alone, and stands the other way round in languages that are read from the right. Three themes, whose texts can be read by the
  rules of WCAG, take the accent colour of the desktop.
- **Nothing keeps the window waiting.** Files, folders, pictures and other programs are read by threads: `read_soon` gives a number, and the view asks with it how far that is.
- **The desktop is a guest.** Dialogs for files, the desktop's colours, notes, links, input methods and screen readers come over D-Bus, without a library for it. Where there are none, everything else goes on, and there is a dialog of our own.

| For | There are |
|---|---|
| Boxes | `row`, `column`, `panel`, `card`, `scroll_area`, `splitter`, `tabs`, or `open_box` with a `BoxStyle`, which has flexbox and grid as CSS has them |
| Controls | `button`, `check_box`, `switch_box`, `radio_button`, `slider`, `choice`, `text_field`, `text_area`, `progress`, `link`, `tip` |
| Menus | `menu_bar`, `open_menu`, `menu_item`, `context_menu`, `open_dialog`, `notify`, `command_palette` |
| Much of something | `open_rows`, `tree_row`, `table_header`, `table_cell`: a million rows, of which those are made that are seen. The titles of a table are used with the arrow keys, and with Shift they make a column wider |
| Source code | `code_editor`, with many carets, folds, marks, hints, a map, and a `CodeSource` of the program that says what the colours are |
| Pictures | `picture` for all that [npkimg](https://github.com/shaglama/npkimg) reads, `drawing` and `diagram` for SVG, whose parts can be pointed at, 76 icons, and `add_icon_pack` for more |
| Instruments | `gauge`, `sparkline`, `color_picker`, `placeholder`, `open_canvas`, drawn by shaders, and by the processor where there is no GPU |

![A colour picker, rings, a line of measurements and a canvas with cards](docs/instruments.png)

**A widget of your own** is a function that calls others. One that draws something else opens a box, asks with `is_hovered`, `is_pressed` and `was_clicked` what happens to it, and says with a `Role` what it is, as those in
[`src/ui/controls.npk`](src/ui/controls.npk) do. Keys come as `ui.event`, and who has to know how long one is held, as in a game, says `hear_keys_up` in each view. **A shader of your own** is written in WGSL, and [npkshader](https://github.com/shaglama/npkshader) makes three modules of it: for the GPU, for the processor, and the structs of its parameters. A struct
that implements `UiShader` brings them together, and `shade_node` puts it into a box: [`src/ui/instruments.npk`](src/ui/instruments.npk) has five. Glyphs at places that the program chooses itself, outlines and lines are drawn into a box with
`draw_glyphs_in`, `draw_outline_in` and `draw_in`.

**Tests of a program** are programs, too: with [npktest-ui](https://github.com/shaglama/npktest-ui) they find a button by its name, click on it, let time pass and compare pictures, without a screen and with the same result everywhere.

## Text

![Text in many weights and scripts, with a selection, emoji, source code, justified lines and decorations](docs/text.png)

The toolkit's text can be used without the toolkit: everything between a string and glyphs at their places, for every script that [npktext-shape](https://github.com/shaglama/npktext-shape) knows, in both directions.

- **Fonts without fontconfig.** The system's fonts are found while the program already runs; the next time they are known in 2 ms. Texts are in the one that somebody has chosen for their desktop. Families, weights, widths and slopes are matched as CSS Fonts 4 says, variable fonts included.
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
| Use | A gallery of all controls with the pointer and with the keyboard alone, ten pictures, and 30,000 random presses anywhere |
| Programs | One that draws by itself, next to what the toolkit draws; it is asked before its window goes, and its window gets the size that it wants |
| Windows | A compositor that checks each request against the protocol's own files, and Weston, sway and labwc; a real X server with and without a window manager; the bare console of a real kernel; 20,000 conversations that were spoiled |
| The desktop | Portals, screen readers, two input methods and `logind`, each of which can be missing, late, or gone in the middle; real `systemd` in a virtual machine |
| Drawings and shaders | 1,200 damaged files; the same from the GPU and from the processor, by 67 decibels or more |
| All at once | The GPU's driver is shot, the bus goes, and the clipboard belongs to somebody who means harm, while somebody types: no key is lost |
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
