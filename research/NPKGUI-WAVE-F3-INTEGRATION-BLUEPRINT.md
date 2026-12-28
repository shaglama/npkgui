Model: Neon
Date: 2026-12-27
Project: `NPKGUI-WAVE-F3-INTEGRATION` (Master Cross-Repository Integration Blueprint Uniting `npkaudio`, `npkvideo`, `npkterm`, and `npkdocview` Across the Complete 16-Repository Linux-Native Nitpick GUI, Multimedia & `npkforge` Workbench Stack)
Target Repositories: `shaglama/npkaudio` (`ee13f39`), `shaglama/npkvideo` (`bcd6a8d`), `shaglama/npkterm` (`35ef4e3`), `shaglama/npkdocview` (`44b2d8c`) integrated with `npkgui` (`80aed38`), `npkrender-scene` (`c3dab1e`), `npkrender-fb` (`c6fadab`), `npkrender-gpu` (`3b3d9c0`), `npkvulkan` (`8c9b515`), `npkbus` (`b0e6b5c`), `npksvg` (`2afffbb`), `npkshader` (`d73e5f1`), `npktext-shape` (`c7bd6c3`), `npktext-bidi` (`389a115`), `npkimg` (`91ed846`), and `npkcompress` (`e934f11`)
Platform Scope: **100% Linux-Focused** (Windows & macOS `Wave F2` intentionally parked per project roadmap until core Nitpick OS support targets non-Linux platforms)
Mandate: `safety > correctness > performance > all else` (`100% --extra-picky=no-wildx`, unified `epoll` `120 Hz` super-loop, hardware audio-master lip-sync, 1-click `OSC 133` -> `CodeEditorAnvil` + `npkprove` Proof-DAG IDE workbench, full-stack `SIGKILL` `npkrender-gpu -> npkrender-fb` failover, Z3/`npkprove` + NIKOS `SAFE`)

# Nitpick GUI Wave `F3` Master Cross-Repository Integration Blueprint (`16` Linux Repositories, `20` Blueprints)

## 1. Executive Mandate & Complete 16-Repository Linux Ecosystem Ledger

With the creation of **`shaglama/npkaudio`**, **`shaglama/npkvideo`**, **`shaglama/npkterm`**, and **`shaglama/npkdocview`**, the **Linux-native Nitpick GUI, Desktop, Multimedia, Terminal & Rich-Document/IDE Workbench stack** reaches **16 live repositories and 20 standalone master blueprints**. Per explicit architectural direction, **Windows (`Win32`/`D3D12`/`WASAPI`/`ConPTY`) and macOS (`Cocoa`/`Metal`/`CoreAudio`) shims (`Wave F2`) remain parked** so 100% of engineering and formal-verification rigor focuses on a rock-solid, zero-C-runtime Linux stack (`X11`, `Wayland`, `DRM/KMS`, `D-Bus/AT-SPI2/Portals`, `PipeWire/ALSA`, `Vulkan Video/V4L2`, `/dev/ptmx` `TIOCGPTPEER`, and `epoll`/`pidfd_open`).

