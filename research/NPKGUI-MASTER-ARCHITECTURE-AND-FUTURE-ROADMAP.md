Model: Neon
Date: 2026-12-27
Project: `npkgui` (Full Production GUI Toolkit Architecture, 9-Repository Master Stack Synthesis & Future Ecosystem Roadmap)
Target Repository: `https://github.com/shaglama/npkgui` (initial commit `80aed381ba3041943b40c06ec264bff1e59d4cfc`, `Apache-2.0`)
Complete 9-Repository Stack Integrated: `npkcompress` (`e934f11`), `npkimg` (`91ed846`), `npktext-bidi` (`389a115`), `npktext-shape` (`c7bd6c3`), `npkvulkan` (`8c9b515`), `npkrender-gpu` (`3b3d9c0`), `npkrender-fb` (`c6fadab`), `npkrender-scene` (`c3dab1e`), `npkgui` (`80aed38`)
Flagship Dogfood Consumer: `npkforge` (Anvil) & `nitpickd` unified LSP/MCP/proof workbench
Mandate: `safety > correctness > performance > all else` (`100% --extra-picky=no-wildx`, zero-libc `epoll` wire display servers, hybrid retained+reactive `EntityId` model, deterministic `Q26.6` Flexbox/Grid solver, Day-1 `AccessKit`-class accessibility, `< 1`-frame `D-149` GPU->FB failover, Z3/`npkprove` + NIKOS `SAFE`)

# `npkgui` Master Toolkit Architecture, 9-Repository Synthesis & Future Ecosystem Roadmap

Reading note (third review pass). This document covers the nine core repositories and the toolkit (Phase 2). The whole stack is eighteen repositories; `roadmap/STACK-MANIFEST.md` is the ledger of record for every count, and `roadmap/EXECUTION-ORDER.md` is the order to build in. Three things changed in this pass and are marked where they occur: Phase 1 is text layout only and all rasterization is `npkrender-scene`'s; five work packages, three ports and seven gates were appended (`WP-TK-37..41`, `PORT-TK-15..17`, `AT-TK-27..33`); and nothing in the toolkit may require threads (section 2.5). After that pass the rendering repositories were split along one more line: `npkrender-gpu` is the GPU renderer, the twin of `npkrender-fb`; `npkvulkan` is the Vulkan binding under it and holds no shader; `npkrender-scene` is the scene layer over the two renderers. `npkrender-gpu`'s blueprint, section 2, lists what moved.

## 1. Executive Synthesis: The Complete 9-Repository Nitpick GUI Stack

This document is the capstone architectural blueprint and long-horizon roadmap for **`shaglama/npkgui`** (initial commit `80aed381ba3041943b40c06ec264bff1e59d4cfc`, `Apache-2.0`). It unites all **eight** underlying Nitpick media, typography, GPU, and framebuffer repositories—plus `npkgui`'s Phase-1 Typography/Paragraph subsystem (`NPKGUI-FONTS-RENDERING-AND-INTEGRATION-BLUEPRINT.md`)—into a complete, safety-critical, 120 Hz desktop and embedded application framework ready to power **`npkforge` (Anvil)** and mission-critical Nitpick software, followed by a concrete engineering roadmap for the **12 next-wave Nitpick ecosystem repositories** needed to advance `npkgui` into a full cross-platform multimedia and 3D platform.

### 1.1 Master 9-Repository Ledger (`301` Work Packages, `125` Frozen Ports, `264` Acceptance Gates)

| Tier | GitHub Repository (skeleton commit) | Blueprint in `RESEARCH` | WPs | Ports | Gates | Process / TCB Regime & Primary Responsibility |
| :--- | :--- | :--- | :-: | :---: | :---: | :--- |
| **T1-A** | `shaglama/npkcompress` (`e934f11`) | `NPKCOMPRESS-MASTER-BLUEPRINT.md` | `26` | `11` | `24` | Pure Nitpick (`no-wildx`): `DEFLATE`/`zlib`/`gzip`, `LZW`, `Brotli` (`WOFF2`), `Zstd`, `LZ4`, `CRC-32`/`XXH64`. |
| **T1-B** | `shaglama/npktext-bidi` (`389a115`) | `NPKTEXT-BIDI-MASTER-BLUEPRINT.md` | `18` | `9` | `19` | Pure Nitpick (`no-wildx`): Unicode 18.0.0 UAX #9 Rev 52, `O(N)` isolates, `BD16` brackets, `HL4` Trojan-Source defense. |
| **T2-A** | `shaglama/npkimg` (`91ed846`) | `NPKIMG-MASTER-BLUEPRINT.md` | `28` | `12` | `24` | Pure Nitpick (`no-wildx`): `PNG` 3rd Ed/`APNG`/`cICP`, `WebP`, `JPEG`, `GIF`, `ICO`/`CUR`, `QOI`, linear LUTs, Shelf `AtlasPacker`. |
| **T2-B** | `shaglama/npktext-shape` (`c7bd6c3`) | `NPKTEXT-SHAPE-MASTER-BLUEPRINT.md` | `32` | `15` | `26` | Pure Nitpick (`no-wildx`): SFNT/TTC/WOFF2, `F2Dot14` var-fonts, `GSUB`/`GPOS`, Indic2/USE/Arabic DFAs, `glyf`/`CFF2`/`COLRv1`. |
| **T3-VK** | `shaglama/npkvulkan` (`8c9b515`) | `NPKVULKAN-MASTER-BLUEPRINT.md` | `31` | `11` | `26` | 95% Nitpick + 5% `D-149` Supervised `npkvk_drv` (`NPKDRV03`): the Vulkan binding. Vulkan 1.4/1.3 Dynamic Rendering, SPIR-V 1.6 builder and validator, TLSF, `Sync2`; no shader of its own. |
| **T3-GPU** | `shaglama/npkrender-gpu` (`3b3d9c0`) | `NPKRENDER-GPU-MASTER-BLUEPRINT.md` | `26` | `11` | `20` | Pure Nitpick (`no-wildx`) over `npkvulkan`: the GPU renderer, twin of `npkrender-fb`. Instance records, the built-in shaders and the closed pipeline set, pages, targets, layers and blur, stepwise bring-up, loss reported as a value. |
| **T3-FB** | `shaglama/npkrender-fb` (`c6fadab`) | `NPKRENDER-FB-MASTER-BLUEPRINT.md` | `26` | `11` | `22` | 100% Pure Zero-C Nitpick (`sys()`): DRM/KMS, `/dev/fb0`, `wl_shm`/`MIT-SHM`, `16 x 16` SIMD tiles, `Q26.6` SDF + `ERF_LUT` shadow. |
| **T4-MUX** | `shaglama/npkrender-scene` (`c3dab1e`) | `NPKRENDER-SCENE-MASTER-BLUEPRINT.md` | `35` | `12` | `33` | Pure Nitpick (`no-wildx`): Pointer-free `SceneIR`, R-tree batcher, the scene layer over both renderers: the glyph rasterizer, colour-glyph compositor, Slug packer and glyph cache (`src/glyph/`), lowering to each renderer, `SurfaceTransport`, `< 1`-frame `GPU -> FB` failover. |
| **T4-INT** | *8-Repo Rendering Integration* | `NPKRENDER-INTEGRATION-BLUEPRINT.md` (in `npkrender-scene/research/`) | `20` | `10` | `20` | Cross-repo `R1..R5` cutover bridges, 16-scene `Lavapipe <-> FB` differential parity (`PSNR >= 48 dB`; Slug-vs-`ftgrays` text `>= 38 dB`), chaos `SIGSEGV` survival. |
| **T5-TXT** | `shaglama/npkgui` *(Phase 1 Text)* | `NPKGUI-FONTS-RENDERING-AND-INTEGRATION-BLUEPRINT.md` | `18` | `6` | `17` | `FontCollection`, system font index, bundled fonts, fallback, Unicode 18.0.0 UAX #14 + UAX #29, `UNSAFE_TO_BREAK` scissor-cut paragraph cache, tabs/alignment/ellipsis, hit testing, `paragraph_paint`. |
| **T5-TK** | `shaglama/npkgui` *(Phase 2 Toolkit)* | **This Master Blueprint** | `41` | `17` | `33` | Zero-libc Wayland/X11/KMS windowing, XKB keymaps, client-side decorations, `epoll` reactor, Entity/View reactivity, `Q26.6` Flexbox/Grid, IME/Clipboard, `AccessTree`, one text-editing core, full widgets & `npkforge` shell. |
| **TOTAL** | **9 Live GitHub Repositories** | **11 Standalone Blueprints in `RESEARCH`** | **`301`** | **`125`** | **`264`** | **End-to-end formally grounded, zero-wildx, crash-isolated GUI stack** |

---

## 2. Core Toolkit Architecture of `npkgui` (2025–2026 Lessons Applied)

Drawing directly on 2025–2026 postmortems from **Zed `gpui` (standalone Dec 2026)**, **Linebender `Xilem` / `Masonry`**, **Dioxus `Taffy`**, **Iced `0.13+`**, **Slint**, and **`AccessKit`**, `npkgui` solves five structural traps that burned contemporary Rust and C++ GUI toolkits:

The issue and pull-request numbers quoted in this section came with the first draft and have not been verified. Each rule stands on the reasoning given with it, and no gate depends on a citation.

### 2.1 Zero-Libc Non-Blocking Windowing & `epoll` Reactor (`PORT-TK-02..03`)

- **Decoupled Event Reactor vs VSync Pacing (`cosmic-comp #2507` & Wayland Occlusion Fix)**:
  - A single Linux `epoll` instance multiplexes: (1) Wayland UNIX socket fd or X11 socket fd (or DRM/KMS + `evdev` input fds in fullscreen console/kiosk mode), (2) `timerfd` (animations, cursor blink, chord timeouts, async clipboard transfer deadlines), (3) `eventfd` (background Nitpick task / `nitpickd` LSP diagnostic wakeups), and (4) `npkvulkan`'s `nbridge` control/pidfd descriptors.
  - **Crucial Rule**: Input, timers, LSP messages, and clipboard state machines **never** wait on `wl_surface.frame`! Wayland compositors withhold `wl_surface.frame` callbacks indefinitely when a window is minimized or occluded on another workspace. `npkgui` gates *only* `GuiRenderer::render_frame` buffer commits on `frame_callback_pending == false && !window.is_occluded`.
