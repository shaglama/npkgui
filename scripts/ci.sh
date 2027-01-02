#!/usr/bin/env bash
# scripts/ci.sh [--part K/N]
#
# Every gate of npkgui: the Phase-0 seeds, the proof gate, and one suite for each work package. What a suite checks is written at its top. --part 2/4 runs every fourth step, beginning with the second: several machines
# share the work.
#
# The other libraries have to be checked out next to this repository. NIKOS is needed too: where it is not installed, as on hosted runners, NPKGUI_ALLOW_NO_NIKOS=1 leaves the proofs out and says so; everything else runs.
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")/.."

part=1 parts=1
if (( $# > 0 )); then
    [[ $# == 2 && "$1" == --part && "$2" =~ ^([1-9])/([1-9])$ ]] && (( BASH_REMATCH[1] <= BASH_REMATCH[2] )) || {
        echo "usage: scripts/ci.sh [--part K/N]" >&2
        exit 2
    }
    part="${BASH_REMATCH[1]}" parts="${BASH_REMATCH[2]}"
fi

for sibling in alternative-intelligence-cp/nitpick shaglama/npk{compress,img,text-bidi,text-shape,svg,vulkan,render-fb,render-gpu,shader,render-scene,bus,audio}; do
    [[ -d "../${sibling#*/}" ]] || {
        echo "[ci] FAIL: ../${sibling#*/} is missing: git clone https://github.com/$sibling next to this repository" >&2
        exit 1
    }
done

has_nikos=0
if command -v "${IKOS_PP:-ikos-pp}" >/dev/null 2>&1 && command -v "${IKOS_ANALYZER:-ikos-analyzer}" >/dev/null 2>&1; then
    has_nikos=1
elif [[ "${NPKGUI_ALLOW_NO_NIKOS:-0}" != "1" ]]; then
    echo "[ci] FAIL: ikos-pp / ikos-analyzer not found (set NPKGUI_ALLOW_NO_NIKOS=1 to do without the proofs)" >&2
    exit 1
fi

count=0 ran=0
step() { # label, command...
    count=$((count + 1))
    (( (count - 1) % parts == part - 1 )) || return 0
    echo "=== [$count] $1 ==="
    shift
    "$@"
    ran=$((ran + 1))
}

if (( has_nikos )); then
    step "Phase-0 seeds (AT-GUI-01, 03)" bash scripts/verify_seed.sh --require-nikos
    step "the proof gate finds planted faults" python3 -B tests/nikos_gate.py
else
    step "Phase-0 seeds, without NIKOS (AT-GUI-01)" bash scripts/verify_seed.sh
fi
step "WP-TK-13, 15, 18..21, 38 the gallery is used (AT-TK-15, 17, 20, 21, 28)" python3 -B tests/tk19_use.py
step "WP-TK-03, 04, 14, 16, 31 windows of Wayland (AT-TK-04..06, 14, 16, 31)" python3 -B tests/tk03_wayland.py
step "WP-TK-03, 04, 14 compositors that others have written, where there are some (AT-TK-04, 06, 14, 28, 31)" python3 -B tests/tk03_compositors.py
step "WP-TK-05, 14, 16 windows of X (AT-TK-07, 14, 16)" python3 -B tests/tk05_x11.py
step "WP-TK-06 devices of the console (AT-TK-08)" python3 -B tests/tk06_console.py
step "WP-TK-06 the console of a real kernel, where there is one to be had (AT-TK-08)" python3 -B tests/vm_console.py
step "WP-F1I-09..11 the gallery on a desktop (AT-F1I-12..15)" python3 -B tests/f1_desktop.py
step "WP-F1I-12, 13 the console by logind (AT-F1I-16)" python3 -B tests/f1_seat.py
step "WP-F1I-13 the same with the real systemd, where there is one to be had (AT-F1I-16)" python3 -B tests/vm_logind.py
step "WP-F1I-04, 05 what shaders draw, and a GPU that goes (AT-F1I-06, 07)" python3 -B tests/f1_shaders.py
step "WP-F1I-06..08 drawings and icons (AT-F1I-08..11)" python3 -B tests/f1_vectors.py
step "WP-F1I-14 everything goes wrong at once, and what a key costs (AT-F1I-17, 18)" python3 -B tests/f1_chaos.py
step "WP-F1I-04 the shaders are what npkshader makes of their sources (AT-F1I-03)" bash scripts/shaders.sh --check
step "WP-F1I-07 the icons are what npksvg makes of theirs (AT-F1I-03)" bash scripts/icons.sh --check
step "WP-TK-30 what window systems say isn't trusted (AT-TK-03..07)" python3 -B tests/tk30_packets.py
step "WP-TK-25, 26, 29 a program in windows, and a GPU that goes (AT-TK-05, 24, 25)" python3 -B tests/tk26_windows.py
step "WP-TK-26 a program that draws by itself, and is asked before it goes (AT-TK-34)" python3 -B tests/tk26_drawer.py
step "WP-TK-29 an hour of somebody's work (AT-TK-24, 25, 26)" python3 -B tests/tk29_dogfood.py
step "WP-TK-15, 16 what a screen reader hears (AT-TK-17, 18)" python3 -B tests/tk15_access.py
step "WP-TK-27, 39, 40 what a desktop has beside windows, and the inspector (AT-TK-18, 24, 29)" python3 -B tests/tk39_desk.py
step "WP-TK-39 texts in other languages (AT-TK-29)" python3 -B tests/tk39_words.py
step "WP-TK-40 files and programs without waiting (AT-TK-30)" python3 -B tests/tk40_background.py
step "WP-TK-20, 39, 40 a dialog for files (AT-TK-29, 30)" python3 -B tests/tk40_chooser.py
step "WP-TK-14, 40 pictures (AT-TK-14)" python3 -B tests/tk14_pictures.py
step "WP-TK-08..10, 12 boxes next to two browsers (AT-TK-10..12)" python3 -B tests/tk09_boxes.py
step "WP-TK-23, 24 the code editor next to a model, and a million rows (AT-TK-13, 22, 23, 32, 33)" python3 -B tests/tk23_editor.py
step "WP-TK-22 a text of any size (AT-TK-22)" python3 -B tests/tk22_rope.py
step "WP-TK-41 typing next to a model (AT-TK-32)" python3 -B tests/tk41_typing.py
step "WP-TK-37 keymaps and compose keys next to libxkbcommon (AT-TK-27)" python3 -B tests/tk37_keymap.py
step "WP-TK-17, 33 colours and motion (AT-TK-19)" python3 -B tests/tk17_theme.py
step "WP-TK-11 rows (AT-TK-13)" python3 -B tests/tk11_rows.py
step "WP-TK-32 one pane of eight (AT-TK-10)" python3 -B tests/tk32_panes.py
step "WP-29 pictures of text (AT-GUI-05, 19, 26)" python3 -B tests/wp29_paint.py
step "WP-09 lines next to a model with HarfBuzz (AT-GUI-08, 09, 23)" python3 -B tests/wp09_lines.py
step "WP-26 how lines stand in their box (AT-GUI-08, 23)" python3 -B tests/wp26_style.py
step "WP-10 carets, hits and movement (AT-GUI-09, 23)" python3 -B tests/wp10_carets.py
step "WP-27 the short way is the same (AT-GUI-24)" python3 -B tests/wp27_fast.py
step "WP-07 where text can be cut (AT-GUI-06, 07, 25)" python3 -B tests/wp07_segments.py
step "WP-03 which font a text gets (AT-GUI-04, 05, 22)" python3 -B tests/wp03_fonts.py
step "WP-24 what fonts say of themselves (AT-GUI-21)" python3 -B tests/wp24_facts.py
step "WP-24 finding the system's fonts (AT-GUI-21)" python3 -B tests/wp24_index.py
step "WP-23 proofs, and no floating point (AT-GUI-20)" python3 -B tests/wp20_proofs.py
step "the program of the README" python3 -B tests/wp28_readme.py
step "the blueprint and the code agree (AT-GUI-02)" python3 -B tests/check_npkgui_plan.py

echo "[ci] $ran of $count steps passed (part $part/$parts)$( (( has_nikos )) || echo ', without the proofs')"
