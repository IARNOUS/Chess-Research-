# Part C — October validation workspace

**Snapshot: December 16, 2026, 16:44 UTC.** Extraction complete; locked evaluation running at inspection. No evaluation outcomes inspected or reported here. This document is operational provenance, not a validation result.

## Dataset ledger

| Month | Role | Distinct raw games | Checkpoints | Status |
|---|---|---:|---:|---|
| November 2026 | Discovery, Parts A–B | 95,146,393 | 48 | Complete |
| October 2026 | Retrospective development transfer | 95,395,628 | 48 | Extraction complete; evaluation in progress |
| Total | Two distinct monthly source archives | 190,542,021 | 96 | 19.0542% of billion-game ceiling |

Counts are raw archive totals, not eligible model observations or independent players. Replaying November does not add distinct games. September or another untouched month remains reserved for confirmation.

## October provenance

- Extraction [49744959442](https://github.com/IARNOUS/Emergent-Statistical-Structure-and-Competing-Termination-Dynamics-in-Chess/actions/runs/49744959442), completed successfully at 10:12 UTC.
- Immutable [October checkpoint snapshot](https://github.com/IARNOUS/Emergent-Statistical-Structure-and-Competing-Termination-Dynamics-in-Chess/tree/5330558e24e6bff6bd248a0eea0732d93384d574), 48 parts.
- [Source receipt](https://github.com/IARNOUS/Emergent-Statistical-Structure-and-Competing-Termination-Dynamics-in-Chess/blob/5330558e24e6bff6bd248a0eea0732d93384d574/complete.json): compressed SHA256 `043906ebfade1bfeb7c00087590fac505370936c028525e4722e2dbd4986ae86`. Computed digest, no independent reference digest verified.
- Merged replication artifact 16986675036, 18,548,464 bytes, expires January 15, 2027, 10:12 UTC.
- 58 raw range artifacts, approximately 30.98 GB including artifact overhead. First expiration December 23, 2026, 07:37 UTC; plan expires 07:34 UTC.
- [Input preservation workflow](../.github/workflows/preserve-october-inputs.yml) copies and compresses the aggregate input tables without examining their outcome contents. Permanent output branch must be checked after completion. No raw replay or new source download.

## Locked evaluation

- [Active evaluation run 49849866231](https://github.com/IARNOUS/Emergent-Statistical-Structure-and-Competing-Termination-Dynamics-in-Chess/actions/runs/49849866231).
- Evaluation source commit [d6a2fc2e](https://github.com/IARNOUS/Emergent-Statistical-Structure-and-Competing-Termination-Dynamics-in-Chess/commit/d6a2fc2e340008351ef8f645dcbecd5fc761a655).
- [Locked protocol](../docs/PART_C_LOCK.md), [455 predictions](../predictions/part_c_intervals.csv), [frozen model](https://github.com/IARNOUS/Emergent-Statistical-Structure-and-Competing-Termination-Dynamics-in-Chess/tree/461bf82ff8bd2fcc0cff8dde7f9c80bef83a8f6d).
- Frozen model SHA256: `78fcb0d070a730161ff6eb96f58ba3bd0db12b67bcfc1e2c541473d84d82ad9f`.
- Existing evaluator workflow already archives results to a dedicated `part-c-october-<run_id>` branch. Do not rerun or modify the evaluator just for documentation.

## Results handoff

After the research agent releases the completed results, copy the [report template](reports/PART_C_REPORT_TEMPLATE.md) to a dated report, link original archived outputs, and record coverage, all six primary criteria, secondary checks, and overall disposition exactly as returned. Keep failure and inconclusive outcomes. Only then generate observed/predicted, residual, support and cross-month figures. No target refitting, no retrospective threshold adjustments. October precedes November; this is retrospective transfer, not chronological forecasting. Even a pass requires untouched confirmation. The original Parts A–B report remains frozen.

## Additional preservation completed

The November paper archive [7a0348cc](https://github.com/IARNOUS/Emergent-Statistical-Structure-and-Competing-Termination-Dynamics-in-Chess/tree/7a0348cccd7137e0ffeba62ed92c8de7b32fc90f/paper-data) and supplemental archive [8088976f](https://github.com/IARNOUS/Emergent-Statistical-Structure-and-Competing-Termination-Dynamics-in-Chess/tree/8088976fe8faa888a0c4aec21e885f536993f93d/supplement) both exist, with successful workflow conclusions. November supplemental tables retain exact signed gaps, opening-family duration strata, calendar counts and annotation presence, not player histories or complete trajectories. Do not launch the equivalent October exploratory metadata replay before the research agent releases the target. Raw range expiry remains a separate risk; permanent aggregate data do not reconstruct raw games.

## Completed evaluation and preservation update

October evaluation and input archive workflows succeeded. [October report](reports/2026-12-16_october_validation.md): all six primary criteria passed, secondary directional forecast failed. [Permanent input archive](https://github.com/IARNOUS/Emergent-Statistical-Structure-and-Competing-Termination-Dynamics-in-Chess/tree/f18d950370d8357e4ff4552ef19f743746c5e580). A separate [Model B development run](reports/2026-12-16_model_b_development.md) used both months; untouched confirmation remains pending. The earlier text records the pre-result snapshot.

## Final Model B handoff

See [final Model B report](reports/2026-12-16_model_b_frozen.md) and [locked September protocol](../docs/MODEL_B_LOCK.md). Original A remains frozen. The B freeze and training-only smoke succeeded, and the September extraction run is queued at inspection. Do not interpret training verification as September confirmation.

## September extraction completed

[Receipt and handoff](reports/2026-12-16_september_extraction.md). Comparative evaluation pending; earlier queued status is historical.
