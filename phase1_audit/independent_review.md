# Independent skeptical review of the Phase 1 audit

Review scope: re-read the generated audit, inspected the actual SQLite schemas and records, ran cross-database key-set and cardinality checks, parsed all 37 sample plans, resolved media paths, reran every audit script, and compared SHA-256 hashes for every file under `dataset/` before and after reruns.

## Executive verdict

The broad inventory is correct, but the original audit was too willing to call some joins “verified” and too permissive in its temporal language. The physical key paths are strongly supported by complete left-side coverage, but most databases declare no formal foreign keys, and right-side orphan-like records are real. More importantly, `settles_on` is NULL for most reports, so a published report cannot be labeled confirmed merely because it was visible by `as_of`.

No Phase 2 work was started.

## 1. Joins: verified, assumed, and unresolved

### Verified by exact key intersection

These joins have complete coverage from the operational side used by the challenge:

| Join | Result |
|---|---|
| `marketing_requests.case_id → case_scopes.case_id` | All 500 request cases have at least one scope. There are 38 additional scope rows whose `case_id` is NULL. |
| `case_scopes.scope_id → delivery_report.scope_id` | Every delivered scope exists in `case_scopes`; three scopes have no delivery. |
| `delivery_report.ad_id → ads.ad_id` | Every delivered ad exists in the catalog; no delivery ad IDs were orphaned. |
| `delivery_report.delivery_id → outcome_reports.delivery_id` | Every outcome report delivery exists in delivery data. |
| `delivery_report.delivery_id → secondary_reports.delivery_id` | Every secondary-report delivery exists in delivery data; 59 deliveries have secondary reports but no outcome report. This is not necessarily an error. |
| `delivery_report.delivery_id → video_segment_metrics.delivery_id` | All video-segment delivery IDs exist in delivery data. The 1,885 delivery rows without video segments are expected because segment instrumentation is selective. |
| `delivery_report.delivery_id → ab_tests.delivery_id` | All A/B assignment delivery IDs exist in delivery data. A delivery is not assigned to multiple comparisons in the observed data. |

The ad catalog has 221 unique `ad_id`s, delivery IDs are unique, outcome and secondary `report_id`s are unique, and segment report IDs are unique. These checks support the joins more strongly than the original narrative did.

### Joins that were stated too confidently

- The original report said `ab_tests.comparison_id → ab_tests arms`, which is structurally true within the denormalized table, but there is no separate comparison or arm table. There are 98 comparison IDs: 84 have two rows and 14 have three rows. The agent must treat rows as arm assignments and group by `comparison_id`, not invent a separate comparison entity.
- `ads.campaign_id → campaign brief filename` is logically supported by the 30 observed campaign IDs and 30 brief files, but the audit did not independently prove that the filename stem is the authoritative key. It should verify the embedded Campaign ID in each brief, which it now extracts into `campaign_catalog.csv`.
- `ads.media_path → dataset/media/` is not one-row/one-file. Eight ads have blank media paths, and six catalog rows contain newline-delimited lists of images. After splitting those lists, all 88 referenced paths resolve. A direct whole-string path check would incorrectly report three missing references.
- No formal foreign-key declarations were found in the inspected schema output. These are logical joins validated by key intersections, not database-enforced relationships.

### Unresolved join questions

- The 38 scope rows with NULL `case_id` and 3 scopes with no delivery should be classified as intentional benchmark fixtures or unused records, not deleted or silently ignored.
- The 59 delivery IDs with secondary reports but no outcome report may represent secondary-only evidence or intentionally incomplete funnel reporting. The production agent must support that state.
- The challenge data does not provide a separate campaign-brief table. Campaign identity is reconstructed from embedded brief text and catalog `campaign_id`.

## 2. Publication versus event timestamps

The prior audit correctly separated `delivery_date` from report dates conceptually, but it did not prove the semantics from a timestamp field or database constraint. The actual fields are date-only:

- `delivery_report.delivery_date` is the delivery/event date.
- `outcome_reports.reported_on`, `secondary_reports.reported_on`, `ab_tests.reported_on`, and `video_segment_metrics.reported_on` are the observed report/availability dates by field name and sample behavior.
- `outcome_reports.settles_on` and `secondary_reports.settles_on` are settlement dates when present.
- There is no explicit `publication_timestamp`, `observation_end`, or confirmation-status column.

Sanity checks found no outcome row reported before its delivery date. However, field names alone do not prove that `reported_on` means publication rather than an event snapshot date. The challenge wording and worked examples support using it as report availability, but this remains an assumption to document in the Phase 2 evidence model.

## 3. Pending, partial, and settlement-unknown reports

The original temporal policy needs a correction. It said a published report with a future settlement date is partial and implied that a missing settlement date could be treated as complete. That is unsafe.

For records reachable from scored-request scopes:

- Outcome rows: 3,313 published with NULL `settles_on`; 32 published but unsettled at the relevant cutoff; 30 published and settled; 54 not yet reported at the relevant cutoff.
- Secondary rows: 1,555 published with NULL `settles_on`; 12 published but unsettled; 11 not yet reported.
- Across the full stores, `settles_on` is NULL for 4,509 of 4,571 outcome rows and 2,116 of 2,193 secondary rows.
- Secondary reports have 77 NULL numerators, but no zero or NULL denominators. A NULL numerator is unavailable/pending, not a measured zero.

Correct policy:

