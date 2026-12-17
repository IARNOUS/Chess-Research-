# September full-archive Phase J — empirical findings

## Scope and provenance

Source run [49983658544](https://github.com/IARNOUS/Emergent-Statistical-Structure-and-Competing-Termination-Dynamics-in-Chess/actions/runs/49983658544), September successful job; exact source tables under [aggregate archive](https://github.com/IARNOUS/Emergent-Statistical-Structure-and-Competing-Termination-Dynamics-in-Chess/tree/phase-j-sep-49983658544/results/phase_j). The raw stream contains 89,616,462 games; 9,372,665 eligible decisive games on 49 pre-specified competitive groups, 251 rating gaps, involving 1,120,105 distinct run-local player identities. The extracted cohort reconciles cell-by-cell to the exact September histogram SHA-256 `3a4cc3410f67d19f6e3ec7f8ec0cbd5821535a014d41a0a2cc56244d9de37bf2` with frozen Phase I prediction digest `33722c20fbc346033b2c7cf50ea4d746958e558694931bff6b14e0a365e40a02`. All six analysis variants retain all 49 groups and the full fixed gap support, with minimum signed-window counts at least 35 (baseline minimum 156; predeclared minimum 25). No individual records are included.

The executable `summarize_september.py` reproduces `SEPTEMBER_SUMMARY.json` directly from the archive's five aggregate files. This report is interpretation of the predeclared analyses, not an additional confirmatory gate.

## The composition structure is stable across participant perturbations

TV is total variation between the three-category termination distributions at windows 16–20 and 46–50 full moves, with equal signs and fixed November gap weights. The across-group average additionally uses the fixed November group weights. Baseline within-pair TV is **0.365800**; the corresponding September-to-November same-window TV is **0.010419**, a descriptive ratio of 35.11. Within-pair TV exceeds same-window cross-month TV in all 49 groups. The comparison is not a formal hypothesis test or a random-sample independence assertion.

| Analysis | Games | Weighted TV | Weighted mean absolute group TV change vs all games | Weighted group sign agreement of outcome contrast |
|---|---:|---:|---:|---:|
| All games | 9,372,665 | 0.365800 | 0 | 100% |
| Disjoint half 0 | 2,332,839 | 0.365965 | 0.003222 | 78.89% |
| Disjoint half 1 | 2,353,117 | 0.367293 | 0.003552 | 76.31% |
| Exclude top 1% within group | 7,342,246 | 0.363776 | 0.003683 | 86.46% |
| Exclude top 5% within group | 4,099,374 | 0.360437 | 0.008885 | 75.36% |
| Inverse incidence | 9,372,665 | 0.352715 | 0.015311 | 67.68% |

The top-5% exclusion removes 56.26% of games yet changes weighted composition TV by only 0.00536 (1.47% relative). The top-1% exclusion removes 21.66% of games. Inverse-incidence weighting reduces weighted TV by 0.01308 (3.58% relative), a modest but nonzero sensitivity. Group-specific top-tail cutoffs include ties; percentages of removed players need not be exactly 1 or 5. The two disjoint halves contain only games whose two endpoints belong to the same player half; cross-half games are excluded, not assigned twice. Their reproducibility is descriptive, not independent external replication. Finite-sample bias, matching behavior and shared environment remain possible contributors.

## Repeated players are pervasive; the outcome contrast is more fragile

Within groups, 96.38% of selected-game endpoint incidences are contributed by players occurring more than once (weighted by selected-game counts across groups). The top-1% and top-5% groups contribute respectively 11.54% and 34.17% of incidences on average. These figures are not proportions of unique players pooled across the platform.

The dyadic-cluster score variance / IID reference variance ratio exceeds 1 in 45/49 groups, median 1.054, range 0.950–1.893 (median standard-error ratio 1.027). The 49 unadjusted groupwise normal diagnostic intervals contain zero in 41 groups, lie below zero in 7, and above in 1. No multiplicity-adjusted claim or pooled variance is made; the shared-player sandwich does not capture all temporal or platform dependence.

The fixed November-weighted signed finite-gap outcome contrast, late minus early, is −0.00750 for all games. Its weighted mean absolute group contrast is 0.01535. Under the five perturbations, mean absolute group contrast deviations range from 0.00639 to 0.01977; weighted group sign agreement ranges from 67.68% to 86.46%. The perturbation magnitudes are comparable with the original mean absolute contrast. Accordingly the outcome contrast is **not** a comparably robust universal effect; neither modest mean signs nor unadjusted group intervals justify asserting robust directional invariance. The composition structure has much stronger robustness evidence.

## Manuscript implications

A warranted formulation is: *The aggregate termination composition exhibits a reproducible separation between early and late decisive games, with pronounced temporal stability and limited sensitivity to participant concentration. This composition is preserved in disjoint player subsets and under removal/reweighting of frequent participants. The corresponding outcome contrasts are less stable, suggesting that robust aggregate composition should be distinguished from detailed conditional outcome behavior.*

Maintain the original aggregation framework: a linear mixture identity is exact algebra given component quantities; the empirical finding is the reproducibility of the component composition/statistical structure, not the algebraic identity itself. Do not assert causal emergence, independence of games, universality across games/platforms, or a physics mechanism. September is retrospective for Phase J; January remains the untouched-outcome historical holdout locked before acquisition (the initial abandoned run was not used for model fitting). Its new [staged recovery run 50111522806](https://github.com/IARNOUS/Emergent-Statistical-Structure-and-Competing-Termination-Dynamics-in-Chess/actions/runs/50111522806) is in progress, and should be reported regardless of success or failure of scientific gates. No new model fits or exclusions are introduced here.
