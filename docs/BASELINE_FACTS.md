# Baseline facts to verify from the pinned DPC4 fork

This file deliberately distinguishes documentation evidence from facts observed in the actual checkout. The official ChampSim documentation describes a class-based module system under `champsim::modules::replacement`, but the project requirement is to verify the pinned DPC4 files rather than assume that documentation applies unchanged.

| Fact | Required evidence | Current state |
|---|---|---|
| ChampSim commit | `git -C external/ChampSim rev-parse HEAD` | PENDING: repository unavailable in the preparation environment. |
| DPC4 commit | `git -C external/DPC4 rev-parse HEAD` | PENDING. |
| FullBW JSON path | actual file path and SHA-256 | PENDING. |
| LimitBW JSON path | actual file path and SHA-256 | PENDING. |
| LLC capacity / ways / latency | fields from the actual JSON | PENDING; do not copy a secondary source. |
| Baseline LLC replacement | `replacement` field in the actual LLC object | PENDING; DRRIP is only an unconfirmed hypothesis from the task prompt. |
| L1D prefetcher | actual L1D object | PENDING; prompt says Berti, to verify. |
| L2 prefetcher | actual L2 object | PENDING; prompt says Pythia, to verify. |
| Module system | actual headers and build output | PENDING; the modules here target the documented class-based interface. |
| Prefetch provenance | `access_type`, request propagation and fill path | PENDING; verify with a counter-based test. |
| Writeback behavior | observed `WRITE` path at LLC | PENDING; writebacks are excluded from demand-hit and prefetch-fill counters. |

## Verification procedure

Run `python scripts/verify_baseline.py --champsim external/ChampSim --dpc4 external/DPC4`, inspect its JSON report, then manually confirm the selected lines in the source/config files. Copy the actual config files to `configs/used/` only after the trace list is fixed and before any result is inspected.
