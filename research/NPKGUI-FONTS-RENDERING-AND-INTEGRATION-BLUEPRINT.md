Model: Neon (plan), Opus 5.6 (as built, 2026-12-31)
Date: 2026-12-27
Project: `npkgui`, Phase 1: fonts and text layout
Target Repository: `https://github.com/shaglama/npkgui` (initial commit `80aed381ba3041943b40c06ec264bff1e59d4cfc`, `Apache-2.0`)
Foundation Repositories: `npktext-shape`, `npktext-bidi`, `npkrender-scene`, `npkcompress` (and through them `npkimg`, `npksvg`, `npkrender-gpu`, `npkrender-fb`, `npkvulkan`)
Mandate: `safety > correctness > performance > all else` (`100% --extra-picky=no-wildx`, no C library, no floating point, font files and text of strangers that do no harm, NIKOS `SAFE`)
Scope: `18` Work Packages (`WP-00..10`, `WP-23..29`), `6` Ports (`PORT-GUI-01..05`, `PORT-GUI-11`), `17` Acceptance Gates (`AT-GUI-01..09`, `AT-GUI-19..26`)

# `npkgui` Fonts and Text Layout: Phase 1

This document describes what was built. Section 3.10 lists where that is not what was planned, and why. The toolkit itself is Phase 2, in [its own blueprint](NPKGUI-MASTER-ARCHITECTURE-AND-FUTURE-ROADMAP.md).

## 1. Role

Phase 1 is everything between a string with styles and glyphs at their places: which fonts there are, which one a piece of text gets, where it can be cut, in which order its pieces lie, where lines end and how they stand, where a caret goes, and the commands for a
scene that show all of it.

What it is not: it shapes no glyphs, which is `npktext-shape`'s; it finds no directions, which is `npktext-bidi`'s; and it draws no pixel, which is `npkrender-scene`'s. It has no windows and no widgets. `npkterm` and `npkdocview` use it without them.

## 2. What Others Decide

- **The session of the shaper belongs to the renderer** (`r.assets.fonts`), for both need the same fonts under the same numbers. Every call here gets it from the caller.
- **A scene takes logical pixels** and brings them to the screen. So text is laid out in logical ones, horizontally without regard to the scale: a window that moves to another screen keeps its lines. Only heights know the scale, for a line stands on whole pixels.
- **Lengths** have 6 fractional bits outside and 16 inside. Units of a font become lengths from the sum over an item, so that nothing adds up.
- **The compiler** takes two types of the same name in lists for one, and two modules of the same name with types of the same name as well. `tests/check_npkgui_plan.py` looks through all thirteen repositories for that.

## 3. Technical Specification

### 3.1 Fonts of the system (`PORT-GUI-03`)

`font_index.npk` walks through the folders of the XDG specification, `~/.fonts`, and those that a sandbox shows, up to eight deep and each only once, in slices of time between two frames. Of a font file it reads the tables `name`, `OS/2`, `head`, `post`, `fvar`
and `cmap`, and keeps the names, the style, and one bit for each 256 characters. That goes into `~/.cache/npkgui/fonts-1.index`, with a sum (XXH64), written beside its place and moved there. The next program reads that file, 2 ms for 400 faces, and then looks only at
sizes and times. A file that isn't whole is made anew. What changes counts `fonts_epoch` up, and paragraphs are shaped again when they are laid out the next time.

### 3.2 Which font (`PORT-GUI-03`)

- **Families** are a list as CSS has it. Generic names stand for lists of well-known ones (`font_lists.npk`), behind what the desktop's settings say.
- **The nearest face** is chosen by CSS Fonts 4, 5.2: width, slope, weight. Variable fonts reach everything between their ends, and get the optical size that the text has. What no face has is made up by the renderer: bold from 600 on, and slanted.
- **Characters that a font doesn't have** come, a whole grapheme at a time, from the next of the list, from a font that helped before, from one that is known to be good for the script, or from any other, the nearest in style first and those of Noto before others.
  A font that has the letter but not its mark is taken when there is none that has both. Characters that could be written in parts, or together, count as there. Han letters go by the language of the text, or the locale.
- **Emoji** come from a font with colours when Unicode says so, or a selector does. A space behind them doesn't.
- **What comes with the library**: Inter and JetBrains Mono as files (`NPKGUI_DATA_DIR`, `../share/npkgui` beside the program, or `npkgui` in `XDG_DATA_DIRS`), and 398 characters of Inter in the program itself. `FontPolicy.BundledOnly` looks nowhere else.

