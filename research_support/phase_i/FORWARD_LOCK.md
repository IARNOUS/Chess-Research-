# Phase I — prospective December validation lock

16 December 2026 (before December's complete monthly archive is available). These tests were chosen after the Phase I retrospective comparison, which was designed after September/October inspection. December is the next intended genuinely forward monthly test. No inspection of December data has been performed here.

## Fixed models and estimands

Freeze the November-only support and exact prediction table `results/forward_frozen_predictions.csv.gz` (uncompressed CSV SHA-256 33722c20fbc346033b2c7cf50ea4d746958e558694931bff6b14e0a365e40a02). The table has 13,554 rows: 3,012 pair and 10,542 seven-bin rows, covering 251 mirrored gap pairs and 49 control/rating strata in each dataset. Each row gives fixed November weights and category shares/rates for the specified sign, category and duration. The 50-game backoff weight, support criterion, bins and gap grouping are fixed. Do not tune, refit, filter groups by target minimum counts, or replace failed groups on December. Any zero signed-window total makes the full pair/curve estimand unavailable and is explicitly reported. Record exact archive provenance, compressed stream and histogram digests, use original extraction/filtering, and check coverage. No player identity publication.

## Three directional checks (not p-value tests)

1. **Collective pair response:** frozen composition-only weighted group contrast MAE < no duration-change MAE (pair, 49 groups).
2. **Pooled seven-bin winner probability:** frozen composition + within-category time (shrinkage 50) lower pooled winner NLL than frozen composition-only on the same decisive games.
3. **Category-conditional seven-bin winner probability:** November time-varying category shrinkage 50 lower category-conditional winner NLL than November time-constant category model, on identical games.

Report all directions and magnitudes, equal-group MAE, per-control results, signed-agreement rates, sample sizes, and all fixed candidate outcomes, including frozen full response even if competitive. Failure does not trigger refitting, exclusions or changes to comparisons. These are practical directional tests; they do not imply statistical significance, and no effect-size cutoff is imposed. Category-conditional scores explicitly use realized ending categories; pooled scores use realized duration but not target categories. None constitute pre-game winner forecasts. Existing A/B freezes are separate and unchanged.

Use the exact prediction table as read-only input:
```
python evaluate_forward.py VERIFIED_DECEMBER_HISTOGRAM results/forward_frozen_predictions.csv.gz DECEMBER_OUTPUT --expected-sha256 VERIFIED_HISTOGRAM_SHA256 --label 2026-12
```
The evaluator verifies the histogram hash, reads the compressed table, tests support integrity, and records scores/coverage plus a receipt; it never fits a model. Before running, verify the compressed prediction artifact SHA-256 against SHA256SUMS and decompressed SHA-256 stated above. October/September replays are software verification, not additional independent tests.
