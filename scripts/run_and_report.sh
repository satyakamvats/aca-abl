#!/usr/bin/env bash
set -euo pipefail

# Example:
# bash /d/ACA-P09/scripts/run_and_report.sh p09_lru_gcc traces/SPEC17/602.gcc_s-1850B.champsimtrace.xz

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
CHAMPSIM="$ROOT/external/ChampSim"
RUNS="$ROOT/results/runs"
LABEL="${1:?Give a run label, for example p09_lru_gcc}"
TRACE="${2:?Give a trace path relative to external/ChampSim}"
BINARY="${3:-$CHAMPSIM/bin/1C.fullBW.baseline}"
WARMUP="${WARMUP_INSTRUCTIONS:-1000000}"
SIM="${SIMULATION_INSTRUCTIONS:-5000000}"

# Accept either a ChampSim-relative path such as bin/my_binary or a
# repository-relative path such as external/ChampSim/bin/my_binary.
if [[ "$BINARY" == external/ChampSim/* ]]; then
  BINARY="$ROOT/$BINARY"
fi

mkdir -p "$RUNS"
LOG="$RUNS/$LABEL.log"
HTML="$RUNS/$LABEL.html"
OVERALL="$ROOT/results/run_report.html"
REPORT_OVERALL="${REPORT_OVERALL:-1}"
VERBOSE="${VERBOSE:-0}"
export MSYSTEM=UCRT64
export PATH="/ucrt64/bin:/usr/bin:$PATH"
cd "$CHAMPSIM"
START_SECONDS=$SECONDS
echo "[START] Running $LABEL"
if [[ "$VERBOSE" == "1" ]]; then
  echo "[CONFIG] Binary: $BINARY"
  echo "[CONFIG] Trace:  $TRACE"
  echo "[CONFIG] Warm-up instructions: $WARMUP"
  echo "[CONFIG] Measured instructions: $SIM"
  echo "[CONFIG] Raw log: $LOG"
  echo "[CONFIG] HTML report: $HTML"
  echo "[RUNNING] ChampSim is executing; a heartbeat will appear every 10 seconds."
  (
    while true; do
      sleep 10
      echo "[RUNNING] Still executing... elapsed ${SECONDS}s"
    done
  ) &
  HEARTBEAT_PID=$!
fi
set +e
# ChampSim repeats this informational line once per replayed instruction when
# a finite trace is shorter than the requested window. Filter it in real time
# so large campaigns do not spend most of their time writing redundant output.
"$BINARY" --warmup-instructions "$WARMUP" --simulation-instructions "$SIM" "$TRACE" 2>&1 |
  grep --line-buffered -v '^\*\*\* Reached end of trace:' > "$LOG"
SIM_STATUS=${PIPESTATUS[0]}
set -e
if [[ "$VERBOSE" == "1" ]]; then
  kill "$HEARTBEAT_PID" 2>/dev/null || true
fi
if [[ "$SIM_STATUS" != "0" ]]; then
  echo "[FAILED] ChampSim exited with status $SIM_STATUS after $((SECONDS - START_SECONDS))s"
  exit "$SIM_STATUS"
fi
python3 "$ROOT/scripts/generate_run_report.py" --runs-dir "$RUNS" --input "$LOG" --output "$HTML" >/dev/null
if [[ "$REPORT_OVERALL" == "1" ]]; then
  python3 "$ROOT/scripts/generate_run_report.py" --runs-dir "$RUNS" --output "$OVERALL" >/dev/null
fi
echo "[DONE] Completed in $((SECONDS - START_SECONDS))s"
echo "[OUTPUT] Raw log: $LOG"
echo "[OUTPUT] Run report: $HTML"
if [[ "$REPORT_OVERALL" == "1" ]]; then
  echo "[OUTPUT] Comparison report: $OVERALL"
else
  echo "[OUTPUT] Comparison report: disabled (REPORT_OVERALL=0)"
fi
