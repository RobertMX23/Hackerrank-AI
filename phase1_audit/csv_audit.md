# CSV audit

All CSVs under `dataset/` were inspected with Python's CSV reader. Types below are inferred from values; blank is missing.

## `dataset\marketing_requests.csv`
Rows: **500**; columns: **13**; duplicate rows: **0**.

| column | inferred type | missing | unique nonblank |
|---|---|---|---|
| case_id | string | 0 | 500 |
| campaign_id | string | 0 | 30 |
| question | string | 0 | 329 |
| as_of | date | 0 | 133 |
| decision_deadline | date | 0 | 133 |
| budget_usd | integer | 0 | 18 |
| objective | string | 0 | 3 |
| success_event | string | 0 | 30 |
| outcome_value_usd | number | 464 | 2 |
| incentive_cost_usd | number | 490 | 9 |
| secondary_metric | string | 0 | 33 |
| secondary_operator | string | 0 | 2 |
| secondary_limit_pct | integer | 0 | 16 |

- Identifier `campaign_id` duplicates: 30 values; examples `['campaign_02', 'campaign_21', 'campaign_15', 'campaign_04', 'campaign_09']`.
- `as_of` range: 2026-01-13 to 2026-12-20.
- `decision_deadline` range: 2026-01-17 to 2026-12-23.

## `dataset\output.csv`
Rows: **0**; columns: **0**; duplicate rows: **0**.

| column | inferred type | missing | unique nonblank |
|---|---|---|---|


## `dataset\sample_marketing_requests.csv`
Rows: **37**; columns: **13**; duplicate rows: **0**.

| column | inferred type | missing | unique nonblank |
|---|---|---|---|
| case_id | string | 0 | 37 |
| campaign_id | string | 0 | 30 |
| question | string | 0 | 37 |
| as_of | date | 0 | 36 |
| decision_deadline | date | 0 | 36 |
| budget_usd | number | 0 | 24 |
| objective | string | 0 | 3 |
| success_event | string | 0 | 30 |
| outcome_value_usd | number | 35 | 2 |
| incentive_cost_usd | string | 37 | 0 |
| secondary_metric | string | 0 | 30 |
| secondary_operator | string | 0 | 2 |
| secondary_limit_pct | number | 0 | 19 |

- Identifier `campaign_id` duplicates: 5 values; examples `['campaign_03', 'campaign_17', 'campaign_19', 'campaign_22', 'campaign_30']`.
- `as_of` range: 2026-01-17 to 2026-12-17.
- `decision_deadline` range: 2026-01-20 to 2026-12-19.

## `dataset\sample_output.csv`
Rows: **37**; columns: **8**; duplicate rows: **0**.

| column | inferred type | missing | unique nonblank |
|---|---|---|---|
| case_id | string | 0 | 37 |
| allocations_json | string | 0 | 36 |
| unallocated_budget_usd | integer | 0 | 21 |
| decision_metrics_json | string | 0 | 37 |
| creative_recommendations_json | string | 0 | 7 |
| comparisons_json | string | 0 | 8 |
| evidence_refs_json | string | 0 | 37 |
| rationale | string | 0 | 37 |
