# P09 Experiment Workflow

```mermaid
flowchart TD
    A[Select 32 traces] --> B[Verify trace files and manifest]
    B --> C[Build 7 policies]
    C --> D{Bandwidth mode}
    D -->|FullBW| E[Run 32 traces × 7 policies]
    D -->|LimitBW| F[Run 32 traces × 7 policies]
    E --> G[448 total simulations]
    F --> G
    G --> H[Parse raw logs]
    H --> I[Validate complete rows and duplicates]
    I --> J[Compute IPC, MPKI and speed-up]
    J --> K[Generate charts, CSV and HTML]
    K --> L[Write report tables]
```

## Campaign arithmetic

`32 traces × 7 policies × 2 bandwidth modes = 448 simulations`.

Every policy uses the same trace and instruction window as its matching baseline. This keeps the comparison controlled.
