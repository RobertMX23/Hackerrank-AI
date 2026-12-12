# Database relationships

Logical relationships below are based on observed identifier intersections and the challenge's stated lookup path; formal FK declarations are reported separately in `sqlite_schema_report.md`.

- Requests: 500 rows, 500 unique case IDs, 30 campaigns.
- `case_scopes`: 1239 rows; columns `['scope_id', 'case_id', 'country', 'region', 'audience', 'platform', 'channel', 'device', 'os', 'language', 'age_band', 'eligible', 'max_spend_usd']`.
- `ads`: 221 rows; columns `['ad_id', 'campaign_id', 'ad_copy', 'cta', 'media_path', 'ad_source', 'brand']`.
- `deliveries`: 2155 rows; columns `['delivery_id', 'scope_id', 'delivery_date', 'impressions', 'clicks', 'interactions', 'video_starts', 'spend_usd', 'ad_id']`.
- `outcomes`: 4571 rows; columns `['report_id', 'delivery_id', 'event', 'stage', 'count', 'reported_on', 'settles_on', 'measurement_definition']`.
- `secondary`: 2193 rows; columns `['report_id', 'delivery_id', 'metric', 'numerator', 'denominator', 'window_days', 'reported_on', 'settles_on']`.
- `ab_tests`: 210 rows; columns `['comparison_id', 'arm_id', 'delivery_id', 'assignment_method', 'changed_element', 'held_fixed', 'reported_on']`.
- `video_segments`: 594 rows; columns `['segment_report_id', 'delivery_id', 'segment_start_ms', 'segment_end_ms', 'playbacks_at_start', 'playbacks_at_end', 'cta_clicks', 'reported_on']`.

## Verified join strategy

1. `marketing_requests.case_id → case_scopes.case_id` (then use each returned `scope_id`).
2. `case_scopes.scope_id → delivery_report.scope_id`; retain eligible market/audience/placement and cap fields from scope.
3. `delivery_report.ad_id → ads.ad_id`; `ads.campaign_id` joins the shared brief and `ads.media_path` joins `dataset/media/`.
4. `delivery_report.delivery_id → outcome_reports.delivery_id` and `secondary_reports.delivery_id` where those columns exist; otherwise use the table's observed report key plus delivery/ad identifiers.
5. `ab_tests.comparison_id → ab_tests arms`, then arm delivery IDs → delivery report; compare only completed tests available by cutoff.
6. `video_segment_metrics.delivery_id → delivery_report.delivery_id` and media path through ads.

Cardinality must be checked per request: one case has many scopes; a scope has many deliveries; an ad has many deliveries; a delivery may have zero or multiple report snapshots. Do not join on campaign alone when a case/scope/delivery key exists.
