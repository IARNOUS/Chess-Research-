# Statistical atlas — discovery data

Six additional descriptive figures from the immutable [Parts A–B archive](https://github.com/IARNOUS/Chess-Research-/tree/9992d17540a1b62a7978b853aff1ef7d474864c2/saved). These are visual derivatives of archived data, not additional model fits or external validation. The unit of analysis varies; see the individual captions.

## Moment geometry

![Moment geometry](figures/08_moment_geometry.svg)

Source: [band_statistics.csv](https://github.com/IARNOUS/Chess-Research-/blob/9992d17540a1b62a7978b853aff1ef7d474864c2/saved/outputs/november-diffusion-fit-49736504080/band_statistics.csv). 137 empirical and fitted cell-level moment pairs; dashed curve is the fixed-stage lower bound, not a universal inequality.

## Residual distribution

![Residual distribution](figures/09_residual_distribution.svg)

Source: [interval_cv.csv](https://github.com/IARNOUS/Chess-Research-/blob/9992d17540a1b62a7978b853aff1ef7d474864c2/saved/outputs/part-b-final-49742075811/interval_cv.csv). Two-mode residuals on 455 held-rating cells, using both equal-cell and archived weights. Bin width 0.05.

## Prediction calibration

![Prediction calibration](figures/10_prediction_calibration.svg)

Source: [interval_cv.csv](https://github.com/IARNOUS/Chess-Research-/blob/9992d17540a1b62a7978b853aff1ef7d474864c2/saved/outputs/part-b-final-49742075811/interval_cv.csv). Two modes and flexible predictions versus observations, 455 points per panel; equal point size, no target data.

## Grouped block distribution

![Grouped block distribution](figures/11_block_distribution.svg)

Source: [group_contrasts.csv](https://github.com/IARNOUS/Chess-Research-/blob/9992d17540a1b62a7978b853aff1ef7d474864c2/saved/outputs/part-b-blocks-49742865187/group_contrasts.csv). All 12 groups in each of four board rating bands. Horizontal jitter is cosmetic and median is unweighted.

## Termination composition

![Termination composition](figures/12_termination_distribution.svg)

Source: [control_counts.csv](https://github.com/IARNOUS/Chess-Research-/blob/9992d17540a1b62a7978b853aff1ef7d474864c2/saved/outputs/replication-49701536198/control_counts.csv). Eligible-stage category proportions normalized separately for each control; absolute denominator printed.

## Skill-sensitivity profiles

![Skill-sensitivity profiles](figures/13_sensitivity_profiles.svg)

Source: [gap_sensitivity_curves.csv](https://github.com/IARNOUS/Chess-Research-/blob/9992d17540a1b62a7978b853aff1ef7d474864c2/saved/outputs/part-b-joint-49739245394/gap_sensitivity_curves.csv). Selected rating bands, 3+0 board-only exploratory fitted diagnostic; not the final frozen model.

## Next visualization priority

The actual move-count probability mass function, survival function, and conditional duration distributions require aggregating the archived count histograms from the permanent checkpoint branch. Those counts were not loaded for this atlas; no game-level histogram or inferred raw density is presented here. Do not substitute a histogram of cell means for the game-duration distribution. Use the existing aggregate histograms, rather than downloading the original PGN again.

The [reproduction workflow](https://github.com/IARNOUS/Emergent-Statistical-Structure-and-Competing-Termination-Dynamics-in-Chess/actions/runs/49746278809) has now succeeded. The earlier paragraph describes the original atlas snapshot; exact empirical counts and five figures are now archived. See the [figure index](FIGURES.md#exact-empirical-duration-distributions--completed-november-archive).