| # | Repository (`shaglama/*`) | Skeleton Commit SHA | Blueprint Filename | WPs | Ports | Gates | Primary Linux Role |
| :---: | :--- | :---: | :--- | :---: | :---: | :---: | :--- |
| 1 | `npkcompress` | `e934f11` | `NPKCOMPRESS-MASTER-BLUEPRINT.md` | `26` | `11` | `24` | Pure-Nitpick DEFLATE/zlib, Zstd, LZ4, Brotli (`npkterm` scrollback & `npkvideo` QOI-LZ4!) |
| 2 | `npkimg` | `91ed846` | `NPKIMG-MASTER-BLUEPRINT.md` | `28` | `12` | `24` | Hardened PNG, JPEG (Loeffler IDCT), WebP, QOI (`npkterm` Kitty Gfx & `npkdocview`!) |
| 3 | `npktext-bidi` | `389a115` | `NPKTEXT-BIDI-MASTER-BLUEPRINT.md` | `18` | `9` | `19` | Unicode UAX #9 BiDi + `HL4` `CVE-2021-42574` Trojan-Source defense |
| 4 | `npktext-shape` | `c7bd6c3` | `NPKTEXT-SHAPE-MASTER-BLUEPRINT.md` | `32` | `15` | `26` | OpenType GSUB/GPOS/var shaper + `'math'`/`'ssty'`/`'flac'`/`'dtls'` shaping |
| — | *(Cross-Repo Fonts)* | — | `NPKGUI-FONTS-RENDERING-AND-INTEGRATION-BLUEPRINT.md` | `18` | `6` | `17` | Linux font discovery, fallback chains, Slug GPU curves & stem-darkened subpixel strips |
| 5 | `npkvulkan` | `8c9b515` | `NPKVULKAN-MASTER-BLUEPRINT.md` | `31` | `11` | `26` | The Vulkan binding: `D-149` `NPKDRV03` out-of-process Vulkan 1.4/1.3 + `VK_KHR_video_decode_queue` + `YCbCr` |
| 6 | `npkrender-gpu` | `3b3d9c0` | `NPKRENDER-GPU-MASTER-BLUEPRINT.md` | `26` | `11` | `20` | The GPU renderer over `npkvulkan`, twin of `npkrender-fb`: shaders, pipelines, pages, targets, the decode relay |
| 7 | `npkrender-fb` | `c6fadab` | `NPKRENDER-FB-MASTER-BLUEPRINT.md` | `26` | `11` | `22` | Zero-GPU SIMD tile rasterizer (`X11 SHM`, `Wayland wl_shm`, `DRM dumb-buffer` failover) |
| 8 | `npkrender-scene` | `c3dab1e` | `NPKRENDER-SCENE-MASTER-BLUEPRINT.md` | `35` | `12` | `33` | The scene layer over both renderers: scene graph, glyph and asset caches, `ExternalSurface`, and the live `GPU -> Framebuffer` failover |
| — | *(Cross-Repo Render)* | — | `NPKRENDER-INTEGRATION-BLUEPRINT.md` (in `npkrender-scene/research/`) | `20` | `10` | `20` | Zero-copy `DMA-BUF` / `nbridge::Shm` frame pacing & GPU-crash recovery contract |
| 9 | `npkgui` | `80aed38` | `NPKGUI-MASTER-ARCHITECTURE-AND-FUTURE-ROADMAP.md` | `41` | `17` | `33` | Retained/reactive `Anvil` toolkit, Linux X11/Wayland/DRM host, `CodeEditorAnvil` |
| 10 | `npkbus` | `b0e6b5c` | `NPKBUS-MASTER-BLUEPRINT.md` | `29` | `13` | `23` | Zero-C `epoll` D-Bus v0.43, AT-SPI2 accessibility, XDG Portals, `logind` |
| 11 | `npksvg` | `2afffbb` | `NPKSVG-MASTER-BLUEPRINT.md` | `30` | `14` | `26` | Zero-DTD SVG2 vector icon & illustration engine (`currentColor` theme slots) |
| 12 | `npkshader` | `d73e5f1` | `NPKSHADER-MASTER-BLUEPRINT.md` | `34` | `15` | `27` | AOT `NpkSL`/WGSL -> SPIR-V 1.6 + `@gui_fragment` `Q16.16` SIMD CPU failover kernels |
| — | *(Wave `F1` Integration)* | — | `NPKGUI-WAVE-F1-INTEGRATION-BLUEPRINT.md` | `18` | `9` | `18` | Unites `npkbus` + `npksvg` + `npkshader` into `npkgui` |
| 13 | **`npkaudio`** | `ee13f39` | **`NPKAUDIO-MASTER-BLUEPRINT.md`** | **`31`** | **`13`** | **`23`** | `D-149` PipeWire `Shm` + zero-C Linux ALSA `ioctl`, `Q2.30`/SIMD DSP, WAV/FLAC/Opus |
| 14 | **`npkvideo`** | `bcd6a8d` | **`NPKVIDEO-MASTER-BLUEPRINT.md`** | **`35`** | **`12`** | **`27`** | MP4/Matroska + SPS/OBU/DPB quarantine, Vulkan Video + V4L2 `EXPBUF` + SIMD `NV12` |
| 15 | **`npkterm`** | `35ef4e3` | **`NPKTERM-MASTER-BLUEPRINT.md`** | **`28`** | **`11`** | **`24`** | Linux `TIOCGPTPEER` + `pidfd_open` PTY, 14-state VT/Kitty firewall, LZ4 scrollback, `OSC 133` |
| 16 | **`npkdocview`** | `44b2d8c` | **`NPKDOCVIEW-MASTER-BLUEPRINT.md`** | **`29`** | **`13`** | **`24`** | `O(N)` CommonMark/GFM, `Q26.6` OpenType `MATH`, Sugiyama-BK Proof-DAGs, `1M`-pt `LTTB`/`M4` |
| — | *(Wave `F3` Integration)* | — | **`NPKGUI-WAVE-F3-INTEGRATION-BLUEPRINT.md`** | **`18`** | **`9`** | **`18`** | **This blueprint: unites Multimedia, Terminal & Rich-Doc/Proof Workbench on Linux!** |
| **Total** | **16 Live Linux Repos** | — | **20 Master Blueprints in Drive `RESEARCH`** | **`553`** | **`234`** | **`474`** | **`100% --extra-picky=no-wildx` + `21` Live NIKOS `SAFE` Phase-0 Seeds** |

## 2. Acyclic 16-Repository Linux Dependency DAG & Unified `epoll` Super-Loop

```
Layer 0 (Pure Zero-I/O Foundations):
  npkcompress ──┬──► npkimg ──► npksvg
                └──► npktext-shape ◄── npktext-bidi
  npkshader (AOT SPIR-V 1.6 + SIMD CPU)
                                          │
                                          ▼
Layer 1 (Linux OS Transports & Dual Renderers):
  npkbus (D-Bus / AT-SPI2 / XDG Portals / logind)
  npkvulkan (NPKDRV03 Vulkan binding + Vulkan Video) ──► npkrender-gpu (GPU renderer)
  npkrender-gpu ◄──(Live SIGKILL Failover, decided in npkrender-scene)──► npkrender-fb (Zero-GPU SIMD)
                                          │
                                          ▼
Layer 2 (Unified Scene Graph & Real-Time Media Clocks):
  npkrender-scene (Scene Graph + ExternalSurface)       npkaudio (PipeWire Shm / ALSA PCM + MasterAudioClock)
                  │                                                   │ (audible_pts_us + Container Audio)
                  ├───────────────────────┬───────────────────────────┘
                  ▼                       ▼
Layer 3 (Application Toolkit & Media Engine):
  npkgui   (Window Host, Unified epoll Loop, CodeEditorAnvil; does not depend on npkaudio)
  npkvideo (MP4/WebM -> Quarantine -> VkVideo/V4L2/SIMD -> ATSC IS-191 Lip-Sync -> ExternalSurface)
                  │ (from npkgui only)
                  ▼
Layer 4 (npkgui Widgets: Terminal & Technical Document Engines):
  npkterm    (needs npkgui, not npktext-bidi: Linux TIOCGPTPEER PTY -> VT500/Kitty Firewall -> 16B Cell Grid + LZ4 -> TerminalAnvil, OSC 133)
  npkdocview (needs npkgui, not npkvideo; video reaches it through the host hooks of PORT-DOC-13: CommonMark 0.31.2 + OpenType MATH + Sugiyama-BK Proof-DAG + 1M-Pt LTTB/M4 -> DocViewAnvil)
  (npkbus is imported only by the two application binaries, npkterm-app and npkdocview-app, not by the widget libraries)
                                          │
                                          ▼
Layer 5 (Turnkey Linux Workbenches):
  src/f3_bridge (this blueprint: joins npkaudio, npkvideo, npkterm & npkdocview to npkgui; built after npkvideo and npkdocview)
                  ├──► npkforge (CodeEditor + Terminal OSC 133 + DocView MATH + npkprove Proof-DAG + Replay!)
                  └──► Desktop Media / Terminal / Spec Viewer Apps & noom Game Audio/Cutscenes
```

