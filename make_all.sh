#!/usr/bin/env bash
set -euo pipefail
PYTHON_BIN="${PYTHON_BIN:-python3}"
CHAMPSIM="${CHAMPSIM:-external/ChampSim}"
DPC4="${DPC4:-external/DPC4}"
if [[ ! -d "$CHAMPSIM" || ! -d "$DPC4" ]]; then echo "Missing external/ChampSim or external/DPC4; clone and pin them first." >&2; exit 2; fi
"$PYTHON_BIN" scripts/verify_baseline.py --champsim "$CHAMPSIM" --dpc4 "$DPC4"
if [[ ! -f configs/trace_plan.csv ]]; then "$PYTHON_BIN" scripts/select_traces.py --manifest "$DPC4/manifest.txt" --out configs/trace_plan.csv; fi
echo "Build/run orchestration is fork-specific. Inspect docs/BASELINE_FACTS.md, copy verified configs, then launch the DPC4 build and append raw outputs under raw_results/."
echo "This script does not download all traces or invent a command for an unverified fork."
