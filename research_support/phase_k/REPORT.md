# Phase K final results — composition structure, falsification and uncertainty

17 December 2026. **K1, K2 and the reproducibility/count audit are complete.** [Protocol](PROTOCOL.md) committed before new K results, source commit 1756d9e8550266dad15af7ae4d1be447dd20a007. These are retrospective checks on previously examined months, including January; they do not modify frozen A/B/I/J predictions or acceptance criteria.

## K1: Does composition require a detailed rating-gap response?

Exact histograms for all four months (SHA-256 in `results/k1/receipt.json`) and frozen November predictions are verified. Both pair and seven-window support have 251 matched gap pairs/49 groups. All models see the same fixed November support with half-count smoothing; evaluation on 9.91M Oct, 9.37M Sep, 9.68M Jan pair games and 49.69M, 47.20M, 48.99M seven-window decisive games. These cohorts overlap, not additive; no new games downloaded. Category scores use observed game duration, not a pre-game forecast.

**Seven-window conditional category negative log loss, nats/game (lower better)**

| November-trained model | Oct | Sep | Jan |
|---|---:|---:|---:|
| Global constant | 1.076637 | 1.076525 | 1.080275 |
| Stratum constant (clock, rating, signed gap; no duration) | 0.966641 | 0.965984 | 0.967330 |
| Duration only | 1.031591 | 1.031311 | 1.033073 |
| Duration + clock | 0.933452 | 0.932270 | 0.933264 |
| Duration + clock + mean rating | 0.906215 | 0.905130 | 0.903645 |
| Full (+ signed gap) | 0.906228 | 0.905147 | 0.903644 |

**Seven-window fixed November-weighted TV to realized target shares**

| Model | Oct | Sep | Jan |
|---|---:|---:|---:|
| Duration only | 0.192623 | 0.192633 | 0.193915 |
| Duration + clock | 0.079091 | 0.079106 | 0.081470 |
| Duration + clock + mean rating | 0.007620 | 0.009259 | 0.010486 |
| Full (+ signed gap) | 0.007601 | 0.009369 | 0.010508 |

The reduced duration/clock/mean-rating model is effectively at the full model's predictive accuracy: full wins the January seven-window NLL by about 1e-6 nats, loses the other two, and loses every pair-window NLL comparison (Jan 0.864015 vs full 0.864020; Oct 0.866305 vs 0.866327; Sep 0.865918 vs 0.865942). It has lower equal-group TV than full in all six month/support comparisons. Across 36 control/month/support NLL comparisons, full wins 12 (maximum absolute improvement <0.00009 nats, maximum loss about 0.000218). These are descriptive score comparisons, not equivalence tests. Restriction to [-400,400), fixed decisive support, train/test platform and rating proxy matter; no assertion that rating gap is irrelevant to winning, or that category composition is exactly gap-independent. Blocked-control and blocked-rating templates perform worse; their full results, category-specific scores, support and equal-group metrics are archived. This suggests the stable composition profile depends strongly on competition configuration and absolute rating, whereas signed gap supplies little incremental aggregate category prediction in the analyzed support.

## K2: A fixed directional witness for the TV separation

Use a November-fixed direction in each signed gap/category. The linear statistic D is a lower bound on target within-pair TV by the triangle inequality and equals TV in November, rather than asserting smooth inference for the nonsmooth TV statistic. Exact histogram-only reference points (all four months, computed without player records):

| Month | TV | Fixed-direction D | TV minus D | Checkmate share change | Nonmate share change | Clock share change |
|---|---:|---:|---:|---:|---:|---:|
| Nov | 0.366442 | 0.366442 | 0 | -0.033813 | -0.313552 | +0.347365 |
| Oct | 0.366515 | 0.366233 | 0.000282 | -0.034779 | -0.313751 | +0.348530 |
| Sep | 0.365800 | 0.365417 | 0.000384 | -0.035324 | -0.313114 | +0.348438 |
| Jan | 0.370773 | 0.370296 | 0.000476 | -0.040973 | -0.313655 | +0.354628 |

Almost all of the early-to-late TV is captured by the same November-frozen directions. The gross shift mainly transfers mass from recorded normal decisive nonmate endings toward clock wins; the average signed checkmate shift is smaller. These are weighted conditional compositions, not changes to individual behavior or causal probabilities.

The global dyadic covariance code retains repeated players and repeated dyads across groups, tests exact covariance against direct pair enumeration, and in 300 specified simulations of a categorical shared-player graph achieved 0.9467 empirical normal-interval coverage (known truth 0.3, mean 0.30133, true simulation variance estimate 0.00011948, mean sandwich variance 0.00011358). A separate synthetic end-to-end extraction reconciled all 30,120 selected games, 49 groups and 31 artificial dates. These are software/simulation checks, not empirical SEs. The full empirical replay is complete; results and limitations follow below.

### Completed empirical uncertainty replay

