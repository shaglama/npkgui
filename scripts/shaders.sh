#!/usr/bin/env bash
# scripts/shaders.sh [--check]
# What the toolkit draws with shaders, from npkshader's library of them, as Nitpick modules in src/ui/shaders: SPIR-V for the GPU, the same for the processor, and the structs for both. With --check nothing is written, and every file has to be there
# as it would be made.
#
# npkshader has to be checked out next to this repository. Its compiler is built from there unless NPKSHADERC names one.
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")/.."
compiler="$(python3 -B tests/compilers.py npkshaderc)"
mkdir -p src/ui/shaders
cd src/ui/shaders
"$compiler" --target=npk-spv,npk-refl,npk-cpu-simd --layout=scalar --vulkan-version=1.3 --deny=cpu-range --rt-import=../../../../npkshader/src/rt/q16_rt.npk -o . "$@" ../../../../npkshader/src/api_cli/stdlib_ui/*.npksl
if [[ "${1:-}" == --check ]]; then
    [[ $(ls | wc -l) == $(($(ls ../../../../npkshader/src/api_cli/stdlib_ui/*.npksl | wc -l) * 3)) ]] || { echo "[shaders] FAIL: src/ui/shaders has files of shaders that are gone" >&2; exit 1; }
    echo "[shaders] src/ui/shaders is what the shaders give"
fi
