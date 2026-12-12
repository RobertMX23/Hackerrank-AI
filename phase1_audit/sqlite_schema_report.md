# SQLite schema report

All databases were opened using SQLite read-only URI connections.

## `dataset\ab_tests.sqlite`

| table | rows | columns | foreign keys | indexes |
|---|---|---|---|---|
| ab_tests | 210 | comparison_id:TEXT, arm_id:TEXT, delivery_id:TEXT, assignment_method:TEXT, changed_element:TEXT, held_fixed:TEXT, reported_on:TEXT | 0 | 1 |

### `ab_tests`

| name | type | not null | pk | null count |
|---|---|---|---|---|
| comparison_id | TEXT | 1 | 1 | 0 |
| arm_id | TEXT | 1 | 2 | 0 |
| delivery_id | TEXT | 1 | 3 | 0 |
| assignment_method | TEXT | 1 | 0 | 0 |
| changed_element | TEXT | 1 | 0 | 0 |
| held_fixed | TEXT | 1 | 0 | 0 |
| reported_on | TEXT | 1 | 0 | 0 |

Representative rows: `[{"arm_id": "arm_01", "assignment_method": "Arm A drew its control group at random from “new eligible iPhone customers”. Starbucks ran this ad in Boston on 2026-05-26.", "changed_element": "This is the Starbucks control in Boston. The caption opens with “On a tight break? Order in the Starbucks app and choose a pickup time at a participating store.” The button reads “Install Now”. Arm B contains the change. The attachment changed from video to text only.", "comparison_id": "ab-test_01", "delivery_id": "delivery_01", "held_fixed": "Both arms shared copy, CTA label, offer, audience, placement, delivery dates, and total arm spend. The Starbucks control ran on Facebook feed in Boston on 2026-05-26.", "reported_on": "2026-06-03"}, {"arm_id": "arm_02", "assignment_method": "Arm B received a randomized share of “new eligible iPhone customers”. Starbucks ran this ad in Boston on 2026-05-26.", "changed_element": "This is the Starbucks treatment in Boston. The caption opens with “On a tight break? Order in the Starbucks app and choose a pickup time at a participating store.” The button reads “Install Now”. The attachment changed from video to text only.", "comparison_id": "ab-test_01", "delivery_id": "delivery_02", "held_fixed": "Both arms shared copy, CTA label, offer, audience, placement, delivery dates, and total arm spend. The Starbucks treatment ran on Facebook feed in Boston on 2026-05-26.", "reported_on": "2026-06-03"}, {"arm_id": "arm_01", "assignment_method": "Arm A drew its control group at random from “adults in participating shops’ pickup areas”. CHAGEE ran this ad in Los Angeles on 2026-07-02.", "changed_element": "This is the CHAGEE control in Los Angeles. The caption opens with “Which tiramisu tea are you picking up? Choose Da Hong Pao oolong or matcha at a participating CHAGEE…” The ad has no CTA label. Arm B contains the change. The product image changed in both cup composition and featured flavor.", "comparison_id": "ab-test_32", "delivery_id": "delivery_517", "held_fixed": "Both arms shared audience, placement, caption, and total arm spend. The CHAGEE control ran on Facebook feed in Los Angeles on 2026-07-02.", "reported_on": "2026-07-12"}]`

## `dataset\ad_limits.sqlite`

| table | rows | columns | foreign keys | indexes |
|---|---|---|---|---|
| ad_limits | 792 | limit_id:TEXT, scope_id:TEXT, ad_id:TEXT, max_spend_usd:REAL, remaining_capacity:INTEGER, effective_on:TEXT, reported_on:TEXT, reason:TEXT | 0 | 1 |

### `ad_limits`

| name | type | not null | pk | null count |
|---|---|---|---|---|
| limit_id | TEXT | 1 | 1 | 0 |
| scope_id | TEXT | 1 | 0 | 0 |
| ad_id | TEXT | 1 | 0 | 0 |
| max_spend_usd | REAL | 0 | 0 | 0 |
| remaining_capacity | INTEGER | 0 | 0 | 774 |
| effective_on | TEXT | 1 | 0 | 0 |
| reported_on | TEXT | 1 | 0 | 0 |
| reason | TEXT | 1 | 0 | 0 |