### 2.1 Deterministic `8.33 ms` (`120 Hz`) Unified Linux `epoll` Budget

All non-real-time Wave `F3` descriptors multiplex onto `npkgui`'s single zero-libc Linux `epoll` loop. `npkaudio`'s real-time thread is not on that loop. Its body, `audio_rt_thread`, is exported by `PORT-AUD-12` and started by the application with `drop` from a scope that lives as long as the engine (`npkaudio` section 1.1). On the PipeWire backend it sleeps in a timed `FUTEX_WAIT` on the wake counter in the helper's shared region (`npkaudio` section 4.2; the design uses no `eventfd`). It shares single-producer/single-consumer rings and atomic words with the other threads, and no mutex with the UI thread:
1. **`0.0 – 1.0 ms` (Input & Bus Priority)**: Drain Wayland/X11/evdev input events, `npkbus` D-Bus/AT-SPI2 signals and MPRIS2 method calls, and `pidfd_open` child status notifications so interactive keystrokes reach `CodeEditorAnvil` or `npkterm`'s PTY master FD with sub-millisecond latency.
2. **`1.0 – 4.0 ms` (Time-Sliced Stream Ingestion)**:
   - `npkterm`'s `pty_drain(session, budget)` reads its PTY masters and feeds the parser until the time or byte budget the frame scheduler passes (`PORT-F3I-01`: a `<= 3.0 ms` PTY/demux slice when other panes are busy, and possibly the rest of the frame when nothing else is pending) is spent or the master would block. A read on a PTY master returns about `4 KiB` or less whatever the buffer size, so the budget is counted in time and bytes, not in reads, and a call exceeds it by at most one read and its parsing. `AT-TRM-03` gates the parser alone at `>= 500 MiB/s`, parser and grid together at `>= 100 MiB/s`, and the live PTY at `>= 10 MiB/s` of wall-clock throughput when `pty_drain` is given `4 ms` of each `16.7 ms` frame and `>= 40 MiB/s` when it is given the whole frame less `2 ms`. `npkterm` also enforces the `100 ms` `DECSET 2026` synchronized-output watchdog.
   - `npkvideo` polls decoded `VkVideo` timeline semaphores / V4L2 `VIDIOC_DQBUF` descriptors, pops `PtsReorderHeap32` against `npkaudio`'s `audio_master_clock_us()`, and binds the winning frame to `npkrender-scene::ExternalSurface`.
   - `npkdocview` incrementally re-parses only dirty edited Markdown blocks (`< 0.4 ms`) or updates active `LTTB`/`M4` streaming profiler series.
