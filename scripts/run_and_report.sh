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

mkdir -p "$RUNS"
LOG="$RUNS/$LABEL.log"
HTML="$RUNS/$LABEL.html"
OVERALL="$ROOT/results/run_report.html"
REPORT_OVERALL="${REPORT_OVERALL:-1}"
export MSYSTEM=UCRT64
export PATH="/ucrt64/bin:/usr/bin:$PATH"
cd "$CHAMPSIM"
echo "Running $LABEL"
set +e
# ChampSim repeats this informational line once per replayed instruction when
# a finite trace is shorter than the requested window. Filter it in real time
# so large campaigns do not spend most of their time writing redundant output.
"$BINARY" --warmup-instructions "$WARMUP" --simulation-instructions "$SIM" "$TRACE" 2>&1 |
  grep -v '^\*\*\* Reached end of trace:' > "$LOG"
SIM_STATUS=${PIPESTATUS[0]}
set -e
if [[ "$SIM_STATUS" != "0" ]]; then
  exit "$SIM_STATUS"
fi
python3 "$ROOT/scripts/generate_run_report.py" --runs-dir "$RUNS" --input "$LOG" --output "$HTML" >/dev/null
if [[ "$REPORT_OVERALL" == "1" ]]; then
  python3 "$ROOT/scripts/generate_run_report.py" --runs-dir "$RUNS" --output "$OVERALL" >/dev/null
fi
echo "Raw log: $LOG"
echo "Run report: $HTML"
echo "Comparison report: $OVERALL"
