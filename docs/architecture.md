# Execution and trust boundaries

```mermaid
flowchart TD
  G[Seeded generator] --> T[Training rooms]
  G --> E[Test rooms]
  T --> L[Training labels]
  L --> M[Fit rankers]
  E --> D[Desk with fault schedule]
  M --> A[Policy or chat adapter]
  A -->|list or read| D
  D -->|metadata or record| A
  A --> O[Structured report]
  E --> K[Independent gold]
  D --> H[Action log]
  K --> V[Verifier]
  H --> V
  O --> V
  V --> S[Paired statistics and replay]
```

The evaluator supplies training labels for fitting only. The policy reads no test key. The rule control reimplements the published selection rule. Model calls use JSON messages and never execute generated code. Only the evaluator holds the intervention labels. A replay checks recorded actions, observations and scores. A fresh inference run additionally checks reproducibility.
