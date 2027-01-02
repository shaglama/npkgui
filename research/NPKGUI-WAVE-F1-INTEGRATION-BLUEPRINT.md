Model: Neon (plan), Opus 5.6 (as built, 2027-01-01)
Date: 2026-12-27
Project: Wave `F1`: the services of a desktop, drawings and shaders in the toolkit
Repositories: `npkbus`, `npksvg`, `npkshader`, and the nine under `npkgui`: `npkcompress`, `npkimg`, `npktext-bidi`, `npktext-shape`, `npkvulkan`, `npkrender-gpu`, `npkrender-fb`, `npkrender-scene`, `npkgui`
Mandate: `safety > correctness > performance > all else` (`100% --extra-picky=no-wildx`, no C library, nobody is waited for, everything works without any of it, NIKOS `SAFE`)
Scope: `18` Work Packages (`WP-F1I-01..18`), `9` Ports (`PORT-F1I-01..09`), `18` Acceptance Gates (`AT-F1I-01..18`)

# Wave `F1`: Desktop Services, Drawings and Shaders

This document describes what was built; section 2.6 lists where that is not what was planned, and why. The results and the versions that were tested together are in [the ledger](../roadmap/WAVE-F1-LEDGER.md).

## 1. Role

Three libraries come into the toolkit here. `npkbus` speaks D-Bus: to screen readers, to the portal with its dialogs and settings, to input methods, and to `logind`. `npksvg` makes drawings of SVG into outlines and paints for any size and theme. `npkshader` compiles shaders ahead, once for the GPU and once for the processor.

The toolkit needs none of the services. A program without a desktop, without a bus, or on a bus that goes away in the middle does all that it did before, and every gate of the toolkit is checked without them.

## 2. How It Fits Together

### 2.1 Looks of the desktop

The portal says which colours somebody likes, which accent, whether they want more contrast and less motion, and says so again when it changes. `BusDesk` hands that to the window as a `Scheme`. The next view has another theme, and nothing is made again for it: text is shaped already, a drawing keeps its outlines in the scene and only its colours are looked up by name, and a shader gets its colours as parameters.

### 2.2 Screen readers

`access_changes` says what is different after a frame. `BusDesk` translates roles, states and places into those of AT-SPI, and answers what a screen reader asks from the tree that it holds. A deed comes back as one of the window's own events, so that there is one way in which a button is pressed. As long as nobody listens, no tree is made.

### 2.3 Colours, fonts, dialogs, links, keys

Colours, contrast and motion are settings that every portal has, and it says when they change. The fonts aren't: they are asked for by the names that GNOME has for them, and else by KDE's. `family_in_setting` finds the family in what is written there. A font that isn't installed changes nothing.

Files are chosen in the desktop's dialog, over the right window, and the answer is waited for before the question is sent. Where there is no portal, or one without that dialog, or one that goes away, this library's own dialog opens instead. IBus or Fcitx gets each key of a text first, and says what becomes of it; the keys behind it wait for their turn, and when the input method goes with a key in its hand, the key is written as it is.

### 2.4 The console without root

`logind` opens the screen and the input devices for whoever sits there, takes them away while another terminal is in front, and gives new ones afterwards. `LoginSeat` is the one who asks, `ConsoleHost` the one who uses them. Between the news that the devices go and the answer that it has let go of them, the host stops drawing. Whoever may open the devices without `logind` still can.

### 2.5 Shaders and drawings

- `npkshaderc` makes three modules of each shader: SPIR-V, the structs of its parameters, and the same picture for the processor, in numbers with 16 fractional bits. `UiShader` names them together. In each frame the widget goes to the scene with its parameters, and with a picture from the processor as soon as the GPU can't draw it, so there is no frame without it.
- A program's own shader is a struct that implements `UiShader`, as those in `src/ui/instruments.npk` are.
- `npksvgc` makes a pack of the 76 files in `assets/icons`, which is a module of constants. Opening it checks its header and its list and reads no drawing. A program adds a pack of its own with `add_icon_pack`, or a drawing from a file with `load_drawing`, whose letters come from the program's fonts and whose pictures from `npkimg`, under one budget for all of it.
- A drawing's parts have the names that its `id`s give them. `diagram` says which of them the pointer is over and which was clicked.

