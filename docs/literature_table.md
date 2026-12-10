# P09 literature table and revised gap statement

The six papers below are the project sheet's required reading set. The DOI links were checked by web search on 2026-12-09. Published performance numbers in these papers are not reused as P09 results.

| Paper | What it contributes to P09 | Relevance and limitation |
|---|---|---|
| Wu et al., “PACMan: Prefetch-Aware Cache Management for High Performance Caching,” MICRO 2011, [doi:10.1145/2155620.2155672](https://doi.org/10.1145/2155620.2155672) | Treats prefetch and demand fills/hits differently in an RRIP substrate. | Direct conceptual ancestor; its workloads and prefetcher setup are not the DPC4 Berti+Pythia setup. |
| Jaleel et al., “High Performance Cache Replacement Using Re-Reference Interval Prediction,” ISCA 2010, [doi:10.1145/1815961.1815971](https://doi.org/10.1145/1815961.1815971) | Establishes RRIP/SRRIP reasoning for LLC insertion and aging. | Supplies the non-prefetch-aware control substrate. |
| Wu et al., “SHiP: Signature-based Hit Predictor for High Performance Caching,” MICRO 2011, [doi:10.1145/2155620.2155671](https://doi.org/10.1145/2155620.2155671) | Uses PC signatures and a compact hit predictor to decide insertion. | A useful storage-normalized control, but its training rule must be made explicit for DPC4. |
| Jain and Lin, “Back to the Future: Leveraging Belady’s Algorithm for Improved Cache Replacement,” ISCA 2016, [doi:10.1109/ISCA.2016.17](https://doi.org/10.1109/ISCA.2016.17) | Shows why learned reuse decisions can beat fixed recency heuristics. | Background for why learned policies are tempting; this project does not use future knowledge. |
| Shah, Jain and Lin, “Effective Mimicry of Belady’s MIN Policy,” HPCA 2022, [doi:10.1109/HPCA53966.2022.00048](https://doi.org/10.1109/HPCA53966.2022.00048) | Motivates compact multi-class prediction for cache replacement. | Related context, not an implemented policy in the core P09 matrix. |
| Navarro-Torres et al., “Berti: an Accurate Local-Delta Data Prefetcher,” MICRO 2022, [doi:10.1109/MICRO56248.2022.00072](https://doi.org/10.1109/MICRO56248.2022.00072) | Defines the modern L1D prefetcher context held fixed while LLC policy changes. | The prefetcher is part of the baseline setup; its paper workloads are not automatically P09 workloads. |

## Additional papers checked

These are labelled additional, as required by the sheet: SHiP++ (CRC-2, 2017), Seshadri et al.'s Evicted-Address Filter (PACT 2013), Harmony (ISCA 2018), Pythia (MICRO 2021), PACIPV (Mostofi et al., ISCA 2025, [doi:10.1145/3695053.3730993](https://doi.org/10.1145/3695053.3730993)), and IP-CaT (ISCA 2026, [arXiv:2605.12433](https://arxiv.org/abs/2605.12433)). The search also surfaced the DPC4 repository and the current ChampSim module documentation.

## Gap statement after checking

The original sheet says that PACMan predates Berti/Pythia and the DPC4 AI-ML, Graph and Google traces, and asks the student to confirm the gap. The literature check means that statement should not be presented as a broad claim that no prefetch-aware replacement work exists. PACIPV is a newer prefetch-aware replacement study, and IP-CaT is a newer cache/TLB scheme for instruction prefetching. Their workloads, cache level and evaluation target differ from this P09 setup, so the defensible question is narrower:

> On a fixed DPC4 ChampSim commit, how do low-state LRU, SRRIP, SHiP-PC and PACMan-style insertion/promotion variants interact with Berti at L1D and Pythia at L2 across the AI-ML, Graph, Google and SPEC17 collections, when performance and every added state bit are reported separately for FullBW and LimitBW?

This is a transfer and measurement question, not a claim of a new universal replacement algorithm. If the actual pinned fork or later literature shows that the exact matrix has already been reported, the student must narrow the question again and say so in the report.
