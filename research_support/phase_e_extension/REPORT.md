# Phase E extension — Three-month duration shapes, termination decomposition and crossover regimes

December 16, 2026. Exploratory continuation of Phase E1. Completed using the existing monthly extended histograms; no raw archive download, new frozen model, or alteration of Parts A–C. September has already been inspected and is not a fresh holdout for Phase E.

## 1. Data provenance and reproduction

The three compressed GitHub Actions artifacts were downloaded and their entire ZIP SHA-256 values checked against workflow metadata:
| Month | Extraction run | Artifact | ZIP SHA-256 |
|---|---:|---:|---|
| November | 49701536198 | 16966519335 | 312e94170ff947cdaca183e88654902f5c37eb1b14966c78fc0ce83b418b137f |
| October | 49744959442 | 16986675036 | e372a86aaf6a2fc78a58033010d983f748f08d0851ba5d77315f2e4cc788cc25 |
| September | 49868527002 | 17054673969 | 85a243a1790d3fe62c61e6e67048239595ba582c30eb0d172bd4fb65df35562f |

The source archive SHA matches each receipt, but publisher reference checksum verification remains false. The artifact-byte digest verification is separate from this limitation. Exact extended histogram inputs are hashed in results/provenance.json. Permanent checkpoint refs (November 175e276fcbc0aeb38c3dcd740acb1b6d8aebb3a7, October 5330558e24e6bff6bd248a0eea0732d93384d574, September aab0a7f220fa1f10cb531a1905888b737784771c) are preserved if the temporary artifacts expire. Reconstruct with src/checkpoint_extended.py merge --store CHECKPOINT_DIRECTORY --out MONTH_DIRECTORY using the existing checkpoint verification. November's archived merged compressed histogram also resides at 7a0348cccd7137e0ffeba62ed92c8de7b32fc90f/paper-data/replication/extended_hist.csv.gz.

Extract extended_hist.csv, checkpoint_manifest.json, stream.sha256 into INPUT_ROOT/{nov,oct,sep}. Run:
```
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python phase_e2.py INPUT_ROOT OUTPUT_DIR
python phase_e2_figures.py OUTPUT_DIR
```
The rerun reproduced all original numeric tables byte for byte; support sensitivity was added in that rerun. All original inputs/metrics are unchanged. Code asserts input hashes, totals and arithmetic identities. Threshold-specific intermediate outputs additionally regenerate next to OUTPUT_DIR. Python 3.12, numpy 2.3.5, pandas 2.2.3, scipy 1.17.0, matplotlib 3.10.8.

| Month | Raw | Extended histogram | Near equal, positive plies |
|---|---:|---:|---:|
| November | 95,146,393 | 71,308,049 | 49,059,269 |
| October | 95,395,628 | 71,363,663 | 49,690,723 |
| September | 89,616,462 | 67,439,139 | 47,305,189 |
The extended histogram is a selected six-control cohort, not a count of independent players or the raw total.

## 2. Shape hierarchy

Near-equal flag is abs(actual signed Glicko-2 rating gap)<50. Use exact positive ply-count distributions, 200-rating-point bands, six controls and five recorded terminal categories (split clock cause by decisive win vs draw). Common eligible strata have >=2,400 games in every month, with at least two other rating bands in November for within-control/cause reference. 263 strata remain (October 49,634,050, September 47,252,920; target total 96,886,970). Conditional distributions include board draw and clock draw, not just decisive outcomes.

Represent each stratum as Z=(T-mu)/sd. Compare October/September target standardized distributions to November templates: (a) same stratum, (b) equal-weight mixture of other rating strata with same control and cause, (c) equal-weight mixture of strata across *other controls* and the same cause, (d) equal-weight mixture across other controls and all causes. November component distributions have equal mixture weights per included stratum, not per game or per cause. Shape-only distances use target moments, not predictions; the exact standardized empirical W1 is not subject to rounding. For predictive comparisons below, transform on original ply scale, round to positive integer plies for scaled prediction, compare direct empirical mixtures. KS measures are exact weighted step-CDF discrepancies; discrete rescaling can affect them. Report weighted and equally weighted scores separately. All evaluated templates use the same target strata.

| Reference shape | Oct weighted W1/SD | Sep weighted W1/SD | Oct equal mean | Sep equal mean |
|---|---:|---:|---:|---:|
| Same rating, control, cause | .011500 | .012789 | .015799 | .016835 |
| Other ratings, same control/cause | .027100 | .026988 | .043859 | .042984 |
| Other controls, same cause | .045427 | .045706 | .063762 | .063381 |
| Other controls, mixed causes | .071568 | .071233 | .095184 | .095279 |

This is a reproducible hierarchy for these specific empirical templates, not a universal scaling theorem. Considering the terminal mechanism improves the across-control mixture in four of five categories in September; clock draws (348,699 games) are the exception and the hardest same-cause cross-control case (.14632, versus .03862 normal decisive nonmate, .04151 checkmate, .04065 board draw, .05631 clock win). Unequal mixture sizes, sparse draw strata, and the choice of equal component weights may influence the hierarchy. The same-stratum standardized comparison is a temporal-variation benchmark, not a held-rating/control test.

Predictive comparison on the original ply scale, no target moment fitting:
| Reference | Oct weighted W1 (plies) | Sep weighted W1 (plies) |
|---|---:|---:|
| Raw common within control/cause | 7.380796 | 7.390933 |
| Same common shape, moments predicted from adjacent November rating bands | .882182 | .930776 |
| Adjacent November rating distribution interpolation | .622734 | .696532 |
| Same November stratum (no rating holdout) | .265548 | .355204 |

