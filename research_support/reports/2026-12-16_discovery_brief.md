# Research brief — Parts A and B

**December 16, 2026 | Documentation derivative | Pre-external-validation snapshot**

Source: [consolidated research report](../../archive/PARTS_A_B_RESEARCH_REPORT.md), [permanent analytical archive](https://github.com/IARNOUS/Chess-Research-/tree/9992d17540a1b62a7978b853aff1ef7d474864c2/saved), and [figure atlas](../FIGURES.md). This is an editorial synthesis, not new scientific analysis.

## Current evidence

November 2026 extraction contains 95,146,393 raw games. Selection reproduces all reported aggregate counts except the strict-gap step (28 fewer games); 10,357,554 games in populated bins match the reported count. Near-equal-strength weighted skewness 0.823630 and excess kurtosis 0.983729 differ markedly from the ideal zero-drift fixed-boundary values 1.959592 and 5.828571. The fitted white advantage is 22.261597 Elo. The matched board-ending upset-minus-favorite duration crosses from negative to positive across rating bands; the outcome-duration logit interaction reverses sign in a related but distinct estimand. Do not conflate these two metrics.

![Duration reversal](../figures/02_duration_reversal.svg)

## Candidate model

Parts A–B selected discrete competing termination hazards with a two-exponential skill-sensitivity mark (20 and 40 full moves on the tested grid). The two-mode mark uses 46 coefficients versus 72 for the flexible mark. On held-rating folds, the two-mode mark NLL is approximately 0.686851, interval MAE 0.052893, and weighted sign agreement 75.37%. The flexible mark has MAE 0.051583. These are within-November discovery comparisons, not external results. Empirical duration/cause distributions remain strong baselines. The tested coherent fixed-boundary model loses on common-support board-only joint NLL, primarily through the duration component; this does not reject unrestricted moving-boundary models or prove a microscopic mechanism.

![Model comparison](../figures/04_model_comparison.svg)

## What remains unresolved

The exact gap-cutoff discrepancy, repeated-player dependence, speed-pool comparability, independent archive digest, full prior-art attribution, moving-boundary alternatives and physical interpretation remain open. Ordered Erlang pathways were inadequate as the primary unified candidate; rank-two completion was unstable; the relaxed moving-boundary diagnostic was competitive. Preserve these negative results alongside successful ones.

## Next evidence milestone

Part C is governed by [the locked protocol](../../docs/PART_C_LOCK.md). It contains 870 training-supported cells and 455 interval forecasts. October is retrospective development transfer, not forward chronological prediction. An untouched confirmation month is required before asserting generalization. No refitting on October is allowed in the locked evaluation. If criteria fail, report the failure and preserve the result; any revised model needs untouched confirmation. The one-billion-distinct-game cap is a ceiling, not a sampling target. At this snapshot the latest inspected workflow list contains successful archive preservation and training smoke tests, not external validation.
