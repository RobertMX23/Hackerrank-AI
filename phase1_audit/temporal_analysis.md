# Temporal analysis

Cutoff policy: evidence is usable only when its publication/availability date is on or before request `as_of`; event and observation dates describe what happened, not when the evidence became available. A report with an observation window extending beyond `as_of` is partial unless its publication explicitly confirms completion.

Requests span as_of 2026-01-13 through 2026-12-20; 133 distinct cutoffs.
- `case_scopes` date-like columns: `[]`.
- `ads` date-like columns: `[]`.
- `deliveries` date-like columns: `['delivery_date']`.
- `outcomes` date-like columns: `['reported_on']`.
- `secondary` date-like columns: `['window_days', 'reported_on']`.
- `ab_tests` date-like columns: `['reported_on']`.
- `video_segments` date-like columns: `['reported_on']`.

## Reproducible cutoff examples

```sql
-- observed publication date is the availability gate
SELECT * FROM outcome_reports
WHERE reported_on <= :as_of
  AND delivery_id IN (SELECT delivery_id FROM delivery_report WHERE scope_id = :scope_id);

-- preserve incomplete settlement as partial/pending
SELECT *, CASE WHEN reported_on <= :as_of AND settles_on <= :as_of
  THEN 'confirmed' WHEN reported_on <= :as_of THEN 'partial_window'
  ELSE 'pending' END AS evidence_status
FROM secondary_reports;
```

For each request, the production agent should retrieve the request cutoff, filter report publication/availability timestamps, separately compare observation start/end to the cutoff, and mark pending or partial evidence rather than treating absent-at-cutoff data as zero.
- `outcomes` uses `reported_on` as the observed publication field: 4571 rows have dates; 3 are after the latest request cutoff; 4568 are complete by the latest cutoff when `settles_on` is available.
- `secondary` uses `reported_on` as the observed publication field: 2193 rows have dates; 3 are after the latest request cutoff; 2187 are complete by the latest cutoff when `settles_on` is available.
- `ab_tests` uses `reported_on` as the observed publication field: 210 rows have dates; 0 are after the latest request cutoff; 210 are complete by the latest cutoff when `settles_on` is available.
