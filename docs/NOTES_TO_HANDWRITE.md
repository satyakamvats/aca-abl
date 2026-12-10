# Draft reading notes for the student to rewrite by hand

**Important:** This is a draft. The student must read the papers and tools, rewrite these notes in their own words, and attach the handwritten pages. Do not submit this Markdown as if it were the handwritten evidence.

## Page 1 draft: why the cache and prefetcher interact

The LLC sees a filtered stream of requests. L1D and L2 prefetchers try to move data closer to the core before a demand arrives. A useful prefetch can hide memory latency, but an inaccurate or late prefetch still occupies a cache way and can evict a line that the program would have reused. This means the replacement policy cannot be evaluated independently from the prefetcher. It needs to know whether a line arrived because of a demand or because of a prefetch.

PACMan is the key starting point. Its idea is not to invent a new cache size; it changes insertion and hit-promotion decisions based on request type. A prefetched line can be inserted farther from the protected side of an RRIP ordering. If the line later serves a demand, it has demonstrated value and can be treated differently. The P09 experiment keeps Berti and Pythia fixed and asks whether this idea transfers to DPC4 collections.

RRIP gives the simple mental model. Each line has a re-reference prediction value. A low value says that the line is likely to be reused soon; a high value makes it a candidate for eviction. SRRIP normally inserts at an intermediate value and promotes a hit to zero. If all lines are too young, the cache ages them until a victim appears. This avoids some scan problems of LRU while keeping the state small.

The cache must avoid giving a writeback the same meaning as a demand hit. A writeback is a movement of modified data and is not evidence that the application reused the line. P09 therefore records the request type from the simulator and excludes `WRITE` from demand-use and promotion decisions. This choice is an implementation decision that must be verified against the pinned source.

## Page 2 draft: SHiP, modern prefetching and storage

SHiP predicts whether a new line will be reused using a signature, commonly derived from the program counter, and a small signature history counter table. A line keeps its signature and an outcome bit. When the line is evicted, the predictor is trained from whether the line was reused. P09 uses a 16K-entry table of 3-bit counters and samples one out of every 32 sets. Sampling reduces update traffic and makes the training rule explicit. It is important that the sampling rule is fixed before results and that the table size is included in the storage budget.

Hawkeye and the Belady-inspired papers explain why reuse prediction can be more informative than recency alone. Belady's optimal policy knows the future, which a real cache cannot know. A practical policy may learn from past behaviour, but P09 does not use the simulator's future trace to make an online choice. Any future-knowledge oracle would violate the project rules.

Berti is an L1D prefetcher that uses local deltas associated with the instruction that generated the access. Pythia is a customizable L2 prefetching framework. In this study, they are the fixed modern-prefetcher context. The important provenance question is how an L1D or L2 prefetch reaches the LLC and which `access_type` the LLC replacement module receives. The unit check must show non-zero, plausible counts for prefetch fills and demand fills. If the simulator changes the type during propagation, the report must say so rather than pretending that the bit is exact.

Storage accounting is part of the result. A 256 KB LLC with 64-byte lines has a finite number of lines. A one-bit prefetch marker per line is not free. RRIP adds RRPV bits, and SHiP adds a signature, an outcome bit and an SHCT. The simulator may use a byte vector for convenience, but the report should distinguish logical hardware bits from software alignment overhead. The budget comparison must not hide the counters used to measure useless evictions.

## Page 3 draft: experiment design and statistics

Trace selection must be independent of results. The committed rule hashes each manifest path with the project rule, sorts the hash keys, selects eight traces per collection and assigns the first five to training and the last three to held-out evaluation. The selection is made before running IPC measurements. Tuning insertion and promotion choices on held-out traces would make the result optimistic, so held-out traces are used only after the design is frozen.

The two required single-core configurations differ in memory bandwidth: FullBW is 4800 MTPS and LimitBW is 800 MTPS according to the project sheet. The experiment compares the confirmed baseline replacement policy, LRU, SRRIP, SHiP and three PACMan-style variants. A no-prefetch sanity control checks the direction of the prefetch effect but is not used to select a policy. The optional four-core run is outside the core scope.

The primary performance statistic is the per-trace IPC ratio against the same-trace baseline. The geometric mean prevents a single very large trace from dominating the suite. A bootstrap confidence interval is computed by resampling the observed trace ratios 10,000 times with a fixed seed. The trace count is always shown. A small point estimate whose interval includes no meaningful improvement must not be described as a win. Negative and inconclusive results are valid outcomes.

The report should also show demand LLC MPKI, prefetch fill count and useless-prefetch evictions. A useless-prefetch eviction is defined as a prefetch-originated LLC line that is evicted before any later demand hit to that line. A prefetch hit by another prefetch is not a demand use. A writeback is not a demand use. These definitions make the counters explainable in the viva.

## One-page gap statement draft

The project sheet's initial gap is not a claim that PACMan is the newest prefetch-aware replacement work. The literature check found newer related work, including PACIPV and IP-CaT, so the broad gap must be narrowed. P09 asks a transfer and measurement question: what happens when simple low-state policies and PACMan-style rules are placed in the current DPC4 ChampSim setup with Berti at L1D and Pythia at L2, and when the answer is normalised by hardware state?

The contribution is therefore a reproducible comparison, not a universal new algorithm. It fixes a commit, a trace list and a train/held-out rule; counts every added state bit; and exposes the interaction between prefetch provenance, insertion, promotion and bandwidth. The four workload collections matter because AI-ML, Graph, Google and SPEC17 can have different locality and prefetch behaviour. The main limitation is that the study is a small pilot and depends on the exact DPC4 fork. The student must revise this paragraph if the final literature check finds an exact prior evaluation.
