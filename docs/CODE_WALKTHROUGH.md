# Code walkthrough

This is a viva aid. It is not a substitute for reading the source.

1. `configs/trace_selection.json` freezes the selection rule. `scripts/select_traces.py` reads only the manifest, hashes each path with the rule and academic year, sorts by that hash, and writes the first eight traces per collection. It never opens `results/`.
2. `modules/replacement/p09_common/p09_common.h` contains the common line metadata. `prefetched` is the logical one-bit per-line state. `demand_seen` is an additional instrumentation bit used to define a useless-prefetch eviction. `WRITE` is treated as a writeback, not as a demand use.
3. `p09_lru` maintains a timestamp per set/way and evicts the smallest timestamp. Its purpose is to reproduce a simple LRU reference using the same interface as the other modules.
4. `p09_srrip` stores a 2-bit RRPV. A fill is inserted at 2; a demand hit moves it to 0; if no line is at 3, all RRPVs age by one.
5. `p09_ship` stores a 14-bit signature and an outcome bit per line plus a 16K-entry 3-bit SHCT. A set whose index is divisible by 32 is sampled for SHCT training. The line's signature is updated on fill; an eviction trains the counter from the line's recorded outcome.
6. `p09_pacman_m` changes only prefetch-fill insertion, using distant RRPV 3. `p09_pacman_h` changes only promotion, refusing to promote on a prefetch hit. `p09_pacman_hm` does both. Demand hits still mark a prefetched line as useful.
7. `scripts/parse_results.py` extracts IPC and the P09 counters from raw output. Missing fields remain blank and the row is marked `partial`; it does not fill a missing value with zero.
8. `scripts/bootstrap_stats.py` joins each policy row to the same trace/config/split baseline, computes a geometric mean of IPC ratios, and uses 10,000 seeded bootstrap resamples for the 95% interval. It only uses rows marked `ok`.
9. `scripts/storage_accounting.py` computes policy state bits from the declared LLC line count and table sizes. It separates policy bits, the prefetch metadata bit, and instrumentation overhead.
10. `scripts/build_submission.py` creates the searchable PDF and PPTX. It prints `PENDING` when the result CSV has no measured rows. The student must inspect the output and rerun it after real simulations.