1. `reported_on > as_of` → `pending` / unavailable at cutoff.
2. `reported_on <= as_of` and `settles_on > as_of` → `partial_window` or `published_unsettled`.
3. `reported_on <= as_of` and `settles_on IS NULL` → `settlement_unknown`; do not call it confirmed or partial without a metric-specific rule.
4. `reported_on <= as_of` and `settles_on <= as_of` → potentially confirmed, subject to the measurement definition and denominator/qualifying-event rules.
5. A report’s `window_days` does not itself prove that the window ended or settled by `as_of`.

This correction supersedes the earlier “complete by latest cutoff” aggregate, which counted NULL settlement dates too generously.

## 4. Dangerous sample-output generalizations

`sample_output.csv` is valid JSON in all 37 rows and all allocation references point to existing ad and scope IDs. That does not make it a complete specification.

Observed patterns that are dangerous to generalize:

- 35 samples allocate at least one placement, but 2 allocate nothing. Therefore an empty allocation can be correct when evidence or eligibility does not support spending.
- Allocation counts are varied: 13 cases have one, 20 have two, 2 have three, and 2 have zero. Never assume a fixed number of ads, markets, or scopes.
- Only 7 samples contain creative recommendations and comparisons; 30 contain neither. Do not infer that every request requires creative work or a test.
- The samples use three objectives, but their wording contains special cases such as net contribution/value, fulfilled outcomes, rejection/return limits, language, audience eligibility, and product-specific counting. Do not reduce all primary metrics to CTR or simple conversion rate.
- Sample evidence references are highly case-specific. Some first references use IDs such as `case_636` and `case_637`, demonstrating that evidence-reference IDs are not necessarily the request’s own `case_id` sequence.
- Sample allocations are not a policy template: some budget remains unallocated, some scope caps bind, and some pending secondary results coexist with usable primary evidence.

The 37 examples cover important reasoning patterns, but 500 scored requests contain many more combinations of dates, scopes, limits, metrics, and report states.

## 5. Budget, metric, and secondary-constraint edge cases

The earlier audit underreported these operational hazards:

- 45 scopes have NULL `eligible`; they must not be treated as eligible or ineligible without an explicit rule.
- 593 scopes have NULL `max_spend_usd`; a missing cap is not the same as an unlimited cap until the benchmark contract confirms that interpretation.
- 774 ad-limit rows have NULL `remaining_capacity`; allocation arithmetic must distinguish unknown capacity from zero capacity.
- Ad-limit references all resolve to known ads and scopes, but the agent must join limits at both `scope_id` and `ad_id`, not only at campaign or ad level.
- The request file has 464 NULL `outcome_value_usd` values and 490 NULL `incentive_cost_usd` values. Net-value calculations must only use these fields when the request supplies them and must not substitute zero for NULL.
- Secondary denominators are nonzero and non-NULL in the stored rows, but 77 numerators are NULL. Rate calculations must preserve NULL status.
- A primary outcome can be available while a secondary report is pending, but that does not establish that the secondary limit will pass. The plan may allocate only under an explicit uncertainty policy or leave funds unallocated.
- A/B tests contain 84 two-arm and 14 three-arm comparisons. Cost and feasibility checks must account for every arm, not assume two arms.
- Delivery data has no negative spend, zero-spend delivery, or clicks greater than impressions in the observed records. These checks do not eliminate metric-definition errors: qualifying outcomes are in separate reports and may require deduplication, fulfillment, cancellation, return, or product-specific rules.
- Budget feasibility for a proposed test must use the request budget left after rollout allocations, while `unallocated_budget_usd` must be calculated from rollout allocations alone.

## 6. Media resolution

All 88 unique media references resolve after splitting newline-delimited catalog values. The prior “three missing paths” result was a false positive caused by treating a multi-file string as one path. There are 8 ads with blank `media_path`; these are catalog records without a referenced media asset, not missing files. They may still be text/copy-only ads because the catalog contains `ad_copy` and `cta`.

Optional metadata remains environment-dependent: image dimensions require Pillow and video durations require `ffprobe`. A blank dimension or duration should be reported as unavailable, not as a media defect.

## 7. Re-run and immutability verification

All six scripts were rerun successfully:

- `audit_csv.py`
- `audit_sqlite.py`
- `inspect_media.py`
- `analyze_campaigns.py`
- `analyze_samples.py`
- `run_full_audit.py`

Python compilation passed. Dataset file count was 131 before and after, and SHA-256 hashes for every dataset file were unchanged. `git status --short -- dataset` produced no changes.

## Corrections to carry into Phase 2

1. Replace “verified join” with “logically verified by exact key intersection; no formal FK enforcement.”
2. Model `settlement_unknown` separately from `partial_window` and `confirmed`.
3. Treat NULL eligibility, NULL scope caps, NULL ad capacity, NULL numerators, and NULL request values as unknowns—not zeros or permissions.
4. Split newline-delimited media paths before resolution.
5. Handle two- and three-arm comparisons generically.
6. Keep report availability, event date, and settlement date as separate evidence attributes.

## Remaining questions

- Does `reported_on` formally mean publication/availability for every report table, or is it a snapshot date whose availability semantics are supplied only by the challenge contract?
- What exact rule should apply when `settles_on` is NULL but the metric’s `window_days` and delivery date imply that the window should have completed?
- Are NULL-eligibility scopes and NULL-cap scopes intentionally unbookable, or do they represent unconstrained values in the benchmark model?
- Are the 38 NULL-case scopes, 3 undelivered scopes, and 59 secondary-only deliveries deliberate fixtures?
- Which metric-specific definitions guarantee deduplication of customers, fulfilled orders, returns, cancellations, or product units?