### 2.6 What is different from the plan

| Planned | Built | Why |
| :--- | :--- | :--- |
| A directory `integration_f1/` with bridges | Files of the toolkit, in `src/app`, `src/host` and `src/ui` | They are parts of it like any other. Three files call the services of `npkbus`, which the plan's check makes sure of |
| Four traits for four services | One, `Desk` | A program has one desktop, and its services know of each other: a screen reader's deed opens a dialog |
| Shaders of the GPU renderer in this repository | In `npkrender-gpu`, with its own check of what the compiler gives | It is the one that uses them |
| Pages for what stands in for a shader | A picture of the processor in the frame that needs it | The parameters are always those of this frame |
| A scene that is laid out anew for a theme, in less than 0.3 ms with everything | The same, and the scene keeps the outlines of drawings from one frame to the next | Copying them was most of the time |
| Scripts for building, proving and checking all twelve | One, `scripts/build_all.sh`, for all thirteen | Each repository knows by itself how it is built and proven |
| A handbook of its own | The README | There is one toolkit |

## 3. Ports (`PORT-F1I-01..09`)

| Port | From | To | What goes over it |
| :--- | :--- | :--- | :--- |
| **`PORT-F1I-01`** | `npkshader` | `npkrender-gpu` | Its shaders as SPIR-V, with the structs of what they get |
| **`PORT-F1I-02`** | `npkshader` | `src/ui/shader_box.npk` | `UiShader`: the same picture from the GPU and from the processor |
| **`PORT-F1I-03`** | `npkcompress` | `npksvg` | `.svgz`, no larger than 16 MiB |
| **`PORT-F1I-04`** | `npktext-shape`, `npkimg` | `src/text/drawing_text.npk`, `src/ui/drawings.npk` | Letters and pictures in drawings |
| **`PORT-F1I-05`** | `npksvg` | `npkrender-scene`, `src/ui/icons.npk` | Compiled drawings, packs, and the theme's colours by name |
| **`PORT-F1I-06`** | `npkbus` | `src/host/bus_files.npk` | The files of the bus, among those that the window waits for |
| **`PORT-F1I-07`** | `src/ui/access_changes.npk` | `npkbus` | What is different for a screen reader, and what it wants done |
| **`PORT-F1I-08`** | `npkbus` | `src/app/bus_desk.npk` | Looks, dialogs, links, notes and input methods |
| **`PORT-F1I-09`** | `npkbus` | `src/host/login_seat.npk` | Screens and input devices from `logind` |

## 4. Work Packages (`WP-F1I-01..WP-F1I-18`)

Every file belongs to one of them, or to one of the toolkit's or of the fonts'; `tests/check_npkgui_plan.py` compares the tables with the repository.

