# Status

## Completed campaign

- Windows MSYS2 UCRT64 campaign completed on the D: drive.
- Exactly 32 selected traces were used: eight each from AI-ML, Graph, Google and SPEC17, with five training and three held-out traces per collection.
- All seven policies completed in both `1C.fullBW` and `1C.limitBW` modes: 448 simulations total.
- Every run used 1,000,000 warm-up instructions and 5,000,000 measured instructions.
- `results/metrics.csv` contains 448 `ok` rows and `results/summary.csv` contains 96 paired summary groups.
- `results/run_report.html` is the generated comparison dashboard.
- The final DOCX report uses the measured CSVs, confidence intervals, LLC MPKI and prefetch counters.

## Reproducibility

- Build and run scripts: `scripts/`
- Fixed trace plan: `configs/trace_plan.csv`
- Policy modules: `modules/replacement/`
- Raw outputs: `results/runs/`
- Dashboard: `results/run_report.html`

## Scope notes

- The campaign is single-core and uses demand-only L1D/L2C prefetchers for stable Windows execution.
- Four-core and SHiP++ experiments remain outside the core matrix.
- Three initially selected traces were replaced after ChampSim allocator failures; the final trace plan is authoritative and all replacement files were manifest-size and gzip verified.
