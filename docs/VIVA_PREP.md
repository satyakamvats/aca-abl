# Viva preparation: 30 likely questions

1. **What is P09?** A controlled study of LLC replacement when modern L1D/L2 prefetchers are fixed.
2. **Why does prefetching affect replacement?** Prefetch fills occupy ways and can evict demand-useful lines.
3. **What is the baseline?** The actual DPC4 JSON's LLC policy, with Berti at L1D and Pythia at L2 after source verification.
4. **Why not assume DRRIP?** The prompt calls it unconfirmed; the actual JSON must decide.
5. **What is SRRIP?** A 2-bit re-reference prediction policy with aging and a distant-victim value.
6. **What does LRU do here?** It is a transparent reference using the same replacement hooks.
7. **What does SHiP predict?** Whether a signature-associated line is likely to be reused.
8. **What is the SHiP table size?** 16K entries with 3-bit counters, plus per-line signature and outcome state.
9. **What is the sampling rule?** Set indices divisible by 32 are sampled for SHCT training.
10. **What is PACMan-M?** Prefetch fills are inserted at distant RRPV; promotion is otherwise unchanged.
11. **What is PACMan-H?** Prefetch hits do not promote; demand hits still can.
12. **What is PACMan-HM?** Both distant prefetch insertion and no prefetch-hit promotion.
13. **How is a prefetched line identified?** From the actual LLC `access_type` on fill, verified against the pinned fork.
14. **What is a useless-prefetch eviction?** A prefetch-originated line evicted without a later demand hit.
15. **Are writebacks demand uses?** No. They are explicitly excluded from demand-use and promotion counters.
16. **Why report held-out traces?** To prevent tuning decisions from being evaluated on the same traces.
17. **How are traces selected?** A fixed SHA-256 rule over manifest paths, before looking at results.
18. **Why use a geometric mean?** It aggregates multiplicative per-trace speedups without letting one trace dominate.
19. **How is the CI computed?** 10,000 fixed-seed bootstrap resamples of per-trace IPC ratios.
20. **What if the CI includes 1?** Report the result as inconclusive rather than claim a speedup.
21. **What is LimitBW?** The DPC4 800 MTPS single-core configuration, pending verification from the actual JSON.
22. **What is FullBW?** The DPC4 4800 MTPS single-core configuration, pending verification from the actual JSON.
23. **Why not run all 610 traces?** The sheet says the full collection is about 1.5 TB and the pilot is sufficient.
24. **What counts toward storage?** Every logical state bit, including the prefetch bit, predictor tables and instrumentation overhead.
25. **Does the policy use future information?** No; only online fills, hits, evictions and stored metadata.
26. **What happens if LLC prefetching is enabled?** The provenance rule must be rechecked because another prefetch source may reach the LLC.
27. **What if the LLC is inclusive?** Evictions and back-invalidations change the meaning of usefulness; counters need a new definition.
28. **What if Berti/Pythia do not propagate type?** Say so, mark the prefetch-bit measurement as limited, and use the observed request path.
29. **What is the main limitation?** Small pilot scale and dependence on the exact DPC4 fork and trace manifest.
30. **What did AI assistance do?** It helped scaffold and review code; the student must inspect, run and explain every line.