### 3.3 Cuts (`PORT-GUI-04`)

`segmenter.npk` goes through a text once and says for each place whether a grapheme, a word or a line can begin there (UAX #29 and #14 of Unicode 18). Everything that the rules ask of a character is one number, from a table of 23 KB. Combining marks are a part of what
they stand on, and letters in a row are one unit. Thai, Lao, Khmer and Burmese have no spaces between words, and no dictionary is here: they are one word for carets, and lines are cut in them only when they have to be. `grapheme_step` does it one character at a time, for
terminals.

### 3.4 Paragraphs (`PORT-GUI-05`)

`shape_paragraph` cuts a text into **items**: the same direction, script, font and shape. Colours and decorations don't cut, so a ligature may have two of them. Scripts follow UAX #24: what belongs to several goes with what is before it, brackets have the script of those
that they belong to, and Han letters go with kana, hangul and bopomofo. Tabs, ends of lines, boxes, and characters that no font has are items of their own.

Each item is shaped as a whole, in its surroundings. From its glyphs come **stops**: for each grapheme where it begins, whether a line may end there, whether spaces there can hang or grow, and whether letters change when it is cut there. A ligature is divided by what
the font says (`GDEF`), or evenly.

Short ways that nobody can notice: ASCII from left to right needs no directions, no scripts and no other fonts; and what was shaped lately is kept, 16 MiB at most, by font, language, features and bytes.

### 3.5 Lines

`lay_out` makes lines for a width, by the first place that fits. Spaces at the end hang over the edge. Where letters change at a cut, what lies between it and the next place where they don't is shaped again, and measured again when it matters. A word that is wider than a
line is cut between graphemes (`Words`); `Anywhere` cuts everywhere; `None` nowhere. The pieces of a line are put into the order of the screen by `npktext-bidi` (rules L1 and L2), once analysed for all lines.

- **Tabs** lead to the next of their places, counted from where the line begins to be read; within 1/16 of a pixel of one is at it.
- **Alignment** knows the direction. Justified lines give what is left to their spaces, exactly; the last line of a paragraph doesn't.
- **Heights** are those of the fonts, or fixed, or a factor of the size. With a fixed one a font that steps in moves nothing.
- **An ellipsis** stands for as little as it can, looks like the text in front of it, and never cuts a grapheme. In the middle it is only in lines of one direction.
- **Natural widths**: how narrow without cutting words, and how wide without any break, for the layout of widgets.

### 3.6 Carets

A place is a byte and a side (`TextPlace`): at the end of a line, and where directions change, it makes a difference whether it belongs to what is before or behind it. `caret_at` says where it stands, and the second place where a letter of the other direction would come
out. Moving left and right is by sight: over the grapheme that is next on the screen. Going up and down keeps the x that the caller remembers. `boxes_of` gives what is behind chosen text, with a little more where the end of a line is chosen.

### 3.7 Source code

With `code` set each token is a world of its own for directions (HL4 of UAX #9): nothing in a comment or a string can move code, and its end stays at its end. Tokens are given without their quotation marks and comment signs. `tricks_in` lists the characters that want to
deceive somebody (CVE-2021-42574), for an editor to mark.

### 3.8 Painting (`PORT-GUI-11`)

`paint_lines` puts lines into a scene: what is behind the text first, then glyphs, in one command for each run and colour, then lines under and through it. Only the lines that are asked for; of 20,000, 51 commands for a window. The colour of chosen text may be another one. The
stripes of flat screens are only used when the caller says that the text lies on one opaque colour.

A character that no font has is a box with its number in two rows of digits.

### 3.9 Numbers

On a Xeon Gold 6146: a line of source code of 60 bytes takes 70 to 90 µs when it is new, and 17 when it was there before; 10,000 words in five scripts are shaped in 130 ms and laid out for another width in 11; a byte of prose is cut in 60 ns.

### 3.10 What is different from the plan

| Planned | Built | Why |
| :--- | :--- | :--- |
| Layout in physical pixels, shaped again for another scale | Logical ones, but for the heights of lines | Lines stay when a window moves to another screen, and the scene wants logical ones |
| `contracts/handles.npk`, `geom_color.npk`, `foundation_bridge.npk` | None; numbers, and the scene's own types | They would only have given other names to what is there |
| Font files mapped into memory | Read | The shaper takes bytes that it owns |
| One bit for each block and then a look into the open font | The same, and a look into the `cmap` of the file before it is opened | A font for Han has 20 MB |
| White space that is collapsed | Never | Who reads HTML does it; labels mean what they say |
| `simple_ascii` fonts without the shaper | The cache of runs | It is as fast, for every font |
| A separate table for words | One for everything | 23 KB in all |
| Hyphenation, vertical text, ruby, kashida, total-fit lines | Not there, as planned | Nobody in the stack needs them yet |

## 4. Files and Ports

| Port | Modules | What it offers | Who uses it |
| :--- | :--- | :--- | :--- |
| **`PORT-GUI-01`** | `src/contracts/ui_errors.npk`, `src/contracts/render_errors.npk` | the errors that a program's `failsafe` has to name | programs |
| **`PORT-GUI-02`** | `src/system/os_files.npk`, `src/system/hash_index.npk` | `read_whole`, `write_whole`, `read_folder`, `facts_of`, `own_value`, `own_folder`, `HashIndex`, `remember`, `find_next`, `hash_of` | all modules |
| **`PORT-GUI-03`** | `src/fonts/fonts.npk`, `src/fonts/font_index.npk`, `src/fonts/font_lists.npk` | `Fonts`, `FontWish`, `add_font`, `look_for_fonts`, `font_families`, `font_chain`, `first_font`, `font_for`, `fonts_epoch`, `set_desktop_fonts`, `han_kind` | text, `npkterm` |
| **`PORT-GUI-04`** | `src/text/segmenter.npk`, `src/text/utf8.npk` | `mark_text`, `grapheme_step`, `word_at`, `next_mark`, `mark_before`, `word_end_after`, `word_start_before`, `char_at` | text, editors, `npkterm` |
| **`PORT-GUI-05`** | `src/text/paragraph.npk`, `src/text/text_lines.npk`, `src/text/text_styles.npk` | `TextEngine`, `SpanStyle`, `ParagraphStyle`, `InlineBox`, `Paragraph`, `set_text`, `set_spans`, `lay_out`, `natural_widths`, `caret_at`, `place_at`, `boxes_of`, `move_place`, `run_glyphs`, `tricks_in` | widgets, editors, `npkdocview` |
| **`PORT-GUI-11`** | `src/text/paragraph_paint.npk` | `paint_lines`, `paint_paragraph`, `lines_between`, `TextPaint`, `tofu_outline` | widgets, `npkdocview` |

`PORT-GUI-06` to `PORT-GUI-09` moved to `npkrender-scene` (`PORT-RGUI-06`), and `PORT-GUI-10` is `npkrender-fb`'s and the toolkit's. `src/api/npkgui_text_api.npk` has all of the above for other repositories.

## 5. Work Packages (`WP-00..WP-29`)

Every file of Phase 1 belongs to one of them; `tests/check_npkgui_plan.py` compares this table with the repository.

| WP | Title | Files | Gates |
| :--- | :--- | :--- | :--- |
| **`WP-00`** | Building and testing | `nitpick.toml`, `scripts/{build.sh,verify_seed.sh,ci.sh}`, `tools/files.npk`, `tests/{suite.py,batch.npk,words.npk,assets.py,assets.lock,check_npkgui_plan.py,wp28_readme.py}`, `.github/workflows/ci.yml`, `.github/ci/{pins.env,requirements.txt,setup-tools.sh,get-siblings.sh}`, `README.md`, `docs/text.png` | `AT-GUI-01`, `AT-GUI-02` |
| **`WP-01`** | Contracts | `src/contracts/{ui_errors,render_errors}.npk`, `src/seed/npkgui_font_seed.npk`, `src/api/npkgui_text_api.npk` | `AT-GUI-01`, `AT-GUI-03` |
| **`WP-02`** | Files, folders and hashes | `src/system/{os_files,hash_index}.npk` | `AT-GUI-02`, `AT-GUI-21` |
| **`WP-03`** | Families, styles and instances | `src/fonts/fonts.npk`, `tests/wp03_fonts.{npk,py}` | `AT-GUI-04` |
| **`WP-04`** | Who steps in | `src/fonts/font_lists.npk` | `AT-GUI-05` |
| **`WP-05`** | Characters without a font | (in `src/text/paragraph_paint.npk`) | `AT-GUI-05` |
| **`WP-06`** | Tables of Unicode | `tools/gen_text_tables.py`, `src/text/text_tables_u18.npk` | `AT-GUI-06` |
| **`WP-07`** | Graphemes and lines | `src/text/{utf8,segmenter}.npk`, `tests/wp07_segments.{npk,py}`, `tests/unicode_rules.py` | `AT-GUI-06`, `AT-GUI-07` |
| **`WP-08`** | Items and shaping | `src/text/{paragraph,text_styles}.npk`, `tests/{layout_case,layout_player}.npk` | `AT-GUI-08` |
| **`WP-09`** | Lines | `src/text/text_lines.npk`, `tests/wp09_lines.py`, `tests/layout_model.py` | `AT-GUI-08`, `AT-GUI-09` |
| **`WP-10`** | Carets and selections | `tests/wp10_carets.py` | `AT-GUI-09` |
| **`WP-23`** | Pictures and proofs | `tests/{paint_player.npk,golden.json,wp20_proofs.npk,wp20_proofs.py,nikos_gate.py,nikos_unproven.json,npkc_prepared.py,veil.npk}`, `scripts/{nikos_gate.py,verify_nikos.sh}` | `AT-GUI-19`, `AT-GUI-20` |
| **`WP-24`** | The system's fonts | `src/fonts/{font_facts,font_index}.npk`, `tests/wp24_facts.{npk,py}`, `tests/wp24_index.{npk,py}` | `AT-GUI-21` |
| **`WP-25`** | Fonts that are always there | `assets/fonts/{Inter.ttf,Inter-OFL.txt,JetBrainsMono.ttf,JetBrainsMono-OFL.txt}`, `tools/gen_embedded_font.py`, `src/fonts/embedded_font.npk` | `AT-GUI-22` |
| **`WP-26`** | How lines stand | `tests/wp26_style.py` | `AT-GUI-23` |
| **`WP-27`** | Short ways | `src/text/run_cache.npk`, `tests/wp27_fast.py` | `AT-GUI-24` |
| **`WP-28`** | Words | (in `src/text/segmenter.npk`) | `AT-GUI-25` |
| **`WP-29`** | Painting | `src/text/paragraph_paint.npk`, `tests/wp29_paint.py` | `AT-GUI-26` |

`WP-11` to `WP-18` moved to `npkrender-scene` and `npkrender-gpu`, where they are `WP-RGUI-29` to `WP-RGUI-36` and `WP-GPU-09`. `WP-19` to `WP-22` are retired: blitters and headless frames are `npkrender-fb`'s, and windows are the toolkit's.

## 6. Acceptance Gates

1. **`AT-GUI-01`** The seeds and everything else compile with `--extra-picky=no-wildx` and exit 0 at `-O0` and `-O2`.
2. **`AT-GUI-02`** This document agrees with the repository, and no type or module has a name that another library of the stack gives to something else.
3. **`AT-GUI-03`** NIKOS finds the seeds `SAFE`.
4. **`AT-GUI-04`** 3,600 wishes get the face that CSS Fonts 4 says, of families made for the test. Files of four kinds are taken; 1,500 spoiled ones do no harm, and no font that was given changes.
5. **`AT-GUI-05`** Graphemes of 16 scripts come from a font for them as a whole. What no font has is a box whose digits can be read.
6. **`AT-GUI-06`** All tests of `GraphemeBreakTest.txt`.
7. **`AT-GUI-07`** All tests of `LineBreakTest.txt`, and 100,000 random texts next to the rules in Python.
8. **`AT-GUI-08`** 1,800 random paragraphs have the lines, glyphs and places that HarfBuzz gives when every line is shaped by itself. Of 10,000 words at fifty widths less than 5 % go through the shaper again.
9. **`AT-GUI-09`** Lines in both directions lie as UAX #9 says; carets, hits, boxes and movement are where the model has them; comments and strings move nothing in source code, and what wants to is told.
10. **`AT-GUI-19`** Twelve pictures are what they were, to the last bit, at `-O0` and `-O2`.
11. **`AT-GUI-20`** NIKOS finds the harnesses for font files and text `SAFE`; nothing works with floating point.
12. **`AT-GUI-21`** What a font says of itself is what fontTools says, for every font of the machine. Among circles of folders, pipes and broken files the right faces are found; the kept index is believed only when it is whole, and spares reading every font again.
13. **`AT-GUI-22`** Without any font file there are Latin letters; the font in the program is what its tool makes; every bundled font has its licence beside it.
14. **`AT-GUI-23`** Six alignments, three ellipses, tabs, spaces that grow, fixed heights with other fonts in the line, whole pixels at six scales, and natural widths.
15. **`AT-GUI-24`** 9,000 texts are the same on the short way, out of the cache, and on the long way.
16. **`AT-GUI-25`** All tests of `WordBreakTest.txt`, and going by words in both directions.
17. **`AT-GUI-26`** Of 20,000 lines only those that are seen make commands; every line stands on a whole pixel at five scales; what is behind text comes before it.
