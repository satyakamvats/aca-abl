#!/usr/bin/env bash
set -euo pipefail

# Full P09 campaign: 32 fixed traces x 7 policies x 2 bandwidth modes.
# Run from MSYS2 UCRT64 with: bash scripts/run_full_campaign.sh

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
CHAMPSIM="$ROOT/external/ChampSim"
PYWIN="${PYWIN:-$ROOT/.venv/Scripts/python.exe}"
PLAN="${PLAN:-$ROOT/configs/trace_plan.csv}"
CONFIGS_CSV="${CONFIGS:-1C.fullBW,1C.limitBW}"
WORKERS="${PARALLEL_JOBS:-4}"
RESUME="${RESUME_RUNS:-1}"
WARMUP="${WARMUP_INSTRUCTIONS:-1000000}"
SIM="${SIMULATION_INSTRUCTIONS:-5000000}"
TRIPLET_DIR="${TRIPLET_DIR:-/ucrt64}"
TRACE_BASE="${TRACE_BASE:-https://pub-c31f67d79d1b4cd28ff320612b1a9f84.r2.dev}"
TRACE_WORKERS="${TRACE_WORKERS:-2}"
PREFETCH_MODE="${PREFETCH_MODE:-no}"
SKIP_BUILD="${SKIP_BUILD:-0}"
POLICIES=(baseline lru srrip ship pacman_m pacman_h pacman_hm)

if [[ ! -x "$PYWIN" ]]; then
  echo "Python environment not found: $PYWIN" >&2
  exit 1
fi
if [[ ! -f "$PLAN" ]]; then
  echo "Trace plan not found: $PLAN" >&2
  exit 1
fi
if [[ "$WORKERS" -lt 1 ]]; then
  echo "PARALLEL_JOBS must be at least 1" >&2
  exit 1
fi

export MSYSTEM=UCRT64
export PATH="/ucrt64/bin:/usr/bin:$PATH"
mkdir -p "$ROOT/configs/generated" "$ROOT/results/build_logs" "$ROOT/results/runs"

echo "=== VERIFYING SELECTED TRACES ==="
"$PYWIN" "$ROOT/scripts/download_selected_traces.py" \
  --manifest "$ROOT/external/DPC4/manifest.txt" \
  --plan "$PLAN" \
  --root "$CHAMPSIM/traces" \
  --base "$TRACE_BASE" \
  --workers "$TRACE_WORKERS"

IFS=',' read -r -a CONFIGS <<< "$CONFIGS_CSV"

safe_label() {
  printf '%s' "$1" | tr -c 'A-Za-z0-9_.-' '_'
}

build_one() {
  local config_name="$1"
  local policy="$2"
  local baseline="$CHAMPSIM/dpc4/${config_name}.baseline.json"
  local generated="$ROOT/configs/generated/${config_name}.p09_${policy}.json"
  local build_log="$ROOT/results/build_logs/${config_name}.${policy}.log"
  local binary="$CHAMPSIM/bin/p09_${config_name}_${policy}"
  echo "=== BUILDING $config_name / $policy ==="
  config_args=(--baseline "$baseline" --policy "$policy" --out "$generated")
  if [[ "$PREFETCH_MODE" == "no" ]]; then config_args+=(--disable-prefetch); fi
  "$PYWIN" "$ROOT/scripts/apply_config.py" "${config_args[@]}" >/dev/null
  (cd "$CHAMPSIM" && "$PYWIN" ./config.sh --no-compile-all-modules --module-dir "$ROOT/modules" "$generated")
  "$PYWIN" "$ROOT/scripts/normalize_config_make.py" "$CHAMPSIM/_configuration.mk"
  if ! (cd "$CHAMPSIM" && make clean >"$build_log" 2>&1 && make TRIPLET_DIR="$TRIPLET_DIR" -j2 >>"$build_log" 2>&1); then
    echo "BUILD FAILED: $config_name / $policy" >&2
    tail -n 80 "$build_log" >&2
    exit 1
  fi
  cp "$CHAMPSIM/bin/${config_name}.baseline" "$binary"
}

