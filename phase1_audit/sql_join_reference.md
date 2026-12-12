# SQL join reference

```sql
-- request to eligible evidence
SELECT r.case_id, r.as_of, s.*
FROM marketing_requests r JOIN case_scopes s ON s.case_id=r.case_id
WHERE r.case_id=:case_id;

-- scope delivery and ad catalog
SELECT d.*, a.* FROM delivery_report d JOIN ads a ON a.ad_id=d.ad_id
WHERE d.scope_id=:scope_id;

-- cutoff-safe report retrieval (adapt date column to schema)
SELECT o.* FROM outcome_reports o
WHERE o.delivery_id=:delivery_id AND o.publication_date <= :as_of;
```

Always inspect the exact schema first; use the report's own publication/availability field and preserve one-to-many snapshots rather than joining only on campaign or ad.
