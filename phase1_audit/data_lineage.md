# Data lineage

```mermaid
flowchart LR
 R[marketing_requests.csv] --> S[case_scopes.sqlite]
 S --> D[delivery_report.sqlite]
 D --> A[ads.sqlite]
 D --> O[outcome_reports.sqlite]
 D --> M[secondary_reports.sqlite]
 D --> V[video_segment_metrics.sqlite]
 D --> T[ab_tests.sqlite]
 A --> C[campaign brief]
 A --> AS[dataset/media]
 O --> P[as_of evidence filter]
 M --> P
 P --> PLAN[decision evidence]
```

Every branch is filtered by the request's `as_of` before it supports a plan.
