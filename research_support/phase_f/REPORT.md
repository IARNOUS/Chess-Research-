# Phase F — Parity, measurement, and diffusion robustness

16 December 2026. Post-lock exploratory analyses using the three existing Phase E2 histograms. No new untouched month; October and September are retrospective transfer tests of November-fit models, not fresh confirmatory holdouts. No change to frozen Models A/B, Part C predictions or prior results.

## Finite-gap crossover

At signed gap +/-g in units of 100 rating points and each duration window, define q+ and q- as the fraction of decisive games won by White, for the White-favorite and Black-favorite orientation respectively. F=(q+-q-)/(2g) measures the antisymmetric finite-gap response. The late-minus-early contrast is decomposed using the previous exact three-term identity (within-cause, duration composition, orientation composition).

Three valid decisive causes and six primary controls; duration bins use full-move periods (ceil(plies/2)) or the alternative floor pairing. Nine specifications: baseline 16–20/46–50, floor pairing, shifted earlier 14–18/44–48, shifted later 18–22/48–52, narrower 17–19/47–49, wider 15–21/45–51, 50/100-point gap bins, 100-point rating bands. Native bins otherwise; absolute gap <400. All 24 sign/window/cause/outcome cells must contain at least 25 games. Fixed common support across months with November weights. For comparisons across six time specs, further intersect all six supports and use baseline November weights. These are sensitivity analyses, not independent replications.

| 3+0 rating band | Nov | Oct | Sep |
|---|---:|---:|---:|
|1000–1200 baseline (cross-spec fixed support)|.032111|.021145|.013708|
|2200–2400 baseline (cross-spec fixed support)|-.050767|-.008511|-.064800|

Lower band positive 18/18 month-spec comparisons; higher band negative 17/18 (earlier-window October +.005826). Both 50- and 100-point gap bins preserve all six baseline month-band signs on their own common supports. Finer 100-point rating bins show only 4/6 expected signs in each broad band; no exact transition rating established. Across all 44 fixed-support control/rating groups, weighted three-month agreement varies approximately 49–68% depending on time specification: the highlighted contrast is not universal.

## Parity and color-center caveat

| Cause | Games | Last mover not winner |
|---|---:|---:|
|Checkmate|52,046,901|0|
|Clock|64,431,590|44|
|Normal decisive nonmate|85,676,240|10,510,917|

Eligible positive-length decisive histograms, all supported controls; parity is post-outcome information and must not be treated as exogenous. Coarsening to full-move periods mitigates parity leakage, not necessarily all selection.

At fixed g, center a=(q++q-)/2. Let D_W=Delta q+/g and D_B=-Delta q-/g. Then Delta F=(D_W+D_B)/2 and Delta a=g(D_W-D_B)/2. Across both highlighted bands and all six time variants, the weighted D_W is negative and D_B positive in every month. The common-support weighted Delta a is -0.0120/-0.0156/-0.0109 in the lower band and -0.0357/-0.0331/-0.0380 in the higher band (baseline, Nov/Oct/Sep): a material duration-dependent color center. This is NOT a causal change in White advantage or an equal-rating intercept; game duration and termination are selected endogenous outcomes. Nor can the headline antisymmetric contrast be described as both favorites changing in the same direction.

## Matched duration prediction

Exact near-equal (|gap|<50), positive-duration 3+0 decisive nonclock board cohort with >=2,400 games per band in all three months; 11 supported bands. Fit November moments only; compare October/September exact empirical CDFs. Models: centered Brownian first exit plus deterministic nonnegative shift (two moments), symmetric two-point or uniform independent nonnegative delay (three moments); gamma and lognormal two-moment distributions; November band empirical distribution. All models discretized to positive integer plies; CDF distances evaluated over the full supported range with residual modeled tail <1e-12. No optimizations against test months. No claim these fits are maximum likelihood or optimal members of their families.

| Model | Oct W1 | Sep W1 |
|---|---:|---:|
|Empirical Nov|.108854|.173570|
|Gamma|.932179|.954342|
|Brownian + uniform delay|1.839090|1.840323|
|Lognormal|1.900349|1.933471|
|Brownian + two-point delay|3.442087|3.442907|
|Brownian + fixed delay|4.613411|4.642393|

Common feasible support eight bands, 7,237,422 Oct games and 6,942,348 Sep games. W1 in plies, game-weighted by test-month band size. Full 11-band scores preserved separately; uniform delay infeasible in three bands due to negative support. Brownian comparisons have duration-marginal scope only, not joint outcome/termination calibration. Empirical baseline very flexible; comparison is predictive, not adjusted for model complexity. Numerical survival integration validates first three exit moments and code checks the CDF and tails.

The [mathematical audit](MATHEMATICAL_AUDIT.md) derives an exact three-drift-magnitude restriction and scale-mixture skewness bound. Skewness alone does not rule out random independent delay. No broad novelty claim established.

## Repeated-player uncertainty

The supplied dyadic-variance script is prepared and passes synthetic comparison with explicit pairwise summation, including repeated and reversed dyads. For a fixed weighted contrast, its variance estimator sums squared player-level score totals minus squared unordered dyad totals; a common player or common pair can induce dependence. Real chess IDs are **not** present in histograms; no empirical dyadic interval computed. Need deterministic uniform game-ID-hash sample from raw games with hashed stable player IDs; preserve same fixed gap support, report sparsity/coverage and player concentration. Keep IDs ephemeral. Analyze separate control/rating contrasts and handle negative variance estimates transparently. Estimator assumes dyadic dependence structure, not general ecosystem shocks. New independent month required for any further selected confirmatory claim.

## Reproduction

The existing Phase E2 exact histogram SHA-256 checks are embedded in both scripts. Stage the three files at INPUT/{nov,oct,sep}/extended_hist.csv; use the same November, October, September artifacts as Phase E2 (not re-download archives solely for N).

```
python parity_robustness.py INPUT OUT
python diffusion_robustness.py INPUT OUT
python dyadic_uncertainty.py --test
```

Python 3.11+ with NumPy, pandas, SciPy. CSV.gz tables are gzip-compressed versions of generated CSV (no data transformation). The script methods, thresholds, and choices are exploratory; all cells and failures retained. See SHA256SUMS for artifact integrity.
