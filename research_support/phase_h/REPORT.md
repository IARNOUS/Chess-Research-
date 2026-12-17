# Phase H — Emergent structure reframing and reviewer-response diagnostics

16 December 2026. All diagnostics use the three previously inspected exact histograms and original frozen predictions. No model parameter, gate, support selection or historical comparison has changed. No new archive or raw player identity acquisition. This is **post-lock** evidence, not a fresh confirmatory test.

## Results

- Zero-change interval baseline, identical 444 locked September contrasts: weighted MAE 0.07343212475, equal-cell MAE 0.08193059524. Model B 0.03454742758 (52.95% lower), empirical-50 0.03031290222. See `locked_interval_baselines.csv`.
- Recomputed all 444 archived September observed slopes and weights from exact histograms with archived 870 frozen keys, mirrored support, per-window/per-sign >=100 decisive games, >=6 signed gaps. Slope disagreement <1e-6 (solver tolerance), identical weights; then intersect mirrored qualifying gaps with October (443 surviving intervals). Refit each observed slope on common gaps. October-to-September observed difference has September-weighted MAE 0.03426465597 and equal-cell MAE 0.05334567433. This is a descriptive repeatability scale, not an irreducible noise floor or identically supported score.
- Exact-ply near-equal board-decisive skewness by control: all three months, common rating bands with >=2400 eligible board games in each month, game-weighted within-band skewness. Clock share is clock wins/draws among all positive-length near-equal games within the same bands. 3+0 roughly .818--.823 skew / 26.6--26.9% clock. 10+5 .922--.934 skew / 9.8--10.1% clock. Less severe clock selection does not eliminate low skewness; no claim of a fully fitted censoring-aware model or rejection of all diffusion.
- Selection-only diagnostic, 16--20 vs 46--50 full moves: use Phase F common support across six time specifications and three months, baseline November weights. For each signed gap and category estimate win probability from November's pooled early/late observations with Jeffreys half-count per outcome. Hold that rate constant; apply actual month/window/category shares; compute mirrored finite-gap response. Color-center relaxed version fixes the November half-logit difference of the two signs while fitting a nuisance intercept separately per month, window and category to combined wins across signs. Both reproduce all six signs in the selected 3+0 rating bands, but do not match magnitudes; the relaxed null also uses target outcomes and is descriptive, not a predictive validation. Lower band observed positive contrasts .03211/.02115/.01371 vs strict .00489/.00552/.00479. Higher band -.05077/-.00851/-.06480 vs -.03332/-.03272/-.03352. A reversal of the aggregate signs does not establish a physical transition or changed individual skill. Full all-control/band and gap-level results are retained.
- Existing parity audit uses exact final plies; clock and mate outcomes are almost perfectly tied to last-mover parity, not an exogenous covariate. Full-move and alternative pairings, color-center checks and finer rating bands are retained from Phase F. No new claim of eliminating parity effects.

## Reproduction

Use the three exact extended histograms (same hash-pinned files as Phases F/G), original frozen B JSON, locked September comparison intervals and Phase F `time_common_cells.csv`; compressed result tables can be decompressed before running.

```
python response_audit.py HIST_ROOT FROZEN_JSON SEPT_INTERVALS PHASE_F_TIME_CELLS OUT
python figures.py FIGURES OUT PHASE_G_RESULTS
```

All input hashes recorded in `results/input_sha256.json`. The new manuscript treats the simple diffusion comparisons as benchmarks, the two-mode form as a descriptive basis and Model B as a flexible benchmark. Kitagawa (1955), Merritt & Clauset (2014), Chacoma & Billoni (2025) and Sunde et al. (2026) clarify novelty and context. No raw player identifiers are published.

## Open before submission

Confirm original predecessor authorship, title, permission/appropriate citation; independent code and mathematical review; 28-game strict-gap selection mismatch; dependence-aware inference (pilot prepared but not run, full-month inference requires a verified full stream); genuinely forward December validation after archive release. Clock-censoring-aware first-passage modeling and mechanistic simulation become optional extensions unless a strong rejection/mechanistic claim is pursued. The current manuscript claims neither. The conditional composition-only benchmark is deliberately not a fully generative model.