Representative rows: `[{"ad_id": "ad_12", "effective_on": "2026-06-05", "limit_id": "ad-limit_01", "max_spend_usd": 55.0, "reason": "Boston operations cleared up to $55 of additional spend for this placement and variant.", "remaining_capacity": 12, "reported_on": "2026-06-05", "scope_id": "scope_110"}, {"ad_id": "ad_71", "effective_on": "2026-05-10", "limit_id": "ad-limit_02", "max_spend_usd": 0.0, "reason": "The creative names the other market's parlour.", "remaining_capacity": null, "reported_on": "2026-05-10", "scope_id": "scope_114"}, {"ad_id": "ad_74", "effective_on": "2026-05-10", "limit_id": "ad-limit_03", "max_spend_usd": 0.0, "reason": "The creative names the other market's parlour.", "remaining_capacity": null, "reported_on": "2026-05-10", "scope_id": "scope_114"}]`

## `dataset\ads.sqlite`

| table | rows | columns | foreign keys | indexes |
|---|---|---|---|---|
| ads | 221 | ad_id:TEXT, campaign_id:TEXT, ad_copy:TEXT, cta:TEXT, media_path:TEXT, ad_source:TEXT, brand:TEXT | 0 | 2 |

### `ads`

| name | type | not null | pk | null count |
|---|---|---|---|---|
| ad_id | TEXT | 1 | 1 | 0 |
| campaign_id | TEXT | 1 | 0 | 0 |
| ad_copy | TEXT | 0 | 0 | 3 |
| cta | TEXT | 0 | 0 | 18 |
| media_path | TEXT | 1 | 0 | 0 |
| ad_source | TEXT | 1 | 0 | 0 |
| brand | TEXT | 1 | 0 | 0 |

Representative rows: `[{"ad_copy": "Bring four eligible phones and see whether your household qualifies for the advertised AT&T unlimited plan. Review the terms before transferring your numbers.", "ad_id": "ad_28", "ad_source": "campaign", "brand": "AT&T", "campaign_id": "campaign_06", "cta": "Shop Now", "media_path": "media/att/bring-your-phone-still-1448495016928983.jpg"}, {"ad_copy": "Discover the Calico Critters Red Roof Cozy Cottage—your new home-sweet-home in Calico Village! 🏡✨", "ad_id": "ad_52", "ad_source": "campaign", "brand": "Barnes & Noble", "campaign_id": "campaign_11", "cta": "Shop now", "media_path": "media/barnes-and-noble/calico-critters-cozy-cottage-1540755104503237.mp4"}, {"ad_copy": "Long distance sisters = saying yes to any excuse to be together 🥹 Grateful she’s always down for the adventure!!", "ad_id": "ad_121", "ad_source": "campaign", "brand": "JBL", "campaign_id": "campaign_25", "cta": "Shop now", "media_path": "media/jbl/soundgear-sisters-getaway-1148597707925628.mp4"}]`

## `dataset\case_scopes.sqlite`

| table | rows | columns | foreign keys | indexes |
|---|---|---|---|---|
| case_scopes | 1239 | scope_id:TEXT, case_id:TEXT, country:TEXT, region:TEXT, audience:TEXT, platform:TEXT, channel:TEXT, device:TEXT, os:TEXT, language:TEXT, age_band:TEXT, eligible:INTEGER, max_spend_usd:REAL | 0 | 1 |

### `case_scopes`

| name | type | not null | pk | null count |
|---|---|---|---|---|
| scope_id | TEXT | 1 | 1 | 0 |
| case_id | TEXT | 0 | 0 | 45 |
| country | TEXT | 1 | 0 | 0 |
| region | TEXT | 0 | 0 | 0 |
| audience | TEXT | 1 | 0 | 0 |
| platform | TEXT | 1 | 0 | 0 |
| channel | TEXT | 1 | 0 | 0 |
| device | TEXT | 0 | 0 | 0 |
| os | TEXT | 0 | 0 | 0 |
| language | TEXT | 0 | 0 | 2 |
| age_band | TEXT | 0 | 0 | 0 |
| eligible | INTEGER | 0 | 0 | 45 |
| max_spend_usd | REAL | 0 | 0 | 593 |

