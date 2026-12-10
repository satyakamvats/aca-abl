#!/usr/bin/env bash
set -euo pipefail
PYTHON_BIN="${PYTHON_BIN:-python3}"
"$PYTHON_BIN" scripts/bootstrap_stats.py
"$PYTHON_BIN" scripts/storage_accounting.py
"$PYTHON_BIN" scripts/make_figures.py
"$PYTHON_BIN" scripts/build_submission.py
echo "Rebuilt derived CSVs, figures, searchable PDF and PPTX from the current repository state."
