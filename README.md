# npkgui

[![CI](https://github.com/shaglama/npkgui/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/shaglama/npkgui/actions/workflows/ci.yml)

A GUI toolkit for Linux, in [Nitpick](https://github.com/alternative-intelligence-cp/nitpick), without C libraries underneath: its own text, images, compositing, Vulkan binding and desktop
services. **In development.** The libraries it stands on are being built from the bottom up, and the toolkit comes after them. This repository holds the plan for all of them, and the toolkit later on.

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
| **npkgui** | Windows, layout, widgets, input | Planned |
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

## What's here to run

`src/seed` has five small programs that pin down the riskiest arithmetic of the plan. `scripts/verify_seed.sh` builds them with `npkc`, runs them at `-O0` and `-O2`, and has NIKOS check them where it's installed.
It needs Linux on x86-64, LLVM 20.1.8 and the compiler at the commit in [`.github/ci/pins.env`](.github/ci/pins.env).

## License

Apache-2.0. See [LICENSE](LICENSE).
