#!/usr/bin/env bash
# Regenerates roadmap/EXECUTION-ORDER.md, roadmap/STACK-MANIFEST.md, the ledgers in the blueprints and the
# seed lines of every Phase-0 checklist, from the blueprints and a fresh run of every seed.
# Needs all 18 repositories checked out side by side, npkc, and NIKOS (verify_seed.sh --require-nikos).
# Edit order_template.md, not EXECUTION-ORDER.md: the second is overwritten.
set -euo pipefail
here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
root="$(cd "$here/../../.." && pwd)"
logs="$(mktemp -d)"
trap 'rm -rf "$logs"' EXIT
repos="npkcompress npkimg npktext-bidi npktext-shape npksvg npkshader npkbus npkvulkan npkrender-gpu npkrender-fb npkrender-scene npkaudio npkgui npkvideo npkterm npkdocview npktest-ui npkforge"
for r in $repos; do
    echo "[regen] verifying $r"
    if ! (cd "$root/$r" && ./scripts/verify_seed.sh --require-nikos) > "$logs/$r.log" 2>&1; then
        echo "[regen] $r: verify_seed.sh failed; nothing was regenerated" >&2
        tail -n 20 "$logs/$r.log" >&2
        exit 1
    fi
done
python3 "$here/reconcile.py" "$logs"
python3 "$here/make_order.py"
