# Phase E1 — Exploratory scaling and first-passage robustness
16 December 2026. Post-Part-C research. No raw data downloaded; no alteration of Parts A–C or frozen models. All new tests exploratory, not new locked acceptance gates.

## 1. Scientific aim and input provenance

Can game length and the conditional skill response be described by low-dimensional transferable statistical functions?

Four input files, all pinned:
- frozen.json: [pooled training counts in frozen Model B](https://github.com/IARNOUS/Emergent-Statistical-Structure-and-Competing-Termination-Dynamics-in-Chess/blob/601e5dd1d9c031bd7b5401ff32f2265fc890bb8c/results/model_b_frozen.json), SHA-256 matches the original selection record. 870 training keys; November and October only; all B coefficients ignored in new fitting.
- sept_intervals.csv: [September locked comparison intervals](https://github.com/IARNOUS/Emergent-Statistical-Structure-and-Competing-Termination-Dynamics-in-Chess/blob/7206b5147b391dbb0200894fb7d1a239b1399757/results/comparison_intervals.csv).
- nov_duration.csv and oct_duration.csv: November and October duration_counts.csv from [immutable figure archive](https://github.com/IARNOUS/Emergent-Statistical-Structure-and-Competing-Termination-Dynamics-in-Chess/tree/509d6f5c1cda89d1ab403a64014820050790874a/month-figures). Legacy cohort: 3+0, decisive board endings, absolute rating gap <50, 200-point mean-rating bands; no bots, tournaments or abnormal terminations per parser. Exact ply counts.

Run: place files under INPUT_DIR using names above, then OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python phase_e_scaling.py INPUT_DIR OUTPUT_DIR; python phase_e_figures.py INPUT_DIR OUTPUT_DIR. Requires NumPy, SciPy, pandas, Matplotlib. File hashes in results/input_sha256.json are checked in code. Python 3.12, NumPy 2.3.5, pandas 2.2.3, SciPy 1.17.0, Matplotlib 3.10.8.

## 2. Conditional skill response

Using frozen pooled training counts, estimate binomial logistic slopes (rating gap in hundreds of Glicko-2 points) separately by control, rating band, decisive cause and 13,18,...,48 representative full moves. In each control/rating/cause group retain only mirrored signed gaps with >=100 decisive games at all eight times; require >=6 signed bins. Thus gap support is fixed over time. Profiled slope Fisher information is used descriptively for harmonic information weights of differences with the 13-move anchor. No independence or inferential p-values asserted. 153 groups, 1,224 measured slopes, 1,071 nonzero-time contrasts; 112,179,343 pooled games in these distinct duration/cause/gap cells, not independent people. Contrasts share anchor data.

Fit change Δs(t)=s(t)-s(13), with 20- and 40-move basis functions F_i=exp(-13 a/tau_i)-exp(-t a/tau_i), a=exp(-kR r - kL L - kC clock), r=(band_center-1700)/500, L=log((base+40 increment)/180). The two-mode models allow independent amplitudes A and B; a shared-shape candidate fixes A:B via a global angle theta (16 candidate angles over [0,pi)), with a signed amplitude per group. Each amplitude uses the same six continuous covariates (1,r,r²,L,log(1+increment),rL) separately by cause; no held-control dummy. Weighted least squares uses weak ridge 1e-7 on RMS-scaled columns. Scale grids are (-.35,0,.35) for kR, (-.35,0,.35,.70) for kL and (0,.35,.70) for kC; each chosen by training-only weighted error. Fixed clock scale (0,.35,.35) comes from earlier B development, not independent discovery. These are constrained representations, not identified physical relaxation rates. Compare two blocked folds: withhold each control in turn, or alternate rating bands (two folds), all using November+October counts. Support chosen upstream with all November data; not independent external test.

| Model | Control-held weighted MAE | Rating-held weighted MAE |
|---|---:|---:|
| Zero change | .058868 | .058868 |
| Single mode (20) | .042785 | .036608 |
| Shared unscaled shape | .041862 | .036608 |
| Shared fitted scale | .041862 | .037432 |
| Two unscaled amplitudes | .041735 | .033730 |
| Two amplitudes, fixed clock scale | .035698 | .031676 |
| Two amplitudes, fitted scale | .047397 | .030910 |

Fixed clock-scaled two-mode lowers control-held MAE 16.5% versus single mode and 14.5% versus unscaled two-mode. Inspect results/response_cv_folds.csv: five of six controls versus unscaled (60+0 slightly worse); arbitrary grid scaling underperforms overall in control-held evaluation, especially 60+0. All six common-shape control folds choose zero scaling and the same theta=2.552544. Opposite or more flexible response shapes not excluded. No general universality conclusion.

Post hoc September comparison on 433 intersection interval cells: two-mode unscaled .038835 count-weighted MAE, fixed clock .039332, grid-scaled .038431; locked B .034418, empirical-50 .030288. This is not external validation of E1: September outcomes previously inspected, and stored intervalwise slope estimates use their original pair-specific gap support rather than E1's fixed eight-time support. No frozen-model metrics altered. The diagnostics use each evaluation's stated weights (information for pooled internal CV, count for September) and different estimands.

## 3. Duration-distribution collapse

Use November training bands with >=2400 near-equal games, withhold one band at a time and compare to that October band (also >=2400). 11 bands, 7,826,300 October games. Equal weight per training band's distribution prevents central ratings dominating the estimated common shape. Predict target mean/SD with quadratic regression of log moments on rating or with adjacent-November-band linear interpolation. Transform exact integer-ply distribution, round to nearest ply and clip to >=1. Score on all support including tail by Wasserstein-1 (sum absolute CDF differences on integer grid) and KS distances; compare direct adjacent-distribution interpolation. Oracle benchmark standardizes using actual October target mean/SD: descriptive only. Prior archive plotted standardized CDFs; this quantitative held-band comparison extends the plot, not a new claim of discovering chess scaling.

| Distribution | Mean W1 (plies) | Count-weighted W1 | Mean KS |
|---|---:|---:|---:|
| Raw common | 8.7384 | 4.0246 | .134605 |
| Mean-only normalization | 3.1485 | 2.1438 | .050808 |
| Global predicted location/scale | 2.0984 | 1.3202 | .037340 |
| Neighbor predicted location/scale | 1.3751 | .4952 | .027374 |
| Adjacent-distribution interpolation | 1.3056 | .3542 | .022070 |
| Oracle target-moment normalization | .4005 | .3307 | .010707 |

Strong approximate location-scale structure in this selected cohort, but predictive moment estimation matters and simple adjacent full-distribution interpolation remains better. Oracle is descriptive. Results support investigating other controls/cause types, not claiming collapse across all competitive human systems.

## 4. Brownian bound and measurement robustness

Independent symbolic algebra: sech(sqrt(2s)) = 1-s+5s²/6-61s³/90+O(s⁴), giving raw moments 1,5/3,61/15 for the standardized symmetric zero-drift Brownian exit. For independent positive random scale tau with E tau=1 and finite third moment, common deterministic shift, let A=E tau²>=1. E tau³>=A² by Cauchy-Schwarz. Skewness lower bound F(A)=((61/15)A²-5A+2)/((5/3)A-1)^(3/2). Multiplying F'(A) by ((5/3)A-1)^(5/2) gives A(305A-357)/90, hence unique minimum at 357/305, F_min=113 sqrt(3538)/3625=1.85416913263. This reproduces the earlier mathematical restriction; positive-scale mixtures may approach the bound as a scale tends to zero. No new priority claim.

Exact within-rating population skewness, count-weighted across 11 near-equal bands:
| Month | Exact plies | Full moves | Five-full-move bin midpoint, no tail cap |
|---|---:|---:|---:|
| November (7,609,242) | .823237 | .824037 | .811759 |
| October (7,826,300) | .820598 | .821464 | .809070 |

All 22 exact-ply band values are below 1.0. This measures robustness to ply/full-move and modest binning, not a general rejection of diffusion. The restriction applies to idealized zero latent drift and common opening shift, not selected decisive board games automatically. Near-equal ratings need not equal latent strength. Unknown starting bias/shift distributions, censoring/selection by cause, drift, dependence and discrete-time increments remain unresolved.

## 5. Literature and next decisions

Targeted search on chess duration scaling and Brownian mixtures (not a systematic priority clearance). Ribeiro et al. 2013, https://doi.org/10.1371/journal.pone.0054165, perform normalized *advantage* data collapse and report historical match-length distributions; distinct from the current duration-shape test. DOI https://doi.org/10.1371/journal.pcbi.1005961 studies move-level response times in millions of games, a different variable from completed game ply count. Historical opening-move scaling (Blasius and Tönjes 2009) also precedes our general scaling motivation. The supplied predecessor still needs attribution; the sharp mixture bound's mathematical priority remains open. Current search did not establish novelty.

Decision: do not promote a universal skill-response law. Retain the compact fixed-clock two-mode candidate as an exploratory reduction; no new Model C lock. Expand the duration-shape analysis and matched decomposition (E3) using existing extended histograms, test selection and dependence, and only then choose whether one new untouched later archive is justified. Current findings are internally reproducible but remain exploratory and rely on one platform, a selected cohort and count aggregates.
