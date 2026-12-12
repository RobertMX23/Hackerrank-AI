# Phase 2B evidence and retrieval engine

Run from the repository root:

```powershell
python code/evidence_cli.py case_36
python -m pytest -q code/tests
```

`EvidenceEngine.build_case_evidence(case_id)` returns a typed, JSON-serializable evidence package. SQLite files are opened with `mode=ro`; queries are parameterized; report rows are retrieved independently by `delivery_id` to prevent report joins from multiplying delivery metrics. The package preserves source identifiers and raw records.

`reported_on` is treated as report availability based on the challenge's reporting language. `delivery_date` is the delivery event date. Outcome and secondary evidence require `settles_on` to be present and no later than `as_of` for `confirmed`; future settlement is `partial_window`, a later `reported_on` is `pending`, and NULL settlement is `settlement_unknown`. This conservative state avoids inferring completion from `window_days`. Video segment and A/B rows have no settlement field, so only their `reported_on` cutoff is applied. Ambiguities and operational details are in `phase1_audit/independent_review.md`.

The engine is retrieval and evidence packaging only. It does not calculate recommendations, optimize allocations, or generate the scored output.
