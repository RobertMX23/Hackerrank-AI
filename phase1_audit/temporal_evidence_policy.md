# Temporal evidence policy

1. Use request `as_of` as the hard availability cutoff.
2. Require report publication/availability <= `as_of`; do not use future reports.
3. Distinguish event date, observation window, confirmation date, and publication date.
4. Mark a result `confirmed` only when the report is published and its required observation window is complete by cutoff; otherwise use `partial_window`, `pending`, or `unavailable`.
5. A primary report may be usable while a secondary report remains pending; preserve that uncertainty and never infer a pass.
6. A completed A/B test is usable only if its comparison result and relevant arm reports are available by cutoff.
7. Proposed tests are future plans; they cannot change today's allocation and must check both-arm cost, remaining budget, and deadline feasibility.

See `temporal_analysis.md` for executable SQL examples.
