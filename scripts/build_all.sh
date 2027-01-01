#!/usr/bin/env bash
# scripts/build_all.sh [--get] [--gates] [--jobs N] [REPOSITORY...]
#
# The whole stack in one go: all thirteen repositories, or those that are named, and then the gallery and the small example into build/.
#     --get     what is not there yet is checked out next to this repository first, at the commits in .github/ci/pins.env; what is there stays as it is
#     --gates   every gate of each repository, its scripts/ci.sh, which takes hours; without it only its seeds are built, run and proven, by scripts/verify_seed.sh
#     --jobs N  so many repositories at once, 3 without it
# Each repository knows by itself how it is built and proven. This only calls them, keeps what they say in build/all/, and ends with 1 if one of them has failed. Without NIKOS nothing is proven, and each of them says so.
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")/.."
STACK=(npkcompress npktext-bidi npkshader npkimg npktext-shape npksvg npkvulkan npkrender-fb npkrender-gpu npkrender-scene npkbus npkaudio npkgui)

get=0 gates=0 jobs=3 names=()
while (( $# > 0 )); do
    case "$1" in
        --get) get=1 ;;
        --gates) gates=1 ;;
        --jobs) [[ "${2:-}" =~ ^[1-9][0-9]?$ ]] || { echo "build_all: --jobs wants a number" >&2; exit 2; }; jobs="$2"; shift ;;
        -*) sed -n '2,8s/^# \{0,1\}//p' "${BASH_SOURCE[0]}" >&2; exit 2 ;;
        *) [[ " ${STACK[*]} " == *" $1 "* ]] || { echo "build_all: $1 is none of: ${STACK[*]}" >&2; exit 2; }; names+=("$1") ;;
    esac
    shift
done
(( ${#names[@]} > 0 )) || names=("${STACK[@]}")

# shellcheck source=../.github/ci/pins.env
source .github/ci/pins.env
commit_of() { awk -v name="$1" '$1 == name { print $2 }' <<< "$SIBLINGS"; }
fetch() { # url commit folder
    git clone -q "$1" "$3"
    git -C "$3" checkout -q --detach "$2"
    echo "[all] ${3##*/} is at ${2:0:8}"
}
missing=()
[[ -d ../nitpick ]] || missing+=(nitpick)
for name in "${STACK[@]}"; do [[ "$name" == npkgui || -d "../$name" ]] || missing+=("$name"); done
if (( ${#missing[@]} > 0 )); then
    (( get )) || { echo "build_all: ${missing[*]} should be next to this repository; --get checks them out" >&2; exit 1; }
    for name in "${missing[@]}"; do
        if [[ "$name" == nitpick ]]; then fetch "$NITPICK_REPO" "$NITPICK_COMMIT" ../nitpick; else fetch "https://github.com/shaglama/$name.git" "$(commit_of "$name")" "../$name"; fi
    done
fi

logs="$PWD/build/all"
mkdir -p "$logs"
one() { # a repository
    local at="../$1" began=$SECONDS command=(scripts/verify_seed.sh)
    [[ "$1" == npkgui ]] && at=.
    (( gates )) && command=(scripts/ci.sh)
    if (cd "$at" && bash "${command[@]}") > "$logs/$1.txt" 2>&1; then
        echo "[all] $1: $(tail -n 1 "$logs/$1.txt" | cut -c1-160) ($((SECONDS - began)) s)"
    else
        echo "[all] $1 FAILED after $((SECONDS - began)) s; the end of $logs/$1.txt:"
        tail -n 12 "$logs/$1.txt" | sed 's/^/    /'
        return 1
    fi
}
bad=0
for name in "${names[@]}"; do
    while (( $(jobs -rp | wc -l) >= jobs )); do wait -n || bad=1; done
    one "$name" &
done
while (( $(jobs -p | wc -l) > 0 )); do wait -n || bad=1; done

if [[ " ${names[*]} " == *" npkgui "* ]] && (( ! bad )); then
    for name in show_gallery counter; do
        bash scripts/build.sh -o build "examples/$name.npk" > "$logs/$name.txt" 2>&1 || { tail -n 12 "$logs/$name.txt"; exit 1; }
        echo "[all] build/$name.O2"
    done
    # Who wants the GPU puts its driver beside the programs, which look for it there
    ../npkvulkan/scripts/build_driver.sh "$PWD/build/npkvk_drv" > "$logs/driver.txt" 2>&1 && echo "[all] build/npkvk_drv" || echo "[all] no driver, so the processor draws: $(tail -n 1 "$logs/driver.txt")"
fi
(( ! bad )) || { echo "[all] FAIL" >&2; exit 1; }
echo "[all] PASS: ${#names[@]} of ${#STACK[@]} repositories"