- **Pure-Wire Wayland Client (Zero `libwayland-client.so` C FFI)**:
  - Implements the 8-byte Wayland wire header (`u32 object_id | (u16 size << 16) | u16 opcode`) + `SCM_RIGHTS` fd passing directly over `nsys.npk` `AF_UNIX` sockets:
    - Core & Shell: `wl_registry`, `wl_compositor` (v6), `wl_shm`, `wl_seat` (`wl_pointer` v9 high-res axis_value120, `wl_keyboard`, `wl_touch`), `wl_output` (v4), `xdg_wm_base` (`xdg_surface`, `xdg_toplevel`, `xdg_popup` with grabs, `xdg_positioner` anchor/gravity flip/slide math). Every global is bound at `min(advertised version, version implemented)`; a removed global (an unplugged output, a seat losing its keyboard) is handled; `wl_display.error` and a closed socket end the application through its normal shutdown path with the state-saving hook called.
    - Window management: `xdg_toplevel` states including `suspended` (version 6; this, not the absence of frame callbacks alone, is the occlusion signal when the compositor offers it), `configure_bounds` and `wm_capabilities`; `xdg-decoration-unstable-v1` to ask for server-side decorations, with client-side decorations (`WP-TK-38`) wherever the compositor does not offer them (GNOME never does); `xdg_activation_v1` so a window can be raised with a token (opening a file from another process, a notification click); `xdg-foreign-unstable-v2` to export the toplevel handle that desktop portals need to parent their dialogs. For a portal call made through `npkbus`, the host supplies both: the handle from `zxdg_exporter_v2.export_toplevel` goes into the portal's `parent_window` as `wayland:<handle>`, and a fresh `xdg_activation_v1` token goes into the `activation_token` option of an `OpenURI` request, so the application that opens the link can take focus.
    - Keyboard: `wl_keyboard.keymap` delivers an XKB text keymap through a file descriptor; `WP-TK-37` parses it. Modifier and group state comes from `wl_keyboard.modifiers`. Key repeat is the client's job: a `timerfd` driven by `wl_keyboard.repeat_info`.
    - HiDPI & Crisp Cursors: `wp_fractional_scale_manager_v1` -> `wp_fractional_scale_v1` (`scale_120`, feeding `npkrender-scene::snap_physical_span_120`) + `wp_viewporter` (`set_destination`); where the compositor has no fractional-scale protocol, `wl_surface.preferred_buffer_scale` (version 6) or the `wl_output` scale gives an integer scale. `wp_cursor_shape_manager_v1` gives server-side cursors; without it a small bundled cursor set (arrow, text, the resize edges, pointer, grab, wait) is attached with `wl_pointer.set_cursor`. The system Xcursor theme is not read in the first release.
    - Text Input & Selection: `zwp_text_input_manager_v3` -> `zwp_text_input_v3` (commit/preedit/surrounding-text state machine capped at `<= 4,000` UTF-8 boundary-aligned bytes; version 1 is bound and its `done` handling applies pending state in the order the protocol text lists: replace the existing preedit, delete the requested surrounding text, insert the commit string, recompute surrounding text, insert the new preedit, place the cursor. Nothing here depends on a later protocol version) + `wl_data_device_manager` (v3 DnD + clipboard) + `zwp_primary_selection_device_manager_v1`.
    - Effects, optional: `ext_background_effect_manager_v1` (compositor blur hint; nothing depends on it). Explicit sync (`linux-drm-syncobj-v1`) is deferred with `npkvulkan`'s section 4.4: the host does not bind it in the first release, and a DMA-BUF is committed when the frame call returns.
    - Presentation: the host implements `npkrender-scene`'s `SurfaceTransport` (`PORT-RGUI-01`). The renderer hands it a `PresentBuffer` (a shared-memory pool slice or DMA-BUF planes) and damage; the host creates and caches the `wl_buffer`, attaches, damages, requests a frame callback and commits, and reports `wl_buffer.release` and the `zwp_linux_dmabuf_v1` feedback (formats, modifiers, main device) back through `transport_poll` and `transport_caps`. The renderer never touches the socket. Four duties follow from `npkvulkan`'s swap pool (its section 4.4 item 3), which `npkrender-gpu` passes through unchanged (its section 3.7). The feedback in `TransportCaps` is what the GPU backend hands `npkrender-gpu` as `GpuDmaBufConstraints`: the DRM FourCC and, for it, at most `64` modifiers in the compositor's preference order. The host makes one `wl_buffer` per pool image and keeps it for the life of the image, destroying it when a resize retires the pool. The host owns each image's busy state: its commit marks the image busy and `wl_buffer.release` clears it, and `transport_poll` reports the released buffers and the age of the buffer about to be drawn. Every frame's damage is sent with `wl_surface.damage_buffer`, this frame's damage alone.
    - Colour: surfaces are sRGB. Colour management and HDR protocols are out of scope for the first release.
