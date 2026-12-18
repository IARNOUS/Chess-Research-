# Phase O completion: exact dependence audit
18 December 2026 (ET). Both repaired October/November jobs completed, including permanent aggregate archive upload. All four historical archives are development data for the Phase N/O formulation; none is an independent test of this formulation. No December data were inspected. All frozen predictions, windows, support, coefficients and gates remain unchanged.

## Input and integrity
The four replay receipts verify the complete compressed SHA-256, original histogram SHA-256, raw game total and all signed-cell winner counts. Every gradient cell met the support requirement (at least 25 decisive games). All coefficient hashes equal `ba7a3cf028622f6877e16e4db0e946b93a791966f11cf11b62adee8d6bdfbc2b`.

| Archive | Raw games | Selected gradient games | Distinct players in selected records | Unordered dyads | Coverage |
|---|---:|---:|---:|---:|---|
| [January](https://github.com/IARNOUS/Emergent-Statistical-Structure-and-Competing-Termination-Dynamics-in-Chess/tree/phase-o-jan-50242738873-1/oresults) | 94,604,722 | 16,758,442 | 1,251,369 | 16,110,802 | Exact |
| [September](https://github.com/IARNOUS/Emergent-Statistical-Structure-and-Competing-Termination-Dynamics-in-Chess/tree/phase-o-sep-50242738873-1/oresults) | 89,616,462 | 16,216,584 | 1,227,513 | 15,651,728 | Exact |
| [October](https://github.com/IARNOUS/Emergent-Statistical-Structure-and-Competing-Termination-Dynamics-in-Chess/tree/phase-o-oct-50330952027-1/oresults) | 95,395,628 | 17,151,865 | 1,337,677 | 16,586,070 | Exact |
| [November](https://github.com/IARNOUS/Emergent-Statistical-Structure-and-Competing-Termination-Dynamics-in-Chess/tree/phase-o-nov-50330952027-1/oresults) | 95,146,393 | 17,124,415 | 1,462,900 | 16,579,853 | Exact |
| Total games | 374,763,205 | 67,251,306 | — | — | Four archives |

Do not sum player or dyad counts as distinct across months. The gradient cohort (67,251,306 games) is narrower than the fixed-support modeling cohort (277,663,902); it is not a replacement count. Both site repair preflights matched the original parser on 20,000 games per source, and deliberately duplicated samples were rejected. The full archive replays also succeeded. See [SITE_REPAIR.md](SITE_REPAIR.md) and [repaired workflow](https://github.com/IARNOUS/Emergent-Statistical-Structure-and-Competing-Termination-Dynamics-in-Chess/actions/runs/50330952027).

## B. Opposing winner-response gradients
For the frozen seven rating brackets, eight signed rating gaps, duration windows 11–20 and 41–50 full moves, and six controls, the equal-control pooled gradient is a linear contrast of cell-specific White-win probabilities. Its units are change in late-minus-early signed-gap response per +100 mean rating points (gap slope is per +100 signed rating gap). Per-game score is a fixed contrast coefficient times the centered binary outcome divided by cell size; the global covariance sums player-score outer products and subtracts unordered-dyad-score outer products, retaining cross-control terms. Two marginal 97.5% normal intervals yield nominal 95% Bonferroni coverage for the pair, within a month under the dyadic/normal approximations.

| Archive | Board gradient (97.5% interval) | Clock gradient (97.5% interval) | Board signs | Clock signs | Locked B gate |
|---|---:|---:|---:|---:|---|
| January | -0.002993 [-0.003866, -0.002120] | +0.003316 [0.001594, 0.005037] | 6/6 | 6/6 | Pass |
| September | -0.003400 [-0.004332, -0.002468] | +0.003463 [0.001714, 0.005213] | 6/6 | 6/6 | Pass |
| October | -0.002643 [-0.003491, -0.001795] | +0.002658 [0.000997, 0.004320] | 6/6 | 5/6 | Pass |
| November | -0.003305 [-0.004094, -0.002517] | +0.002889 [0.001141, 0.004638] | 6/6 | 6/6 | Pass |

All four within-month pooled covariance estimates were positive definite. All four historical pairs satisfy the locked practical effect thresholds, sign-count thresholds and directional exclusion of zero. Across the 24 control-month pairs, all 24 board estimates are negative and 23 clock estimates are positive (47/48 expected signs). The October 600+0 clock point is -0.001056 with interval [-0.004578, 0.002466]; retain this exception. Individual marginal intervals exclude zero in the predicted direction for 21/24 board estimates and 7/24 clock estimates; these counts are descriptive, not separate multiplicity-adjusted tests. Thus the pooled signal is reproducible, not evidence that each time control has a statistically distinguishable clock gradient. The pooled dyadic SE is 1.029–1.060 times the IID SE. This is the specific Phase O gradient statistic, not the earlier Phase K directional-composition estimator.

## A. Frozen coefficient sharing and disjoint-player diagnostic
The existing November-based shared and control-specific comparator results are development diagnostics, not prospective results.

| Archive | Shared mean TV | Local scalar mean TV | Sharing cost | Improved over anchor in controls |
|---|---:|---:|---:|---:|
| January | 0.027578 | 0.022217 | 0.005361 | 6/6 |
| September | 0.032209 | 0.026246 | 0.005963 | 6/6 |
| October | 0.030651 | 0.024634 | 0.006017 | 6/6 |
| November (training month) | 0.029331 | 0.023800 | 0.005530 | 6/6 |

Source: [frozen comparator development scores](development/sharing_by_month.csv). This comparison measures the accuracy cost of coefficient sharing with the same objective and anchors. It does not prove a universal coefficient.

The player-half fits were generated from disjoint endpoint sets; games with endpoints in different halves are discarded for this diagnostic. All 48 local scalar estimates were positive and the largest same-control, same-month difference between the two local beta estimates was 0.030882. In leave-control-out shared slopes the maximum corresponding half difference was 0.010472. Across the local estimates the multiplier per +100 rating ranges from 1.100 to 1.182, with meaningful variation across controls; in particular 10+5 is not interchangeable with 1+0. These are descriptive split diagnostics, not confidence intervals, independent replication, or new acceptance gates.

## Conclusion and next decision
Phase O historical replay is complete. The analytic object has an empirically reproducible paired response gradient after shared-player/dyad adjustment and first-order board-termination odds sharing at modest prediction cost. The four historical sources cannot cure the exploratory forking-paths issue; they also share players. No causal inference, cognitive mechanism, physics analogy, independent cross-month significance, or exact law is established.

Phase P must use the [unaltered quantitative December acceptance lock](frozen/DECEMBER_ACCEPTANCE_LOCK.md), with separate A and B verdicts and joint headline only if both pass. Obtain author ratification before the archive release; the tolerances were analyst-selected. The month was partially elapsed at lock time; this is an untouched archive-release test rather than a fully prospective month. Do not refit, change support, or retroactively select windows. New percentile or move-level mechanism studies may be designed for future untouched archives, but must not supplant this locked test. The player dependence model does not automatically account for calendar-level shocks.

[Original January/September replay](https://github.com/IARNOUS/Emergent-Statistical-Structure-and-Competing-Termination-Dynamics-in-Chess/actions/runs/50242738873) · [October/November repaired replay](https://github.com/IARNOUS/Emergent-Statistical-Structure-and-Competing-Termination-Dynamics-in-Chess/actions/runs/50330952027) · [Phase O method and limitations](README.md).
