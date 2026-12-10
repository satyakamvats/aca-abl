# Build and provenance log

This file is append-only. It must be updated with the exact commands and hashes used for the final run.

## Preparation state

- Date checked: 2026-12-09, Asia/Colombo.
- ChampSim commit: **PENDING: GitHub DNS failed; no repository was fetched.**
- DPC4 commit: **PENDING: GitHub DNS failed; no repository was fetched.**
- Compiler: `g++` was found but failed to start with an OS DLL relocation error.
- Traces: **PENDING: manifest and trace subset were not downloaded.**
- Results: **PENDING: no simulator output exists.**

## Required entries before submission

```text
git -C external/ChampSim rev-parse HEAD
git -C external/DPC4 rev-parse HEAD
sha256sum configs/trace_plan.csv
sha256sum configs/used/*.json
compiler --version
python --version
```
