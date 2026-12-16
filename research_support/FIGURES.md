# Figure atlas — November discovery and frozen forecasts

All charts are derived from the immutable [analytical archive](https://github.com/IARNOUS/Chess-Research-/tree/9992d17540a1b62a7978b853aff1ef7d474864c2/saved) or the [locked predictions](https://github.com/IARNOUS/Chess-Research-/blob/57776d8498c784c32513abe30cdfe5b113687e85/predictions/part_c_intervals.csv). No target observations are included. SVG figures use archived values directly, rounded only for display. They are documentation derivatives, not new model fits.

## Replication cohort

![Replication cohort](figures/01_selection.svg)

Source: [replication_counts.csv](https://github.com/IARNOUS/Chess-Research-/blob/9992d17540a1b62a7978b853aff1ef7d474864c2/saved/outputs/replication-49701536198/replication_counts.csv). The strict gap-cutoff discrepancy remains 28 games.

## Upset-duration reversal

![Upset-duration reversal](figures/02_duration_reversal.svg)

Source: [termination_summary.csv](https://github.com/IARNOUS/Chess-Research-/blob/9992d17540a1b62a7978b853aff1ef7d474864c2/saved/outputs/november-termination-49736277443/termination_summary.csv). Plots bands 600–2600 Elo (centers 700–2500); total = within + composition. No causal interpretation.

## Outcome-duration interaction

![Outcome-duration interaction](figures/03_outcome_coupling.svg)

Source: [coupling_coefficients.csv](https://github.com/IARNOUS/Chess-Research-/blob/9992d17540a1b62a7978b853aff1ef7d474864c2/saved/outputs/november-coupling-49736277443/coupling_coefficients.csv). Nominal ±1 SE only; repeated-player dependence remains uncorrected.

## Winner-model comparison

![Winner-model comparison](figures/04_model_comparison.svg)

Source: [interval_summary.csv](https://github.com/IARNOUS/Chess-Research-/blob/9992d17540a1b62a7978b853aff1ef7d474864c2/saved/outputs/part-b-final-49742075811/interval_summary.csv). Rating-fold conditional mark NLL from [final_summary.csv](https://github.com/IARNOUS/Chess-Research-/blob/9992d17540a1b62a7978b853aff1ef7d474864c2/saved/outputs/part-b-final-49742075811/final_summary.csv); constant sign fraction omitted as numerically uninformative.

## Fixed-boundary benchmark

![Fixed-boundary benchmark](figures/05_diffusion_benchmark.svg)

Source: [diffusion_summary.csv](https://github.com/IARNOUS/Chess-Research-/blob/9992d17540a1b62a7978b853aff1ef7d474864c2/saved/outputs/part-b-diffusion-49742358129/diffusion_summary.csv). Same support within this comparison; not a target-month test.

## Frozen prediction map

![Frozen prediction map](figures/06_frozen_prediction_map.svg)

Source: [part_c_intervals.csv](https://github.com/IARNOUS/Chess-Research-/blob/57776d8498c784c32513abe30cdfe5b113687e85/predictions/part_c_intervals.csv). Only 18–48 contrast is displayed; all 455 locked rows remain in the original CSV. Cells without locked support are grey.

## Archive-block sensitivity

![Archive-block sensitivity](figures/07_block_sensitivity.svg)

Source: [block_summary.csv](https://github.com/IARNOUS/Chess-Research-/blob/9992d17540a1b62a7978b853aff1ef7d474864c2/saved/outputs/part-b-blocks-49742865187/block_summary.csv). Four selected rating bands; same-sign fractions are descriptive, not independent-player uncertainties.

## Original archived figures

- [coupling.png](https://github.com/IARNOUS/Chess-Research-/blob/9992d17540a1b62a7978b853aff1ef7d474864c2/saved/outputs/november-coupling-49736277443/coupling.png)
- [drift_comparison.png](https://github.com/IARNOUS/Chess-Research-/blob/9992d17540a1b62a7978b853aff1ef7d474864c2/saved/outputs/november-diffusion-fit-49736504080/drift_comparison.png)
- [kurtosis_test.png](https://github.com/IARNOUS/Chess-Research-/blob/9992d17540a1b62a7978b853aff1ef7d474864c2/saved/outputs/november-diffusion-fit-49736504080/kurtosis_test.png)
- [skew_test.png](https://github.com/IARNOUS/Chess-Research-/blob/9992d17540a1b62a7978b853aff1ef7d474864c2/saved/outputs/november-diffusion-fit-49736504080/skew_test.png)
- [upset_reversal.png](https://github.com/IARNOUS/Chess-Research-/blob/9992d17540a1b62a7978b853aff1ef7d474864c2/saved/outputs/november-diffusion-fit-49736504080/upset_reversal.png)
- [equal_cv.png](https://github.com/IARNOUS/Chess-Research-/blob/9992d17540a1b62a7978b853aff1ef7d474864c2/saved/outputs/replication-49701536198/equal_cv.png)
- [equal_kurtosis.png](https://github.com/IARNOUS/Chess-Research-/blob/9992d17540a1b62a7978b853aff1ef7d474864c2/saved/outputs/replication-49701536198/equal_kurtosis.png)
- [equal_mean.png](https://github.com/IARNOUS/Chess-Research-/blob/9992d17540a1b62a7978b853aff1ef7d474864c2/saved/outputs/replication-49701536198/equal_mean.png)
- [equal_skew.png](https://github.com/IARNOUS/Chess-Research-/blob/9992d17540a1b62a7978b853aff1ef7d474864c2/saved/outputs/replication-49701536198/equal_skew.png)

## Additional statistical figures

See the [statistical atlas](STATISTICAL_ATLAS.md) for moment geometry, residual distributions, prediction calibration, grouped block variability, termination composition, and exploratory skill-sensitivity profiles.

## Exact empirical duration distributions — completed November archive

Five additional plots generated by the verified checkpoint workflow are preserved in [the permanent November paper-data branch](https://github.com/IARNOUS/Emergent-Statistical-Structure-and-Competing-Termination-Dynamics-in-Chess/tree/7a0348cccd7137e0ffeba62ed92c8de7b32fc90f/paper-data/distributions). Source: 48 verified checkpoint parts; 10,661,834 strict-gap decisive board games across the legacy cohort. The plotted near-equal and favorite/upset subcohorts have their own denominators, retained in the archived counts and summaries.

- [Empirical duration PMF](https://github.com/IARNOUS/Emergent-Statistical-Structure-and-Competing-Termination-Dynamics-in-Chess/blob/7a0348cccd7137e0ffeba62ed92c8de7b32fc90f/paper-data/distributions/duration_pmf.png) ([SVG](https://github.com/IARNOUS/Emergent-Statistical-Structure-and-Competing-Termination-Dynamics-in-Chess/blob/7a0348cccd7137e0ffeba62ed92c8de7b32fc90f/paper-data/distributions/duration_pmf.svg))
- [Standardized CDF (visual collapse diagnostic)](https://github.com/IARNOUS/Emergent-Statistical-Structure-and-Competing-Termination-Dynamics-in-Chess/blob/7a0348cccd7137e0ffeba62ed92c8de7b32fc90f/paper-data/distributions/standardized_cdf.png) ([SVG](https://github.com/IARNOUS/Emergent-Statistical-Structure-and-Competing-Termination-Dynamics-in-Chess/blob/7a0348cccd7137e0ffeba62ed92c8de7b32fc90f/paper-data/distributions/standardized_cdf.svg))
- [Log-scale survival](https://github.com/IARNOUS/Emergent-Statistical-Structure-and-Competing-Termination-Dynamics-in-Chess/blob/7a0348cccd7137e0ffeba62ed92c8de7b32fc90f/paper-data/distributions/duration_survival.png) ([SVG](https://github.com/IARNOUS/Emergent-Statistical-Structure-and-Competing-Termination-Dynamics-in-Chess/blob/7a0348cccd7137e0ffeba62ed92c8de7b32fc90f/paper-data/distributions/duration_survival.svg))
- [Rating–duration probability heatmap](https://github.com/IARNOUS/Emergent-Statistical-Structure-and-Competing-Termination-Dynamics-in-Chess/blob/7a0348cccd7137e0ffeba62ed92c8de7b32fc90f/paper-data/distributions/duration_rating_heatmap.png) ([SVG](https://github.com/IARNOUS/Emergent-Statistical-Structure-and-Competing-Termination-Dynamics-in-Chess/blob/7a0348cccd7137e0ffeba62ed92c8de7b32fc90f/paper-data/distributions/duration_rating_heatmap.svg))
- [Unmatched favorite/upset PMF](https://github.com/IARNOUS/Emergent-Statistical-Structure-and-Competing-Termination-Dynamics-in-Chess/blob/7a0348cccd7137e0ffeba62ed92c8de7b32fc90f/paper-data/distributions/favorite_upset_pmf.png) ([SVG](https://github.com/IARNOUS/Emergent-Statistical-Structure-and-Competing-Termination-Dynamics-in-Chess/blob/7a0348cccd7137e0ffeba62ed92c8de7b32fc90f/paper-data/distributions/favorite_upset_pmf.svg))

## October validation and Model B development

### Primary gate

![Primary gate](figures/14_october_primary_gate.svg)

### October calibration

![October calibration](figures/15_october_calibration.svg)

### October residuals

![October residuals](figures/16_october_residuals.svg)

### Secondary directional failure

![Secondary directional failure](figures/17_october_directional_failure.svg)

### Model B development MAE

![Model B development MAE](figures/18_model_b_development_mae.svg)

### Duration/cause comparison

![Duration/cause comparison](figures/19_model_b_hazard_comparison.svg)

Sources and scope: [October report](reports/2026-12-16_october_validation.md), [Model B report](reports/2026-12-16_model_b_development.md). No new fits.

## Monthly and combined atlas

[October, November and pooled comparison report](reports/2026-12-16_cross_month_comparison.md) — new archival plotting workflow, with exact data and common-support comparisons.

## Completed two-month atlas

[Permanent atlas](https://github.com/IARNOUS/Emergent-Statistical-Structure-and-Competing-Termination-Dynamics-in-Chess/tree/509d6f5c1cda89d1ab403a64014820050790874a/month-figures) · [provenance](https://github.com/IARNOUS/Emergent-Statistical-Structure-and-Competing-Termination-Dynamics-in-Chess/blob/509d6f5c1cda89d1ab403a64014820050790874a/month-figures/provenance.json) · [checksums](https://github.com/IARNOUS/Emergent-Statistical-Structure-and-Competing-Termination-Dynamics-in-Chess/blob/509d6f5c1cda89d1ab403a64014820050790874a/month-figures/SHA256SUMS). Run 49862955850 succeeded; 25 plots in PNG and SVG plus underlying CSVs. Verified legacy decisive-board counts: November 10,661,834; October 10,859,218; pooled 21,521,052. Raw count 190,542,021 is not the plot denominator.

| Group | Permanent folder |
|---|---|
| November | [Five plots and exact counts](https://github.com/IARNOUS/Emergent-Statistical-Structure-and-Competing-Termination-Dynamics-in-Chess/tree/509d6f5c1cda89d1ab403a64014820050790874a/month-figures/november) |
| October | [Five plots and exact counts](https://github.com/IARNOUS/Emergent-Statistical-Structure-and-Competing-Termination-Dynamics-in-Chess/tree/509d6f5c1cda89d1ab403a64014820050790874a/month-figures/october) |
| Pooled | [Five plots and exact counts](https://github.com/IARNOUS/Emergent-Statistical-Structure-and-Competing-Termination-Dynamics-in-Chess/tree/509d6f5c1cda89d1ab403a64014820050790874a/month-figures/pooled) |
| Direct comparison | [Ten plots and comparison tables](https://github.com/IARNOUS/Emergent-Statistical-Structure-and-Competing-Termination-Dynamics-in-Chess/tree/509d6f5c1cda89d1ab403a64014820050790874a/month-figures/cross_month) |

## Final frozen Model B figures

### Final B development MAE

![Final B development MAE](figures/20_model_b_final_mae.svg)

### Mark gain

![Mark gain](figures/21_model_b_mark_gain.svg)

### Selection trade-off

![Selection trade-off](figures/22_model_b_selection.svg)

### Termination gain decomposition

![Termination gain decomposition](figures/23_model_b_termination_gain.svg)

### Frozen comparative forecasts

![Frozen comparative forecasts](figures/24_frozen_ab_predictions.svg)

### High-rating directional forecasts

![High-rating directional forecasts](figures/25_frozen_directional_forecasts.svg)

See [final Model B handoff](reports/2026-12-16_model_b_frozen.md) for provenance. Forecast figures contain no September outcomes.
