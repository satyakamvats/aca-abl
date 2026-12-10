# Replacement modules

The modules target the class-based ChampSim interface documented by ChampSim: inherit from `champsim::modules::replacement`, implement the five replacement hooks, and register a model name. The actual DPC4 checkout must be checked before compiling because the assignment requires verification rather than assumption.

All policies maintain a one-bit logical `prefetched` state per LLC line and a separate instrumentation bit `demand_seen`. A prefetch fill sets the first bit; a later demand hit marks the line useful. A prefetch-originated line evicted without a demand hit increments `P09_USELESS_PREFETCH_EVICTIONS`. `WRITE` accesses are treated as writebacks and do not promote a line or count as demand use.

`p09_srrip` uses 2-bit RRPV, inserts at 2, promotes demand hits to 0, and ages all ways when no victim has RRPV=3. `p09_ship` uses a 16K-entry, 3-bit SHCT and a 14-bit PC signature; sets whose index is divisible by 32 are the fixed training sample. The PACMan variants isolate distant prefetch insertion (`M`), no prefetch-hit promotion (`H`), or both (`HM`).

The class code is intentionally commented and small enough to explain line by line in a viva. It is a target implementation, not evidence that a simulator build succeeded in the current environment.
