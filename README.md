# P09: Prefetch-aware LLC replacement with modern L1D and L2 prefetchers

This repository is the implementation scaffold and submission pack for S5CSPE04 ABL2, project P09, for Satyakam Vats (1SI24CS157). It targets the CMU-SAFARI DPC4 ChampSim fork with Berti at L1D, Pythia at L2, and a controlled comparison of LLC replacement policies.

The current checkout is intentionally honest about the execution state. At preparation time the host had approximately 0.68 GB free, no working network route to GitHub, no usable C++ compiler invocation, and no DPC4 traces. Therefore no IPC, MPKI, speedup, confidence interval, trace hash, or ChampSim commit hash is fabricated. The analysis scripts emit `pending` until real raw simulator output is present.

## Quick start after resources are available

```bash
git clone https://github.com/CMU-SAFARI/ChampSim.git external/ChampSim
git clone https://github.com/CMU-SAFARI/DPC4.git external/DPC4
git -C external/ChampSim rev-parse HEAD
git -C external/DPC4 rev-parse HEAD
python scripts/select_traces.py --manifest external/DPC4/manifest.txt --out configs/trace_plan.csv
python scripts/verify_baseline.py --champsim external/ChampSim --dpc4 external/DPC4
python scripts/apply_config.py --baseline external/ChampSim/config/1C.fullBW.json --policy srrip --out configs/generated/1C.fullBW.srrip.json
./make_all.sh
./reproduce.sh
```

The exact baseline configuration filenames and replacement policy are not assumed here; `verify_baseline.py` stops with a diagnostic if they cannot be found. Use the actual filenames from the pinned fork and copy them into `configs/used/` before running experiments.

## Reproduction contract

`reproduce.sh` only parses existing raw outputs and regenerates CSVs, storage accounting, figures, the PDF and the PPTX. `make_all.sh` is the opt-in full build/run driver and refuses to download traces or run a campaign until the user explicitly supplies the external paths and confirms free disk. No script selects traces based on results.

## Deliverables

- `S5CSPE04_ABL2_1SI24CS157_Satyakam_Vats.pdf` is generated as a searchable combined submission pack.
- `S5CSPE04_ABL2_1SI24CS157_Satyakam_Vats.pptx` is generated with nine slides and speaker notes.
- `docs/NOTES_TO_HANDWRITE.md` is a draft for the student to rewrite by hand.
- `docs/LEARNING_LOG_TEMPLATE.md`, `docs/VIVA_PREP.md`, `docs/CODE_WALKTHROUGH.md`, `docs/literature_table.md` and `docs/BASELINE_FACTS.md` support the viva and faculty check.

## AI assistance declaration

AI assistance was used to create and review the code scaffold, documentation and document-generation templates. The student must inspect every line, run the actual experiment, rewrite the reading notes in their own words, and be able to explain the implementation in the viva.
