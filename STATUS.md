# Status

## Done in this checkout

- Read the attached project sheet and P09 instructions fully enough to distinguish its specification from the user's request.
- Wrote `PLAN.md` before implementation.
- Added a result-independent trace-selection rule, run-matrix metadata, baseline-verification tooling and configuration overlays.
- Added class-based replacement-module implementations for LRU, SRRIP, SHiP-PC, PACMan-M, PACMan-H and PACMan-HM.
- Added prefetch-bit/usefulness instrumentation, raw-output parsing, bootstrap statistics, storage accounting and figure generation.
- Added README, license, code walkthrough, literature table, handwritten-notes draft, learning-log template and viva preparation.
- Added generators for the searchable PDF and PPTX submission pack.

## Not done or unverified

- No ChampSim or DPC4 repository was cloned: GitHub DNS failed during preparation.
- No ChampSim commit hash, DPC4 commit hash, baseline JSON path, LLC geometry or actual baseline replacement policy is recorded.
- No manifest or trace subset is present.
- No compiler build or simulator run completed; therefore no IPC, MPKI, speedup, CI, prefetch-fill or useless-eviction result exists.
- The module code targets the current documented class-based API but must be compiled against the pinned DPC4 headers. API differences must be fixed from evidence, not guessed.
- The combined PDF/PPTX are templates until `scripts/build_submission.py` is run and inspected; empirical result sections remain pending until real CSVs exist.

## Student-only actions

- Free disk space and obtain permitted network/toolchain access.
- Clone and pin ChampSim and DPC4; record both hashes in `logs/build_log.md`.
- Verify baseline facts and prefetch provenance, generate `configs/trace_plan.csv`, build, run and inspect raw outputs.
- Re-run all analysis and review every figure/table against the raw CSVs.
- Rewrite `docs/NOTES_TO_HANDWRITE.md` by hand in personal wording, complete and sign the 24-hour learning log, and obtain faculty verification.
- Push the repository or share access, create the `abl2-submission` tag, fill final page numbers/deadline and confirm Times New Roman/printing in Word.

## Limitations to state in the report

The current artifact is a reproducible implementation and submission pack, not evidence of a completed simulator campaign. Any final paper must replace `PENDING` with measured values only after the parser and raw-output checks pass. A negative or inconclusive measured result is acceptable; an invented result is not.