if [[ "$SKIP_BUILD" == "1" ]]; then
  echo "=== SKIPPING BUILD: using existing p09 binaries ==="
  for config in "${CONFIGS[@]}"; do
    [[ -n "$config" ]] || continue
    for policy in "${POLICIES[@]}"; do
      [[ -x "$CHAMPSIM/bin/p09_${config}_${policy}" ]] || { echo "Missing binary: $config/$policy" >&2; exit 1; }
    done
  done
else
  for config in "${CONFIGS[@]}"; do
    [[ -n "$config" ]] || continue
    for policy in "${POLICIES[@]}"; do
      build_one "$config" "$policy"
    done
  done
fi

JOBS=()
while IFS=',' read -r trace_id trace_path suite subsuite split order manifest_sha; do
  [[ "$trace_id" == "trace_id" || -z "$trace_id" ]] && continue
  for config in "${CONFIGS[@]}"; do
    [[ -n "$config" ]] || continue
    for policy in "${POLICIES[@]}"; do
      label="$(safe_label "${config}_${policy}_${suite}_${trace_id}")"
      JOBS+=("${config}|${policy}|${suite}|${split}|${trace_id}|${trace_path}|${label}")
    done
  done
done < "$PLAN"

run_one() {
  local config="$1" policy="$2" suite="$3" split="$4" trace_id="$5" trace_path="$6" label="$7"
  local log="$ROOT/results/runs/${label}.log"
  local binary="$CHAMPSIM/bin/p09_${config}_${policy}"
  if [[ "$RESUME" == "1" && -s "$log" ]] && grep -q "ChampSim completed all CPUs" "$log"; then
    echo "SKIP $label (completed log exists)"
    return 0
  fi
  echo "RUN $label"
  REPORT_OVERALL=0 WARMUP_INSTRUCTIONS="$WARMUP" SIMULATION_INSTRUCTIONS="$SIM" \
    bash "$ROOT/scripts/run_and_report.sh" "$label" "traces/$trace_path" "$binary" >/dev/null
}

echo "=== RUNNING ${#JOBS[@]} JOBS with $WORKERS workers ==="
batch=()
for job in "${JOBS[@]}"; do
  batch+=("$job")
  if [[ "${#batch[@]}" -ge "$WORKERS" ]]; then
    pids=()
    for item in "${batch[@]}"; do
      IFS='|' read -r config policy suite split trace_id trace_path label <<< "$item"
      run_one "$config" "$policy" "$suite" "$split" "$trace_id" "$trace_path" "$label" &
      pids+=("$!")
    done
    failed=0
    for pid in "${pids[@]}"; do wait "$pid" || failed=1; done
    [[ "$failed" == "0" ]] || { echo "A run batch failed" >&2; exit 1; }
    batch=()
  fi
done
if [[ "${#batch[@]}" -gt 0 ]]; then
  pids=()
  for item in "${batch[@]}"; do
    IFS='|' read -r config policy suite split trace_id trace_path label <<< "$item"
    run_one "$config" "$policy" "$suite" "$split" "$trace_id" "$trace_path" "$label" &
    pids+=("$!")
  done
  failed=0
  for pid in "${pids[@]}"; do wait "$pid" || failed=1; done
  [[ "$failed" == "0" ]] || { echo "A run batch failed" >&2; exit 1; }
fi

"$PYWIN" "$ROOT/scripts/collect_campaign_metrics.py" \
  --plan "$PLAN" --configs "$CONFIGS_CSV" --runs-dir "$ROOT/results/runs" --out "$ROOT/results/metrics.csv"
"$PYWIN" "$ROOT/scripts/bootstrap_stats.py" --metrics "$ROOT/results/metrics.csv" --out "$ROOT/results/summary.csv"
"$PYWIN" "$ROOT/scripts/generate_campaign_report.py" \
  --metrics "$ROOT/results/metrics.csv" --summary "$ROOT/results/summary.csv" --output "$ROOT/results/run_report.html"
echo "=== COMPLETE: ${#JOBS[@]} jobs ==="
echo "Open: $ROOT/results/run_report.html"
