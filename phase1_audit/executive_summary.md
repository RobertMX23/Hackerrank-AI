# Executive summary

The dataset contains 500 scored requests across 30 campaigns, 8 SQLite evidence stores, 30 campaign briefs, and 88 media assets. The core evidence path is case → scope → delivery → ad/brief, with outcome, secondary, comparison, and video-segment evidence attached at delivery/test level.

The main reliability risk is temporal leakage: publication/availability must be checked against each request's `as_of`, independently of event and observation dates. Secondary reports can remain pending while primary outcome evidence is available, and a completed comparison must be cutoff-safe.

See the schema, relationship, temporal, sample, media, and data-quality reports for row-level details and uncertainties.