Representative rows: `[{"age_band": "25–44", "audience": "working professionals considering a foldable phone", "case_id": "case_10", "channel": "facebook_feed", "country": "KR", "device": "mobile", "eligible": 0, "language": "ko-KR", "max_spend_usd": null, "os": "iOS", "platform": "Facebook", "region": "Seoul", "scope_id": "scope_01"}, {"age_band": "18+", "audience": "platform engineering leads", "case_id": "case_06", "channel": "facebook_feed", "country": "US", "device": "mobile", "eligible": 1, "language": "en-US", "max_spend_usd": 74.0, "os": "iOS", "platform": "Facebook", "region": "United States", "scope_id": "scope_02"}, {"age_band": "25–49", "audience": "internal developer-tooling and platform engineering teams", "case_id": "case_30", "channel": "facebook_feed", "country": "SG", "device": "desktop", "eligible": 0, "language": "en-SG", "max_spend_usd": null, "os": "web", "platform": "Facebook", "region": "Singapore", "scope_id": "scope_03"}]`

## `dataset\delivery_report.sqlite`

| table | rows | columns | foreign keys | indexes |
|---|---|---|---|---|
| delivery_report | 2155 | delivery_id:TEXT, scope_id:TEXT, delivery_date:TEXT, impressions:INTEGER, clicks:INTEGER, interactions:INTEGER, video_starts:INTEGER, spend_usd:REAL, ad_id:TEXT | 0 | 1 |

### `delivery_report`

| name | type | not null | pk | null count |
|---|---|---|---|---|
| delivery_id | TEXT | 1 | 1 | 0 |
| scope_id | TEXT | 1 | 0 | 0 |
| delivery_date | TEXT | 1 | 0 | 0 |
| impressions | INTEGER | 1 | 0 | 0 |
| clicks | INTEGER | 1 | 0 | 0 |
| interactions | INTEGER | 0 | 0 | 0 |
| video_starts | INTEGER | 0 | 0 | 1252 |
| spend_usd | REAL | 1 | 0 | 0 |
| ad_id | TEXT | 1 | 0 | 0 |

Representative rows: `[{"ad_id": "ad_13", "clicks": 168, "delivery_date": "2026-05-26", "delivery_id": "delivery_01", "impressions": 6400, "interactions": 245, "scope_id": "scope_110", "spend_usd": 72.0, "video_starts": 1040}, {"ad_id": "ad_12", "clicks": 132, "delivery_date": "2026-05-26", "delivery_id": "delivery_02", "impressions": 6400, "interactions": 164, "scope_id": "scope_110", "spend_usd": 72.0, "video_starts": null}, {"ad_id": "ad_13", "clicks": 193, "delivery_date": "2026-05-27", "delivery_id": "delivery_03", "impressions": 7550, "interactions": 271, "scope_id": "scope_29", "spend_usd": 90.0, "video_starts": 1180}]`

## `dataset\outcome_reports.sqlite`

| table | rows | columns | foreign keys | indexes |
|---|---|---|---|---|
| outcome_reports | 4571 | report_id:TEXT, delivery_id:TEXT, event:TEXT, stage:TEXT, count:INTEGER, reported_on:TEXT, settles_on:TEXT, measurement_definition:TEXT | 0 | 2 |

### `outcome_reports`

| name | type | not null | pk | null count |
|---|---|---|---|---|
| report_id | TEXT | 1 | 1 | 0 |
| delivery_id | TEXT | 1 | 0 | 0 |
| event | TEXT | 1 | 0 | 0 |
| stage | TEXT | 1 | 0 | 0 |
| count | INTEGER | 0 | 0 | 62 |
| reported_on | TEXT | 1 | 0 | 0 |
| settles_on | TEXT | 0 | 0 | 4509 |
| measurement_definition | TEXT | 0 | 0 | 4049 |