Scaling appreciably helps against a raw common distribution, but adjacent rating interpolation wins among rating-held candidates. The same-cell baseline is much more accurate in ordinary month transfer; it is not a fair rating-held baseline. This extends E1 to all five causes and six controls without claiming predictive dominance or new microscopic laws.

## 3. Replication of finite-gap response decomposition

Replicate the original risk_response.py analysis at 16–20 and 46–50 full moves, signed gap bin range [-400,400). For every control, rating band, and mirrored expected gap midpoint g/100, count wins of both colors by cause (checkmate, normal decisive nonmate, clock) in both gap signs and both windows. Require >=25 games in *every* one of the 24 cells. No draw data in this decisive outcome decomposition; cause probabilities are conditional on decisive endings. Use identical mirrored gap support across all three months (238 common pairs across 48 control/rating groups). Freeze the aggregating weights at each retained November cell's total; weighting by current-month events and equal gap cells also reported. Common support selected using all three months for comparability; no prospective claims. Identity verified numerically for every eligible cell.

Let q denote conditional White-win probability and w cause fraction. At either window, F=(q(+g)-q(-g))/(2g) equals sum of wbar*s_c + qbar*u_c, where s_c=(q_c(+g)-q_c(-g))/(2g), u_c=(w_c(+g)-w_c(-g))/(2g); over windows take exact product differences. Three terms are within-category sensitivity change, duration-associated composition, and gap-associated composition. These are finite-gap probability slopes, not the earlier logit slope; decomposition is algebraic, not causal mediation.

| Month | Eligible events in both windows | Common-support events | Coverage |
|---|---:|---:|---:|
| November | 10,734,357 | 9,800,324 | 91.30% |
| October | 10,701,902 | 9,841,354 | 91.96% |
| September | 10,090,308 | 9,304,794 | 92.22% |

### Key replication: mean rating crossover, 3+0

Original November local support and monthly weights exactly reproduce the previously reported .031666 (1000–1200) and -.042711 (2200–2400). Across three-month common support, fixed November weights:
| Band | Month | Total | Within | Duration composition | Gap composition |
|---|---|---:|---:|---:|---:|
| 1000–1200 | Nov | .031666 | .033309 | -.001686 | .000043 |
| | Oct | .020738 | .030210 | -.009649 | .000177 |
| | Sep | .013974 | .011923 | .001834 | .000217 |
| 2200–2400 | Nov | -.044364 | -.004888 | -.040126 | .000650 |
| | Oct | -.013350 | .004930 | -.018116 | -.000164 |
| | Sep | -.054389 | -.035455 | -.018830 | -.000104 |

The total slope change retains sign in both selected rating bands in all months. At lower rating the within-category term consistently dominates duration composition. At higher rating, composition dominates in Nov/Oct; in Sep, within-category change is larger. Thus the observed crossover is robust in these examples, but a stable single explanation is not. This is a replication of the project’s own November decomposition observations and does not settle general mechanism or priority.

### All support: negative result and stability distinction

48 common control/rating groups; sign agreement across all months and unweighted correlations with Nov:
| Term | All-month sign agreement | Nov-game weighted | Oct correlation | Sep correlation |
|---|---:|---:|---:|---:|
| Total change | 25/48 (52.1%) | 55.76% | .515 | -.188 |
| Within category | 22/48 (45.8%) | 50.17% | .527 | -.162 |
| Duration composition | 30/48 (62.5%) | 68.65% | .807 | .620 |
| Gap composition | 16/48 (33.3%) | 47.78% | .109 | -.204 |

Absolute within-term dominates absolute duration-composition term in all three months for 20 groups, reverse for 8; remaining 20 are mixed. This dominance comparison is not a proportion of total (cancellations). Whole-control total sign is consistent in four of six (1+0 positive; 3+0,5+0,10+0 negative); 3+2 and 10+5 are variable. Correlations are descriptive and sensitive to small groups. No significance or causal interpretation, no inference treating games as independent.

Support threshold sensitivity (10/25/50 per cell): number of common rating/control groups 53/48/43; fixed-weight all-month sign agreement of total 55.54%/55.76%/54.75%, within 49.45%/50.17%/51.72%, duration composition 68.49%/68.65%/70.86%. October/September retained event coverage goes from ~94.3% at 10 to ~88% at 50. The relative stability of duration composition survives this sensitivity, but some unweighted correlations change substantially. Not a new locked statistical test.

## 4. Publication implications and outstanding work

The combined result is stronger than a blanket universality claim: shape is highly reproducible within the same competitive conditions; coarser pooling predictably worsens the common template; some response crossovers transfer but component dominance is heterogeneous. A hierarchy of conditional statistical regularity, rather than a universal chess curve or two identified physical timescales, is a defensible description. These are exploratory comparisons; absence of independent players, target-moment fitting for oracle curves, retrospective three-month common-support selection, outcome/termination-selection and binning remain limitations. No claims of physical phase transitions, causation or generality outside Lichess.

Next: extend priority audit of the Brownian-mixture restriction; address repeated-player dependence (requires raw-game sample with identifiers, unavailable in histograms), color/move-parity and rating/move-bin sensitivity; use matched first-passage comparators. Any newly selected law requires a prospective untouched archive and lock if we claim independent prediction. Complete predecessor attribution and integrate conditional scaling as a qualified empirical result. Keep these results separate from Part C's predefined validation.