3. **`4.0 – 7.5 ms` (Layout, Damage Culling & Dual-Backend Render Submit)**: `npkgui` runs dirty-subtree layout (`TerminalAnvil` dirty-row bitmask, `DocViewAnvil` lazy block layout over the toolkit's row index, `PORT-TK-06`, in which a block not yet laid out has an estimated height and the visible blocks and two viewports around them are laid out exactly within `2 ms` per frame, `VideoViewAnvil` `ExternalSurface` transform) and `npkrender-scene` submits to `npkrender-gpu` or, on a failover, to `npkrender-fb` in the same call.

## 3. Nine Frozen Wave `F3` Cross-Repository Integration Ports (`PORT-F3I-01..09`)

`src/f3_bridge/` is built after `npkdocview`, as a separate package from the `npkgui` library: no module of the library imports it, because `npkterm` and `npkdocview` depend on `npkgui` and an import the other way would close a cycle.

| Port ID | Integration Module (`npkgui/src/f3_bridge/*`) | Producer -> Consumer Seam | Key Exported Contracts & Invariants |
| :--- | :--- | :--- | :--- |
| **`PORT-F3I-01`** | `epoll_f3_mux.npk` | `npkterm` (`ptmx`+`pidfd`), `npkvideo` (`V4L2`/`eventfd`), `npkbus` -> `npkgui` `epoll` | `F3PollToken`, `F3FrameBudget` (`<= 3.0 ms` PTY/demux slice at `120 Hz`), zero FD starvation |
| **`PORT-F3I-02`** | `av_master_clock_bridge.npk` | `npkaudio` (`PORT-AUD-09..12`) <-> `npkvideo` (`PORT-VID-03..04`, `11..12`) | `audio_master_clock_us`; the container audio-track feeder, which takes each packet from `video_next_audio_packet` (`PORT-VID-12`) and passes its `pts_us`, `discard_end_frames` and bytes to `audio_stream_push_packet` (`PORT-AUD-12`), calling `audio_stream_flush` when `seek_gen` changes; `audio_stream_clock` read once per frame and passed to `video_step_for_present` as a number (`VideoTick.audio_clock_us`, `audio_clock_valid`), so that neither library calls the other; ATSC IS-191 sync. The bridge is the code that starts, with `drop` from a scope that lives as long as the engine and the player, the thread bodies the two libraries export: `audio_rt_thread`, `audio_feeder_thread` and the task `audio_control_task` (`PORT-AUD-12`), and `video_worker_thread` (`PORT-VID-12`) |
| **`PORT-F3I-03`** | `video_surface_failover.npk` | `npkvideo` (`VkYcbcr` / `DMA-BUF` / `CpuYuv`) -> `npkrender-scene` (`ExternalSurface`) | `route_video_present_path`, and the behaviour of `npkvideo` section 1.1 when `npkvk_drv` dies. QOI-Stream and MJPEG are decoded in the host process to `CpuBgra8` frames and continue on `FramebufferBackend` on the next frame. H.264, HEVC, AV1 and VP9 are decoded inside `npkvk_drv`, so the decoder and every decoded picture die with it: the stream enters `DecodeState.Suspended` while audio continues, then resumes when the renderer is back on `GpuBackend` or reports `Unavailable`. A stream is resumed automatically once; a second fault inside the refault window sets `Blocked` |
| **`PORT-F3I-04`** | `ide_term_diag_bridge.npk` | `npkterm` (`PORT-TRM-10..11` `OSC 133`) -> `npkgui::CodeEditorAnvil` & `npkaudio` | `resolve_diag_target_line`, 1-click `file.npk:line:col` jump, build pass/fail earcons via `npkaudio` |
| **`PORT-F3I-05`** | `ide_doc_proof_inspector.npk` | `npkprove` / NIKOS + `CodeEditorAnvil` <-> `npkdocview` (`PORT-DOC-08..12`) | Live `CommonMark` + OpenType `MATH` hover cards, interactive Sugiyama-BK Proof-DAG pane & obligation jump |
| **`PORT-F3I-06`** | `doc_media_profiler_embed.npk`, `replay_doc_player.npk` | `npkaudio`, `npkvideo`, `npksvg`, `npkimg` -> `npkdocview` (`DocViewAnvil`) | `replay_doc_player.npk` implements `npkdocview`'s `DocEmbedProvider` (`PORT-DOC-13`) with `npkvideo`'s `VideoPlayer`, which gives inline `QOI+LZ4` test-failure video players without `npkdocview` importing `npkvideo`; `1M`-point `LTTB`/`M4` audio/CPU profiler charts & themed `npksvg` diagrams |
| **`PORT-F3I-07`** | `desktop_portal_mpris_bridge.npk`, `theme_sync.npk` | `npkaudio`, `npkvideo`, `npkterm`, `npkdocview` <-> `npkbus` (`PORT-BUS-08`, `PORT-BUS-10`, `mpris_inhibit.npk`) | MPRIS2 transport controls (`npkbus`'s `MprisPlayer` server, `PORT-BUS-10`, bound to the active player), XDG `Inhibit` screen-blank lock during active video, safe `OpenURI` for `OSC 8`/Markdown links |
| **`PORT-F3I-08`** | `a11y_f3_atspi_tree.npk` | `TerminalAnvil`, `DocViewAnvil`, `VideoViewAnvil` -> `npkbus` AT-SPI2 (`PORT-BUS-09`) | Unified Linux `Orca` tree (`Role.Terminal`, `Role.DocumentWeb`, `Role.Math`, `WebVTT` live-region captions) |
| **`PORT-F3I-09`** | `workbench_shell_f3.npk` | All 16 Linux repositories -> `npkforge` & `npkworkbench-demo` | Turnkey 4-pane Linux workbench (`CodeEditor` + `DocView/ProofDAG` + `Terminal` + `Media/Profiler`) surviving GPU `SIGKILL`! |

## 4. Parallel 18-Work-Package Wave `F3` Integration Matrix (`WP-F3I-01..18`) & Milestones `F3-M1..M4`

### 4.1 Four Progressive Integration Milestones (`F3-M1..M4`)

- **`F3-M1` (Synchronized Linux Multimedia Stack — `WP-F3I-01..05`)**: `npkaudio` + `npkvideo` + `npkrender-scene` + `npkbus` play 1080p/4K MP4 & WebM (H.264/HEVC/AV1 + Opus/FLAC + WebVTT BiDi captions) with zero-copy `VkSamplerYcbcrConversion` / V4L2 `EXPBUF`, ATSC IS-191 lip-sync, MPRIS2 controls, XDG idle-inhibit, and the helper-loss behaviour of `npkvideo` section 1.1: QOI-Stream and MJPEG continue on the framebuffer on the next frame; H.264, HEVC, AV1 and VP9 suspend while audio continues, then resume when the renderer is back on the GPU or report unavailable.
- **`F3-M2` (Interactive Linux Terminal & Compiler Console — `WP-F3I-06..09`)**: `npkterm` embeds inside `npkgui` & `npkforge` over the unified `epoll` loop (`TIOCGPTPEER` + `pidfd_open`), linking `OSC 133` build commands and `npkc`/`NIKOS`/`npkprove` diagnostics directly to `CodeEditorAnvil` with Kitty Graphics (`npkimg`) and `npkbus` `OpenURI` / AT-SPI2 integration.
- **`F3-M3` (Mathematical Spec, Proof-DAG & `1M`-Point Profiler Workbench — `WP-F3I-10..14`)**: `npkdocview` renders live CommonMark + OpenType `MATH` specs, interactive Sugiyama + Brandes-Köpf `npkprove`/NIKOS Proof-DAGs, inline `QOI+LZ4` UI test-replay videos, and `1,000,000`-point `LTTB`/`M4` telemetry charts inside `npkforge`.
- **`F3-M4` (Full 16-Repository Linux Chaos, Accessibility & Release Signoff — `WP-F3I-15..18`)**: Proves simultaneous 4-subsystem `SIGKILL npkvk_drv` GPU->Framebuffer survival, `SIGKILL npkpw_drv` survival (the engine continues on the wall-clock null sink and respawns the helper; direct ALSA is used only if the device is free), Linux `Orca` AT-SPI2 conformance, NIKOS `SAFE` verification, and deterministic container CI across all 16 repositories.

### 4.2 Work-Package Breakdown (`WP-F3I-01..18`)

The `Prerequisites` column lists integration WPs only: a WP also needs the WPs that provide the ports it uses (section 3) in the other repositories.

A WP writes only the files its row names (paths are in `npkgui`), plus a unit test of its own at `tests/unit/<WP ID>.npk`. Where rows share a file (`part 1`, `part 2`, ...), each part depends on the one before it, so two of them never run at the same time.

| WP ID | Milestone | Work Package Title | Exclusive Writable File(s) | Primary Deliverables | Prerequisites | Verification Gate |
| :--- | :---: | :--- | :--- | :--- | :--- | :--- |
| **`WP-F3I-01`** | `F3-M1` | 16-Repo Workspace `nitpick.toml` & Unified `epoll` Mux (`PORT-F3I-01`) | `src/f3_bridge/nitpick.toml`, `src/f3_bridge/epoll_f3_mux.npk` | Lockstep version manifest + `epoll_f3_mux.npk` `8.33 ms` (`120 Hz`) frame-slice scheduler | `WP-AUD/VID/TRM/DOC-01` | `AT-F3I-01`, `AT-F3I-02` |
| **`WP-F3I-02`** | `F3-M1` | Container Audio Feeder & `audio_master_clock_us` Lip-Sync (`PORT-F3I-02`) | `src/f3_bridge/av_master_clock_bridge.npk` | Starts with `drop` the thread bodies the two libraries export (`audio_rt_thread`, `audio_feeder_thread` and the task `audio_control_task`; `video_worker_thread`). Each frame it moves demuxed MP4/Matroska audio packets from `video_next_audio_packet` to `audio_stream_push_packet` (FLAC, Opus or PCM; `pts_us` and `discard_end_frames` passed through; `audio_stream_flush` when `seek_gen` changes; `EAudStreamQueueFull` means try again next frame), then reads `audio_stream_clock` and passes it to `video_step_for_present` for the ATSC IS-191 PTS lock. When `audio_stream_open` returns `EAudCodecUnsupported` the picture runs on `npkvideo`'s monotonic media clock and the user is told | `WP-F3I-01` | `AT-F3I-03` |
| **`WP-F3I-03`** | `F3-M1` | Zero-Copy `ExternalSurface` Binding & `route_video_present_path` (`PORT-F3I-03`) | `src/f3_bridge/video_surface_failover.npk` | Binds the player to the renderer through the producer calls of `npkrender-scene` section 3.5 (`renderer_ext_create`, `renderer_ext_set_frame` with `GpuYcbcr` or `CpuBgra8` frames, `renderer_backend_state` -> `video_on_backend`, `renderer_frame_timing` -> `VideoTick`) and drives the decode relay between frames (`video_fill_decode_batch` -> `renderer_relay_submit`, `renderer_relay_poll` -> `video_on_decode_reply`), plus the routing of `npkvideo` section 1.1 on loss of `npkvk_drv`: software streams (QOI-Stream, MJPEG) keep presenting `CpuBgra8` frames on `npkrender-fb` from the next frame; hardware streams (H.264, HEVC, AV1, VP9) show the placeholder while suspended, with audio still playing, and resume once the renderer is back on the GPU or report unavailable | `WP-F3I-02` | `AT-F3I-04`, `AT-F3I-05` |
| **`WP-F3I-04`** | `F3-M1` | `VideoViewAnvil` Controls, BiDi `WebVTT` Overlay & `npksvg` Transport Icons | `src/f3_bridge/video_view_controls.npk` | Scrubbing timeline, volume/mute ramp, `npkgui::ParagraphEngine` RTL/LTR captions & `currentColor` icons | `WP-F3I-03` | `AT-F3I-06` |
| **`WP-F3I-05`** | `F3-M1` | `npkbus` MPRIS2 Media Controls & XDG `org.freedesktop.portal.Inhibit` | `src/f3_bridge/desktop_portal_mpris_bridge.npk` (part 1) | Desktop media-key integration + screensaver/idle inhibition active strictly while video is playing | `WP-F3I-04` | `AT-F3I-07` |
| **`WP-F3I-06`** | `F3-M2` | `TerminalAnvil` `epoll` Host, X11/Wayland Clipboard & IME Bridge | `src/f3_bridge/terminal_host.npk` | Zero-copy PTY wakeup in `npkgui`, middle-click primary selection, `Ctrl+Shift+C/V` & cursor-anchored IME | `WP-F3I-01` | `AT-F3I-08` |
| **`WP-F3I-07`** | `F3-M2` | `OSC 133` Build Task Runner & `resolve_diag_target_line` IDE Jump (`PORT-F3I-04`) | `src/f3_bridge/ide_term_diag_bridge.npk` (part 1) | 1-click `npkc` / `NIKOS` / `npkprove` terminal error -> `CodeEditorAnvil` exact line/col scroll + focus | `WP-F3I-06` | `AT-F3I-09` |
| **`WP-F3I-08`** | `F3-M2` | Safe `OSC 8` -> `npkbus` `OpenURI` Portal & Build Completion Earcons | `src/f3_bridge/desktop_portal_mpris_bridge.npk` (part 2), `src/f3_bridge/ide_term_diag_bridge.npk` (part 2) | Unspoofed URL confirmation tooltip -> XDG `OpenURI` (`CVE-2025-43929` safe!) + optional `npkaudio` pass/fail chimes | `WP-F3I-05`, `WP-F3I-07` | `AT-F3I-10` |
| **`WP-F3I-09`** | `F3-M2` | Inline Terminal `npkimg` Asset & Plot Inspector (`Kitty Graphics`) | `src/f3_bridge/terminal_image_inspector.npk` | Renders `npkc` CFG thumbnails, pixel-diff failure heatmaps, and images inline inside `TerminalAnvil` | `WP-F3I-06` | `AT-F3I-11` |
| **`WP-F3I-10`** | `F3-M3` | `CodeEditorAnvil` <-> `DocViewAnvil` Live `120 Hz` Spec & `MATH` Split Preview | `src/f3_bridge/editor_doc_split_preview.npk` | Synchronized scroll & live preview of Markdown + OpenType `MATH` docstrings: each editor edit is reported to `npkdocview` as `(offset, removed_len, inserted_bytes)` and the preview follows its edit-range re-parse (`WP-DOC-05`; `< 0.4 ms` for a one-character edit, `AT-DOC-05`). No block hashing is involved | `WP-F3I-01` | `AT-F3I-12` |
| **`WP-F3I-11`** | `F3-M3` | Interactive `npkprove` / NIKOS Proof-DAG Inspector (`PORT-F3I-05`) | `src/f3_bridge/ide_doc_proof_inspector.npk` | Streams live SMT/abstract-interpretation proof obligations into Sugiyama-BK DAG with 1-click editor highlighting | `WP-F3I-07`, `WP-F3I-10` | `AT-F3I-13` |
| **`WP-F3I-12`** | `F3-M3` | `1,000,000`-Point `LTTB`/`M4` Live Audio, Frame-Time & Memory Telemetry Pane (`PORT-F3I-06`) | `src/f3_bridge/doc_media_profiler_embed.npk` | Real-time `120 Hz` `npkaudio` waveform/XRUN & `npkrender-scene` frame-budget monitor inside `DocViewAnvil` | `WP-F3I-02`, `WP-F3I-10` | `AT-F3I-14` |
| **`WP-F3I-13`** | `F3-M3` | Deterministic `QOI-Stream + LZ4` UI Replay Recorder & `DocView` Inline Player | `src/f3_bridge/replay_doc_player.npk` | Records failing `npkgui` widget sessions via `npkvideo` `qoi_lz4_recorder` and embeds interactive playback in bug reports. The player implements `npkdocview`'s `DocEmbedProvider` (`PORT-DOC-13`: `probe`, `mount`, `set_rect`, `set_visible`, `on_event`, `unmount`) with `npkvideo`'s `VideoPlayer` and paints inside the slot `npkdocview` reserves | `WP-F3I-04`, `WP-F3I-10` | `AT-F3I-15` |
| **`WP-F3I-14`** | `F3-M3` | Global Theme Synchronization (`npkbus` XDG `color-scheme` Across All 16 Repos) | `src/f3_bridge/theme_sync.npk` | 1-frame live Light/Dark/High-Contrast switch updating `CodeEditor`, `TerminalAnvil`, `DocView` `MATH`, & `npksvg` icons | `WP-F3I-05`, `WP-F3I-11` | `AT-F3I-12` |
| **`WP-F3I-15`** | `F3-M4` | Unified `npkbus` AT-SPI2 Accessibility Tree (`PORT-F3I-08`) | `src/f3_bridge/a11y_f3_atspi_tree.npk` | End-to-end `Orca` keyboard & screen-reader traversal across Editor, Terminal, Math DocView, Proof-DAG & Video captions | `WP-F3I-04`, `WP-F3I-06`, `WP-F3I-11` | `AT-F3I-16` |
| **`WP-F3I-16`** | `F3-M4` | Turnkey 4-Pane `npkworkbench-demo` & Simultaneous Dual-Daemon Chaos Test (`PORT-F3I-09`) | `src/f3_bridge/workbench_shell_f3.npk`, `tests/f3/test_dual_daemon_chaos.npk` | Kills **both** `npkvk_drv` and `npkpw_drv` during active 4-pane video+audio+terminal-build+Proof-DAG session (`0` crash!) | `WP-F3I-01..15` | `AT-F3I-05`, `AT-F3I-17` |
| **`WP-F3I-17`** | `F3-M4` | Cross-Repo NIKOS & `npkprove` Formal Contract Verification Suite | `scripts/verify_f3_nikos.sh` | `SROA -> ikos-pp -> ikos-analyzer` `SAFE` gate across `npkf3_integration_seed.npk` and all 9 `f3_bridge` ports | `WP-F3I-16` | `AT-F3I-18` |
| **`WP-F3I-18`** | `F3-M4` | Master 16-Repository Headless Linux CI Runner & Wave `F4` Handoff Guide | `scripts/run_f3_linux_ci.sh`, `roadmap/WAVE-F4-HANDOFF.md` | Single-command `run_f3_linux_ci.sh` verifying all `474` ecosystem gates in a clean Linux container | `WP-F3I-17` | `AT-F3I-18` |

## 5. Verbatim Live-Verified Phase-0 Seed (`src/seed/npkf3_integration_seed.npk`)

Compiled directly with live `npkc --extra-picky=no-wildx` (`3f8b455` and `2ab8d2c`, static zero-libc Linux ELF `-O0` exit `0` == `-O2` exit `0`) and is NIKOS-clean (`SROA -> ikos-pp -> ikos-analyzer`: **`32` checks: `24` ok, `8` unreachable, `0` errors, `0` warnings**). This covers the calls the harness makes with fixed arguments, not every input, and NIKOS does not model Nitpick traps such as `IntOverflow`; discharge `npkc --obligations` for those.

`route_video_present_path` is a pure router and is kept as written. Its third argument, `cpu_nv12_mapped`, may be true only for a stream whose frames exist in host memory. In the first release those are QOI-Stream and MJPEG, which `npkvideo` decodes in the host process and hands over as `CpuBgra8` frames; the names `cpu_nv12_mapped` and `VIDEO_PATH_FB_SIMD_NV12_BLIT` date from the first draft. For H.264, HEVC, AV1 and VP9 the caller passes `false`, because the decoder and its pictures live in `npkvk_drv`, and the plane readback (`renderer_relay_readback_planes`) serves the checksum gate only. Off the GPU backend the function then returns `VIDEO_PATH_UNAVAILABLE`, and the stream is `Suspended` or `Unavailable` as `npkvideo` section 1.1 describes.

```nitpick
// Phase-0 Executable Seed & NIKOS Formal Soundness Harness for Wave-F3 Integration (npkaudio + npkvideo + npkterm + npkdocview -> npkgui).
mod:npkf3_integration_seed;

pub fixed int64:VIDEO_PATH_VK_YCBCR_ZERO_COPY = 1i64;
pub fixed int64:VIDEO_PATH_FB_SIMD_NV12_BLIT  = 2i64;
pub fixed int64:VIDEO_PATH_UNAVAILABLE        = 0i64;

// 1. Drift-Free Hardware Audio Master Clock (`npkaudio` -> `npkvideo` PTS in microseconds).
// `audible_frames = max(0, written_frames - hardware_delay_frames)`; `pts_us = (audible_frames * 1,000,000) / sample_rate_hz`.
pub func:audio_master_clock_us = int64(int64:written_frames, int64:hw_delay_frames, int64:rate_hz) pure never fails {
    if (rate_hz < 8000i64) { pass 0i64; }
    int64:sr = is (rate_hz > 384000i64) : 384000i64 : rate_hz;
    int64:wf = is (written_frames < 0i64) : 0i64 : (is (written_frames > 34560000000i64) : 34560000000i64 : written_frames);
    int64:df = is (hw_delay_frames < 0i64) : 0i64 : (is (hw_delay_frames > wf) : wf : hw_delay_frames);
    int64:audible = wf - df;
    int64:whole_sec = audible / sr;
    int64:rem_frames = audible % sr;
    pass ((whole_sec * 1000000i64) + ((rem_frames * 1000000i64) / sr));
};

// 2. `npkterm` `OSC 133` Diagnostic Click -> `CodeEditorAnvil` / `npkdocview` Safe 0-Based Line Resolver.
pub func:resolve_diag_target_line = int64(int64:one_based_line, int64:doc_total_lines) pure never fails {
    if (doc_total_lines <= 1i64) { pass 0i64; }
    int64:max_idx = (is (doc_total_lines > 100000000i64) : 100000000i64 : doc_total_lines) - 1i64;
    if (one_based_line <= 1i64) { pass 0i64; }
    int64:zero_idx = one_based_line - 1i64;
    pass (is (zero_idx > max_idx) : max_idx : zero_idx);
};

// 3. `npkvideo` -> `npkrender-scene` `ExternalSurface` Live Failover Router (`VkSamplerYcbcrConversion` -> `npkrender-fb` SIMD `NV12`).
pub func:route_video_present_path = int64(int64:active_render_backend, bool:vk_ycbcr_ready, bool:cpu_nv12_mapped) pure never fails {
    if ((active_render_backend == 1i64) && vk_ycbcr_ready) {
        pass 1i64;
    }
    if (cpu_nv12_mapped) {
        pass 2i64;
    }
    pass 0i64;
};

pub func:nikos_proof_harness = int32() never fails {
    // 1. At 48,000 Hz, 96,960 written frames minus 960 buffered frames = 96,000 audible frames = exact 2,000,000 us (2.0 s)
    if ((raw audio_master_clock_us(96960i64, 960i64, 48000i64)) != 2000000i64) { pass 1i32; }

    // 2. Clicked `npkc` diagnostic `foo.npk:94:28` in 500-line file -> 0-based line 93; OOB line 9999 -> clamped to 499
    if ((raw resolve_diag_target_line(94i64, 500i64)) != 93i64) { pass 2i32; }
    if ((raw resolve_diag_target_line(9999i64, 500i64)) != 499i64) { pass 3i32; }

    // 3. Video routes to Vulkan YCbCr (`1`) normally, and seamlessly degrades to FB SIMD NV12 (`2`) when Vulkan fails over (`backend=2`)!
    if ((raw route_video_present_path(1i64, true, true)) != 1i64) { pass 4i32; }
    if ((raw route_video_present_path(2i64, false, true)) != 2i64) { pass 5i32; }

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

## 6. 18 Wave `F3` Cross-Repository Acceptance Gates (`AT-F3I-01..18`)

1. **`AT-F3I-01` (Acyclic 16-Repository `--extra-picky=no-wildx` Workspace Build)**: All 16 Linux repositories compile together under `npkc --extra-picky=no-wildx` with zero circular dependencies, zero in-process C `.so` links in the Nitpick host binary, and only two optional `D-149` `NPKDRV03` helpers (`npkvk_drv` and `npkpw_drv`).
2. **`AT-F3I-02` (`120 Hz` Unified `epoll` Zero-Starvation Gate)**: Simultaneous PTY flood (a child writing as fast as `npkterm` drains it inside its `<= 3.0 ms` slice), `60 fps` `1080p` `npkvideo` playback, and `1M`-point `npkdocview` panning sustain `>= 120 Hz` (`<= 8.33 ms` P99 UI frame time) with `< 1.0 ms` keyboard input-to-PTY/editor latency.
3. **`AT-F3I-03` (2-Hour Hardware Audio->Video ATSC IS-191 Lip-Sync)**: Continuous 2-hour `MP4` (`H.264 + FLAC/Opus`) and `WebM` (`AV1 + Opus`) playback holds `video_pts - audio_clock` strictly inside `[-15 ms, +45 ms]` (sound leads by at most `15 ms`, lags by at most `45 ms`) across seeks and pause/resume cycles. The MP4 fixture carries FLAC or Opus audio. An MP4 with AAC audio is silent until `npkaudio`'s deferred `WP-AUD-31` lands: `audio_stream_open` returns `EAudCodecUnsupported` and `npkvideo` paces the picture on its monotonic clock, so such a file is outside this gate. H.264 and AV1 are decoded only through a hardware decode queue, so those parts follow the skip rule of `npkvideo`'s gates (`AT-VID-12`, `AT-VID-26`): each runs on a runner whose device reports a decode queue for the codec and is skipped, with the reason printed, elsewhere.
4. **`AT-F3I-04` (Zero-Copy `VkSamplerYcbcrConversion` & V4L2 `EXPBUF` Render Path)**: On Vulkan/V4L2 Linux hosts, decoded `NV12`/`P010` frames reach the screen with **`0` CPU pixel-buffer copies**.
5. **`AT-F3I-05` (Mid-Video `SIGKILL npkvk_drv` Survival)**: Killing `npkvk_drv` mid-playback causes `0` audio glitch and `0` dropped window state, and the picture behaves as `npkvideo` section 1.1 and `AT-VID-22` say. A QOI-Stream or MJPEG stream, decoded in the host process, shows its next frame in order at the next render pass on `npkrender-fb`. An H.264, HEVC, AV1 or VP9 stream, whose decoder lived in the killed process, shows the `VideoView` placeholder (`DecodeState.Suspended`) while its audio continues without a gap; it returns to `Running` when the renderer is back on the GPU, or reports `Unavailable` when the renderer has locked itself to the framebuffer or the new device cannot decode the stream. A stream is resumed automatically once; a second fault inside the refault window sets `Blocked`. The hardware part uses a real `SIGKILL` where a decode queue exists and the scripted decoder elsewhere.
6. **`AT-F3I-06` (BiDi-Safe `WebVTT` Captions & Vector Transport Chrome)**: Mixed Arabic/Hebrew/English subtitles and `npksvg` media controls render cleanly over `VideoViewAnvil` at all HiDPI scales.
7. **`AT-F3I-07` (`npkbus` MPRIS2 & XDG Idle-Inhibit Lifecycle)**: Desktop media keys control playback via `npkbus`, and XDG idle inhibition releases immediately upon pause, stop, or tab close (`0` leaked portal tokens).
8. **`AT-F3I-08` (`TerminalAnvil` Zero-Drop PTY Multiplexing)**: Running `4` concurrent `TerminalAnvil` split panes executing `npkc` + NIKOS builds drops `0` bytes and reaps all child `pidfd`s cleanly.
9. **`AT-F3I-09` (1-Click `OSC 133` -> `CodeEditorAnvil` Diagnostic Navigation)**: Clicking any `npkc`, `NIKOS`, or `npkprove` `file.npk:line:col` diagnostic in `TerminalAnvil` opens and highlights the clamped 0-based target line in `< 2 ms`.
10. **`AT-F3I-10` (Safe Portal Link Dispatch & Accessibility Earcons)**: `OSC 8` and Markdown external links preview full target URIs and route strictly through `npkbus` `OpenURI` (`0` direct `execve`), while build completion triggers optional `npkaudio` earcons.
11. **`AT-F3I-11` (Inline Terminal `npkimg` Kitty Graphics Parity)**: `TerminalAnvil` renders inline `npkimg` PNG plots identically on `npkrender-gpu` and `npkrender-fb` while rejecting oversized and out-of-bounds Kitty Graphics payloads before any allocation. The requirement is the vulnerability class (allocation before validation, and unchecked shared-memory bounds), tested by those reproducers as in `AT-TRM-13`; the class was reported as `GHSA-mhff-mv4q-fp63` (unverified id).
12. **`AT-F3I-12` (Live `120 Hz` Markdown + OpenType `MATH` Split Preview & Global Theme Sync)**: Typing TeX math or Markdown in `CodeEditorAnvil` updates `DocViewAnvil` in `< 1` frame, and toggling Linux XDG `color-scheme` rethemes all 4 panes atomically.
13. **`AT-F3I-13` (Interactive `npkprove` / NIKOS Sugiyama-BK Proof-DAG Round-Trip)**: Clicking a `Counterexample` or `Safe` obligation node in `ProofDagInspectorAnvil` highlights the corresponding Nitpick expression in `CodeEditorAnvil` and vice versa.
14. **`AT-F3I-14` (`1M`-Point `M4` Telemetry Spike Fidelity)**: Injecting a `1`-frame `14 ms` UI stall or `1`-quantum audio XRUN appears immediately as an unaliased vertical peak in `DocViewAnvil`'s live `M4` profiler chart.
15. **`AT-F3I-15` (Deterministic `QOI+LZ4` UI Failure Replay)**: Recording a `5`-second `npkgui` widget interaction via `qoi_lz4_recorder` and playing it back inline inside `DocViewAnvil` reproduces frames pixel-for-pixel.
16. **`AT-F3I-16` (End-to-End Linux `Orca` AT-SPI2 Conformance)**: `Orca` reads `CodeEditorAnvil` lines, `TerminalAnvil` command outputs, `DocViewAnvil` spoken OpenType `MATH` formulas, and `VideoViewAnvil` captions over `npkbus`.
17. **`AT-F3I-17` (Simultaneous Dual-Daemon `SIGKILL` Chaos Gate)**: Killing both `npkvk_drv` (GPU) and `npkpw_drv` (PipeWire) concurrently while the 4-pane workbench is active fails graphics over to `npkrender-fb`, and audio recovers as `npkaudio`'s `AudioBackendRouter` does (`PORT-AUD-05`, `AT-AUD-08`). PipeWire still holds the device, so there is no live switch to ALSA: the real-time thread moves to the wall-clock null sink, the master clock keeps advancing and `EngineStatus.backend` reads `NullWallClock` within `100 ms`; the control task respawns the helper (three attempts, `250 ms`, `1 s` and `4 s` after the fault) and `backend` reads `PipeWire` again within `2 s` while the daemon is running. Direct ALSA (`linux_alsa_pcm.npk`) is tried only when all three attempts fail, and opens only if no sound server holds the device. The gate requires `0` process crash, `0` shell PTY loss, and `0` file corruption.
18. **`AT-F3I-18` (20-Blueprint / 16-Repo NIKOS `SAFE` & Headless Linux CI Gate)**: `npkf3_integration_seed.npk` (`32` checks) and all `16` repository seed/contract suites pass `ikos-analyzer` (`0` errors, `0` warnings — `SAFE`) under `run_f3_linux_ci.sh`.

## 7. Remaining Ecosystem Roadmap Status (Linux-First Alignment)

- **Completed & Blueprinted (`16` Live Linux Repositories, `20` Master Blueprints, `553` WPs, `234` Ports, `474` Gates)**:
  - **Foundation & Text/Render Core**: `npkcompress`, `npkimg`, `npktext-bidi`, `npktext-shape`, `npkvulkan`, `npkrender-gpu`, `npkrender-fb`, `npkrender-scene`, `npkgui`.
  - **Wave `F1` (Linux Desktop Services, Vector Assets & Safe Shader Toolchain)**: `npkbus`, `npksvg`, `npkshader`.
  - **Wave `F3` (Linux Multimedia, Hardened Terminal & Rich Math/Proof/Chart Workbench)**: `npkaudio`, `npkvideo`, `npkterm`, `npkdocview`.
- **Intentionally Deferred (`Wave F2` — Windows & macOS Host/GPU/Audio/PTY Backends)**: Parked cleanly until Nitpick's compiler, syscall layer, and native toolchain target Windows and macOS; zero cross-platform deadweight pollutes the 16 Linux repositories.
- **Ready Next Layer (`Wave F4` — Application & Automation Assembly on Top of the 16 Linux Repos)**:
  1. **`npkforge` Linux Desktop Assembly**: Connects the existing `nitpickd` LSP/MCP + `npkprove` + NIKOS engines directly into `npkgui` (`CodeEditorAnvil` + `npkterm::TerminalAnvil` + `npkdocview::DocViewAnvil` + `ProofDagInspectorAnvil`).
  2. **`npktest-ui`**: Deterministic headless Linux AT-SPI2 + pixel-golden + `QOI+LZ4` replay harness driving any `npkgui` application in CI.
