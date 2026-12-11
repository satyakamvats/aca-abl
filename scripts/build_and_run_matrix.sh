#!/usr/bin/env bash
set -euo pipefail

# Build and run DRRIP, LRU, SRRIP, SHiP-PC and PACMan M/H/HM on one trace.
# Usage from MSYS2 UCRT64:
# bash /d/ACA-P09/scripts/build_and_run_matrix.sh traces/SPEC17/602.gcc_s-1850B.champsimtrace.xz

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
CHAMPSIM="$ROOT/external/ChampSim"
PYWIN="${PYWIN:-$ROOT/.venv/Scripts/python.exe}"
TRACE="${1:-traces/SPEC17/602.gcc_s-1850B.champsimtrace.xz}"
POLICIES=(baseline lru srrip ship pacman_m pacman_h pacman_hm)

export MSYSTEM=UCRT64
export PATH="/ucrt64/bin:/usr/bin:$PATH"
mkdir -p "$ROOT/configs/generated" "$CHAMPSIM/bin"

for policy in "${POLICIES[@]}"; do
  echo "=== BUILDING $policy ==="
  if [[ "$policy" == baseline ]]; then
    config="$CHAMPSIM/dpc4/1C.fullBW.baseline.json"
  else
    config="$ROOT/configs/generated/1C.fullBW.p09_${policy}.json"
    "$PYWIN" "$ROOT/scripts/apply_config.py" --baseline "$CHAMPSIM/dpc4/1C.fullBW.baseline.json" --policy "$policy" --out "$config" >/dev/null
  fi
  (cd "$CHAMPSIM" && "$PYWIN" ./config.sh --no-compile-all-modules --module-dir "$ROOT/modules" "$config")
  "$PYWIN" "$ROOT/scripts/normalize_config_make.py" "$CHAMPSIM/_configuration.mk"
  (cd "$CHAMPSIM" && make clean >/dev/null && make TRIPLET_DIR=/ucrt64 -j2 >/dev/null)
  cp "$CHAMPSIM/bin/1C.fullBW.baseline" "$CHAMPSIM/bin/matrix_${policy}"
done

for policy in "${POLICIES[@]}"; do
  echo "=== RUNNING $policy ==="
  bash "$ROOT/scripts/run_and_report.sh" "${policy}_gcc" "$TRACE" "$CHAMPSIM/bin/matrix_${policy}"
done

echo "=== COMPLETE ==="
echo "Open: $ROOT/results/run_report.html"
