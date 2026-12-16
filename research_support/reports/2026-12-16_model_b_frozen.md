# Final frozen Model B — documentation handoff

Status: **development complete, parameter freeze and training-only software verification successful; external confirmation not yet available**. The authoritative [October and Model B scientific report](../../archive/OCTOBER_MODEL_B_RESEARCH_REPORT.md) and [artifact index](../../archive/OCTOBER_MODEL_B_ARTIFACTS.tsv) remain intact. Model A/B labels are independent of research stages A/B.

## Model lineage

Model A is November-only and remains unchanged. A-refit is the same 46-coefficient mark design trained on both months; B-clock is the 76-coefficient nonlinear clock-rescaled backbone. Final B adds an affine gap-logit residual with positive ridge and rating-only graph regularization (dimension 2, ridge 100, duration penalty 0, rating penalty 500), and a weak normalized duration/cause tilt. These are semiparametric corrections, not evidence for new physical relaxation modes. The graph-smoothed corrected field need not obey the original two-mode ODE.

## Development results

| Fold type | B mark NLL gain vs A-refit | A-refit interval MAE | B interval MAE | B sign agreement |
|---|---:|---:|---:|---:|
| month | 0.000486521 | 0.050523 | 0.033991 | 85.90% |
| rating | 0.000442477 | 0.047920 | 0.035034 | 84.00% |
| gap | 0.000499872 | 0.050556 | 0.035759 | 85.78% |

![Final interval MAE](../figures/20_model_b_final_mae.svg)

![Mark gain](../figures/21_model_b_mark_gain.svg)

![Selection objective](../figures/22_model_b_selection.svg)

Source: [anisotropic summary](https://github.com/IARNOUS/Emergent-Statistical-Structure-and-Competing-Termination-Dynamics-in-Chess/blob/4b336be175fc3d85b0ef73b1eb88a3bcf2ee766d/results/smooth_summary.csv). Means over development folds, not untouched external results. Empirical 50/200 have lower cross-month MAE than selected B; local affine has slightly better month/gap mark NLL. B wins the committed three-type selection objective, not every metric. The weak termination tilt improves interpolated empirical only by roughly 0.00005 nats/game; the larger gain over original hazard includes the empirical baseline change.

![Termination gain](../figures/23_model_b_termination_gain.svg)

## Frozen predictions and protocol

[Immutable frozen model](https://github.com/IARNOUS/Emergent-Statistical-Structure-and-Competing-Termination-Dynamics-in-Chess/tree/601e5dd1d9c031bd7b5401ff32f2265fc890bb8c/results), [455 numerical contrasts](../../archive/model_b_v1_predictions.csv), [selection and hashes](../../archive/model_b_v1_selection.json), [locked B protocol](../../docs/MODEL_B_LOCK.md), [original A protocol](../../docs/PART_C_LOCK.md). Verified that the main-branch prediction and selection copies are text-identical to the frozen branch and contain 455 rows. The earlier software workflow [49867747448](https://github.com/IARNOUS/Emergent-Statistical-Structure-and-Competing-Termination-Dynamics-in-Chess/actions/runs/49867747448) reports successful hash, normalization and scoring checks; this documentation pass did not independently hash the large parameter JSON.

![A versus B predictions](../figures/24_frozen_ab_predictions.svg)

![Directional forecasts](../figures/25_frozen_directional_forecasts.svg)

September compares A, A-refit, B-clock, B and empirical 50/200 on original support. B primary thresholds versus A-refit: mark gain >=0.0002 nats/decisive game; joint gain >=0.005 nats/all game; interval MAE gain >=0.005; sign >=65%. Coverage gates 95% games, 80% cells, 90% November reference weight. A's original six criteria and directional secondary stay unchanged. September staged extraction [49868527002](https://github.com/IARNOUS/Emergent-Statistical-Structure-and-Competing-Termination-Dynamics-in-Chess/actions/runs/49868527002) completed successfully; comparative evaluation pending. [Extraction handoff](2026-12-16_september_extraction.md). No September outcome data read by documentation agent. No model refits or threshold changes.

## Original development artifacts

- [First development](https://github.com/IARNOUS/Emergent-Statistical-Structure-and-Competing-Termination-Dynamics-in-Chess/tree/247d849d50794718380cfb74dfb70d07f383c54a/results)
- [Structured residual](https://github.com/IARNOUS/Emergent-Statistical-Structure-and-Competing-Termination-Dynamics-in-Chess/tree/a57ae68533ee60621a6de2b20849900c6e1e45b9/results)
- [Termination tilt](https://github.com/IARNOUS/Emergent-Statistical-Structure-and-Competing-Termination-Dynamics-in-Chess/tree/f8132bea97133db01c937839d59fc388e9b2ef99/results)
- [Anisotropic selection](https://github.com/IARNOUS/Emergent-Statistical-Structure-and-Competing-Termination-Dynamics-in-Chess/tree/4b336be175fc3d85b0ef73b1eb88a3bcf2ee766d/results)
- [Frozen parameters](https://github.com/IARNOUS/Emergent-Statistical-Structure-and-Competing-Termination-Dynamics-in-Chess/tree/601e5dd1d9c031bd7b5401ff32f2265fc890bb8c/results)

All candidates and negative results remain in immutable source branches. No claim of physical mechanism, novelty priority, independent players, or chronological forecasting.