Both [workflow jobs](https://github.com/IARNOUS/Emergent-Statistical-Structure-and-Competing-Termination-Dynamics-in-Chess/actions/runs/50197589851) completed successfully at 20:32 Eastern on 17 December 2026. Permanent aggregate archives: [September](https://github.com/IARNOUS/Emergent-Statistical-Structure-and-Competing-Termination-Dynamics-in-Chess/tree/phase-k-sep-50197589851-1/kresults) and [January](https://github.com/IARNOUS/Emergent-Statistical-Structure-and-Competing-Termination-Dynamics-in-Chess/tree/phase-k-jan-50197589851-1/kresults). Both report source commit 1756d9e8550266dad15af7ae4d1be447dd20a007, the exact frozen prediction content digest and Phase J reference histogram digest; raw game, selected game and player counts match Phase J. The independent aggregate-histogram directional points and player-stream estimates agree to numerical precision. No raw participant identifiers are archived.

| Month | Selected games | Distinct players | Distinct unordered dyads | Fixed-direction D | Dyadic SE | IID-reference SE | Conditional normal 95% interval |
|---|---:|---:|---:|---:|---:|---:|---|
| September | 9,372,665 | 1,120,105 | 9,147,314 | 0.365416610 | 0.000503087 | 0.000302478 | [0.364430578, 0.366402642] |
| January | 9,682,111 | 1,140,972 | 9,423,615 | 0.370296450 | 0.000498158 | 0.000298910 | [0.369320078, 0.371272821] |

The dyadic/IID variance ratios are 2.7663 and 2.7775 (standard errors 1.6632 and 1.6666 times IID, respectively). This is a meaningful dependence correction for the central pooled composition observable, not the earlier group-level outcome contrast. All 49 groups and fixed November gap/sign support were reconciled. All four empirical variance diagonals are positive and both covariance matrices are symmetric; the covariance of the sum of the three component changes is numerical zero, as required by composition normalization.

| Component change (late minus early) | September estimate [95% diagnostic interval] | January estimate [95% diagnostic interval] |
|---|---|---|
| Checkmate | -0.035324 [-0.036235, -0.034412] | -0.040973 [-0.041874, -0.040071] |
| Normal decisive nonmate | -0.313114 [-0.314178, -0.312050] | -0.313655 [-0.314704, -0.312606] |
| Clock win | +0.348438 [0.347516, 0.349360] | +0.354628 [0.353715, 0.355540] |

No dates were missing. Every leave-one-UTC-day-out comparison retained complete support: September 30/30, D range 0.365251–0.365535; January 31/31, D range 0.370050–0.370433. This is a leave-day sensitivity diagnostic, not a correction for all temporal dependence. The observed month-to-month D difference is 0.004880 (roughly 1.34% of September's D); the individual diagnostic intervals do not overlap. Consequently the evidence supports a robust, approximately reproducible direction and magnitude, not exact invariance or equality of month effects. These are conditional normal intervals under shared-player dyadic dependence assumptions, not intervals for nonsmooth TV and not a test of between-month equality. No cross-month independence or complete control of platform/session dependence is assumed. The selective Phase K estimand was formed after earlier month inspections; it is retrospective evidence. No numerical acceptance gate has been changed.

**Phase K closure:** K1, K2 and K3 computational tasks completed. The outstanding work is independent review, predecessor attribution, interpretation and final manuscript synthesis (Phase L); no further large archive or post-hoc model fitting required for the scoped historical claim.

## K3: Strict boundary discrepancy accounted for internally

The predecessor's reported strict-gap stage had 10,661,862 board-decisive 3+0 games; our legacy strict absolute gap <400 had 10,661,834. On the same November archive, the extended half-open gap interval [-400,400) selects **exactly 10,661,862**. The two aggregate histograms reconcile by 28 extra counts in exactly 28 cells, all lower-bound signed gap -400, each gap sum equal to -400 times count; 8 White wins and 20 Black wins. All other cells match. Thus the entire internal count difference is explained by lower-endpoint inclusion, not dropped games or missing ratings. This exactly reproduces the predecessor count, consistent with a half-open convention; its exact filter source/identity has not been independently verified. No locks, prior cohorts or model outputs were modified. A separate code path distinguishes legacy strict replication from the extended half-open cohort, as disclosed in the manuscript.

The `reproduce_audit.py` tool verifies all three input hashes, produces the 28-cell aggregate difference, checks all January A/B/I criteria from archived scores and gate quantities, independently recomputes interval weighted MAE/sign and the A secondary observed/predicted directional means, and confirms the four-month denominators: 374,763,205 raw; 277,663,902 fixed-support modeled; 267,135,685 decisive marks. It is a score-arithmetic audit, not an independently rewritten original model training pipeline. The original parser, Model B source, original Part C prediction CSV, Phase I prediction gzip/evaluator and Phase J extractor/evaluator Git blob IDs are unchanged relative to the January lock commit (see `results/k3/immutable_blobs.json`). 

The remaining mandatory attribution and independent review tasks are not completed by the count reconciliation. Phase L should emphasize the reduced composition model, the frozen directional witness, and distinct levels of aggregation; not claim that exact algebra or the observed 0.366 value is a novel universal law.