Representative rows: `[{"count": 25, "delivery_id": "delivery_01", "event": "attributed_new_install", "measurement_definition": null, "report_id": "outcome-report_01", "reported_on": "2026-05-29", "settles_on": null, "stage": "funnel"}, {"count": 12, "delivery_id": "delivery_01", "event": "first_fulfilled_attributed_app_order", "measurement_definition": null, "report_id": "outcome-report_02", "reported_on": "2026-05-29", "settles_on": null, "stage": "outcome"}, {"count": 25, "delivery_id": "delivery_02", "event": "attributed_new_install", "measurement_definition": null, "report_id": "outcome-report_03", "reported_on": "2026-05-29", "settles_on": null, "stage": "funnel"}]`

## `dataset\secondary_reports.sqlite`

| table | rows | columns | foreign keys | indexes |
|---|---|---|---|---|
| secondary_reports | 2193 | report_id:TEXT, delivery_id:TEXT, metric:TEXT, numerator:INTEGER, denominator:INTEGER, window_days:INTEGER, reported_on:TEXT, settles_on:TEXT | 0 | 2 |

### `secondary_reports`

| name | type | not null | pk | null count |
|---|---|---|---|---|
| report_id | TEXT | 1 | 1 | 0 |
| delivery_id | TEXT | 1 | 0 | 0 |
| metric | TEXT | 1 | 0 | 0 |
| numerator | INTEGER | 0 | 0 | 77 |
| denominator | INTEGER | 0 | 0 | 0 |
| window_days | INTEGER | 1 | 0 | 0 |
| reported_on | TEXT | 1 | 0 | 0 |
| settles_on | TEXT | 0 | 0 | 2116 |

Representative rows: `[{"delivery_id": "delivery_01", "denominator": 25, "metric": "seven_day_uninstall_rate", "numerator": 3, "report_id": "secondary-report_01", "reported_on": "2026-06-03", "settles_on": null, "window_days": 7}, {"delivery_id": "delivery_02", "denominator": 25, "metric": "seven_day_uninstall_rate", "numerator": 1, "report_id": "secondary-report_02", "reported_on": "2026-06-03", "settles_on": null, "window_days": 7}, {"delivery_id": "delivery_03", "denominator": 30, "metric": "seven_day_uninstall_rate", "numerator": 1, "report_id": "secondary-report_03", "reported_on": "2026-06-04", "settles_on": null, "window_days": 7}]`

## `dataset\video_segment_metrics.sqlite`

| table | rows | columns | foreign keys | indexes |
|---|---|---|---|---|
| video_segment_metrics | 594 | segment_report_id:TEXT, delivery_id:TEXT, segment_start_ms:INTEGER, segment_end_ms:INTEGER, playbacks_at_start:INTEGER, playbacks_at_end:INTEGER, cta_clicks:INTEGER, reported_on:TEXT | 0 | 1 |

### `video_segment_metrics`

| name | type | not null | pk | null count |
|---|---|---|---|---|
| segment_report_id | TEXT | 1 | 1 | 0 |
| delivery_id | TEXT | 1 | 0 | 0 |
| segment_start_ms | INTEGER | 1 | 0 | 0 |
| segment_end_ms | INTEGER | 1 | 0 | 0 |
| playbacks_at_start | INTEGER | 1 | 0 | 0 |
| playbacks_at_end | INTEGER | 1 | 0 | 0 |
| cta_clicks | INTEGER | 0 | 0 | 0 |
| reported_on | TEXT | 1 | 0 | 0 |

Representative rows: `[{"cta_clicks": 14, "delivery_id": "delivery_03", "playbacks_at_end": 690, "playbacks_at_start": 1180, "reported_on": "2026-05-28", "segment_end_ms": 3000, "segment_report_id": "video-segment_01", "segment_start_ms": 0}, {"cta_clicks": 36, "delivery_id": "delivery_03", "playbacks_at_end": 580, "playbacks_at_start": 690, "reported_on": "2026-05-28", "segment_end_ms": 4000, "segment_report_id": "video-segment_02", "segment_start_ms": 3000}, {"cta_clicks": 10, "delivery_id": "delivery_45", "playbacks_at_end": 390, "playbacks_at_start": 567, "reported_on": "2026-05-17", "segment_end_ms": 3100, "segment_report_id": "video-segment_03", "segment_start_ms": 0}]`
