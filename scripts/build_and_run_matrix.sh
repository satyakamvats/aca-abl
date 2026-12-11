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
mkdir -p "$ROOT/configs/generated" "$CHAMPSIM/bin" "$ROOT/results/build_logs"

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
  build_log="$ROOT/results/build_logs/${policy}.log"
  if ! (cd "$CHAMPSIM" && make clean >"$build_log" 2>&1 && make TRIPLET_DIR=/ucrt64 -j2 >>"$build_log" 2>&1); then
    echo "BUILD FAILED: $policy"
    tail -n 80 "$build_log"
    exit 1
  fi
  cp "$CHAMPSIM/bin/1C.fullBW.baseline" "$CHAMPSIM/bin/matrix_${policy}"
done

run_one() {
  local policy="$1"
  echo "=== RUNNING $policy ==="
  REPORT_OVERALL=0 bash "$ROOT/scripts/run_and_report.sh" "${policy}_gcc" "$TRACE" "$CHAMPSIM/bin/matrix_${policy}"
}

if [[ "${PARALLEL_RUNS:-0}" == "1" ]]; then
  echo "Running policies in parallel; this uses more CPU and memory."
  pids=()
  for policy in "${POLICIES[@]}"; do
    run_one "$policy" &
    pids+=("$!")
  done
  failed=0
  for pid in "${pids[@]}"; do
    wait "$pid" || failed=1
  done
  if [[ "$failed" != "0" ]]; then
    echo "One or more simulations failed; inspect results/runs/*.log"
    exit 1
  fi
else
  for policy in "${POLICIES[@]}"; do
    run_one "$policy"
  done
fi

labels=""
for policy in "${POLICIES[@]}"; do
  [[ -n "$labels" ]] && labels+="," || true
  labels+="${policy}_gcc"
done
python3 "$ROOT/scripts/generate_run_report.py" --runs-dir "$ROOT/results/runs" --labels "$labels" --output "$ROOT/results/run_report.html" >/dev/null

echo "=== COMPLETE ==="
echo "Open: $ROOT/results/run_report.html"
