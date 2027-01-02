Model: Neon (plan), Opus 5.6 (as built, 2027-01-01)
Date: 2026-12-27
Project: `npkgui`, Phase 2: the toolkit, and what comes after it
Target Repository: `https://github.com/shaglama/npkgui` (initial commit `80aed381ba3041943b40c06ec264bff1e59d4cfc`, `Apache-2.0`)
Foundation Repositories: `npkrender-scene` (and through it `npkrender-gpu`, `npkrender-fb`, `npkvulkan`), `npktext-shape`, `npktext-bidi`, `npksvg`, `npkimg`, `npkcompress`, `npkshader`; `npkbus` only for the services of a desktop
Mandate: `safety > correctness > performance > all else` (`100% --extra-picky=no-wildx`, no C library, windows and layout without floating point, nothing that comes from outside is trusted, a frame also when the GPU's driver dies)
Scope: `41` Work Packages (`WP-TK-01..41`), `17` Ports (`PORT-TK-01..17`), `33` Acceptance Gates (`AT-TK-01..33`)

# `npkgui` Toolkit: Phase 2, and What Comes After It

Sections 1 to 5 describe what was built; section 2.10 lists where that is not what was planned, and why. Section 6 is the outlook from the plan. Fonts and text layout are Phase 1, in [their own blueprint](NPKGUI-FONTS-RENDERING-AND-INTEGRATION-BLUEPRINT.md), and how the services of a desktop, drawings and shaders come in is in [that of Wave F1](NPKGUI-WAVE-F1-INTEGRATION-BLUEPRINT.md). What was measured is in [the milestones](../roadmap/MILESTONES.md).

## 1. Role

The toolkit is everything between a program's own data and a window: it opens windows, brings what somebody does to them in, lets the program say what there is to see, lays that out, and hands a scene to the renderer. It tells a screen reader the same, and it can run on a bare console without any window system.

What it is not: it draws no pixel, which is `npkrender-scene`'s; it shapes no letter, which is `npktext-shape`'s; and it speaks to no service of a desktop, which is `npkbus`'s. [The manifest](../roadmap/STACK-MANIFEST.md) counts all eighteen repositories.

## 2. How It Works

### 2.1 Windows (`PORT-TK-02`, `PORT-TK-03`)

- **One trait, three hosts.** `trait:Host` opens, changes and closes windows and popups, hands frames over and says what has happened. `WaylandHost` and `X11Host` speak the protocols themselves, over a socket; `ConsoleHost` has the kernel's screen and input devices for itself. What a host says goes through one list, `HostEvents`.
- **The protocol is checked from both sides.** Requests and events of Wayland come from a table that `tools/gen_wayland_table.py` makes from the protocols' own files. Every length, count and number that arrives is looked at before it is used, and a global is bound at the version that both know.
- **Scales** are in 120ths, from `wp_fractional_scale_v1` or from `Xft.dpi` and XSETTINGS. A window has logical pixels, and its boxes end on whole pixels of the screen.
- **Who draws the frame.** Where the compositor has no decorations of its own, the window has a title bar, edges to pull and a shadow (`src/ui/shell.npk`). Somebody else's frame is never drawn twice.
- **Keyboards** are keymaps of XKB, which `src/host/keymap.npk` reads as text from a compositor and in the binary form from an X server, with compose keys and dead keys. The console has one of its own.
- **Waiting.** The program sleeps until one of its files has something, or until the moment that something wants to move. A window that can't be seen draws nothing, and everything else goes on.

### 2.2 A program says what there is (`PORT-TK-04`, `PORT-TK-14`)

- `trait:Program` has one function that has to be there, `view`. It calls functions from the top to the bottom for everything that the window shows, each time that something has happened. Nothing has to be kept in step: a button that isn't called isn't there.
- **What outlives a frame** is known by keys. A key comes from where something stands and from its name or the number that the program gives it, and under it stay the scroll position, the focus, the history of a text, and shaped lines. What hasn't been there for a while is forgotten.
- **All of it is described again, and little of it is done again.** Text that is the same isn't shaped again, and the renderer compares the scene with the last one and draws what is different. So there are no marks for what is out of date, and none that could be forgotten.
- `run_app` finds the host, the renderer and the desktop. `run_on` and `run_with` take them from the program, and a test takes a script and no window.

### 2.3 Boxes and rows (`PORT-TK-05`, `PORT-TK-06`)

- Boxes are flexbox and grid as CSS has them, in 64ths of a pixel, without floating point: rows, columns, wrapping, growing and shrinking, baselines, `fr`, `minmax`, spans, gaps, boxes that float, and from right to left. What is shared out adds up to what there was.
- A box that is asked for its size the same way again answers from memory, so that depth costs nothing extra.
- Lists, tables, trees and the editor only make the rows that can be seen. Rows of one height need no memory; other heights stand in a tree that finds, changes, adds and takes away rows in logarithmic time.

### 2.4 Hands, keys and clipboards (`PORT-TK-07`, `PORT-TK-08`)

- What is hit is what was drawn last there, inside of everything that cuts it. A box that was pressed keeps the pointer until it is let go, and a finger that moves becomes scrolling.
- Everything can be used with the keyboard. Shortcuts have names, as `Ctrl+K Ctrl+S`, and menus show them.
- **Clipboards and things that are dragged** come in pieces, and nobody waits for them. Somebody who is silent for 1.5 seconds is given up, 64 MiB are enough, and one bad owner doesn't spoil the next.
- Input methods write into any field: over `zwp_text_input_v3`, or over D-Bus from IBus and Fcitx, where they get the keys first.

### 2.5 One thread for the window (`PORT-TK-17`)

- Only one thread knows the window, and it never waits for a file, a program or a service. What takes a while has a number: `read_soon`, `write_soon`, `list_soon`, `picture_soon`, `run_soon`. A view asks with this number how far it is.
- Up to four threads do the work. They get records through a pipe and answer through another one, and have no pointer to anything of the window. A thread ends with the block that has started it, so the program starts them in its own `main`: `worker_ends`, as in `examples/`.
- Files are read in pieces and never mapped, for a file that somebody makes shorter would end the program. A file is written beside the old one and takes its place when it is whole.

### 2.6 The desktop is asked through one trait (`PORT-TK-15`)

- `trait:Desk` is what a desktop has beside windows: colours and contrast, dialogs for files, links, notes, input methods, screen readers. `NoDesk` has nothing of it, `PlainDesk` opens links, and `BusDesk` has all of it over `npkbus`.
- Everything works without one. Where the desktop has no dialog for files, or loses it, this library's own opens.
- Only `src/app/bus_desk.npk`, `src/host/bus_files.npk` and `src/host/login_seat.npk` call `npkbus`; the plan's check looks for others. The hosts use its sockets, which can carry files, and nothing else of it.
- Texts of the widgets can be in any language: a program gives a catalogue of gettext (`read_words`), with the plurals of its language.

### 2.7 What can't be seen (`PORT-TK-09`)

- Every box has a role, a name, a value, states, and what can be done with it, from the same call that draws it. `access_changes` compares them with what was said last and tells what is different, in pieces that grow with the change and not with the window.
- Somebody who uses a screen reader can press, choose, type and scroll; a deed goes the way that a click would have gone.
- Without a screen reader none of this is worked out.

### 2.8 Looks (`PORT-TK-10`, `PORT-TK-11`, `PORT-TK-12`)

- A theme is a list of colours with names: dark, light, and one with high contrast, each with the accent colour that somebody likes, as long as it can be read. A new theme colours the same texts, outlines and drawings; none of them is made again.
- What moves follows an ease or a spring, as a function of time, and stands still at once for somebody who wants no motion.
- Widgets: rows, columns, panels, cards, areas that scroll, splitters, labels, headings, buttons, links, check boxes, switches, sliders, choices, fields, text areas, progress, tips, notes, menus, menu bars, dialogs, tabs, lists, tables, trees and a palette of commands.
- Pictures of all kinds that `npkimg` reads, and drawings of SVG whose parts can be pointed at. The icons are drawings too, and a program adds its own.
- Shaders, compiled ahead to SPIR-V and to code for the processor, draw gauges, lines of measurements, a colour picker, placeholders and a canvas. A program's own work the same way.

### 2.9 Text (`PORT-TK-13`, `PORT-TK-16`)

- Fields and text areas share one way to edit (`src/ui/text_edit.npk`): graphemes, words, lines, by sight where directions mix, selections, a history, and what an input method is working on. A password is told to nobody.
- The code editor stands on a rope (`src/ui/rope.npk`): a tree of pieces that knows the bytes, UTF-16 units and lines under each of its nodes. A snapshot costs nothing, and edits at any number of carets are one step back.
- It knows no language. A `CodeSource` of the program says colours, marks, folds, hints and what somebody is in. Each token has its own direction, so that no character in one can move another, and characters that turn text round are shown as what they are.

### 2.10 What is different from the plan

| Planned | Built | Why |
| :--- | :--- | :--- |
| Entities in an arena with observers; kept nodes with four marks for what is out of date | A view that says everything again; keys for what stays | A forgotten mark is a wrong picture, and there are no marks now. A frame of 1,600 boxes takes a few milliseconds, and what is drawn is still only what has changed |
| Limits for a node of 128 bytes | None | Nodes live for one frame |
| Popups of X drawn by one surface for all | A surface for each popup, one renderer for all | It is how `npkrender-scene` has them |
| `HeadlessTestHost` | A script that plays a program without any window, and real hosts against compositors and servers that the tests play | A host that exists only for tests tests itself |
| Weston in the tests | A compositor that checks each request against the protocols' own files | It checks more, and needs nothing installed |
| `XIM` | IBus and Fcitx over D-Bus | Both speak it everywhere, and XIM can't say where the caret is without stopping the keys |
| Files over `io_uring` | Threads that read | `io_uring` is forbidden in many containers, and the threads are needed there anyway |
| Panels that can be dragged to another place | Splitters and tabs | `npkforge` asks for no more. What is where is the program's to say |
| A light box drawn for the GPU that is in use, `FB-SAFE` | The inspector at `F12` says who has drawn, and what each part of a frame took | It is nobody's business in a finished program |

## 3. Ports (`PORT-TK-01..17`)

| Port | File | What it offers |
| :--- | :--- | :--- |
| **`PORT-TK-01`** | `src/ui/events.npk`, `src/ui/box_style.npk` | `UiEvent`, `UiEvents`, `KeyChord`, `UiWish`, `Role`, `AccessAsk`, `BoxStyle` |
| **`PORT-TK-02`** | `src/host/host_types.npk` | `Host`, `HostEvent`, `HostEvents`, `WindowWish`, `PopupWish`, `WaitFile` |
| **`PORT-TK-03`** | `src/host/wayland_host.npk`, `src/host/x11_host.npk`, `src/host/console_host.npk` | `WaylandHost`, `X11Host`, `ConsoleHost`, `restore_terminal` |
| **`PORT-TK-04`** | `src/ui/ui.npk` | `Ui`, `UiNode`, `Look`, `open_box`, `close_box`, `put_box`, `put_fixed`, `numbered`, `named`, `memo_of`, `keep`, `glide`, `wake_by`, `lines_are_told`, `close_window`, `stay_open`, `resize_window` |
| **`PORT-TK-05`** | `src/ui/flex_layout.npk` | `LayoutNode`, `LayoutTree`, `add_node`, `lay_out_tree`, `natural_width`, `natural_height` |
| **`PORT-TK-06`** | `src/ui/row_heights.npk` | `RowHeights`, `row_heights`, `set_height`, `row_at`, `top_of`, `change_rows` |
| **`PORT-TK-07`** | `src/ui/ui.npk` | `UiLayer`, `UiPop`, `Opened`, `coming_key` |
| **`PORT-TK-08`** | `src/host/transfers.npk` | `Transfer`, `PipeEnds`, `add_transfer`, `step_transfer`, `end_transfer`, `clean_text` |
| **`PORT-TK-09`** | `src/ui/access_tree.npk`, `src/ui/access_changes.npk` | `AccessNode`, `access_tree`, `AccessUpdate`, `AccessPast`, `access_changes` |
| **`PORT-TK-10`** | `src/ui/theme.npk`, `src/ui/motion.npk` | `Theme`, `Scheme`, `theme_of`, `with_accent`, `contrast_of`, `Motion`, `motion_at`, `send_to` |
| **`PORT-TK-11`** | `src/ui/controls.npk`, `src/ui/shell.npk` | `row`, `column`, `panel`, `card`, `scroll_area`, `label`, `heading`, `button`, `check_box`, `slider`, `progress`, `tip`, `title_bar`, `draw_in`, `draw_glyphs_in`, `draw_outline_in` |
| **`PORT-TK-12`** | `src/ui/menus.npk`, `src/ui/views.npk`, `src/ui/shell.npk` | `menu_bar`, `open_menu`, `menu_item`, `context_menu`, `choice`, `open_dialog`, `notify`, `tabs`, `splitter`, `open_rows`, `open_row`, `tree_row`, `table_header`, `command_palette` |
| **`PORT-TK-13`** | `src/ui/rope.npk`, `src/ui/code_buffer.npk`, `src/ui/code_editor.npk` | `Rope`, `Snapshot`, `snapshot`, `CodeBuffer`, `apply_edits`, `EditDelta`, `CodeSource`, `CodeView`, `code_editor`, `editor_place` |
| **`PORT-TK-14`** | `src/app/program.npk`, `src/app/application.npk`, `src/app/run_app.npk`, `src/ui/ui_paint.npk` | `Program`, `AppDesc`, `AppEnd`, `run_app`, `run_on`, `run_with` |
| **`PORT-TK-15`** | `src/app/desk.npk`, `src/app/bus_desk.npk`, `src/ui/catalog.npk` | `Desk`, `NoDesk`, `PlainDesk`, `BusDesk`, `Catalog`, `read_words` |
| **`PORT-TK-16`** | `src/ui/text_edit.npk` | `text_input`, `text_field`, `text_area`, `FieldLook`, `FieldUsed`, `choose_in`, `put_caret` |
| **`PORT-TK-17`** | `src/app/background.npk` | `Background`, `read_soon`, `write_soon`, `list_soon`, `picture_soon`, `run_soon`, `how_far`, `take_bytes`, `forget_task`, `worker_ends` |

A program needs `src/api/npkgui_api.npk` only.

## 4. Work Packages (`WP-TK-01..WP-TK-41`)

Every file of the toolkit belongs to one of them; `tests/check_npkgui_plan.py` compares this table with the repository.

| WP | Title | Files | Gates |
| :--- | :--- | :--- | :--- |
| **`WP-TK-01`** | Contracts | `src/contracts/app_errors.npk`, `src/ui/{events,box_style}.npk`, `src/seed/npkgui_seed.npk`, `tests/tk_numbers.npk` | `AT-TK-01`, `AT-TK-03` |
| **`WP-TK-02`** | Hosts and waiting | `src/host/{host_types,waiting,socket_line}.npk`, `tests/host_player.npk` | `AT-TK-02` |
| **`WP-TK-03`** | Wayland | `src/host/{wayland_host,wayland_wire,wayland_table,cursor_files,cursor_pictures}.npk`, `tools/gen_wayland_table.py`, `tests/{tk03_wayland,tk03_compositors,wayland_mock,wayland_side}.py`, `tests/wayland_protocol.json` | `AT-TK-04`, `AT-TK-06` |
| **`WP-TK-04`** | Text input and data of Wayland | (in `src/host/wayland_host.npk`) | `AT-TK-06`, `AT-TK-14` |
| **`WP-TK-05`** | X11 | `src/host/{x11_host,x11_wire}.npk`, `tests/{tk05_x11,x_side,x_mock}.py` | `AT-TK-07` |
| **`WP-TK-06`** | The console | `src/host/{console_host,evdev}.npk`, `tests/evdev_player.npk`, `tests/tk06_console.py`, `tests/vm_console.{npk,py}` | `AT-TK-08` |
| **`WP-TK-07`** | What stays | `src/ui/ui.npk` | `AT-TK-09` |
| **`WP-TK-08`** | Boxes | `src/ui/flex_layout.npk` | `AT-TK-10` |
| **`WP-TK-09`** | Flexbox | (in `src/ui/flex_layout.npk`) | `AT-TK-11` |
| **`WP-TK-10`** | Grid, and room for scroll bars | (in `src/ui/flex_layout.npk`) | `AT-TK-12` |
| **`WP-TK-11`** | Rows | `src/ui/row_heights.npk`, `tests/tk11_rows.py` | `AT-TK-13`, `AT-TK-33` |
| **`WP-TK-12`** | Two browsers say the same | `tests/layout_trees.npk`, `tests/{tk09_boxes,boxes_model}.py`, `tests/boxes.xz` | `AT-TK-11`, `AT-TK-12` |
| **`WP-TK-13`** | Hits, focus and shortcuts | `src/ui/touch.npk` | `AT-TK-15` |
| **`WP-TK-14`** | Clipboards, and things that are dragged | `src/host/transfers.npk`, `src/ui/pictures.npk`, `tests/tk14_pictures.py` | `AT-TK-14`, `AT-TK-16` |
| **`WP-TK-15`** | What a screen reader is told | `src/ui/{access_tree,access_changes}.npk` | `AT-TK-17`, `AT-TK-18` |
| **`WP-TK-16`** | Hostile owners, and trees that hear of changes | `tests/{access_player,access_lines}.npk`, `tests/tk15_access.py` | `AT-TK-16`, `AT-TK-18` |
| **`WP-TK-17`** | Colours and motion | `src/ui/{theme,motion}.npk` | `AT-TK-19` |
| **`WP-TK-18`** | Boxes with a look | `src/ui/{controls,icons}.npk` | `AT-TK-17`, `AT-TK-20` |
| **`WP-TK-19`** | Controls | (in `src/ui/controls.npk`) | `AT-TK-20` |
| **`WP-TK-20`** | Menus, dialogs and the palette | `src/ui/menus.npk`, `src/app/file_chooser.npk`, `tests/tk40_chooser.py` | `AT-TK-20`, `AT-TK-21`, `AT-TK-31` |
| **`WP-TK-21`** | Lists, tables and trees | `src/ui/views.npk` | `AT-TK-13` |
| **`WP-TK-22`** | The rope | `src/ui/{rope,code_buffer}.npk`, `tests/rope_player.npk`, `tests/tk22_rope.py` | `AT-TK-22` |
| **`WP-TK-23`** | The code editor | `src/ui/{code_editor,find_bar}.npk`, `src/app/nitpick_source.npk`, `tests/editor_player.npk`, `tests/tk23_editor.py` | `AT-TK-22`, `AT-TK-23` |
| **`WP-TK-24`** | A million rows | (in `tests/tk23_editor.py`) | `AT-TK-13`, `AT-TK-26` |
| **`WP-TK-25`** | From boxes to a scene | `src/ui/ui_paint.npk` | `AT-TK-24` |
| **`WP-TK-26`** | Programs in windows | `src/app/{program,application}.npk`, `tests/{window_player,drawer_player}.npk`, `tests/{tk26_windows,tk26_drawer}.py` | `AT-TK-05`, `AT-TK-25`, `AT-TK-34` |
| **`WP-TK-27`** | The inspector | `src/ui/inspector.npk` | `AT-TK-18`, `AT-TK-24` |
| **`WP-TK-28`** | The gallery | `src/app/{gallery,script_player}.npk`, `tests/ui_player.npk`, `tests/tk19_use.py`, `tests/golden_ui.json` | `AT-TK-24` |
| **`WP-TK-29`** | An hour of work | `tests/tk29_dogfood.py` | `AT-TK-24`, `AT-TK-25`, `AT-TK-26` |
| **`WP-TK-30`** | Window systems aren't trusted | `tests/packets_player.npk`, `tests/tk30_packets.py` | `AT-TK-03`, `AT-TK-04`, `AT-TK-07` |
| **`WP-TK-31`** | Windows that nobody sees | (in `tests/{tk03_wayland,tk26_windows}.py`) | `AT-TK-05`, `AT-TK-30` |
| **`WP-TK-32`** | One pane of eight | `tests/panes_player.npk`, `tests/tk32_panes.py` | `AT-TK-10` |
| **`WP-TK-33`** | Colours that can be read | `tests/tk17_theme.py` | `AT-TK-19` |
| **`WP-TK-34`** | All repositories at once | `scripts/build_all.sh` | `AT-TK-01`, `AT-TK-03` |
| **`WP-TK-35`** | What was measured | `roadmap/MILESTONES.md` | `AT-TK-01` |
| **`WP-TK-36`** | The handbook | (in `README.md`), `src/api/npkgui_api.npk`, `src/app/run_app.npk`, `examples/{counter,show_gallery}.npk`, `docs/{controls,code,instruments}.png` | `AT-TK-26` |
| **`WP-TK-37`** | Keymaps and compose keys | `src/host/{keymap,keyboard,compose,compose_table,keysym_table}.npk`, `tools/gen_keysym_tables.py`, `assets/keymaps/us.xkb`, `tests/keymap_player.npk`, `tests/tk37_keymap.py`, `tests/keymaps.xz` | `AT-TK-27` |
| **`WP-TK-38`** | The window's own frame | `src/ui/shell.npk` | `AT-TK-28` |
| **`WP-TK-39`** | The desktop is a hook | `src/app/desk.npk`, `src/ui/catalog.npk`, `tools/make_words.py`, `assets/words/`, `tests/{test_desk,words_player}.npk`, `tests/{tk39_desk,tk39_words}.py` | `AT-TK-29` |
| **`WP-TK-40`** | Without waiting | `src/app/background.npk`, `tests/background_player.npk`, `tests/tk40_background.py` | `AT-TK-30` |
| **`WP-TK-41`** | One way to edit | `src/ui/text_edit.npk`, `tests/typing_player.npk`, `tests/tk41_typing.py` | `AT-TK-32` |

## 5. Acceptance Gates (`AT-TK-01..34`)

Each is checked by the tests of its work packages; [the milestones](../roadmap/MILESTONES.md) name them with what they measured. Times are for a build with `-O2`.

1. **`AT-TK-01`** Everything compiles with `npkc --extra-picky=no-wildx`, in all repositories at once.
2. **`AT-TK-02`** The window's thread waits in one place, for all files at once and with an end.
3. **`AT-TK-03`** The seeds are proven `SAFE` by NIKOS, and no packet of a window system makes a host read or write where it may not.
4. **`AT-TK-04`** Windows of Wayland open, change their size and scale, and have popups at their places; each request is right by the protocol's own files.
5. **`AT-TK-05`** A window that nobody sees draws nothing, and its timers, its input and its files go on.
6. **`AT-TK-06`** What an input method writes, deletes and is told never cuts a character, and is never more than 4,000 bytes.
7. **`AT-TK-07`** Windows of a real X server, with and without a cookie: sizes, scales, smooth wheels, grabs, closing, pings, dragging, and no error from the server.
8. **`AT-TK-08`** The gallery runs on the bare console of a real kernel, with keyboard, mouse, tablet and touch screen, one of which is unplugged and plugged in again.
9. **`AT-TK-09`** A number of something that is gone (a task, a picture, a drawing, a box) is answered with nothing, and never with something else.
10. **`AT-TK-10`** A change in one of eight panes draws that row and nothing beside it; no box is measured more than a few times, however deep it is.
11. **`AT-TK-11`** What is shared out adds up to what there was, and boxes are where two browsers put them, with the same bits at `-O0` and `-O2`.
12. **`AT-TK-12`** Scroll bars come and go once and never flicker.
13. **`AT-TK-13`** Of a million rows only those are made that are seen, and scrolling costs the same anywhere.
14. **`AT-TK-14`** An owner of the clipboard who says nothing is given up after 1.5 seconds; the window goes on meanwhile, and the next one is asked at once.
15. **`AT-TK-15`** What is cut off or covered can't be clicked, and shortcuts of two steps work.
16. **`AT-TK-16`** An owner who never stops is given up at 64 MiB.
17. **`AT-TK-17`** Everything that can be used has a role, a name, a place, and a way to use it without a pointer.
18. **`AT-TK-18`** A screen reader hears of what has changed and of nothing else.
19. **`AT-TK-19`** All text stands out from what it stands on, 4.5 : 1, and 7 : 1 with high contrast; another theme shapes no text again.
20. **`AT-TK-20`** Everything can be used with the keyboard alone, and stands the other way round in languages that are read from the right.
21. **`AT-TK-21`** The palette finds among 10,000 commands while somebody types.
22. **`AT-TK-22`** Random edits at many carets, taken back and done again, leave the text that a simple model has, and never half a character.
23. **`AT-TK-23`** In source code nobody can hide anything by turning directions, and carets are right where directions meet.
24. **`AT-TK-24`** The gallery's pages are the pictures they were, in a window as without one, with a GPU as without one, and at `-O0` as at `-O2`.
25. **`AT-TK-25`** The GPU's driver is killed while somebody types: every key arrives, and the next frame comes.
26. **`AT-TK-26`** A key in a large file costs less than 1.5 ms of a processor, from the event to the picture, when nothing else wants the machine.
27. **`AT-TK-27`** Keymaps of every layout give what libxkbcommon says, with every set of modifiers; compose keys and dead keys too; damaged ones do no harm.
28. **`AT-TK-28`** The window's own frame moves, sizes, maximizes, minimizes and closes it, and is not there where the desktop draws one.
29. **`AT-TK-29`** Everything works without any service of a desktop, and only three files call `npkbus` for one.
30. **`AT-TK-30`** Slow files, slow folders and programs that flood never keep the window waiting, and what is given up leaves nothing behind.
31. **`AT-TK-31`** Menus are windows of their own: they reach over the window's edge, turn round where there is no room, and go when somebody clicks elsewhere.
32. **`AT-TK-32`** Fields, text areas and the editor edit the same way; a password is told to nobody.
33. **`AT-TK-33`** After any changes the tree of heights finds the same rows as a plain list.
34. **`AT-TK-34`** A program can draw by itself what the toolkit draws, to the same pixels; it is asked before its window goes, whoever closes it; it can change its window's size; and the fonts of the machine are found while it runs.

---

## 6. Future Nitpick GUI & Multimedia Ecosystem Roadmap (`12` New Repositories Across Waves `F1..F4`)

Once the 9-repository v1.0 stack (`npkcompress`, `npkimg`, `npktext-bidi`, `npktext-shape`, `npkvulkan`, `npkrender-gpu`, `npkrender-fb`, `npkrender-scene`, `npkgui`) reaches `AT-TK-26` signoff, the following **12 concrete future Nitpick repositories** (counting the `npkhost-win32` / `npkhost-macos` pair once) advance the ecosystem from a rock-solid Linux/embedded desktop & IDE toolkit into a universal cross-platform application, audio/video, and 3D platform—**all preserving `100% --extra-picky=no-wildx` and `D-149` driver isolation**:

Waves are release themes, not build order. `npkbus`, `npksvg` and `npkshader` are dependencies of the core renderers and `npkgui` in their `nitpick.toml`, so they are built before them; the build order is section 4.1 of `NPKGUI-WAVE-F4-CAPSTONE-INTEGRATION-BLUEPRINT.md`.

### Wave `F1` — Native Desktop OS Services, Vector Assets & AOT Shader Compiler (Immediate v1.1 Priorities)

1. **`shaglama/npkbus` (Pure-Nitpick Wire D-Bus Client & Server — Zero `libdbus`)**:
   - **Why Needed Next**: On modern Linux desktops (Wayland sandboxes, Flatpak, GNOME/KDE/COSMIC), three critical desktop capabilities speak **D-Bus over `AF_UNIX` with `SCM_RIGHTS` fd passing**:
     1. **Linux Screen-Reader Accessibility (`org.a11y.atspi`)**: Bridges `npkgui::AccessTreeUpdate` (`PORT-TK-09`) live to Orca and assistive technologies (mirroring how Rust's `AccessKit` uses pure-Rust `zbus`).
     2. **XDG Desktop Portals (`org.freedesktop.portal.Desktop`)**: Native OS `FileChooser` open/save dialogs, `ScreenCast` / screenshot permission fds, `Notification` toasts, `Settings` (`color-scheme` system dark/light live sync), and `GlobalShortcuts`.
     3. **Unprivileged KMS Session Handoff (`org.freedesktop.login1.Session.TakeDevice`)**: Lets `npkrender-fb` open `/dev/dri/cardN` on bare TTYs without root or `libseat.so` C FFI!
   - **Regime**: 100% pure in-process `--extra-picky=no-wildx` Nitpick (`epoll`-integrated, endian-checked D-Bus wire marshaler).

2. **`shaglama/npksvg` (Deterministic Zero-Float/Fixed-Point SVG 2 UI Subset Parser & Compiler)**:
   - **Why Needed Next**: Compiles `.svg` and `.svgz` (via `npkcompress` gzip!) vector icons, technical diagrams, and illustrations directly into `npkrender-scene::SceneIR` (`VectorPathCmd` Slug 2026 GPU curves / `4xN` sparse strips, `PaintSpec` linear/radial gradients, `<clipPath>`, `<mask>`, `currentColor` dynamic theme binding).
   - **Regime**: 100% pure Nitpick (`no-wildx`), bounded XML token depth (`<= 128`, XXE entity-expansion immune by omitting external DTDs completely!).

3. **`shaglama/npkshader` (Native Nitpick Shader DSL & WGSL-Subset AOT Compiler)**:
   - **Why Needed Next**: Eliminates hand-assembling raw SPIR-V builder calls for custom user/app shaders (`Makepad` & Flutter `Impeller` lesson: AOT-compiled typed shaders give custom UI widgets, plots, and compute kernels 120 Hz zero-jank performance). Compiles a verified, loop-bounded Nitpick shader subset into:
     - Validated **SPIR-V 1.6** (validated by `npkvulkan`, loaded by `npkrender-gpu` as custom pipelines),
     - **Metal Shading Language (MSL)** (for `npkrender-gpu`'s Metal device over `npkmetal`; deferred with the parked Windows and macOS wave, not in the Linux first release),
     - **HLSL** (for `npkrender-gpu`'s Direct3D 12 device over `npkd3d12`; deferred with the same wave: `npkshaderc` answers `EShdTargetDeferred` for the `msl` and `hlsl` targets until then), and
     - **Deterministic Nitpick SIMD CPU Tiles** (so custom widget shaders ALSO survive `GPU -> npkrender-fb` hot failover.).

### Wave `F2` — Cross-Platform Native OS Windowing & GPU Backends (`D-149` Supervised)

4. **`shaglama/npkmetal` (macOS & iOS Metal Binding, a Device of `npkrender-gpu`)**:
   - **Scope**: A binding in the place `npkvulkan` has on Linux: a `< 1,200`-LOC Objective-C/C11 `NPKDRV03` supervised driver (`MTLDevice`, `MTLHeap` integer TLSF sub-allocation, `IOSurface` zero-copy cross-process texture sharing). `npkrender-gpu` gains a `MetalDevice` that implements its `trait:GpuDevice` (`PORT-GPU-04`, `WP-GPU-25`) with the Slug 2026 and SDF pipelines in MSL. `npkrender-scene` and `npkgui` do not change: they still see one `GpuBackend`.

5. **`shaglama/npkd3d12` (Windows Direct3D 12 + DirectComposition Binding, a Device of `npkrender-gpu`)**:
   - **Scope**: The same arrangement on Windows 10/11: `npkrender-gpu` gains a `D3d12Device` over a supervised `NPKDRV03` Win32/C11 companion driver using `DXGI_SWAP_EFFECT_FLIP_DISCARD` + `IDCompositionVisual` (solving Windows Vulkan's well-known inability to render per-pixel transparent/acrylic window surfaces!) + Win32 `CreateFileMapping` shared-memory staging ring.

6. **`shaglama/npkhost-win32` & `shaglama/npkhost-macos` (Native Windows & macOS `PlatformHost` Bridges)**:
   - **Scope**: Implements `npkgui::PlatformHost` (`PORT-TK-02`) out-of-process via `D-149` `NPKDRV03` bridges for Win32 (`HWND`, RawInput, `ITfThreadMgr` TSF IME, `IRawElementProviderSimple` `UIAutomation` a11y, Win32 clipboard/OLE DnD) and macOS AppKit (`NSWindow`, `CADisplayLink` low-latency pacing, `NSTextInputClient` IME, `NSAccessibility` a11y, `NSPasteboard`), plus **`npkrender-fb` GDI `DIBSection` / `CGContext` shared-memory software fallback** on both OSes!

### Wave `F3` — Low-Latency Audio, Hardware Video & IDE Workbench Surfaces

7. **`shaglama/npkaudio` (Lock-Free Real-Time Audio & DSP Graph)**:
   - **Scope**: Linux **PipeWire** through the supervised `npkpw_drv` `NPKDRV03` helper, plus a pure-`sys()` ALSA PCM `/dev/snd/pcmC*D*` `ioctl` backend (and later supervised WASAPI / CoreAudio drivers), over a lock-free sealed-`memfd` single-producer/single-consumer audio ring buffer—zero allocations or locks on the real-time audio callback thread!

8. **`shaglama/npkvideo` (Hardware-Accelerated Video Decode & Zero-Copy `DMA-BUF` Presentation)**:
   - **Scope**: Drives **Vulkan Video** (`VK_KHR_video_queue` + `VK_KHR_video_decode_queue` + `VK_KHR_video_decode_h264` / `h265` / `av1` inside `npkvulkan`) and Linux `V4L2`/`VA-API` `DMA-BUF` export directly into `npkrender-scene::ExternalSurface` (the `SceneCmd` in `PORT-RGUI-02`, composited by `WP-RGUI-18`), with pure-Nitpick YUV->`Bgra8Premul` SIMD tile conversion fallback on `npkrender-fb`.

9. **`shaglama/npkterm` (High-Throughput GPU/SIMD Terminal Emulator & PTY Multiplexer)**:
   - **Scope**: Zero-libc Linux PTY (`/dev/ptmx` + `TIOCGPTPEER` / `TIOCSWINSZ` `ioctl` on `epoll`) + state-machine VT100/VT520/xterm-256color/TrueColor/Kitty-image parser feeding a ring-buffered `npkgui` widget for **`npkforge`'s integrated build/debugger terminal** (`AT-TRM-03`: parser `>= 500 MiB/s` from memory, parser and grid together `>= 100 MiB/s`; a live PTY delivers `>= 10 MiB/s` when `pty_drain` is given `4 ms` of each `16.7 ms` frame, and `>= 40 MiB/s` when it is given the whole frame less `2 ms`).

10. **`shaglama/npkdocview` (Rich Markdown, OpenType `MATH`, Plot & Proof-Tree Document Surface)**:
    - **Scope**: Native CommonMark/GFM Markdown viewer, OpenType `MATH` table formula layout (built on `npktext-shape`!), scientific 2D/strip-chart plotting, and interactive `npkprove` / NIKOS counterexample call-graph & proof-tree visualizer for `npkforge`.

### Wave `F4` — 3D/Compute Engine & Certified Autonomous UI Verification

11. **`shaglama/npk3d` (Retained 3D Scene Graph, glTF 2.0 & PBR Viewport Engine)**:
    - **Scope**: Builds directly on `npkvulkan` (and `npkmetal`/`npkd3d12`), `npkimg` (KTX2/PNG/WebP textures), `npkcompress` (`Zstd`/`meshopt` buffer decompression), and `npkshader` to embed 120 Hz PBR 3D CAD, robotics, simulation, and game-editor viewports directly inside `npkgui::ExternalSurface` panels.

12. **`shaglama/npktest-ui` (Deterministic Frame-Replay, Accessibility Fuzzer & `npkprove` Widget Verifier)**:
    - **Scope**: Turns `npkgui::HeadlessTestHost` into an automated certification harness: records compact binary event traces (mouse, keyboard, IME, resize, `scale_120`, injected `EDriverFault`s), replays them deterministically with `-O0 == -O2` golden-frame & `AccessTree` assertions, fuzzes UI trees for unreachable focus traps or clipped labels, and discharges widget state-machine invariants through **`npkprove`**!

### Summary Dependency & Wave Roadmap Table

| Wave | Repository | Depends On | TCB Regime | Primary Milestone Unlocked |
| :---: | :--- | :--- | :--- | :--- |
| **`F1`** | `npkbus` | `nsys` (`epoll`, `AF_UNIX`) | 100% Pure Nitpick | Linux AT-SPI2 screen readers, XDG FileChooser/Portals, `logind` rootless KMS |
| **`F1`** | `npksvg` | `npkcompress`, `npkimg` | 100% Pure Nitpick | Crisp vector SVG/SVGZ icons & theme-reactive illustrations |
| **`F1`** | `npkshader` | — (`npkvulkan` validates its SPIR-V and `npkrender-gpu` loads it) | 100% Pure Nitpick | AOT custom widget/compute shaders -> SPIR-V 1.6 & CPU SIMD (MSL and HLSL output deferred with the parked Windows and macOS wave) |
| **`F2`** | `npkmetal` | `nbridge`, `npkshader`; consumed by `npkrender-gpu` | Nitpick + `D-149` Driver | Native 120 Hz macOS / iOS Metal hardware acceleration |
| **`F2`** | `npkd3d12` | `nbridge`, `npkshader`; consumed by `npkrender-gpu` | Nitpick + `D-149` Driver | Native Windows 10/11 Direct3D 12 + DirectComposition transparent windows |
| **`F2`** | `npkhost-win32` / `macos` | `nbridge`, `npkgui` (`PORT-TK-02`) | Nitpick + `D-149` Driver | Full cross-platform Windows & macOS desktop windowing, IME & native a11y |
| **`F3`** | `npkaudio` | `npkcompress`, `npkbus`, `nsys` / `nbridge` | Nitpick + `D-149` `npkpw_drv` | Lock-free low-latency PipeWire/ALSA/WASAPI/CoreAudio engine |
| **`F3`** | `npkvideo` | `npkaudio` and `npkvulkan` (types only), `npkrender-scene` (which reaches `npkrender-gpu`'s decode relay and `npkrender-fb`), `npkimg`, `npkcompress` | Nitpick + Vulkan Video | Zero-copy hardware H.264/HEVC/AV1 `DMA-BUF` video playback in `npkgui` |
| **`F3`** | `npkterm` | `npkgui`, `npkrender-scene`, `npkcompress`, `npkimg`, `npktext-shape` (`npkbus` only in the `npkterm-app` binary; `npktext-bidi` is not called in the first release) | 100% Pure Nitpick | GPU/SIMD integrated terminal widget for `npkforge` (Anvil) |
| **`F3`** | `npkdocview` | `npkgui`, `npkrender-scene`, `npktext-bidi`, `npktext-shape`, `npksvg`, `npkimg` (`npkbus` only in the `npkdocview-app` binary; not `npkvideo`: video reaches it through the host hooks of `PORT-DOC-13`) | 100% Pure Nitpick | Markdown, OpenType `MATH` equations, charts & `npkprove` proof-graph viewer |
| **`F4`** | `npk3d` | `npkvulkan`, `npkimg`, `npkcompress`, `npkshader` | Pure Nitpick over GPU backends | Embedded 3D glTF 2.0 / PBR / CAD / simulation viewports inside `npkgui` |
| **`F4`** | `npktest-ui` | `npkgui`, `npkrender-scene` (and through it `npkrender-gpu` and `npkvulkan`), `npkrender-fb`, `npkimg`, `npkcompress`, and from `npkbus` only the AT-SPI numbering and node types of `PORT-BUS-09` (not `npkvideo`, `npkdocview`, `npkterm` or `npkaudio`) | 100% Pure Nitpick | Deterministic UI replay, WCAG/a11y fuzzing & `npkprove` formal UI certification |


---

## 7. Live-Verified Phase-0 Toolkit Layout, HiDPI & Failover Seed (`npkc` + NIKOS `SAFE`)

`src/seed/npkgui_seed.npk` holds the toolkit's own Phase-0 functions: zero-seam fractional-scale snapping (`snap_physical_span_120`), remainder-conserving `Q26.6` Flexbox distribution (`solve_flex_row_2_q6`) and the scrollbar decision that cannot oscillate (`resolve_scrollbar_visible`). The renderer-side functions this roadmap also relies on (`on_gpu_backend_fault`, `compute_opaque_rrect_core_q6`) are in `npkrender-scene`'s `src/seed/npkrender_scene_seed.npk`. The `snap_physical_span_120` here takes whole logical pixels and is the toolkit's layout-side statement of the rule; the port other code calls is `npkrender-scene`'s (`PORT-RGUI-01`, on `Q26.6`), and for whole-pixel input the two return the same span.

The seed compiles under `npkc --extra-picky=no-wildx` (`3f8b455` and `2ab8d2c`), exits `0` at `-O0` and `-O2`, and is NIKOS-clean (`opt SROA -> ikos-pp -> ikos-analyzer`: **`126` checks: `76` ok, `50` unreachable, `0` errors, `0` warnings**). This covers the calls the harness makes with fixed arguments, not every input, and NIKOS does not model Nitpick traps such as `IntOverflow`; discharge `npkc --obligations` for those.

```nitpick
// Phase-0 Executable Seed & NIKOS Formal Soundness Harness for npkgui (shaglama/npkgui, Linux-only).
mod:npkgui_seed;

#[derive(Copy)]
pub struct:FlexPairQ6 = {
    int64:w0_q6;
    int64:w1_q6;
};

#[derive(Copy)]
pub struct:PhysSpan = {
    int64:px_start;
    int64:px_len;
};

// 1. Remainder-Conserving Q26.6 Flexbox Row Solver (w0_q6 + w1_q6 == avail_w_q6 whenever sum_grow > 0 and avail >= sum_base!).
pub func:solve_flex_row_2_q6 = FlexPairQ6(int64:avail_w_q6, int64:base0_q6, int64:grow0, int64:base1_q6, int64:grow1) pure never fails {
    int64:av = is (avail_w_q6 < 0i64) : 0i64 : (is (avail_w_q6 > 16777216i64) : 16777216i64 : avail_w_q6);
    int64:b0 = is (base0_q6 < 0i64) : 0i64 : (is (base0_q6 > 8388608i64) : 8388608i64 : base0_q6);
    int64:b1 = is (base1_q6 < 0i64) : 0i64 : (is (base1_q6 > 8388608i64) : 8388608i64 : base1_q6);
    int64:g0 = is (grow0 < 0i64) : 0i64 : (is (grow0 > 1024i64) : 1024i64 : grow0);
    int64:g1 = is (grow1 < 0i64) : 0i64 : (is (grow1 > 1024i64) : 1024i64 : grow1);
    int64:sum_base = b0 + b1;
    int64:sum_grow = g0 + g1;
    if (av <= sum_base) {
        pass FlexPairQ6{ w0_q6: b0, w1_q6: b1 };
    }
    if (sum_grow <= 0i64) {
        pass FlexPairQ6{ w0_q6: b0, w1_q6: b1 };
    }
    int64:free_q6 = av - sum_base;
    int64:add0 = (free_q6 * g0) / sum_grow;
    int64:add1 = free_q6 - add0;
    pass FlexPairQ6{ w0_q6: b0 + add0, w1_q6: b1 + add1 };
};

// 2. Two-Pass Scrollbar Hysteresis Resolver (eliminates infinite 1-frame layout oscillation when adding scrollbar wraps text!).
// The full-width measurement decides alone, once: if content fits without a scrollbar none is opened, even though the narrower
// wrap would overflow (re-testing after narrowing is what oscillates). The second pass only lays out again at the narrow width.
pub func:resolve_scrollbar_visible = bool(int64:content_h_wide_q6, int64:viewport_h_q6) pure never fails {
    pass (content_h_wide_q6 > viewport_h_q6);
};

// 3. Wayland `wp-fractional-scale-v1` (`scale_120`: 120=1.0x, 150=1.25x, 180=1.5x, 240=2.0x) Zero-Seam Physical Edge Snapper.
// Snaps start and end edges independently so adjacent logical panels [0, L) and [L, 2L) share the EXACT integer physical boundary!
pub func:snap_physical_span_120 = PhysSpan(int64:logical_start_px, int64:logical_len_px, int64:scale_120) pure never fails {
    int64:sc = is (scale_120 < 60i64) : 60i64 : (is (scale_120 > 480i64) : 480i64 : scale_120);
    // Negative starts are real (partly scrolled-off panels): keep them, and floor instead of truncating towards zero.
    int64:ls = is (logical_start_px < (0i64 - 32768i64)) : (0i64 - 32768i64) : (is (logical_start_px > 32768i64) : 32768i64 : logical_start_px);
    int64:ll = is (logical_len_px < 0i64) : 0i64 : (is (logical_len_px > 32768i64) : 32768i64 : logical_len_px);
    int64:le = ls + ll;
    int64:n0 = (ls * sc) + 60i64;
    int64:n1 = (le * sc) + 60i64;
    int64:p0 = is (n0 < 0i64) : (0i64 - ((119i64 - n0) / 120i64)) : (n0 / 120i64);
    int64:p1 = is (n1 < 0i64) : (0i64 - ((119i64 - n1) / 120i64)) : (n1 / 120i64);
    pass PhysSpan{ px_start: p0, px_len: is (p1 >= p0) : (p1 - p0) : 0i64 };
};

pub func:nikos_proof_harness = int32() never fails {
    FlexPairQ6:fp = raw solve_flex_row_2_q6(64000i64, 6400i64, 1i64, 6400i64, 2i64);
    if ((fp.w0_q6 + fp.w1_q6) != 64000i64) { pass 1i32; }

    // Fits at full width: hidden (same rule as npkrender-scene's seed). Overflows at full width: shown
    if (raw resolve_scrollbar_visible(40000i64, 40000i64)) { pass 2i32; }
    if (!(raw resolve_scrollbar_visible(40001i64, 40000i64))) { pass 3i32; }

    // At 1.25x (scale_120 = 150), adjacent [0, 33) and [33, 66) logical spans meet with 0-pixel seam!
    PhysSpan:s0 = raw snap_physical_span_120(0i64, 33i64, 150i64);
    PhysSpan:s1 = raw snap_physical_span_120(33i64, 33i64, 150i64);
    if ((s0.px_start + s0.px_len) != s1.px_start) { pass 4i32; }
    // Same rule across zero: [-33, 0) ends where [0, 33) starts
    PhysSpan:sn = raw snap_physical_span_120(0i64 - 33i64, 33i64, 150i64);
    if ((sn.px_start != (0i64 - 41i64)) || ((sn.px_start + sn.px_len) != s0.px_start)) { pass 5i32; }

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
