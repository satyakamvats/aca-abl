#!/usr/bin/env bash
set -euo pipefail

# Build and run DRRIP, LRU, SRRIP, SHiP-PC and PACMan M/H/HM on one trace.
# Usage from MSYS2 UCRT64:
# bash /d/ACA-P09/scripts/build_and_run_matrix.sh traces/SPEC17/602.gcc_s-1850B.champsimtrace.xz [more traces ...]

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
CHAMPSIM="$ROOT/external/ChampSim"
PYWIN="${PYWIN:-$ROOT/.venv/Scripts/python.exe}"
if [[ "$#" -gt 0 ]]; then
  TRACES=("$@")
else
  TRACES=("traces/SPEC17/602.gcc_s-1850B.champsimtrace.xz")
fi
POLICIES=(baseline lru srrip ship pacman_m pacman_h pacman_hm)
STRESS_CACHE="${STRESS_CACHE:-0}"

export MSYSTEM=UCRT64
export PATH="/ucrt64/bin:/usr/bin:$PATH"
mkdir -p "$ROOT/configs/generated" "$CHAMPSIM/bin" "$ROOT/results/build_logs"

if [[ "$STRESS_CACHE" == "1" ]]; then
  BASELINE_CONFIG="$ROOT/configs/generated/1C.fullBW.baseline.stress.json"
  stress_args=()
  if [[ "${STRESS_KEEP_PREFETCH:-0}" == "1" ]]; then stress_args+=(--keep-prefetch); fi
  "$PYWIN" "$ROOT/scripts/apply_config.py" --baseline "$CHAMPSIM/dpc4/1C.fullBW.baseline.json" --policy baseline --stress "${stress_args[@]}" --out "$BASELINE_CONFIG" >/dev/null
else
  BASELINE_CONFIG="$CHAMPSIM/dpc4/1C.fullBW.baseline.json"
fi

for policy in "${POLICIES[@]}"; do
  echo "=== BUILDING $policy ==="
  if [[ "$policy" == baseline ]]; then
    config="$BASELINE_CONFIG"
  else
    if [[ "$STRESS_CACHE" == "1" ]]; then
      config="$ROOT/configs/generated/1C.fullBW.p09_${policy}.stress.json"
      stress_args=()
      if [[ "${STRESS_KEEP_PREFETCH:-0}" == "1" ]]; then stress_args+=(--keep-prefetch); fi
      "$PYWIN" "$ROOT/scripts/apply_config.py" --baseline "$CHAMPSIM/dpc4/1C.fullBW.baseline.json" --policy "$policy" --stress "${stress_args[@]}" --out "$config" >/dev/null
    else
      config="$ROOT/configs/generated/1C.fullBW.p09_${policy}.json"
      "$PYWIN" "$ROOT/scripts/apply_config.py" --baseline "$CHAMPSIM/dpc4/1C.fullBW.baseline.json" --policy "$policy" --out "$config" >/dev/null
    fi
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
  local trace="$2"
  local trace_id
  trace_id="$(basename "$trace" .champsimtrace.xz)"
  echo "=== RUNNING $policy ==="
  REPORT_OVERALL=0 bash "$ROOT/scripts/run_and_report.sh" "${policy}_${trace_id}" "$trace" "$CHAMPSIM/bin/matrix_${policy}"
}

if [[ "${PARALLEL_RUNS:-0}" == "1" ]]; then
  echo "Running policy/trace jobs in parallel; this uses more CPU and memory."
  pids=()
  for trace in "${TRACES[@]}"; do
    for policy in "${POLICIES[@]}"; do
      run_one "$policy" "$trace" &
      pids+=("$!")
    done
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
  for trace in "${TRACES[@]}"; do
    for policy in "${POLICIES[@]}"; do
      run_one "$policy" "$trace"
    done
  done
fi

labels=""
for trace in "${TRACES[@]}"; do
  trace_id="$(basename "$trace" .champsimtrace.xz)"
  for policy in "${POLICIES[@]}"; do
    [[ -n "$labels" ]] && labels+="," || true
    labels+="${policy}_${trace_id}"
  done
done
python3 "$ROOT/scripts/generate_run_report.py" --runs-dir "$ROOT/results/runs" --labels "$labels" --output "$ROOT/results/run_report.html" >/dev/null

echo "=== COMPLETE ==="
echo "Open: $ROOT/results/run_report.html"
