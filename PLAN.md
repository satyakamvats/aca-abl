# P09 plan: prefetch-aware LLC replacement

## Scope and blocking questions

This repository implements P09 for S5CSPE04, using the DPC-4 ChampSim fork as the execution target. No blocking question is being sent to the student: the repository can be prepared without choosing a result or a trace after the fact. Empirical runs remain pending until a machine with enough free storage, network access, and a working C++ toolchain is available.

## Environment checked on 2026-12-09 (Asia/Colombo)

| Item | Finding | Consequence |
|---|---|---|
| Logical processors | 8 | Suitable for a small pilot, but not a full parallel campaign. |
| Free space on `C:` | approximately 0.68 GB | Insufficient for the DPC-4 repository plus even a cautious trace subset; the full 610-trace collection is explicitly out of scope. |
| Python | bundled Python 3.12.16; `python-docx`, `python-pptx`, NumPy and ReportLab available | Report/PPT/generator tooling can be created locally. |
| Git | 2.50.0 | Repository pinning is supported once network access returns. |
| C++ toolchain | `g++` is present but fails to start with an OS DLL relocation error; CMake and Make are not on PATH | ChampSim cannot be built in this environment. |
| Network | GitHub DNS/443 check failed | ChampSim, DPC4, manifest and traces cannot be fetched here. |

These findings are evidence for the pending state, not simulation results.

## Intended repository layout

```text
configs/                 DPC-4 config overlays and the committed trace-selection rule
docs/                    baseline facts, literature, walkthrough, notes and submission templates
figures/                 generated SVG figures only; no hand-drawn measurements
logs/                    build/run logs and traceability records
modules/replacement/     class-based ChampSim replacement modules for LLC
raw_results/             unmodified simulator stdout/stderr, one run per manifest row
results/                 parser output and derived CSVs
scripts/                 selection, parsing, statistics, figures and submission builders
submission/              generated source fragments and handoff material
tests/                   parser and policy-state checks that do not require ChampSim
PLAN.md                  this plan, written before implementation
STATUS.md                honest completion and limitations report
README.md                exact setup and reproduction commands
reproduce.sh             figures/tables from existing raw CSVs
make_all.sh              full build, run and analysis driver when dependencies exist
LICENSE                  repository license
```

## Trace-selection rule (committed before results)

The rule is fixed in `configs/trace_selection.json` and implemented by `scripts/select_traces.py`:

1. Read the DPC4 `manifest.txt`; ignore comments and the header.
2. Recognise the four collections by manifest path: `ai-ml`, `Graph`, `gtrace_v2` (reported as Google), and `SPEC17`.
3. Sort paths lexicographically within each collection, then deterministically shuffle with SHA-256 of `P09-trace-split-v1|2026-27|<collection>|<path>` as the key. The rule never reads IPC or any result file.
4. Select the first eight traces per collection for the pilot. The first five are `train`; the final three are `held_out`. Graph subcollections (`GAP`, `GMS`, `Ligra`) remain visible in the `subsuite` column.
5. Write the selected rows and SHA-256 of the manifest into `configs/trace_plan.csv` before the first simulator run. If fewer than eight traces exist in a collection, select all available traces and record the actual count; do not silently substitute another collection.

Until the manifest is available, `trace_plan.csv` is deliberately absent rather than fabricated.

## Run matrix

Development uses the shortest simulator window supported by the checked-out DPC4 scripts. Final runs use the DPC4 full warm-up and simulation window if storage and time allow; otherwise the report labels the reduced window as a limitation.

| Dimension | Values |
|---|---|
| Bandwidth | `1C.fullBW` (4800 MTPS), `1C.limitBW` (800 MTPS) |
| L1D/L2 | fixed DPC4 baseline: Berti at L1D and Pythia at L2 |
| LLC policy | confirmed baseline policy, LRU reference, SRRIP, SHiP-PC, PACMan-M, PACMan-H, PACMan-HM |
| Workloads | 8 traces each from AI-ML, Graph, Google and SPEC17; 5 train and 3 held-out per collection |
| Sanity control | baseline prefetchers disabled, baseline LLC policy, on the same fixed trace plan |
| Optional only | 4-core DPC4 configuration and SHiP++-style split tables; neither is required for the core submission |

The main campaign is therefore 7 policies × 2 bandwidth settings × 32 traces = 448 single-core jobs, plus the no-prefetch sanity control. This is a planning count, not a completed-run count. If the machine is constrained, run the 5-trace-per-collection pilot first (3 train, 2 held-out), then widen only if the first campaign completes.

Estimated wall time is intentionally recorded as a range until one pilot job is measured on the actual host: `pilot job count × measured job time / parallel jobs`, plus 20% for build and parsing. No duration is presented as an observed result.

## Risks and mitigations

- **Network or storage failure:** keep the repo self-contained; the student downloads only the manifest-selected subset after checking free space.
- **DPC4 fork drift:** record the ChampSim and DPC4 commit hashes in `logs/build_log.md`; copy the exact configs used into `configs/used/`.
- **API mismatch:** the modules target the current class-based interface and document the five replacement hooks. If the pinned fork is legacy, stop and adapt against its actual headers instead of guessing.
- **Prefetch provenance ambiguity:** use the actual `access_type` and fill path from the pinned fork; write a counter-based unit check and document how writebacks are excluded.
- **Overfitting:** tune insertion/promotion only on `train`; held-out traces are never used for parameter choices.
- **Small sample size:** report trace counts and bootstrap 95% confidence intervals with 10,000 resamples and a fixed seed; do not claim a gain smaller than its interval.
- **Missing or negative results:** keep the row with `status=pending` or the measured negative value; never replace it with a guessed number.

## Things only the student can do

- Confirm that every generated line is understood and explain it in the viva.
- Obtain/use permitted network and disk resources, run the pinned ChampSim/DPC4 jobs, and review all raw outputs.
- Open each tool link once and date that action in the learning log.
- Write the required handwritten notes in the student's own words, complete the 24-hour learning log, sign it, and obtain faculty verification.
- Push the public repository or provide access, create the `abl2-submission` tag, fill final page references and deadline, and confirm fonts/printing in Word.

## Planned implementation order

1. Freeze this plan and the deterministic trace rule.
2. Add the class-based replacement modules and policy-state tests.
3. Add the parser, statistics, storage accounting and figure generators.
4. Add report, PPT, notes, viva and submission-pack generators that emit `pending` when no raw CSV exists.
5. When resources are available, clone and pin DPC4/ChampSim, verify baseline facts, generate `trace_plan.csv`, build, run the pilot, inspect outputs, and then widen the campaign.
