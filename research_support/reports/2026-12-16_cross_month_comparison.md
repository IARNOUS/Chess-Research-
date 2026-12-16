# October and November comparison atlas

Source cohorts: two distinct monthly archives, 190,542,021 raw games. November is discovery, October locked retrospective evaluation; both are subsequently development data for Model B. Pooled plots are descriptive, not another validation dataset.

The [reproduction workflow](../../.github/workflows/cross-month-figures.yml) reads the two pinned checkpoints and the archived merged inputs and evaluator results. It does not download raw games, change models, or access September. It verifies both checkpoint count ledgers and the merged archive checksum manifests. Source script: [cross_month_figures.py](../scripts/cross_month_figures.py).

## Figure groups

Each month (November, October), and a pooled count-summed cohort: duration PMF, standardized CDF, log survival, rating–duration heatmap, raw favorite/upset PMF. Exact duration count and summary CSVs accompany each group.

Matched cross-month comparisons: duration PMF, survival, standardized CDF, shared-scale rating–duration heatmaps and difference, total variation and KS distances, mean duration by rating, unmatched raw favorite/upset mean contrast, termination composition across six controls, matched observed interval response, and residual distributions. PNG and SVG versions, exact tables and provenance are saved on a dedicated `cross-month-figures-<run_id>` branch.

## Interpretation

Legacy duration cohort: 3+0, decisive normal board endings, strict absolute Elo gap below 400; near-equal subset below 50. Favorite/upset uses raw signed gap bins [−200,−50) and [50,200), not matched or color-adjusted. Minimum 2,400 observations in each displayed group. Durations are plies. The pooled cohort is formed by summing counts, not averaging monthly probability distributions. Matched distribution distances use the full integer support, without inferential significance claims. Termination composition uses the extended selected-control histogram denominator, not the legacy board-only denominator. Interval plots use the 450 locked common cells, November held-rating and October frozen predictions, which are different fit protocols; no refit. Missing support is not imputed.

Execution status: workflow definition and figure plan committed; verify run and permanent result branch before treating the plots as generated.
