# Phase 1 completion report

## Discovered

The complete source inventory was read; CSV metadata and duplicate/missing/date checks, every SQLite schema/table/row count/null summary, campaign brief extraction, media inventory, sample matching, logical join paths, temporal policy, and quality notes were generated.

## Uncertain

Some schemas use snapshot/report-specific identifiers and date names; the exact publication field must be selected from the generated schema report rather than inferred from a generic suffix. Media dimensions/durations are blank when optional local tooling is unavailable.

## Important relationships

Use `case_id` to scopes, `scope_id` to deliveries, `ad_id` to ads, `campaign_id` to briefs, and delivery/report/test keys at their observed granularities. Media paths are joined through the ad catalog.

## Temporal leakage risks

Future publication dates, incomplete observation windows, pending secondary reviews, and test results completed after `as_of` must not influence today’s allocation. Event date alone is insufficient.

## Hardest scenarios

Eligibility and scope caps, ad-specific limits, pending secondary metrics, partial windows, net fulfilled/product-value calculations, completed comparisons with multiple arms, and creative decisions requiring timestamp-level evidence.

## Phase 2 implications

Implement typed retrieval tools, cutoff-aware evidence objects, explicit eligibility/cap arithmetic, metric calculators with denominator status, comparison pooling rules, creative/media inspection, citations, and deterministic post-generation validation.

## Manual verification

Review any blank optional media metadata and confirm report publication columns/semantics before production use. No Phase 2 agent was implemented.
