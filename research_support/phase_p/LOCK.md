# Phase P: frozen September 2025 archive holdout

Locked December 18, 2026 (ET), before acquisition or evaluation of the target archive. Ibrahim Arnous confirmed that neither author had analyzed this month. The available development record lists January, September, October and November 2026. The target month was selected deterministically, not by comparing outcomes: the first eight hex digits (ba7a3cf0) of the previously frozen Phase N gradient SHA-256, interpreted as an unsigned integer 3128573168, modulo 12 plus 1, give month 9 of 2025. No other 2025 archive is to be substituted after observing results.

Source: https://database.lichess.org/standard/lichess_db_standard_rated_2025-09.pgn.zst
Official archive listing: 87,049,890 games (28.3 GB). Historical development data: 374,763,205 raw games. This is a previously uninspected historical archive, held out by analysis order, not a prospective future-month prediction, independent player population, or external platform.

## Unchanged tests

The exact original Phase N and O acceptance locks under ../phase_o/frozen/ govern both primary tests. September 2025 replaces December 2026 as the required held-out evaluation because submission is planned by the end of December 2026. December 2026 remains an optional later replication; original lock files are preserved. Legacy A/B/I/J protocols remain part of the development record, not additional primary requirements of Phase P.

A. Shared board-ending scalar transfer: same November-fitted coefficients, anchors, common support, 42 groups, weights, comparator and 420 frozen rows. Shared TV S <= 0.040, S minus local TV L <= 0.010, and shared scalar beats anchor-only in all six controls. Report every model and per-control score. No refitting.

B. Board and clock winner-response gradients: original 1,344 coefficients, primary ceil(plies/2), early 11–20 and late 41–50, seven rating bands and eight gap bins. Equal-control pooled board gradient <= -0.001, pooled clock gradient >= +0.001, at least five of six control signs correct per channel, and both 97.5% dyadic normal intervals exclude zero in the expected direction. Exact global endpoint-minus-dyad covariance and minimum 25 games per cell. Missing support or invalid covariance is unresolved. Report all twelve gradients, deviations from all four development estimates, pooled intervals, player halves (descriptive), and every original floor/ceil, earlier/primary/later, and cause sensitivity. Sensitivity windows are 6–15/36–45, 11–20/41–50, and 16–25/46–55. No diagnostic replaces a primary result.

Both gates must pass for the joint headline; every unfavorable result is retained. No primary target refit, threshold changes, window changes, or target choice changes. Each gate may independently pass, fail or be unresolved. We distinguish a numerical replication from causal explanation and from a universal law. The analysis is conditional on realized duration and channel. Shared players across months may remain. All raw data and player-level intermediates stay in the ephemeral GitHub runner; only aggregate results and non-identifying provenance are published.

The compressed archive is pinned by byte length and stable HTTP validator, each range verified against its own SHA-256 and the full compressed SHA-256 recorded. The official raw game count must match both parsers, and decisive outcome counts must independently match exactly in all primary cells. A computed stream hash is not an independently published official checksum.
