# Status

## Completed in this checkout

- Windows MSYS2 UCRT64 build completed on the D: drive.
- Seven policies built and run: DRRIP baseline, LRU, SRRIP, SHiP-PC, PACMan-M, PACMan-H and PACMan-HM.
- SPEC17/602.gcc_s-1850B completed for all seven policies at a 1M-instruction simulation window.
- SPEC17/603.bwaves_s-1080B completed for all seven policies at a 5M-instruction simulation window.
- Raw logs, per-run HTML pages and the comparison dashboard are present under `results/`.
- The report records the measured result: every policy ties on both completed traces (602.gcc_s IPC 1.242; 603.bwaves_s IPC 5.000).
- The latest repository wording is clean and the implementation is pushed at commit `1caac72`.

## Scope and limitations

- The AI-ML, Graph and Google collections, held-out traces, repeated seeds and confidence intervals are not part of this completed run set.
- The available logs show zero LLC misses and zero project prefetch counters in these windows, so no policy advantage is claimed.
- A larger LLC-active campaign is required before drawing conclusions about replacement-policy effectiveness.

## Reproducibility locations

- Build/run scripts: `scripts/`
- Policy modules: `modules/replacement/`
- Raw outputs: `results/runs/`
- Dashboard: `results/run_report.html`
