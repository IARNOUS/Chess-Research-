# Reproducible distribution figures

The [distribution plotting script](scripts/checkpoint_distributions.py) is a documentation-only derivative. It consumes the existing legacy aggregate histograms, never raw games, and does not run fits, alter frozen predictions or modify checkpoints.

## Reproduce

From an existing repository clone:

```sh
git worktree add --detach ../chess-november-checkpoints 175e276fcbc0aeb38c3dcd740acb1b6d8aebb3a7
python -m pip install numpy matplotlib
python research_support/scripts/checkpoint_distributions.py ../chess-november-checkpoints ./research_support/distribution_output_2026-11
```

The output directory must not exist. Keep generated output separate until the run completes and the figures are reviewed. Retain the source commit, output count tables and provenance JSON alongside the rendered figures. The source commit argument is a declared provenance field, not an automatic Git identity check: use the pinned checkout as above. Check the output count against 10,661,834 strict-gap decisive board games reported in Part A; the script also checks against the sum of the checkpoint counts independently of this reference.

## Outputs

| Output | Interpretation |
|---|---|
| duration_pmf | Near-equal-strength duration probability mass per ply |
| standardized_cdf | Empirical CDF of standardized duration by rating, a visual collapse diagnostic |
| duration_survival | Empirical survival P(T ≥ t), logarithmic y-axis |
| duration_rating_heatmap | Rating-conditional duration mass, 10-ply intervals and 200+ overflow |
| favorite_upset_pmf | Raw favorite/upset duration distributions, selected gap bins; unmatched |
| duration_counts.csv | Exact aggregated counts, including zero-ply games |
| duration_summary.csv | Sample sizes, means, standard deviations and zero-ply counts |
| provenance.json | Declared checkpoint commit, raw archive metadata and settings |

Figures are exported as SVG and PNG. The main population is the legacy 180+0 strict absolute gap <400, decisive board cohort; near-equal is raw absolute gap <50, as encoded by the extractor. Durations are plies, not full moves. The visualization support cutoff defaults to 2,400 per plotted group; the exact output counts retain lower-support groups. Favorite/upset plots select fully contained coarse gap bins and use raw rating favorite; they are neither color-adjusted nor matched by gap. No confidence intervals or formal tests are added. Do not infer distributional universality from visual CDF similarity.

## Status

Script added for future reproduction; the full 48-part archive was not downloaded or processed in this documentation pass. No new empirical distribution figures are claimed. The connector cannot directly stream the compressed histogram files into the local execution environment, so a clone/worktree or equivalent authorized execution environment is required. Runtime and full-archive output have not been verified yet.

Synthetic integrity test (not run in this documentation pass): `python research_support/scripts/test_checkpoint_distributions.py`.

## Completion update

The November [preservation run 49746278809](https://github.com/IARNOUS/Emergent-Statistical-Structure-and-Competing-Termination-Dynamics-in-Chess/actions/runs/49746278809) completed successfully, including the synthetic integrity test, checkpoint verification, exact counts and five plots in both formats. See [permanent output](https://github.com/IARNOUS/Emergent-Statistical-Structure-and-Competing-Termination-Dynamics-in-Chess/tree/7a0348cccd7137e0ffeba62ed92c8de7b32fc90f/paper-data/distributions). Earlier pending statements record the initial script-only snapshot.