| WP | Title | Files | Gates |
| :--- | :--- | :--- | :--- |
| **`WP-F1I-01`** | One build | (in `scripts/build_all.sh`) | `AT-F1I-01` |
| **`WP-F1I-02`** | Contracts | `src/contracts/shader_errors.npk`, `src/seed/npkf1_integration_seed.npk` | `AT-F1I-02` |
| **`WP-F1I-03`** | The renderer's own shaders | (in `npkrender-gpu`) | `AT-F1I-04`, `AT-F1I-05` |
| **`WP-F1I-04`** | Shaders as widgets | `src/ui/{shader_box,instruments}.npk`, `src/ui/shaders/`, `scripts/shaders.sh`, `tests/compilers.py` | `AT-F1I-03`, `AT-F1I-06` |
| **`WP-F1I-05`** | When the driver dies | `tests/f1_shaders.py` | `AT-F1I-06`, `AT-F1I-07` |
| **`WP-F1I-06`** | Drawings | `src/ui/drawings.npk`, `src/text/drawing_text.npk` | `AT-F1I-08` |
| **`WP-F1I-07`** | Icons | `assets/icons/`, `scripts/icons.sh`, `src/ui/icon_pack.npk` | `AT-F1I-03`, `AT-F1I-10` |
| **`WP-F1I-08`** | Sharp, quick, and found where they are | `tests/vectors_player.npk`, `tests/f1_vectors.py` | `AT-F1I-08`, `AT-F1I-09`, `AT-F1I-10`, `AT-F1I-11` |
| **`WP-F1I-09`** | The bus in the window's own waiting | `src/host/bus_files.npk` | `AT-F1I-12` |
| **`WP-F1I-10`** | Looks, dialogs, links, input methods, screen readers | `src/app/bus_desk.npk` | `AT-F1I-13`, `AT-F1I-14`, `AT-F1I-15` |
| **`WP-F1I-11`** | A desktop that is played | `tests/bus_player.npk`, `tests/{bus_side,f1_desktop}.py` | `AT-F1I-12`, `AT-F1I-13`, `AT-F1I-14`, `AT-F1I-15` |
| **`WP-F1I-12`** | The console by `logind` | `src/host/login_seat.npk` | `AT-F1I-16` |
| **`WP-F1I-13`** | To another terminal and back | `tests/seat_player.npk`, `tests/{f1_seat,vm_logind}.py` | `AT-F1I-16` |
| **`WP-F1I-14`** | Everything at once | `tests/f1_chaos.py` | `AT-F1I-17`, `AT-F1I-18` |
| **`WP-F1I-15`** | Proofs of all | (in `scripts/build_all.sh`) | `AT-F1I-02` |
| **`WP-F1I-16`** | Gates of all | (in `scripts/build_all.sh`) | `AT-F1I-01` |
| **`WP-F1I-17`** | The ledger | `roadmap/WAVE-F1-LEDGER.md` | `AT-F1I-01` |
| **`WP-F1I-18`** | The handbook | (in `README.md`) | `AT-F1I-18` |

## 5. Acceptance Gates (`AT-F1I-01..18`)

The desktop is one that the tests play: a bus with a portal, a registry of screen readers, input methods and `logind`, each of which can be missing, late, slow, or gone. Nothing of the machine's own desktop is used. With a real kernel and the real `systemd`, it is a virtual machine.

1. **`AT-F1I-01`** All thirteen repositories are built by one script, each with `--extra-picky=no-wildx`.
2. **`AT-F1I-02`** NIKOS finds the seeds of all of them `SAFE`, and the arithmetic that the shaders for the processor stand on.
3. **`AT-F1I-03`** The compilers of shaders and drawings are programs in Nitpick, and what is in the repository is byte for byte what they give.
4. **`AT-F1I-04`** The GPU renderer's own shaders are written in `NpkSL`, and its pictures are the ones they were.
5. **`AT-F1I-05`** When a struct of a shader and that of the program don't agree any more, the program doesn't compile.
6. **`AT-F1I-06`** What shaders draw is the same from the GPU and from the processor, 46 decibels or more.
7. **`AT-F1I-07`** When the driver dies while somebody pulls at a colour picker, there is no frame without it.
8. **`AT-F1I-08`** Damaged and hostile drawings, with text and pictures in them and packed with gzip, do no harm and take no longer than a second.
9. **`AT-F1I-09`** Icons are the same on both renderers and as sharp as they can be at every scale.
10. **`AT-F1I-10`** A pack of icons is there without any drawing being read, and a damaged one is refused.
11. **`AT-F1I-11`** Another theme makes another scene in less than 0.3 ms: no drawing is read, no line outlined, no text shaped.
12. **`AT-F1I-12`** The bus is one file more that the window waits for. Without one nothing costs anything, and nobody is ever waited for.
13. **`AT-F1I-13`** A screen reader finds everything with its name, hears of what changes, reads source code by lines, and uses what it finds.
14. **`AT-F1I-14`** Colours, contrast and motion are as the desktop says, at the beginning and as soon as they change, and texts are in its font.
15. **`AT-F1I-15`** Files are opened and saved with the desktop's dialogs, also when the answer comes before the one who asked is ready for it, and with our own where there are none.
16. **`AT-F1I-16`** Without root, `logind` gives the screen and the devices. Another terminal gets them within a moment, and afterwards everything is drawn anew.
17. **`AT-F1I-17`** The driver is shot, the bus goes, and the clipboard belongs to somebody who means harm, all while somebody types: no key is lost, and no file stays open.
18. **`AT-F1I-18`** A key costs less than 1.5 ms of a processor, with all that a screen reader is told, when nothing else wants the machine; otherwise by as much more as copying a picture takes longer.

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
