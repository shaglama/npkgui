#!/usr/bin/env bash
# scripts/ci.sh — npkgui CI gate driver.
# Runs all Phase-0 seeds at -O0 and -O2. NIKOS is required locally; set NPKGUI_ALLOW_NO_NIKOS=1
# on hosted runners where IKOS/NIKOS is not installed.
set -euo pipefail
repo="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$repo"

allow_no_nikos="${NPKGUI_ALLOW_NO_NIKOS:-0}"
has_nikos=0
if command -v "${IKOS_PP:-ikos-pp}" >/dev/null 2>&1 && command -v "${IKOS_ANALYZER:-ikos-analyzer}" >/dev/null 2>&1; then
    has_nikos=1
fi

echo "=== [1/2] Phase-0 seeds (-O0 and -O2) ==="
if (( has_nikos )); then
    bash scripts/verify_seed.sh --require-nikos
    echo "=== [2/2] NIKOS static analysis: PASS (included in verify_seed.sh) ==="
    echo "[ci] 2/2 GATES GREEN"
elif [[ "$allow_no_nikos" == "1" ]]; then
    bash scripts/verify_seed.sh
    echo "=== [2/2] NIKOS static analysis: SKIPPED (NPKGUI_ALLOW_NO_NIKOS=1) ==="
    echo "[ci] 1/2 GATES GREEN (1 SKIPPED: NIKOS)"
else
    echo "[ci] FAIL: ikos-pp / ikos-analyzer not found (set NPKGUI_ALLOW_NO_NIKOS=1 on hosted runners)" >&2
    exit 1
fi
