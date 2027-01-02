# What was measured

The numbers behind the gates of the [toolkit](../research/NPKGUI-MASTER-ARCHITECTURE-AND-FUTURE-ROADMAP.md) and of its [text](../research/NPKGUI-FONTS-RENDERING-AND-INTEGRATION-BLUEPRINT.md), on 2027-01-01, with Linux 7.0, Mesa 26.2.4 (`lavapipe`), `Xvfb` 21.1 and a Xeon Gold 6146
that had other work as well. Each is asserted by the test that is named, and `tests/check_npkgui_plan.py` compares the gates with the blueprints. What came in with desktop services, drawings and shaders is in [the ledger of Wave F1](WAVE-F1-LEDGER.md).

**Not tried yet:** a physical GPU, and somebody who needs a screen reader. `tk03_wayland.py` plays the compositor itself and checks each request against the protocol's own files; `tk03_compositors.py` has Weston 14.0.2, sway 1.11 and labwc 0.9.3. GNOME's mutter 50.1 was tried by hand: menus, pulling at edges, maximizing, and
keys. The X server and the kernel are real ones.

## The toolkit

| Gate | Result | Test |
| :--- | :--- | :--- |
| `AT-TK-01` | Everything compiles with `--extra-picky=no-wildx`: thirteen repositories by one script | `scripts/build_all.sh` |
| `AT-TK-02` | One place waits, for windows, the bus, threads and timers together; with nothing to do it sleeps | `tk26_windows.py`, `f1_desktop.py` |
| `AT-TK-03` | The seeds are `SAFE`. 20,000 spoiled conversations with a compositor and an X server, 560,000 events: no harm | `verify_seed.sh`, `tk30_packets.py` |
| `AT-TK-04`, `AT-TK-06` | 14 conversations with a compositor, each request right by the protocol; an input method never gets more than 4,000 bytes nor half a character. In Weston, sway and labwc the gallery is pixel for pixel what it is without a window, at 1, 1.25, 1.5 and 2 times the size, and text goes from one program to another | `tk03_wayland.py`, `tk03_compositors.py` |
| `AT-TK-05` | A window that nobody sees draws nothing, and its timers, input and files go on | `tk03_wayland.py`, `tk26_windows.py` |
| `AT-TK-07` | 13 conversations with a real X server, with and without a window manager, without one error | `tk05_x11.py` |
| `AT-TK-08` | 2,000 devices that say nonsense do no harm; the gallery on the screen of Linux 7.0 in a virtual machine, with keys, a mouse, a finger, another terminal, and a device that comes later | `tk06_console.py`, `vm_console.py` |
| `AT-TK-09` | What is there stays what it is when the rest is forgotten, and a number of something that is gone finds nothing | `tk19_use.py`, `tk40_background.py` |
| `AT-TK-10` | Eight panes with 1,619 boxes, of which one row changes: that row is drawn. Saying what there is takes 1.3 ms and drawing it 0.7. Of 400 boxes in each other each is measured at most 2.5 times | `tk32_panes.py`, `tk09_boxes.py` |
| `AT-TK-11`, `AT-TK-12` | 42,510 boxes of 3,000 trees are where a browser has them, 2,965 trees to 1/32 of a pixel; 276 trees are not the same in two browsers, and 8 of them as in neither | `tk09_boxes.py` |
| `AT-TK-13` | A file of 62 MiB with a million rows is open after 0.4 s and seen 36 ms later; a jump to any row takes 9 ms | `tk23_editor.py`, `tk19_use.py` |
| `AT-TK-14`, `AT-TK-16` | An owner of the clipboard who says nothing is given up after 1.5 seconds, one who never ends at 64 MiB; eight pastes at once don't get in each other's way | `tk03_wayland.py`, `tk05_x11.py` |
| `AT-TK-15`, `AT-TK-20` | Every control with the pointer and with the keys alone, from left to right and from right to left; 29 of them are reached by Tab. 120 people press anything, 30,000 times | `tk19_use.py` |
| `AT-TK-17`, `AT-TK-18` | 60 trees that only hear of changes are right at 3,600 moments: they heard of 12,196 things where there are 372,392 | `tk15_access.py`, `tk19_use.py` |
| `AT-TK-19` | 17,079 pairs of colours in three themes with any accent can be read by the rules of WCAG | `tk17_theme.py` |
| `AT-TK-21` | The best 50 of 10,000 commands for a few letters after 1.8 ms | `tk11_rows.py` |
| `AT-TK-22` | 141,317 edits and questions in 3,000 texts next to a model. 40 MiB with a million lines are there after 0.23 s, an edit takes 13 µs | `tk22_rope.py` |
| `AT-TK-23` | 82,461 keys in 3,000 texts, with up to 19 carets, next to an editor in Python, and all of it taken back and done again. 900 moments while somebody writes, folds, and changes width and theme: what was kept for the next picture is what it would be if it were made anew | `tk23_editor.py`, `tk19_use.py` |
| `AT-TK-24` | Ten pictures of the gallery are what they were, to the last bit, in a window as without one, with a GPU as without one, and at `-O0` as at `-O2` | `tk19_use.py`, `tk26_windows.py` |
| `AT-TK-25` | 183 keys between five scripts while the driver is shot three times: each arrives, and the file is what was typed | `tk29_dogfood.py`, `tk26_windows.py` |
| `AT-TK-26` | A key in a file of 100,000 lines takes 1.1 to 1.5 ms when nothing else wants the machine, with a screen reader that hears of everything; in one of a million rows 0.6 ms until the editor has it | `f1_chaos.py`, `tk23_editor.py` |
| `AT-TK-27` | 652 keymaps of 99 layouts are what libxkbcommon makes of them, 267,282 symbols and 77,502 keys of sequences; 3,006 spoiled ones do no harm, and reading one takes 1.4 ms | `tk37_keymap.py` |
| `AT-TK-28` | The window's own frame moves, sizes, maximizes, minimizes and closes it, with a finger too | `tk19_use.py`, `tk03_compositors.py` |
| `AT-TK-29` | Everything works without any service of a desktop, and with one that comes late or goes. 44 texts in 11 languages with the rules for numbers of each, 4,000 broken catalogues | `tk39_desk.py`, `tk39_words.py`, `tk40_chooser.py` |
| `AT-TK-30` | Slow files, folders without an end and programs that flood: no turn of the window took longer than 7.5 ms; one that asks for three hundred things took 94 ms | `tk40_background.py` |
| `AT-TK-31` | Menus are windows of their own, reach over the edge, turn round where there is no room, and go by a click elsewhere | `tk05_x11.py`, `tk26_windows.py`, `tk03_compositors.py` |
| `AT-TK-32` | 97,826 events in 3,000 fields next to a model, 6,978 steps taken back and done again | `tk41_typing.py` |
| `AT-TK-33` | 2,000 lists of rows that grow, shrink and change next to plain ones; a million are ready after 13 ms, and one more, or finding one, takes 7 µs | `tk11_rows.py` |
| `AT-TK-34` | Glyphs that a program puts into a box are those of a label, pixel for pixel. Its window stays until it agrees, for the title bar's button, the window manager and a shortcut. A font of the machine is there without waiting for it | `tk26_drawer.py`, `tk03_wayland.py`, `tk05_x11.py` |

