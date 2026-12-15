# P09: Prefetch-aware LLC replacement with modern L1D and L2 prefetchers

This repository is the implementation scaffold and submission pack for S5CSPE04 ABL2, project P09, for Satyakam Vats (1SI24CS157). It targets the CMU-SAFARI DPC4 ChampSim fork with Berti at L1D, Pythia at L2, and a controlled comparison of LLC replacement policies.

The checkout contains the Windows/MSYS2 UCRT64 implementation, the pinned ChampSim and DPC4 repositories, the deterministic 32-trace selection plan, and the campaign scripts. Results are claimable only after the expected 448 logs pass the collection and pairing checks.

## Quick start after resources are available

```bash
git clone https://github.com/CMU-SAFARI/ChampSim.git external/ChampSim
git clone https://github.com/CMU-SAFARI/DPC4.git external/DPC4
git -C external/ChampSim rev-parse HEAD
git -C external/DPC4 rev-parse HEAD
python scripts/select_traces.py --manifest external/DPC4/manifest.txt --out configs/trace_plan.csv
python scripts/download_selected_traces.py --manifest external/DPC4/manifest.txt --plan configs/trace_plan.csv --root external/ChampSim/traces --workers 4
python scripts/verify_baseline.py --champsim external/ChampSim --dpc4 external/DPC4
python scripts/apply_config.py --baseline external/ChampSim/config/1C.fullBW.json --policy srrip --out configs/generated/1C.fullBW.srrip.json
./make_all.sh
./reproduce.sh
```

The exact baseline configuration filenames and replacement policy are not assumed here; `verify_baseline.py` stops with a diagnostic if they cannot be found. Use the actual filenames from the pinned fork and copy them into `configs/used/` before running experiments.

## Reproduction contract

`reproduce.sh` only parses existing raw outputs and regenerates CSVs, storage accounting, figures, the PDF and the PPTX. `make_all.sh` is the opt-in full build/run driver and refuses to download traces or run a campaign until the user explicitly supplies the external paths and confirms free disk. No script selects traces based on results.

## Windows run and automatic HTML report

Open **MSYS2 UCRT64** and type only the commands, not the terminal prompt:

```bash
cd /d/ACA-P09
export MSYSTEM=UCRT64
export PATH=/ucrt64/bin:/usr/bin
bash scripts/run_and_report.sh p09_lru_gcc traces/SPEC17/602.gcc_s-1850B.champsimtrace.xz
```

The runner saves the raw log under `results/runs/`, creates a per-run HTML report there, and refreshes `results/run_report.html` with an IPC comparison chart for every completed log. Use a different label for each policy or trace, such as `baseline_gcc`, `p09_srrip_gcc`, or `p09_ship_gcc`. The default window is 1,000,000 warm-up instructions and 5,000,000 simulation instructions; override it with `WARMUP_INSTRUCTIONS` and `SIMULATION_INSTRUCTIONS` if the assignment run rule changes.

To build and run the complete P09 matrix after the manifest and selected traces are available, use one command:

```bash
bash scripts/run_full_campaign.sh
```

This builds DRRIP, LRU, SRRIP, SHiP-PC and PACMan-M/H/HM for both `1C.fullBW` and `1C.limitBW`, then runs all seven policies on all 32 selected traces. The default is four parallel jobs, one million warm-up instructions and five million measured instructions. Set `PARALLEL_JOBS=2` if memory pressure appears. Completed logs are resumed automatically; set `RESUME_RUNS=0` to force reruns. Compiler output is saved under `results/build_logs/`.

The campaign writes `results/metrics.csv`, `results/summary.csv` and a filterable `results/run_report.html`. The metrics collector requires every expected row to be complete before the campaign is considered claimable.

## Architecture and experiment diagrams

The following diagrams are included for the report, viva and project demonstration:

- [Architecture flow](docs/architecture-flow.md) — trace, CPU, cache hierarchy, replacement policy and memory.
- [Experiment workflow](docs/experiment-workflow.md) — trace selection through the 448-run campaign and validation.
- [Results pipeline](docs/results-pipeline.md) — raw logs through CSV validation, charts and report tables.

GitHub renders the Mermaid diagrams directly. Open any link above and switch to the rendered view to explain the project visually.

If a trace has no post-warmup L1D misses, use `STRESS_CACHE=1` for a controlled diagnostic comparison. This applies the same tiny L1D (1×1), L2 (8×4), and multi-way LLC (64×4) geometry to every policy, and disables L1D/L2 prefetching so demand replacement behavior reaches the LLC. The LLC has multiple ways intentionally, so policies have a real victim choice.

For a deterministic replacement-only demonstration, create the labeled conflict trace and run it with `STRESS_CACHE=1`. It is a controlled workload, not a SPEC result:

```bash
python scripts/make_conflict_trace.py external/ChampSim/traces/p09_conflict.champsimtrace --instructions 1200000
export WARMUP_INSTRUCTIONS=100000
export SIMULATION_INSTRUCTIONS=1000000
export STRESS_CACHE=1
bash scripts/build_and_run_matrix.sh traces/p09_conflict.champsimtrace
```

## Deliverables

- `S5CSPE04_ABL2_1SI24CS157_Satyakam_Vats.pdf` is generated as a searchable combined submission pack.
- `S5CSPE04_ABL2_1SI24CS157_Satyakam_Vats.pptx` is generated with nine slides and speaker notes.
- `docs/NOTES_TO_HANDWRITE.md` is a draft for the student to rewrite by hand.
- `docs/LEARNING_LOG_TEMPLATE.md`, `docs/VIVA_PREP.md`, `docs/CODE_WALKTHROUGH.md`, `docs/literature_table.md` and `docs/BASELINE_FACTS.md` support the viva and faculty check.

## AI assistance declaration

AI assistance was used to create and review the code scaffold, documentation and document-generation templates. The student must inspect every line, run the actual experiment, rewrite the reading notes in their own words, and be able to explain the implementation in the viva.

