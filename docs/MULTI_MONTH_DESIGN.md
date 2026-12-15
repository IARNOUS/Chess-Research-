# Multi-month research design (2026-12-15)

Goal: distinguish robust population-level termination statistics from features of a single month, rating pool, or clock format. The supplied manuscript uses November 2026 180+0; credit its empirical results explicitly. More games alone are not novelty.

Official archive: https://database.lichess.org/standard/ . Available Jan–Nov 2026, 325.3 GB compressed in total (decimal GB). November 30.89 GB, October 30.98 GB, September 29.22 GB, June 28.24 GB. The approximate one-billion-game total extrapolates from November; exact counts must be measured or verified, not treated as results.

## Staged design
1. November 2026: independent exact replication, selection/parser audit, model development. Do not start mass extraction before baseline is validated.
2. October and September 2026: lock analysis definitions and candidate models on November; predict October and September without re-estimating parameters for the primary test. Report month-specific results and separate recalibrated fits as secondary analysis. Same players may recur; chronological holdout does not mean player independence.
3. Earlier epochs: select January 2026 and November 2025 to test time/season effects. Consider extending to all completed 2026 months if initial validation warrants cost. Keep results by month; pooling is secondary.
4. Clock generalization: use commonly populated standard time controls (e.g. 60+0, 180+0, 180+2, 300+0, 600+0, 600+5). Audit availability and sample size before inclusion. Parse all selected controls during each archive pass, with a time-control column; no repeated raw downloads per control. Rating pools differ by speed class; stratify and do not assume comparable absolute rating scales.
5. Longer-horizon expansion (e.g. 2018–2026, representative months) only after method and cost review.

## Primary tests
- Full standardized length CDFs: predefine common-support/quantile and Wasserstein distances, maximum CDF deviations and uncertainty. Estimate location/scale from training months for prediction; separately permit within-month standardization to assess shape only. Compare against sampling variability and meaningful effect tolerances rather than merely p-values.
- Joint outcome/time distribution and cross-gap restrictions; held-out joint log score against common discrete observation baselines. Report effect magnitudes, calibration and tail residuals.
- Upset reversal: separate checkmate and resignation, clock and draw; estimate the within-cause and composition components. Final SAN checkmate notation is a candidate label, audit via legal-move parser. Do not infer mate from result parity. Treat termination causes explicitly.
- Temporal robustness: estimate rating-dependent slopes and reversal location per month; quantify between-month dispersion and changes rather than assuming stationarity.
- Dependence: repeated players, time controls and changing rating pools. Use privacy-preserving player-cluster or temporal-block summaries in a revised extractor where feasible; no public player identifiers. Months not independent cohorts. Large sample size cannot fix systematic bias.
- Microscopic validation: use a stratified random game sample with reproducible engine evaluation; user-analyzed games alone may be selected. Compare candidate mechanisms using at-risk denominators.

## Pipeline constraints
Existing src/parse.cpp is restricted to 180+0 and src/analyze.py hardcodes November benchmark counts. It cannot yet perform the all-control design; refactor to use month/control-specific output and benchmarks (November only), retain terminal cause and ideally clock/material features. Reuse aggregated artifacts and verify each source checksum. Preserve provenance per month and extractor version. Test new parser on synthetic and independently parsed real samples. Use bounded concurrency and avoid excess requests to Lichess. Current main run remains active; no extra archive job launched in this design update. Do not treat estimated data size or candidate analyses as completed research.