## Text

| Gate | Result | Test |
| :--- | :--- | :--- |
| `AT-GUI-01`, `AT-GUI-02` | Every file compiles with `--extra-picky=no-wildx`, belongs to one work package, and has no floating point but what goes to shaders; no name of a type is in the way of another's in thirteen repositories | all, `check_npkgui_plan.py` |
| `AT-GUI-03`, `AT-GUI-20` | NIKOS: five seeds with 414 checks, and what reads text and styles of strangers with 3,559; nothing is left open | `verify_seed.sh`, `wp20_proofs.py` |
| `AT-GUI-04` | 3,600 wishes get the face that CSS says; of 1,500 spoiled files 378 are still fonts | `wp03_fonts.py` |
| `AT-GUI-05` | 85 graphemes of 16 scripts come from a font for them as a whole | `wp03_fonts.py` |
| `AT-GUI-06`, `AT-GUI-07`, `AT-GUI-25` | All 853, 19,346 and 1,944 official tests of Unicode 18 for graphemes, lines and words, and 100,000 random texts next to the rules, written down a second time; a byte of prose takes 68 ns | `wp07_segments.py` |
| `AT-GUI-08` | 1,800 random paragraphs in seven scripts, with 10,709 lines and 86,922 glyphs, are where HarfBuzz and a model have them. 400 are as narrow and as wide as they say | `wp09_lines.py`, `wp26_style.py` |
| `AT-GUI-09` | 37,126 carets stand where the model has them, and go left and right, by lines and by hits | `wp10_carets.py` |
| `AT-GUI-19` | Twelve pictures are what they were, to the last bit | `wp29_paint.py` |
| `AT-GUI-21` | 392 faces of 366 files say what fontTools says; twelve faces are found among circles of folders, pipes and files that are none | `wp24_facts.py`, `wp24_index.py` |
| `AT-GUI-22` | Without a single font file there are Latin letters | `wp03_fonts.py` |
| `AT-GUI-23` | 1,477 lines are aligned in six ways, 511 leave out as much as they have to and say so, and lines stand on whole pixels at six scales | `wp26_style.py` |
| `AT-GUI-24` | 9,000 texts are laid out the same on every way. A line of source code takes 74 µs the long way and 19 µs when it is known | `wp27_fast.py` |
| `AT-GUI-26` | Of 20,000 lines only those that are seen are drawn, and all stand on whole pixels | `wp29_paint.py` |

## Found on the way

- In `npkrender-scene` and `npkrender-fb`: a frame that changed in a few places went through all of its commands, and through all tiles of the window. Typing takes half as long now.
- In `npkrender-scene`: outlines of drawings were copied from one frame to the next, which was most of the time for another theme.
- In `npkbus`: a program of the console had no way to speak to `logind` without a bus of a session.
- The host for X asked for one paste at a time, so a clipboard that said nothing took away the paste after it. Each has a place of its own now.
- The editor forgot the heights of all rows when only its colours changed, undid folds with another width, and moved the text. It keeps them, and the row at the top stays there.
- A title bar asked the compositor for a move as soon as it was pressed, so mutter kept the second of two quick clicks for itself, and a finger couldn't move a window at all.
- Nobody had called `look_for_fonts` in a program with windows, so only the two fonts of this repository were ever seen there: a terminal that showed Thai found it. The loop looks for them now, for 2 ms at a time.
- Nobody asked the desktop for its fonts either. With them another fault was found: texts that were there already kept the room that they had needed in the font before, and were cut off.
- A window whose program wanted to stay and opened a dialog to ask why went all the same, for the second look at the view had forgotten the answer.
- Chrome and Firefox don't agree on every tree of boxes; where they differ, this library stands with one of them.
