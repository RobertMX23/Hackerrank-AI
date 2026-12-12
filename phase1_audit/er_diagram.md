# Entity relationship diagram

```mermaid
erDiagram
 MARKETING_REQUESTS ||--o{ CASE_SCOPES : selects
 CASE_SCOPES ||--o{ DELIVERIES : contains
 ADS ||--o{ DELIVERIES : serves
 DELIVERIES ||--o{ OUTCOME_REPORTS : produces
 DELIVERIES ||--o{ SECONDARY_REPORTS : reviews
 AB_COMPARISONS ||--o{ TEST_ARMS : defines
 TEST_ARMS ||--o{ DELIVERIES : assigns
 ADS ||--o{ MEDIA : references
```

The diagram expresses verified challenge-level join paths; report snapshots can make the effective relationship one-to-many.
