#!/usr/bin/env bash
# scripts/icons.sh [--check]
# The icons of the toolkit, assets/icons/*.svg, as a pack in a Nitpick module: src/ui/icon_pack.npk. With --check nothing is written, and the module has to be as it would be made.
#
# npksvg has to be checked out next to this repository. Its compiler is built from there unless NPKSVGC names one.
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")/.."
compiler="$(python3 -B tests/compilers.py npksvgc)"
made="$(mktemp -d)"
trap 'rm -rf "$made"' EXIT
# An icon is never larger than 512 pixels: its curves are as exact as that takes
LC_ALL=C "$compiler" assets/icons/*.svg --emit-npk "$made/icon_pack.npk" --mod icon_pack --max-render-extent 512
if [[ "${1:-}" == --check ]]; then
    cmp "$made/icon_pack.npk" src/ui/icon_pack.npk || { echo "[icons] FAIL: src/ui/icon_pack.npk isn't what scripts/icons.sh makes of assets/icons" >&2; exit 1; }
    echo "[icons] src/ui/icon_pack.npk is what the drawings give"
else
    cp "$made/icon_pack.npk" src/ui/icon_pack.npk
fi
