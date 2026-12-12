# Data quality report

Findings are categorized as evidence-quality conditions, not automatically as source errors; benchmark cases intentionally include pending evidence, ineligible scopes, caps, and incomplete windows.

- `case_scopes.case_id` has 657 repeated identifier occurrences; determine whether the key is a snapshot/report key before treating as duplicate.
- `ads.campaign_id` has 191 repeated identifier occurrences; determine whether the key is a snapshot/report key before treating as duplicate.
- `deliveries.scope_id` has 919 repeated identifier occurrences; determine whether the key is a snapshot/report key before treating as duplicate.
- `deliveries.ad_id` has 1934 repeated identifier occurrences; determine whether the key is a snapshot/report key before treating as duplicate.
- `outcomes.delivery_id` has 2416 repeated identifier occurrences; determine whether the key is a snapshot/report key before treating as duplicate.
- `secondary.delivery_id` has 97 repeated identifier occurrences; determine whether the key is a snapshot/report key before treating as duplicate.
- `ab_tests.comparison_id` has 112 repeated identifier occurrences; determine whether the key is a snapshot/report key before treating as duplicate.
- `ab_tests.arm_id` has 208 repeated identifier occurrences; determine whether the key is a snapshot/report key before treating as duplicate.
- `video_segments.delivery_id` has 324 repeated identifier occurrences; determine whether the key is a snapshot/report key before treating as duplicate.
- Media references not found on disk: 0 (`[]`).
- Zero denominators, missing report rows, and date sequence anomalies require per-table inspection; the audit preserves null counts and representative records in the schema report.
- Logical orphan checks should use exact observed keys and are sensitive to snapshot granularity; no source rows were altered.
