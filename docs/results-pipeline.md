# P09 Results Pipeline

```mermaid
flowchart LR
    A[ChampSim executable] --> B[Raw .log files]
    B --> C[Metrics parser]
    C --> D[results/metrics.csv]
    D --> E[Validation checks]
    E --> F[results/summary.csv]
    F --> G[HTML comparison dashboard]
    F --> H[Report tables and figures]

    E -->|missing or duplicate rows| X[Failure log for correction]
```

## What the outputs mean

- **Raw logs:** original simulator output for auditability.
- **metrics.csv:** one validated row for each policy, trace and bandwidth combination.
- **summary.csv:** grouped values used for tables and charts.
- **HTML dashboard:** readable comparison for demonstration and checking.
