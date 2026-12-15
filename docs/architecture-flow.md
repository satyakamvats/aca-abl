# P09 Architecture Flow

```mermaid
flowchart LR
    A[Program trace\nAI-ML / Graph / Google / SPEC17] --> B[ChampSim trace reader]
    B --> C[CPU core\n1 core]
    C --> D[L1D cache\nwith prefetcher]
    D --> E[L2 cache\nwith prefetcher]
    E --> F[LLC\nreplacement policy]
    F --> G[Main memory]

    P[Policy under test\nDRRIP / LRU / SRRIP / SHiP-PC / PACMan] --> F
    BW[Bandwidth mode\nFullBW or LimitBW] --> G
    B --> H[Warm-up window]
    H --> I[Measured window]
    I --> J[Raw simulator log]
    J --> K[CSV metrics + HTML dashboard]
```

## How to explain it

The trace is the same input for every policy, so the comparison is fair. The program instructions pass through the cache hierarchy. The replacement policy is used at the LLC when a cache line must be chosen for removal. ChampSim records IPC, cycles, cache misses and prefetch statistics, which are converted into CSV tables and the HTML report.
