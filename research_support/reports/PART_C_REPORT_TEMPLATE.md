# Part C external validation — report template

**Status: unfilled template, not results.** Copy to a new dated file for each external target. Do not edit the original lock or the Parts A–B report.

Target month: TBD | Evaluation run: TBD | Extraction run: TBD | Source digest: TBD | Code commit: TBD | Frozen parameter digest: TBD | Artifact and permanent snapshot: TBD.

## Coverage (evaluate first)

| Measure | Locked minimum | Observed | Status |
|---|---:|---|---|
| Eligible target games covered | 95% | TBD | TBD |
| Locked interval cells covered | 80% | TBD | TBD |
| November reference weight covered | 90% | TBD | TBD |

## Primary gate

| Criterion | Locked tolerance | Observed | Status |
|---|---:|---|---|
| Mark NLL gain over constant | ≥0.00005 | TBD | TBD |
| Mark NLL gain over single | ≥0.000025 | TBD | TBD |
| Mark NLL excess over flexible | ≤0.00002 | TBD | TBD |
| Weighted interval MAE | ≤0.08 | TBD | TBD |
| Weighted sign agreement | ≥65% | TBD | TBD |
| MAE gain over single | ≥0.005 | TBD | TBD |

All six required, subject to coverage; failed coverage means inconclusive. Use evaluator outputs, not re-estimated gates.

## Secondary checks

Hazard joint NLL excess over empirical ≤0.015 (tolerance). 3+0 checkmate equal-band averages across 2000–2200 and 2200–2400: 13–28 forecast +0.059004; 28–48 forecast −0.031315. Both bands must be supported per interval. Record observed and predicted means. No external diffusion-superiority claim from this evaluator.

## Figures to prepare once results exist

Observed vs locked predicted slope (identity line); residuals by rating/control/cause; coverage heatmap; six primary metrics versus thresholds; interval sign agreement and support. Preserve units, denominators, and missingness. Do not draw simulated observations as data.

## Conclusion and disposition

TBD: pass / fail / inconclusive; limitations; anomalies; source links; whether untouched confirmation is warranted. October is retrospective transfer, not prospective chronological prediction; do not tune and call October confirmatory.