- **Pure-Wire X11 Client (Zero `libX11` / `libxcb` C FFI)**:
  - Asynchronous sequence-numbered X11 wire client supporting `MIT-SHM`, `XInput2` (smooth pixel scrolling, multi-touch), `XKB` (keymap state machine + dead-key `Compose` table), `XIM` preedit, `_NET_WM_*` (`EWMH` state/fullscreen/frame-sync `_NET_WM_SYNC_REQUEST`), `XDND` v5 drag-and-drop, and `XFIXES` (`XFixesSelectSelectionInput` event-driven clipboard ownership tracking).
  - Connection: `DISPLAY` is parsed for the local socket (`/tmp/.X11-unix/X<n>`, then the abstract socket); the `MIT-MAGIC-COOKIE-1` entry for that display is read from `$XAUTHORITY` (default `~/.Xauthority`), without which most servers refuse the connection. `BIG-REQUESTS` is enabled. Shared-memory images use `ShmAttachFd` (MIT-SHM 1.2) with a sealed `memfd`, falling back to `PutImage` in request-sized strips on an older or remote server.
  - Keyboard: `XkbGetMap` supplies key types and symbols in binary form, loaded into the same `Keymap` structure `WP-TK-37` builds from Wayland's text, so translation, consumed modifiers and Compose are one implementation for both hosts.
  - Window-manager duties a wire client must do itself: `WM_PROTOCOLS` with `WM_DELETE_WINDOW` and `_NET_WM_PING`; `WM_CLASS`, `_NET_WM_NAME`, `_NET_WM_PID`, `WM_CLIENT_MACHINE`, `_NET_WM_WINDOW_TYPE`, `WM_NORMAL_HINTS`, `WM_TRANSIENT_FOR`; `_NET_WM_MOVERESIZE` for custom title bars; `_NET_STARTUP_ID` completion; override-redirect windows with pointer and keyboard grabs for menus.
  - Scale: there is no per-surface scale on X11. `scale_120` comes from `Xft.dpi` in the `RESOURCE_MANAGER` property and, when an XSETTINGS manager is present, from `Xft/DPI` and `Gdk/WindowScalingFactor`, with updates on change; `RandR` supplies output geometry.
  - Smooth scrolling reads the `XIScrollClass` valuators, and re-reads their absolute values on `XI_Enter`: they keep counting while the pointer is over other windows, and using a stale value makes the first scroll after re-entry jump.
  - Presentation: the host implements `SurfaceTransport` for shared memory (`ShmPutImage` paced by `_NET_WM_SYNC_REQUEST` or, when present, the `Present` extension's completion events). With the GPU backend the driver process presents through its own `VK_KHR_xcb_surface` swapchain, so the host passes the window id, display name and authority cookie down in `TransportCaps` and receives `PresentedByDriver`. The driver selects no events on its connection, so the host tells the renderer of every resize it sees as `ConfigureNotify`, and the driver recreates the swapchain. The host destroys the renderer's surface, and waits for that call to return, before it destroys the window.
- **Clean `PlatformHost` Trait Boundary (`PORT-TK-02`)**: Isolates Linux Wayland, Linux X11, Linux DRM/KMS+`evdev` console, and Headless Deterministic Test Host behind one trait so the parked `npkhost-win32` and `npkhost-macos` hosts can plug in later.
- **Console host scope (`kms_evdev_host.npk`)**: there is no `libinput`, so the host reads `evdev` itself and supports keyboards (key codes through the `WP-TK-37` keymap and its state machine, a built-in `us` layout, an optional keymap file), relative mice including high-resolution wheels, and multi-touch touchscreens (protocol B slots). Touchpads get pointer motion and buttons only: palm rejection, tap-to-click and gestures are `libinput`'s work and are not reproduced. Devices are found by scanning `/dev/input` and watched with `inotify`. Opening them needs the `input` group, or a `logind` session through the `SeatDevices` hook (`PORT-TK-15`, implemented in wave F1), which also delivers VT-switch pause and resume. Two display duties are the host's, because `npkrender-fb` opens no netlink socket and reads no bus: the host watches kernel uevents for a `drm` change (or polls on a timer) and calls `fb_drm_rescan_outputs`, and on a `logind` pause it calls `fb_drm_pause` before it acknowledges the pause, then `fb_drm_resume` on resume.

### 2.2 Hybrid Retained + Reactive Entity/View Model with 4-Stage Isolated Dirty Bits (`PORT-TK-04`)

- **Why Hybrid Wins (`gpui` + `Masonry` Synthesis)**: Pure immediate-mode UIs struggle with persistent focus, IME composition, and screen-reader trees; pure virtual-DOM diffing wastes CPU allocating shadow trees; and early `gpui` suffered upward root-invalidation cascades whenever a single leaf entity called `cx.notify()` ([Zed Nov 2026](https://zed.dev/blog/this-month-in-gpui-2026-11)).
- **`npkgui` Solution**:
  1. **Typed Generation-Counted `EntityArena`**: Application state models (`EditorBuffer`, `FileTreeModel`, `ProofPanelState`) live in generation-counted `Entity<T>` slots (`{ slot: int32, gen: uint32 }`) with explicit observer subscriptions (`cx.notify(entity_id)`), zero `Rc<RefCell<T>>` cycles, and zero runtime borrow panics!
  2. **Compact `< 128`-Byte Retained `LayoutNode`s**: Interactive handlers (`on_click`, `on_key`, `tooltip`, `a11y_meta`) live in a sparse side-table indexed by `NodeId` (applying Zed PR `#66723`'s `1.4 KB -> 100 B` node-shrinking lesson so layout passes stay L1/L2 cache-resident!).
  3. **4-Stage Relayout-Boundary Dirty Flags (`DIRTY_STYLE | DIRTY_LAYOUT | DIRTY_PREPAINT | DIRTY_PAINT`)**:
     - Blinking a caret or hovering a button sets **only `DIRTY_PAINT`** on that leaf node (`0` layout solver runs, damage limited to that node's rectangle).
     - Scrolling sets no dirty bit on the scrolled content at all: the pane's content sits under a `TimedTransform::Slot` whose offset is stored with `renderer_set_transform_slot`, and only rows entering the viewport are built.
     - Mutating text inside a fixed-size or `overflow: scroll` container (**Relayout Boundary**) stops `DIRTY_LAYOUT` propagation at that container boundary instead of walking up to the window root!

### 2.3 Deterministic Zero-Float `Q26.6` CSS Flexbox & Grid Engine + `1,000,000`-Row Virtualization (`PORT-TK-05..06`)

- **`Taffy`-Complete Integer `Q26.6` Constraint Solver**:
  - Implements CSS Block, **Flexbox** (`flex-direction`, `flex-wrap`, `flex-grow`/`shrink`/`basis`, `justify-content`, `align-items`, first/last text baseline alignment across `npkgui` `ParagraphId` runs), and **CSS Grid** (`fr` tracks, `minmax()`, `auto-fit`, span placement) strictly in 64-bit `Q26.6` fixed-point arithmetic (`1/64 px`).
  - **Per-Node 4-Slot Layout Memoization Cache**: Keyed by `(avail_w_q6, avail_h_q6, known_w_q6, known_h_q6, sizing_mode)` — cutting multi-pass Flexbox/Grid intrinsic measurement costs by `70%+`.
  - **Guaranteed 2-Pass Scrollbar Hysteresis Termination**: Supports `ScrollbarGutter::Stable` (default for IDE panels), `Overlay`, and `Auto` with `resolve_scrollbar_visible` hysteresis (proven `SAFE` in our Phase-0 seed: if wide layout fits `<= viewport_h`, never oscillates into narrow wrap overflow!).
- **`O(log N)` Summary-Tree / `O(1)` Fixed-Row Virtualized Viewport (`PORT-TK-06`)**:
  - `VirtualList` and `CodeEditorCanvas` handle **`1,000,000+` lines** (`npkforge` viewing compiler LLVM IR dumps or massive audit logs), materializing layout/paint nodes **only** for `[first_visible_row - 6 .. last_visible_row + 6]`.
  - Rows of one height (an editor with wrapping off, tables, trees): the offset of row `r` is `r * height`. No structure at all.
  - Rows of varying height (soft wrap, rich lists): the heights live in the tree that already holds the items. Each internal node of the editor's rope, or of a counted B-tree for a list, stores for every child the number of rows below it and the sum of their heights. Inserting or deleting a row, or changing one height, updates one root-to-leaf path: `O(log N)`. "Which row is at pixel `Y`" and "where is row `r`" are one walk down.
  - The first draft used a Fenwick array here. A Fenwick array cannot insert or delete an element without rebuilding everything after it, so pressing Enter near the top of a million-line file would have cost a million updates on every keystroke. It is not used.
  - A row that has never been laid out has an estimated height (the default line height, or for wrapped text an estimate from its byte length). When it is first laid out the real height replaces the estimate, and scroll anchoring keeps the first visible row where it is, so content never jumps under the pointer; only the scrollbar thumb adjusts.

### 2.4 Non-Blocking Async Clipboard / DnD & Day-1 `AccessKit`-Class Accessibility (`PORT-TK-08..09`)

- **Deadlock-Proof Async Clipboard & `INCR` Streamer (`VS Code #349747` & `deskflow #10401` Fix)**:
  - Clipboard reads (`Ctrl+V`) and drag-and-drop payload transfers run as an **asynchronous per-transfer state machine** on `epoll` + `timerfd`: `1,500 ms` per-chunk idle deadline, isolated fd teardown on timeout (never poisoning subsequent pastes per `opencode #50847`), immediate cancellation on `XFIXES` / Wayland selection-owner change, and a configurable **`64 MiB` hard byte cap** against malicious multi-GiB `INCR`/pipe DoS attacks.
- **Day-1 `AccessTree` Incremental Semantic Diffing (`PORT-TK-09`)**:
  - Avoiding `gpui`'s multi-year screen-reader retrofit trap, every `npkgui` widget emits semantic `AccessNode` metadata during `Prepaint` (`NodeId`, `AccessRole`, localized name/value, `RectPx` physical screen bounds, `Checked`/`Expanded`/`Focused`/`Disabled` state bits, character-to-screen-rect text runs from `ParagraphEngine`, and invocable `AccessAction`s).
  - After every frame, `diff_access_tree` emits a minimal `AccessTreeUpdate` delta to the installed `AccessSink` (`PORT-TK-15`): the Linux **AT-SPI2** bridge over `npkbus` (wave F1), the headless test recorder (`AT-TK-18`), or nothing.

### 2.5 One UI Thread, No Blocking (`PORT-TK-17`)

- **What the language gives.** Threads, channels and atomics are part of the language, not of `lib/` (decisions `D-181`, `D-182`, `D-016`; `CONCURRENCY_REFERENCE.md` sections 5 to 9). A thread is a function declared `thread async func:name = NIL(args) joins CONST { ... }`, started with `drop name(args)` and joined when the scope that started it ends; there is no thread handle. `Channel<T, LEVEL, CAP>` has `send`, `recv` and `close`, every wait takes a deadline, and there is no `select`. For now a channel element must be free of pointers (scalars, handles, endpoints, structs and arrays of those): a `string` or a buffer cannot be sent. Across a spawn go plain data, channel endpoints, an owner into a `move` parameter, and a `Mutex`, `RwLock`, `CondVar`, `Barrier` or `shared_arena<T>` by pointer; a slice or any other borrow does not (`NITPICK-BORROW-004`), and neither does a pointer to an `atomic<T>`. A trap on any thread stops every thread and ends the process (`D-291`). The runtime registers at most `64` threads. What does not exist, and is on no roadmap of the compiler team, is a pool, actor or work-queue library: `D-073` says they are to be built from thread functions and channels, which is what `WorkPool` below does. The shape was compiled and run on `npkc` `2ab8d2c` under `--extra-picky=no-wildx` before this section was written: three thread bodies receiving a pointer-free job record from one channel, answering on a second, and adding into a `Mutex<int64, LEVEL>` lent at the spawn.
- **Rules.** (1) Only the UI thread touches toolkit state: the entity arena, the widget tree, the retained scene, the text rope and every renderer call. Nothing there is locked, and no worker is handed a pointer into it. (2) The UI thread never blocks: every wait is a descriptor on the reactor. (3) Work that reads or writes UI-thread state and cannot finish inside a frame is a `BackgroundJob`: an object with a `step(TickBudget)` function that does a bounded slice and says whether it is done. The scheduler runs job slices between frames, visible work first (the lines on screen before the rest of the file), and stops when the next frame is due. (4) Work that needs no UI-thread state goes to `WorkPool`: decoding an image, scanning font files for the index, reading a file, searching a copy of some text, compressing. (5) Work that is somebody else's code, or that can crash or run away, is a helper process on a pipe or socket: language servers, compilers, the GPU driver. A worker thread is not a sandbox, since a trap in it ends the application: a parser of untrusted bytes that runs on a worker must be as trap-free as one on the UI thread.
- **`WorkPool`.** Threads are lexical, so a library cannot own one. `bg_work.npk` exports the worker body, and the application's run loop (`app_run`) starts `N` of them in the scope that holds the event loop, with `N = clamp(hardware_concurrency() - 1, 1, GuiLimits.max_workers)` (default limit `4`); other libraries that need a thread of their own export a body the same way (`npkaudio`'s real-time loop, `npkvideo`'s decode loop) and the application starts it in that scope. Jobs are pointer-free records on one channel: a job kind, the entity that asked, and its inputs as numbers and descriptors. A worker runs the kind's function and posts a pointer-free completion record on a second channel, then writes to the reactor's `eventfd` so the UI thread wakes; the UI thread drains completions with a zero deadline, which never waits. Bytes travel outside the channel: the input as a descriptor the worker reads (a file, or a sealed `memfd` the UI thread filled), the output as a sealed `memfd` whose number rides in the completion record, read by the UI thread (in slices when it is large) and closed after use. Cancelling sets a per-job flag word that the worker's function polls between units of work; a cancelled job's completion is dropped and its descriptors are closed. With `max_workers = 0`, or when `clone` is refused, the same jobs run as `BackgroundJob`s on the UI thread, so every feature works without a second thread and tests can pin either mode.
- **Files.** Regular files are not pollable, and one `read` on a cold or network file system can block for seconds. `AsyncFile` hands the read to a worker, which may block; with no workers it reads through `io_uring` when the kernel and the sandbox allow it (completion arrives on an `eventfd`), and otherwise in slices of at most `256 KiB` per tick. Files are read into memory in pieces; user files are never memory-mapped, because another process truncating a mapped file would fault this one.
- **What stays on one thread.** Layout, text shaping of visible lines, scene building and syntax work on the live rope are slices on the UI thread, because they read state that only that thread may touch. The framebuffer renderer rasterizes on the calling thread in the first release and states its budgets for one core (`npkrender-fb` blueprint, section 3 item 5); rasterizing bands on workers is a measured follow-up there, not an assumption here.

### 2.6 Hooks Instead of Dependencies (`PORT-TK-15`)

The toolkit core must build, run and pass every gate in this document with no desktop service present. Desktop integration (wave F1) is compiled into the same library, but the core never names it. `src/contracts/service_hooks.npk` defines the traits, each with a null implementation that the application starts with:

- `DesktopServices`: colour scheme, accent colour, UI font and text scale; file-chooser, notification and open-URI requests. Null: fixed defaults; a request reports `Unavailable`, and the built-in file chooser widget is used.
- `AccessSink`: receives `AccessTreeUpdate`s and returns `AccessAction` requests. Null: discards.
- `SeatDevices`: opens input and DRM devices on behalf of a session and reports pause and resume. Null: opens the paths directly.
- `IconSource`: resolves a themed icon name to a `RenderImageId` or a path. Null: the bundled icon set.
- `StringCatalog`: translates a message id with plural selection. Null: returns the source string. Every user-visible string in the stock widgets goes through it from the first widget on; retrofitting translation later means touching every widget.

---

## 3. Repository Layout & Frozen 14-Port Toolkit Contract (`PORT-TK-01..14`)

Extending `shaglama/npkgui` (`80aed38`) alongside Phase-1's `src/fonts/` and `src/text/` modules. Phase 1 has no rasterizer, blitter or presenter of its own: pixels are `npkrender-scene`'s, and windows are this phase's hosts. Ports `PORT-TK-15..17` are listed after the tree.

```
npkgui/
├── LICENSE                                  # Existing Apache-2.0 (commit 80aed38)
├── README.md                                # Complete 9-repo GUI toolkit manual & npkforge quickstart
├── nitpick.toml                             # Depends on: npkrender-scene, npkbus, npktext-bidi, npktext-shape, npksvg, npkimg, npkcompress (npkrender-gpu, npkvulkan and npkrender-fb come through npkrender-scene; npkshaderc is a build-time tool for the F1 shader bundles)
├── research/
│   ├── NPKGUI-FONTS-RENDERING-AND-INTEGRATION-BLUEPRINT.md
│   ├── NPKGUI-MASTER-ARCHITECTURE-AND-FUTURE-ROADMAP.md
│   └── NPKGUI-WAVE-{F1,F3,F4-CAPSTONE}-INTEGRATION-BLUEPRINT.md
├── roadmap/
│   ├── EXECUTION-ORDER.md                   # The checklist of what to build in which order, across all 18 repositories
│   ├── STACK-MANIFEST.md                    # Ledger of record: every repository's blueprints, seeds and counts
│   └── MILESTONES.md                        # WP-TK-35: unified 59-WP (18 Phase-1 + 41 Phase-2) execution & gate ledger
├── scripts/
│   ├── build_all.sh                         # Full 9-repo --extra-picky=no-wildx static builder
│   ├── verify_seed.sh                       # Phase-0 seed -O0/-O2 parity + NIKOS SAFE gate
│   └── run_ide_headless_suite.sh            # Headless npkforge workbench golden-frame, input, IME & a11y test suite
├── src/
│   ├── contracts/                           # Extends Phase-1 PORT-GUI-01..02
│   │   ├── toolkit_ids.npk                  # PORT-TK-01: EntityId, NodeId, WindowId, TimerId, ActionId, FocusId, AccessNodeId
│   │   ├── events_style.npk                 # PORT-TK-01: PlatformEvent, KeyChord, PointerEvent, StyleSheet, ThemeTokens, BoxStyleQ6
│   │   └── service_hooks.npk                # PORT-TK-15 (WP-TK-39): DesktopServices, AccessSink, SeatDevices, IconSource, StringCatalog traits + null implementations
│   ├── host/
│   │   ├── platform_trait.npk               # PORT-TK-02: PlatformHost trait + epoll/timerfd/eventfd non-blocking EventReactor
│   │   ├── wayland_wire.npk                 # PORT-TK-03: Pure-wire Wayland client (xdg_shell, xdg_decoration, xdg_activation, fractional_scale_v1, viewporter, cursor_shape_v1, linux_dmabuf_v1); implements SurfaceTransport
│   │   ├── wayland_ime_data.npk             # PORT-TK-03: zwp_text_input_v3, wl_data_device v3 & primary-selection pipe transfers
│   │   ├── x11_wire.npk                     # PORT-TK-03: Pure-wire X11 client (Xauthority, XInput2, XKB, XIM, ICCCM/EWMH, XSETTINGS, RandR, XDND v5, XFIXES, MIT-SHM); implements SurfaceTransport
│   │   ├── xkb_keymap.npk                   # PORT-TK-03 (WP-TK-37): XKB text keymap parser, Keymap, key -> keysym/UTF-8, consumed modifiers, state machine for the console host, Compose, key repeat
│   │   ├── xkb_keysyms_table.npk            # WP-TK-37 (generated): keysym names and keysym -> Unicode
│   │   ├── compose_table.npk                # WP-TK-37 (generated): the en_US.UTF-8 Compose sequences as a trie
│   │   ├── kms_evdev_host.npk               # PORT-TK-03: Direct fullscreen console/kiosk host over npkrender-fb DRM/KMS + Linux /dev/input/event* evdev!
│   │   └── headless_host.npk                # PORT-TK-02: Deterministic HeadlessTestHost implementing PlatformHost with virtual clock injection
│   ├── core/
│   │   ├── entity_arena.npk                 # PORT-TK-04: Generation-counted Entity<T> state store, subscription graph, completion queue for background jobs
│   │   ├── bg_work.npk                      # PORT-TK-17 (WP-TK-40): BackgroundJob scheduler under TickBudget, AsyncFile (io_uring or sliced reads), helper-process pipes, WorkPool worker body (threads + channels)
│   │   └── view_tree.npk                    # PORT-TK-04: Compact <128B retained Node tree + 4-stage isolated dirty flags (STYLE/LAYOUT/PREPAINT/PAINT) + relayout boundaries
│   ├── layout/
│   │   ├── flexbox_q6.npk                   # PORT-TK-05: Zero-float Q26.6 CSS Flexbox solver + baseline alignment + 4-slot memoization cache
│   │   ├── grid_q6.npk                      # PORT-TK-05: Zero-float Q26.6 CSS Grid track sizing (fr, minmax, span) + 2-pass scrollbar hysteresis lock
│   │   └── virtual_viewport.npk             # PORT-TK-06: O(1) fixed-row and O(log N) counted-B-tree (row count + height sums) 1,000,000-item virtualized scroller
│   ├── input_a11y/
│   │   ├── hit_focus_keymap.npk             # PORT-TK-07: Z-ordered clip-aware Prepaint HitTestStack, pointer capture, tab-focus ring, multi-key chord router (Ctrl+K Ctrl+S)
│   │   ├── ime_clipboard_dnd.npk            # PORT-TK-08: 6-step zwp_text_input_v3/XIM IME controller + 1.5s-timeout 64-MiB-capped async clipboard & DnD state machine
│   │   └── access_tree.npk                  # PORT-TK-09: AccessKit-model semantic AccessNode builder, incremental AccessTreeUpdate differ, & wire AT-SPI2 JSON/D-Bus framing hook
│   ├── theme_anim/
│   │   └── theme_animator.npk               # PORT-TK-10: Semantic OKLCH/sRGB dark/light/high-contrast token engine + integer spring/cubic-Bezier animator + TimedTransform binder
│   ├── widgets/
│   │   ├── primitives_containers.npk        # PORT-TK-11: Div, Stack, SplitPane (1px snapped), ScrollArea, Card, Badge, Icon, Image, Tooltip, Toast
│   │   ├── window_frame.npk                 # PORT-TK-11 (WP-TK-38): client-side title bar, resize margins and shadow; hidden when the compositor decorates
│   │   ├── controls_forms.npk               # PORT-TK-11: Button, Toggle, Checkbox, Radio, Slider, Select/ComboBox, TextInput (single-line BiDi/IME), ProgressSpinner
│   │   ├── nav_overlays.npk                 # PORT-TK-12: MenuBar, ContextMenu (xdg_positioner flip/slide), CommandPalette (fuzzy matcher), Tabs, DockWorkspace, ModalDialog
│   │   ├── data_views.npk                   # PORT-TK-12: VirtualTree (file explorer), VirtualTable (sortable/resizable columns), PropertyInspector
│   │   ├── text_edit_core.npk               # PORT-TK-16 (WP-TK-41): trait TextStore, selection model, movement and edit commands, IME composition, clipboard; shared by TextInput, TextArea and the code editor
│   │   ├── text_area.npk                    # PORT-TK-16 (WP-TK-41): multi-line plain-text editor on a gap buffer
│   │   ├── piece_table_rope.npk             # PORT-TK-13: Immutable-snapshot UTF-8 PieceTable / B-tree rope with per-node byte, UTF-16, line and row-height summaries and bounded undo/redo transactions
│   │   └── code_editor_anvil.npk            # PORT-TK-13: Flagship 1M-line Nitpick IDE code editor (PieceTable rope, HL4 Trojan-Source guard, BiDi split caret, multi-cursor, syntax/NIKOS squiggles, gutter, minimap!)
│   └── app/
│       ├── render_bridge.npk                # PORT-TK-14: ViewTree + paragraph_paint (PORT-GUI-11) -> npkrender-scene SceneBuilder / GuiRenderer, DirtyRegion & scale_120 forwarding
│       ├── application.npk                  # PORT-TK-14: Top-level Application::run entrypoint wiring PlatformHost + ViewTree + ParagraphEngine + GuiRenderer (npkrender-gpu/npkrender-fb)
│       ├── inspector_hud.npk                # F12 developer HUD: frame-time graph, active backend, DirtyRegion & AccessTree inspector
│       └── anvil_shell_demo.npk             # Widget gallery and multi-pane demo (the toolkit's test subject; the IDE shell is npkforge's)
└── tests/
    ├── test_flexbox_grid_taffy.npk          # 250-case Q26.6 Flexbox & CSS Grid layout conformance + scrollbar hysteresis termination proof
    ├── test_virtual_1m_editor.npk           # 1,000,000-line PieceTable + summary-tree virtual scroll + HL4 Trojan-Source + multi-caret edit benchmark
    ├── test_async_clipboard_dos.npk         # Hung selection owner, mid-paste owner death, & 100-MiB INCR bomb non-blocking rejection test
    ├── test_access_tree_diffs.npk           # Verifies incremental AccessTreeUpdate semantic parity across focus, edit, and tree-expand actions
    ├── test_wayland_x11_wire_fuzz.npk       # 10,000 truncated/oversized/malformed Wayland & X11 server packets against the wire parsers
    ├── test_occlusion_zero_spin.npk         # Withheld wl_surface.frame: 0% render spin while eventfd-driven state updates continue
    ├── test_relayout_boundary_perf.npk      # Editing one docked pane visits 0 sibling panes and 0 ancestors above its relayout boundary
    ├── test_wcag_contrast_audit.npk         # Every theme token pair meets WCAG AA (High-Contrast: AAA)
    └── test_anvil_ide_dogfood.npk           # Full headless npkforge multi-pane workbench render + keyboard chord + GPU->FB crash failover test
```

Ports added in the third pass:

| Port | File | Surface | Used by |
| :--- | :--- | :--- | :--- |
| `PORT-TK-15` | `src/contracts/service_hooks.npk` | `trait:DesktopServices`, `trait:AccessSink`, `trait:SeatDevices`, `trait:IconSource`, `trait:StringCatalog`, each with a null implementation; `app_install_hooks(ServiceHooks)` | Toolkit core and widgets (callers); wave F1 bridges (`integration_f1/`, implementers); `npktest-ui` (recording implementations) |
| `PORT-TK-16` | `src/widgets/text_edit_core.npk` | `trait:TextStore` (`len`, `slice`, `replace(range, bytes)`, `snapshot`), `EditState` (selections, preedit, undo group), `apply_edit_command(EditCommand)`, `ime_set_preedit` / `ime_commit` / `ime_surrounding(max 4,000 bytes)`, `content_purpose` (`Normal`, `Password`, `Number`, `Url`) | `TextInput`, `TextArea`, `CodeEditorAnvil`, `npkterm` (its input line), `npkdocview`, `npkforge` |
| `PORT-TK-17` | `src/core/bg_work.npk` | `trait:BackgroundJob` (`step(TickBudget) -> JobState`), `spawn_job(priority)`, `cancel_job`, `AsyncFile` (`open`, `read_at`, completion as an entity notification), `HelperProcess` (spawn with pipes on the reactor), `WorkPool` (`work_pool_worker` thread body started by `app_run`, `submit_work(kind, inputs) -> JobId`, `cancel_work`, completions as entity notifications; falls back to `BackgroundJob`s with no workers) | Every widget that loads or indexes; `npkforge`, `npkdocview`, `npkterm` |

---

## 4. Parallel Zero-Collision Toolkit Work-Package Breakdown (`41` WPs Across 6 Tracks)

Building atop Phase-1 (`WP-00..10`, `WP-23..29` in `NPKGUI-FONTS-RENDERING-AND-INTEGRATION-BLUEPRINT.md`), Phase-2 executes **`41` Work Packages (`WP-TK-01..41`)** across **6 parallel zero-collision worker seats (`Track A..F`)**. `Depends On` lists toolkit work packages; a WP also needs the ports it consumes from Phase 1 and from `npkrender-scene`. Text widgets need `PORT-GUI-05` and `PORT-GUI-11`; everything that draws needs `npkrender-scene`'s `PORT-RGUI-01..03` contracts, and everything that shows a window needs `PORT-RGUI-11`.

| WP ID | Track | Exclusive Writable File Path(s) | Exact Deliverable & Technical Invariants | Depends On | Gate(s) |
| :--- | :---: | :--- | :--- | :--- | :--- |
| **`WP-TK-01`** | **Phase 0** | `nitpick.toml` (extends it; after Phase-1 `WP-00`, which creates it), `src/contracts/toolkit_ids.npk`, `src/contracts/events_style.npk` | Generation-counted `EntityId`/`NodeId`/`WindowId`, normalized `PlatformEvent`, `KeyChord`, `BoxStyleQ6`, `ThemeTokens`, zero `DEF-235` banned keywords. | — | `AT-TK-01` |
| **`WP-TK-02`** | **Phase 0** | `src/host/platform_trait.npk`, `scripts/verify_seed.sh` (extends it; after Phase-1 `WP-00`) | Frozen `trait:PlatformHost` + `epoll`/`timerfd`/`eventfd` non-blocking `EventReactor` decoupled from VSync frame callbacks + Phase-0 NIKOS `SAFE` gate. | `WP-TK-01` | `AT-TK-02`, `AT-TK-03` |
| **`WP-TK-03`** | **Track A** *(Windowing Hosts)* | `src/host/wayland_wire.npk` | Pure-wire Wayland client (`wl_compositor`, `xdg_wm_base` toplevel/popup/positioner, `wl_seat` v9 `axis_value120`, `wp_fractional_scale_v1` `scale_120`, `wp_viewporter`, `wp_cursor_shape_manager_v1`, `zwp_linux_dmabuf_v1`, `xdg-decoration`, `xdg_activation_v1`, `xdg-foreign-v2`, `xdg_toplevel` `suspended` and frame-callback occlusion tracking, popups with grabs, version negotiation and global removal), and the Wayland `SurfaceTransport` (buffer creation and caching, attach/damage/commit, release tracking, DMA-BUF feedback) of section 2.1. | `WP-TK-02` | `AT-TK-04`, `AT-TK-05`, `AT-TK-31` |
| **`WP-TK-04`** | **Track A** *(Windowing Hosts)* | `src/host/wayland_ime_data.npk` | Pure-wire Wayland `zwp_text_input_v3` (6-step `done` commit + `<= 4,000`-B UTF-8 boundary-safe surrounding text) + `wl_data_device_manager` v3 & primary-selection non-blocking pipe transfer hooks. | `WP-TK-03` | `AT-TK-06`, `AT-TK-14` |
| **`WP-TK-05`** | **Track A** *(Windowing Hosts)* | `src/host/x11_wire.npk` | Pure-wire async X11 client (`XInput2` smooth scroll, `XKB` map into the shared `Keymap`, `XIM`, `_NET_WM_*` EWMH + `_NET_WM_SYNC_REQUEST` resize sync, `XDND` v5, `XFIXES` selection notifications), plus the connection, ICCCM/EWMH, scale-detection, override-redirect popup and `SurfaceTransport` duties listed in section 2.1. | `WP-TK-02`, `WP-TK-37` | `AT-TK-07`, `AT-TK-31` |
| **`WP-TK-06`** | **Track A** *(Windowing Hosts)* | `src/host/kms_evdev_host.npk`, `src/host/headless_host.npk` | Direct zero-display-server Linux KMS + `/dev/input/event*` `evdev` kiosk/console host (over `npkrender-fb`; device scope, hot-plug and session handling as in section 2.1) + deterministic `HeadlessTestHost` with virtual clock injection, a recording `SurfaceTransport`, and scripted compositor conversations for the Wayland and X11 hosts' tests. The headless host has no `timerfd` and meets `npktest-ui`'s time contract (its section 2.4): the caller sets the time, asks for the next timer deadline and fires what is due; a single-threaded task mode runs ready tasks until none can run; timers that never end (cursor blink, an indeterminate spinner) are tagged perpetual, so a settle check can ignore them; and the caller can inject any `PlatformEvent` a display host would deliver. | `WP-TK-02`, `WP-TK-37`, `WP-TK-39` | `AT-TK-08` |
| **`WP-TK-07`** | **Track B** *(Reactivity & Layout)* | `src/core/entity_arena.npk` | Generation-counted `EntityArena`, typed `ModelContext`, observer/effect subscriptions, and the `eventfd`-backed completion queue through which background jobs and helper processes (`WP-TK-40`) notify entities on the UI thread. | `WP-TK-01` | `AT-TK-09` |
| **`WP-TK-08`** | **Track B** *(Reactivity & Layout)* | `src/core/view_tree.npk` | `< 128`-byte `LayoutNode` arena, sparse `InteractivityTable`, 4-stage `DIRTY_STYLE/LAYOUT/PREPAINT/PAINT` bitset propagation, and automatic `RelayoutBoundary` short-circuiting. | `WP-TK-07` | `AT-TK-10` |
| **`WP-TK-09`** | **Track B** *(Reactivity & Layout)* | `src/layout/flexbox_q6.npk` | Deterministic zero-float `Q26.6` CSS Flexbox solver (`min-content`/`max-content`, grow/shrink remainder conservation `solve_flex_row_2_q6`, cross-axis rich-text baseline alignment, 4-slot memoization cache). | `WP-TK-08` | `AT-TK-11` |
| **`WP-TK-10`** | **Track B** *(Reactivity & Layout)* | `src/layout/grid_q6.npk` | Zero-float `Q26.6` CSS Grid solver (`fr`, `minmax`, explicit/auto placement, gap distribution) + max-2-pass `resolve_scrollbar_visible` hysteresis lock. | `WP-TK-09` | `AT-TK-12` |
| **`WP-TK-11`** | **Track B** *(Reactivity & Layout)* | `src/layout/virtual_viewport.npk` | `O(1)` uniform-row & `O(log N)` counted-B-tree variable-height virtualized scroller (section 2.3: row counts and height sums per node, estimated heights replaced on first layout, scroll anchoring) supporting `1,000,000+` items with pixel-exact smooth scroll driven through a `TimedTransform::Slot`. | `WP-TK-09` | `AT-TK-13`, `AT-TK-33` |
| **`WP-TK-12`** | **Track B** *(Reactivity & Layout)* | `tests/test_flexbox_grid_taffy.npk` | 250-case `Taffy`-derived Flexbox/Grid `Q26.6` conformance suite + scrollbar oscillation termination & `-O0 == -O2` bit-exact layout proof. | `WP-TK-10`, `WP-TK-11` | `AT-TK-11..13` |
| **`WP-TK-13`** | **Track C** *(Input, IME, Clip, A11y)* | `src/input_a11y/hit_focus_keymap.npk` | Clip- & z-index-aware `HitTestStack` built during `Prepaint`, active pointer-capture routing, directional/Tab `FocusRing`, and `timerfd`-bounded multi-key `KeyChordRouter` (`Ctrl+K Ctrl+S`, Vim/Emacs modal maps). | `WP-TK-01`, `WP-TK-08` | `AT-TK-15` |
| **`WP-TK-14`** | **Track C** *(Input, IME, Clip, A11y)* | `src/input_a11y/ime_clipboard_dnd.npk` | Unified IME preedit/candidate-rect manager + non-blocking async clipboard & DnD transfer engine (`1.5 s` timeout, isolated fd cleanup, `64 MiB` `INCR`/pipe DoS cap, MIME negotiation `text/plain;charset=utf-8`, `text/uri-list`, `image/png` via `npkimg`). | `WP-TK-02` | `AT-TK-14`, `AT-TK-16` |
| **`WP-TK-15`** | **Track C** *(Input, IME, Clip, A11y)* | `src/input_a11y/access_tree.npk` | `AccessKit`-architecture semantic `AccessTree` builder, `O(dirty)` incremental `AccessTreeUpdate` differ, keyboard-action invoker, and pure-wire Linux AT-SPI2 / JSON-inspector serializer hook. | `WP-TK-08` | `AT-TK-17`, `AT-TK-18` |
| **`WP-TK-16`** | **Track C** *(Input, IME, Clip, A11y)* | `tests/test_async_clipboard_dos.npk`, `tests/test_access_tree_diffs.npk` | Hostile clipboard hang/bomb tests (`0 ms` UI thread stall!) + full `AccessTreeUpdate` diff & action-dispatch regression tests. | `WP-TK-13..15` | `AT-TK-16..18` |
| **`WP-TK-17`** | **Track D** *(Theme & Core Widgets)* | `src/theme_anim/theme_animator.npk` | Semantic design-token engine (Anvil Dark, Anvil Light, High-Contrast WCAG AAA `>= 7:1`), runtime `0xFFFF` `COLRv1` tint sync, `Q16.16` critically-damped spring & cubic-Bézier interpolators, `TimedTransform` slot allocator. | `WP-TK-01` | `AT-TK-19` |
| **`WP-TK-18`** | **Track D** *(Theme & Core Widgets)* | `src/widgets/primitives_containers.npk` | Foundational containers: `Div`, `FlexRow`/`FlexCol`, `Grid`, `SplitPane` (`scale_120` 1px snapped divider + drag capture), `ScrollArea` (overlay/stable scrollbars, kinetic scrolling after `axis_stop`), `Card`, `Badge`, `Icon`, `Image`, `Tooltip`, `ToastStack`. | `WP-TK-09`, `WP-TK-13`, `WP-TK-17` | `AT-TK-20` |
| **`WP-TK-19`** | **Track D** *(Theme & Core Widgets)* | `src/widgets/controls_forms.npk` | Accessible interactive controls: `Button`, `IconButton`, `Toggle`, `Checkbox`, `RadioGroup`, `Slider`, `Select`, and single-line `TextInput` built on `text_edit_core` (BiDi UAX #9, IME preedit underline, undo/redo, clipboard, password purpose). | `WP-TK-14`, `WP-TK-15`, `WP-TK-18`, `WP-TK-41` | `AT-TK-20`, `AT-TK-32` |
| **`WP-TK-20`** | **Track E** *(Dock, Nav & Data Views)* | `src/widgets/nav_overlays.npk` | `MenuBar`, anchored `ContextMenu` / `Popover` (viewport-clamped `xdg_positioner` flip/slide), sub-millisecond fuzzy `CommandPalette` (`Ctrl+Shift+P`), `TabBar`, and multi-split `DockWorkspace` (drag-to-dock IDE panels). Menus, combo-box lists and tooltips that may extend past the window are native popups (`xdg_popup`, or override-redirect windows on X11), each a `RenderSurfaceId` of the one `GuiRenderer`; the command palette and toasts are in-window overlays. A built-in file chooser dialog serves when `DesktopServices` reports no portal. | `WP-TK-10`, `WP-TK-13`, `WP-TK-17` | `AT-TK-21`, `AT-TK-31` |
| **`WP-TK-21`** | **Track E** *(Dock, Nav & Data Views)* | `src/widgets/data_views.npk` | Virtualized `VirtualTree` (100k-file project explorer with expand/collapse & indent guides), `VirtualTable` (pinned headers, column resize, NIKOS proof-obligation ledger), and `PropertyInspector`. | `WP-TK-11`, `WP-TK-15`, `WP-TK-17` | `AT-TK-21` |
| **`WP-TK-22`** | **Track F** *(Anvil Code Editor)* | `src/widgets/piece_table_rope.npk` | Immutable-snapshot UTF-8 `PieceTable` / B-tree text rope, the only text buffer in the stack (`npkforge` builds on it and lists what it needs as `R-TK-1..13` in its blueprint, section 1.2). Nodes carry a `RopeSummary` (bytes, UTF-16 code units, line breaks, bidi-control count, visual rows and row-height sums), so byte, `(row, byte column)`, `(row, UTF-16 column)` and pixel offsets convert in `O(log N)`. `snapshot()` is `O(1)` and returns its nodes when dropped: a single-threaded node pool with reference counts and per-node free, not a `shared_arena` (which never reuses a live slot and would grow for the whole session). One edit entry point, `apply_edits(edits, origin, undo_group)`, is atomic, returns the new version and reports an `EditDelta { version, offset, removed_bytes, inserted_bytes, removed_newlines, inserted_newlines }` per edit to subscribers; undo and redo report deltas the same way, are grouped by the caller's `undo_group` or by typing burst, keep a `saved_version` mark, and are bounded by bytes. Implements `TextStore`. The buffer does no file I/O: the embedder appends pieces (read with `AsyncFile`, never a memory map), and UTF-8 is validated per piece with invalid bytes shown as replacement characters. A buffer holds at most `1 GiB`. | `WP-TK-01`, `WP-TK-41` | `AT-TK-22`, `AT-TK-33` |
| **`WP-TK-23`** | **Track F** *(Anvil Code Editor)* | `src/widgets/code_editor_anvil.npk` | Flagship **`npkforge` (Anvil)** code editor view: `HL4` per-token BiDi isolation + `CVE-2021-42574` Trojan-Source alert badges, BiDi visual/logical `SplitCaret`, multi-cursor rectangular editing, `UnderlineDeco::WavyDiagnostic` squiggles (`npkc`/`nikos`/`npkprove`), fold gutter, sticky scope headers, and overview minimap. Editing goes through `text_edit_core`; only visible lines are laid out and painted. The widget contains no lexer, no language-server code and no file I/O. What to draw comes from providers the embedder installs: style runs and underlines per layer for a line range, with an invalidation call (`R-TK-6`); inlay text at a byte offset that is not in the buffer and is skipped by the caret (`R-TK-7`); full-width blocks above or below a line holding a fixed height or a child widget (`R-TK-8`); gutter lanes with marks, click and hover (`R-TK-9`); fold ranges (`R-TK-10`). It exposes the visible line range and its changes, pointer dwell at an offset, the screen rectangle of an offset for anchoring popups, and scroll-to-offset with a reveal policy (`R-TK-11`); read-only mode, a large-file mode that turns off wrap and per-line providers, per-buffer tab width and indent unit (`R-TK-12`); a line longer than `64 KiB` is laid out in segments and gets no provider calls (`R-TK-13`). The Trojan-Source badge reads `summary().bidi_controls` and needs no language knowledge. | `WP-TK-11`, `WP-TK-14`, `WP-TK-22`, `WP-TK-41` | `AT-TK-22`, `AT-TK-23`, `AT-TK-32` |
| **`WP-TK-24`** | **Track F** *(Anvil Code Editor)* | `tests/test_virtual_1m_editor.npk` | Benchmarks & verifies a `1,000,000`-line, `40 MiB` `.npk` file: first screen shown `< 15 ms` after the first piece arrives, the line index complete `< 300 ms` later without one reactor iteration over `4 ms`, random jump/scroll (`< 0.2 ms`), typing latency (`< 0.6 ms` layout+paint) including Enter and Backspace at line 10 with soft wrap on, and 100% Trojan-Source visual isolation. Times are for the reference machine in `roadmap/PERF-BASELINE.md`. | `WP-TK-23` | `AT-TK-13`, `AT-TK-22`, `AT-TK-23`, `AT-TK-33` |
| **`WP-TK-25`** | **Integration** | `src/app/render_bridge.npk` | Connects `npkgui` `ViewTree` (`Layout -> Prepaint -> Paint`) + Phase-1 `paragraph_paint` (`PORT-GUI-11`) into `npkrender-scene::SceneBuilder` & `GuiRenderer` (`PORT-RGUI-03,11`), forwarding `DirtyRegion` & `scale_120`, binding scroll offsets and animations to `TimedTransform::Slot`s, and telling `paragraph_paint` which text sits on an opaque background. | `WP-TK-08`, `WP-TK-18..23` | `AT-TK-24` |
| **`WP-TK-26`** | **Integration** | `src/app/application.npk` | Top-level `Application` lifecycle: CLI/env backend override (`NPKGUI_BACKEND=auto\|vulkan\|fb`), multi-window and popup manager (one `GuiRenderer`; one `RenderSurfaceId`, `SurfaceTransport` and frame-callback state per window and popup), `EventReactor` loop with the background-job scheduler, `ServiceHooks` installation, `GuiRenderer` failover toast hook, clean `failsafe` shutdown. | `WP-TK-03..06`, `WP-TK-25`, `WP-TK-39`, `WP-TK-40` | `AT-TK-24`, `AT-TK-25`, `AT-TK-31` |
| **`WP-TK-27`** | **Integration** | `src/app/inspector_hud.npk` | Built-in toggleable `F12` Developer HUD overlay displaying live FPS/frame-time graph, active backend (`Vulkan 1.4` vs `Framebuffer SIMD`), `DirtyRegion` tile wireframe, `LayoutNode` bounds, and live `AccessTree` inspector! | `WP-TK-15`, `WP-TK-26` | `AT-TK-18`, `AT-TK-24` |
| **`WP-TK-28`** | **Integration** | `src/app/anvil_shell_demo.npk` | A widget gallery and a small multi-pane demo that exercises every stock widget: `VirtualTree` over a directory, tabbed `CodeEditorAnvil` with a fixed sample style provider, a `VirtualTable`, the `CommandPalette`, and a status bar showing the active backend. It is the toolkit's test subject, not an IDE: the workbench shell, documents, languages and proofs are `npkforge`'s, and nothing here is reused as its shell. | `WP-TK-20`, `WP-TK-21`, `WP-TK-23`, `WP-TK-26` | `AT-TK-25` |
| **`WP-TK-29`** | **Integration** | `tests/test_anvil_ide_dogfood.npk`, `scripts/run_ide_headless_suite.sh` | End-to-end 9-repository dogfood test: boots `anvil_shell_demo`, opens mixed English/Arabic/Emoji + Trojan-Source `.npk` buffers, executes `Ctrl+Shift+P` fuzzy command, triggers `npkvk_drv` `SIGSEGV` mid-typing, verifies `< 1`-frame failover to `npkrender-fb` with zero dropped keystrokes and valid `.png` golden frame! | `WP-TK-28` | `AT-TK-24..26` |
| **`WP-TK-30`** | **Polish & Proof** | `tests/test_wayland_x11_wire_fuzz.npk` | Fuzzes Wayland and X11 wire-protocol parsers with 10,000 truncated/oversized/malformed server packets -> proves 100% checked bounds safety (`0` panics/OOB under `--extra-picky=no-wildx` & NIKOS). | `WP-TK-03..05` | `AT-TK-03..07` |
| **`WP-TK-31`** | **Polish & Proof** | `tests/test_occlusion_zero_spin.npk` | Simulates occluded/minimized Wayland window (`0` `wl_surface.frame` callbacks while 500 background LSP `eventfd` events fire) -> verifies `0%` GPU render spin while background `EntityArena` state updates in `< 0.1 ms`! | `WP-TK-03`, `WP-TK-26` | `AT-TK-05` |
| **`WP-TK-32`** | **Polish & Proof** | `tests/test_relayout_boundary_perf.npk` | Modifies text inside 1 of 8 docked IDE panes -> asserts `DIRTY_LAYOUT` visits `0` sibling panes and `0` root ancestors above the pane's `ScrollArea` relayout boundary. | `WP-TK-08`, `WP-TK-28` | `AT-TK-10` |
| **`WP-TK-33`** | **Polish & Proof** | `tests/test_wcag_contrast_audit.npk` | Automated contrast verifier proving every text/foreground token pair in Anvil Dark & Anvil Light meets WCAG AA (`>= 4.5:1`) and High-Contrast meets WCAG AAA (`>= 7.0:1`). | `WP-TK-17` | `AT-TK-19` |
| **`WP-TK-34`** | **Polish & Proof** | `scripts/build_all.sh` | Turnkey 9-repository workspace build, NIKOS proof sweep, and golden-frame CI runner. It passes the 9-repository list to Phase-1's `scripts/build.sh`, which holds the only copy of the compile and link steps, and runs each repository's own `scripts/verify_seed.sh`; it adds no build logic of its own. The later wave scripts (`scripts/build_f1_stack.sh`, `scripts/run_f3_linux_ci.sh`, `scripts/run_capstone_linux_ci.sh`; their names carry no repository count, so adding a repository renames nothing) do the same with longer lists. | `WP-TK-29..33` | `AT-TK-01`, `AT-TK-26` |
| **`WP-TK-35`** | **Polish & Proof** | `roadmap/MILESTONES.md` | Complete 59-WP `npkgui` (`18` Phase-1 + `41` Phase-2) and 9-repository signoff ledger. | `WP-TK-34` | `AT-TK-01..33` |
| **`WP-TK-36`** | **Polish & Proof** | `README.md` | Master `npkgui` developer handbook, widget gallery reference, custom widget/shader authoring guide, and 12-repo future ecosystem roadmap index. | `WP-TK-35` | `AT-TK-26` |
| **`WP-TK-37`** | **Track A** *(Windowing Hosts)* | `src/host/xkb_keymap.npk`, `tools/gen_keysym_tables.py`, `src/host/xkb_keysyms_table.npk`, `src/host/compose_table.npk`, `assets/keymaps/us.xkb` | The keyboard layer both display hosts and the console host share. Parser for the XKB text keymap format a compositor sends (the `xkb_keycodes`, `xkb_types`, `xkb_compat` and `xkb_symbols` sections of a fully resolved keymap; no includes, no rules files): untrusted input, bounded in size (`1 MiB`), nesting and counts. `Keymap` with key types, groups and levels; virtual modifiers resolved through the `interpret` statements and `modifier_map`; `key_to_keysym(keycode, mods, group)`, keysym to UTF-8, and the consumed-modifier mask that shortcut matching needs (so `Ctrl+Shift+2` and `Ctrl+@` both work). Modifier state is taken from the server on Wayland and X11; for the console host the same module runs the state machine from key actions (`SetMods`, `LatchMods`, `LockMods`, `SetGroup`, `LockGroup`). Compose: the bundled `en_US.UTF-8` sequence table as a trie plus `~/.XCompose` when present. Key repeat from a `timerfd` (rate and delay from the server, or defaults). | `WP-TK-02` | `AT-TK-27` |
| **`WP-TK-38`** | **Track D** *(Theme & Core Widgets)* | `src/widgets/window_frame.npk` | Client-side window frame: title bar with title, minimize, maximize and close (only the ones `wm_capabilities` allows), drag to move (`xdg_toplevel.move`, `_NET_WM_MOVERESIZE`), invisible resize margins with the right cursors and `xdg_toplevel.resize` edges, double-click to maximize, the window menu on right click, a shadow outside `set_window_geometry`, and no shadow or rounding when maximized, tiled or fullscreen. Hidden when the compositor agrees to server-side decoration; an application can also put its own content in the title bar (`WindowFrame::Custom`). Every control is keyboard-reachable and has an `AccessRole`. | `WP-TK-03`, `WP-TK-05`, `WP-TK-18` | `AT-TK-28` |
| **`WP-TK-39`** | **Phase 0** | `src/contracts/service_hooks.npk` | The hook traits and null implementations of section 2.6 (`PORT-TK-15`), and `app_install_hooks`. | `WP-TK-01` | `AT-TK-29` |
| **`WP-TK-40`** | **Track B** *(Reactivity & Layout)* | `src/core/bg_work.npk` | `PORT-TK-17` of section 2.5: the `BackgroundJob` scheduler (priorities, cancellation, slices sized from the time left before the next frame), `AsyncFile` over `io_uring` with a probed fallback to sliced reads, `HelperProcess` (spawn with `nproc`, pipes on the reactor, bounded output buffers, kill on drop), and `WorkPool`: the exported worker body that `app_run` starts, the job and completion channels with their pointer-free records, `memfd` hand-off of bytes, per-job cancel flags, and the fallback that runs the same job kinds as `BackgroundJob`s when there are no workers. Its first step is a test that pins the language behaviour the design rests on (a thread body, both channels, a lent `Mutex`, a descriptor crossing in a record), so a compiler change shows up there first. | `WP-TK-02`, `WP-TK-07` | `AT-TK-30` |
| **`WP-TK-41`** | **Track C** *(Input, IME, Clip, A11y)* | `src/widgets/text_edit_core.npk`, `src/widgets/text_area.npk` | `PORT-TK-16`: one editing engine for every text widget. `trait:TextStore`; selections with affinity (one or many); the command set (grapheme, word, line and document movement in visual or logical order through `PORT-GUI-05`'s `move_caret`; select, delete, transpose, indent; undo grouping by typing burst); IME preedit and commit with surrounding text cut at grapheme boundaries within the protocol's 4,000 bytes; clipboard and primary selection; `content_purpose` (a password field gives the IME no surrounding text, copies nothing, and exposes no value to accessibility). `TextArea`: a multi-line plain-text editor over a gap buffer with soft wrap. | `WP-TK-14`, `WP-TK-15` | `AT-TK-32` |

---

## 5. 33 Machine-Checkable Toolkit Acceptance Gates (`AT-TK-01..33`)

How the gates run. Protocol gates run against the scripted compositor conversations of `HeadlessTestHost` everywhere, against `weston --backend=headless` and `Xvfb` in CI, and against the desktops named in a gate as a manual release check recorded in `roadmap/MILESTONES.md`. A gate that needs hardware says how it is skipped. A time is for the reference machine in `roadmap/PERF-BASELINE.md` (`-O2`), and CI on other hardware compares against its own recorded baseline with a `25%` allowance.

1. **`AT-TK-01` (9-Repo Zero-Wildx & Keyword Hygiene)**: Entire `npkgui` toolkit compiles with `npkc --extra-picky=no-wildx` and `0` `DEF-235` reserved-keyword violations.
2. **`AT-TK-02` (Zero-Libc Reactor Non-Blocking Invariant)**: `EventReactor` contains zero blocking `read`/`write`/`poll(-1)` syscalls outside `epoll_pwait` with bounded `timerfd` deadlines.
3. **`AT-TK-03` (NIKOS Formal Soundness `SAFE`)**: Core layout, physical-pixel snapping, scrollbar hysteresis, and wire-header parsers pass `SROA -> ikos-pp -> ikos-analyzer` with `0` errors and `0` warnings (`SAFE`).
4. **`AT-TK-04` (Pure-Wire Wayland Protocol Compliance)**: Opens, resizes, scales (`wp_fractional_scale_v1` + `wp_viewporter`), and positions popups (`xdg_positioner`) with `0` `libwayland-client.so` dependencies and `0` protocol errors: automatically against the scripted conversations and headless Weston (run with `WAYLAND_DEBUG`-equivalent tracing so every request is checked against the protocol XML's argument types and version limits), and manually against Mutter, KWin and Sway before a release.
5. **`AT-TK-05` (Wayland Occlusion Starvation/Spin Immunity)**: When `wl_surface.frame` is withheld (window occluded), timers/input/RPC continue at full speed while GPU/FB frame submission drops cleanly to `0 Hz`.
6. **`AT-TK-06` (`zwp_text_input_v3` 6-Step & 4000-Byte Invariant)**: CJK/emoji IME preedit + commit + surrounding-text updates never split a UTF-8 codepoint or exceed the protocol's 4,000-byte cap on `set_surrounding_text`.
7. **`AT-TK-07` (Pure-Wire X11 Protocol Compliance)**: Connects to `Xvfb` with and without an authority cookie, and supports `XInput2` smooth scroll (no jump after the pointer leaves and re-enters), `XKB` + `Compose`, `_NET_WM_SYNC_REQUEST` resize, `WM_DELETE_WINDOW` and `_NET_WM_PING`, `Xft.dpi` scale detection, `XDND` v5, and `XFIXES` with `0` `libX11`/`libxcb` dependencies and `0` X errors.
8. **`AT-TK-08` (Direct KMS + `evdev` Kiosk Execution)**: `kms_evdev_host.npk` runs `anvil_shell_demo` with zero Wayland or X11 server: in CI on the kernel's virtual KMS device (`vkms`) with `uinput` keyboard, mouse and touchscreen devices, including a device unplugged and re-plugged; the job is skipped, and says so, where `/dev/dri` or `/dev/uinput` is unavailable. A run on a real VT is a manual release check.
9. **`AT-TK-09` (Generation-Safe `EntityArena`)**: Accessing a dropped `EntityId` returns a clean stale-handle `Option.None` / typed error (`0` use-after-free or borrow-checker panics).
10. **`AT-TK-10` (Relayout-Boundary & `< 128`-B Node Efficiency)**: `sizeof(LayoutNode) <= 128` bytes; leaf paint updates run `0` layout passes, and scrolled-pane edits stop `DIRTY_LAYOUT` at the pane boundary.
11. **`AT-TK-11` (`Q26.6` Flexbox Conservation & `-O0 == -O2` Determinism)**: Whenever free space is distributed (`sum_grow > 0`, content fits), child widths/heights sum identically to available space (`0` fractional rounding drift), and match 100% of the 250-case Flexbox/Grid suite across `-O0` and `-O2`.
12. **`AT-TK-12` (2-Pass Scrollbar Hysteresis Termination)**: Content hovering at the exact viewport wrap threshold terminates layout in `<= 2` passes with `0` frame-to-frame scrollbar oscillation.
13. **`AT-TK-13` (`1,000,000`-Row Virtualized Constant-Memory Bound)**: Scrolling a `1,000,000`-row `VirtualTable` or `CodeEditorAnvil` materializes `<= 256` live `LayoutNode`s at any frame (`< 0.2 ms` scroll step), and a scroll step that brings no new row into view rebuilds `0` scene commands.
14. **`AT-TK-14` (Non-Blocking Clipboard Timeout & Isolation)**: A hung X11/Wayland clipboard owner times out cleanly at `1,500 ms` without stalling 120 Hz UI rendering, and the next paste from a healthy owner succeeds immediately.
15. **`AT-TK-15` (Clip-Aware Hit-Testing & Multi-Key Chords)**: Scrolled-out or popup-occluded buttons never receive clicks; `Ctrl+K Ctrl+S` chord sequences dispatch accurately with `timerfd` timeout reset.
16. **`AT-TK-16` (`64 MiB` `INCR`/Pipe DoS Protection)**: A hostile peer streaming `100 MiB` into clipboard/DnD aborts cleanly at `64 MiB` with `0` OOM traps.
17. **`AT-TK-17` (100% Interactive Widget `AccessRole` Coverage)**: Every interactive widget in `src/widgets/*` populates a valid `AccessRole`, physical bounds, focusable state, and keyboard `AccessAction`.
18. **`AT-TK-18` (`O(dirty)` Incremental `AccessTreeUpdate`)**: Moving focus between two buttons emits an `AccessTreeUpdate` containing only the 2 changed `AccessNode`s + root focus ID (`< 512` bytes).
19. **`AT-TK-19` (WCAG Contrast & Zero-Reshape Theme Toggle)**: Toggling Anvil Dark <-> Light <-> High-Contrast meets WCAG contrast floors and recolors the entire IDE in `< 0.5 ms` without re-shaping unchanged paragraphs.
20. **`AT-TK-20` (Core Controls BiDi & Keyboard Completeness)**: Every form control (`Button`, `Toggle`, `Slider`, `Select`, `TextInput`) operates 100% keyboard-only and mirrors layout cleanly in RTL (`dir: Rtl`) locales.
21. **`AT-TK-21` (Sub-Millisecond Fuzzy `CommandPalette` & Docking)**: Fuzzy-filtering `10,000` IDE commands completes in `< 0.4 ms`, and drag-docking panels preserves `EntityId` state across splits.
22. **`AT-TK-22` (`PieceTable` Rope UTF-8 & UAX #29 Integrity)**: `100,000` random multi-cursor inserts/deletes/undos preserve valid UTF-8 and extended grapheme cluster boundaries (`0` split surrogate/ZWJ clusters).
23. **`AT-TK-23` (`HL4` Trojan-Source & BiDi SplitCaret Editor Defense)**: Opening any `CVE-2021-42574` Trojan-Source file isolates BiDi overrides to single tokens, renders explicit warning pills, and places split visual carets accurately at RTL/LTR junctions.
24. **`AT-TK-24` (End-to-End 9-Repo Golden Workbench Parity)**: `anvil_shell_demo` renders within the `AT-RGUI-20` bounds (`PSNR >= 48 dB` on non-text primitives, `>= 38 dB` on Slug-vs-`ftgrays` text) across `GpuBackend` (`lavapipe`, forced with `ForceGpu`) and `FramebufferBackend`, and matches SHA-256 bit-for-bit across `-O0 == -O2`.
25. **`AT-TK-25` (Zero-Keystroke-Loss Live GPU Crash Failover)**: Killing `npkvk_drv` while typing a stream of characters into `CodeEditorAnvil` loses `0` characters, switches live to `npkrender-fb` on that exact frame, and updates the status-bar backend pill to `FB-SAFE`.
26. **`AT-TK-26` (120 Hz Typing Latency Budget)**: End-to-end `KeyEvent -> PieceTable edit -> Scissor-cut incremental reshape -> Flexbox relayout-boundary -> SceneIR diff -> Backend submit` completes in `< 1.5 ms` p99 at `-O2`, over 10,000 keystrokes into a 100,000-line file on the framebuffer backend at `1920 x 1080`, including newlines and deletions.
27. **`AT-TK-27` (Keymaps Without `libxkbcommon`)**: For the committed keymap texts (as compositors emit them: `us`, `us(intl)`, `de`, `fr`, `ru,us` with two groups, `jp`, `de(neo)` with level 5), every key with every modifier combination gives the keysym and UTF-8 text of the committed tables, which are generated offline with `xkbcli`; the consumed-modifier mask matches; the Compose table yields the committed results for 200 sequences including dead keys and a cancelled sequence; 10,000 truncated, oversized and mutated keymap texts are rejected without a fault and within the size and time bounds; key repeat fires at the configured delay and rate on the virtual clock and stops on key release and on focus loss.
28. **`AT-TK-28` (Window Frame)**: On a scripted compositor without `xdg-decoration` the window has a title bar; pressing it sends `xdg_toplevel.move` with the press serial; each resize margin sends `resize` with its edge and shows its cursor; a double click maximizes; the maximized and tiled states draw no shadow and no rounded corners; `set_window_geometry` excludes the shadow. With server-side decoration negotiated, no client frame is drawn. On X11 the same actions send `_NET_WM_MOVERESIZE`. Every frame control is reachable by keyboard and present in the `AccessTree`.
29. **`AT-TK-29` (No Desktop Service Required)**: With the null hooks installed, every gate in this document passes; no file under `src/core`, `src/layout`, `src/input_a11y`, `src/theme_anim`, `src/widgets` or `src/app` imports a module of `integration_f1/`, `npkbus`, or any wave bridge.
30. **`AT-TK-30` (Nothing Blocks the UI Thread)**: While a `1 GiB` file loads through a virtual file layer that delays every read by `20 ms`, and a helper process floods its pipe, no reactor iteration exceeds `4 ms`, input events are answered within one frame, and cancelling the load frees its memory; the same holds with `io_uring` disabled. The emitted IR of the toolkit contains no blocking `read`, `write`, `connect` or `waitid` on a descriptor that is not registered with the reactor, outside `bg_work.npk`'s sliced reader and worker body. The whole gate runs twice, with `max_workers = 0` and with `2` workers; with workers, `1,000` jobs submitted and half of them cancelled leave no descriptor open and no completion undelivered, and the process exits within its join deadline while jobs are still queued.
31. **`AT-TK-31` (Popups Are Surfaces)**: A context menu opened near the window's edge is an `xdg_popup` whose positioner carries the anchor rectangle, gravity and flip/slide constraints, extends past the parent's bounds, takes a grab with the triggering serial, opens a nested submenu, and is dismissed by `popup_done`, an outside click and Escape; on X11 the same menu is an override-redirect window with a pointer grab. All popups render through the one `GuiRenderer` (`AT-RGUI-29`), and closing them leaves the descriptor count unchanged.
32. **`AT-TK-32` (One Editing Engine)**: A committed script of 500 editing commands (movement in visual and logical order over mixed-direction text, selection, IME compose and commit, deletion, undo and redo) leaves identical text and selections in `TextInput`, `TextArea` and `CodeEditorAnvil`. In a password field the IME receives no surrounding text, copy and cut do nothing, and the `AccessTree` value is empty.
33. **`AT-TK-33` (Row Index Is Logarithmic)**: After `100,000` random line insertions, deletions and height changes in a `1,000,000`-line document with soft wrap on, every row-to-pixel and pixel-to-row query agrees with a plain array model, and each edit visited at most `64` tree nodes. The UTF-16 offset of every tested byte offset agrees with a direct count.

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
