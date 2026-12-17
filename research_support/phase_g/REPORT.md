# Phase G — Joint duration–winner benchmark and dependence audit preparation

16 December 2026. Retrospective sensitivity analysis using verified November, October and September exact histograms. November-only model fitting, but both comparison months previously inspected; not a new confirmatory test of the original locks. A/B parameters, predictions, support and gates unchanged.

## 1. A stricter first-passage comparison

For centered standard Brownian motion with dimensionless drift lambda between fixed boundaries ±1, P(upper)=logistic(2 lambda), and the joint exit-time density factors into exit-sign probability and marginal density:

    f_lambda(t) = f_0(t) cosh(lambda) exp(-lambda^2 t/2).
    E[T_lambda] = tanh(lambda)/lambda, with continuous value 1 at zero.

These are established drift-diffusion identities, not new mathematical claims. The supplied 20-page predecessor (main.pdf, first page begins with Introduction, authors/title not present in the inspected front/back text) already compares drift inferred from wins against length and reports weaker gap effects on lengths, low skewness, gamma agreement, and upset-duration structure. The additions here are the explicit common-support cross-month predictive scoring, random-delay alternatives, and matched terminal-law comparisons; the original empirical discrepancy is replicated, not newly discovered. No predecessor file or unpublished text is uploaded. For each November signed-gap/200-point rating cell infer lambda=logit(p_W)/2 from a Jeffreys-smoothed board-decisive marginal White-win probability. Fit the duration scale and independent constant, two-point or uniform delay from November exact near-equal (|actual gap|<50) moments, treating these games approximately as zero drift. Constrain delay nonnegative. Compare tilted vs otherwise identical zero-drift models, gamma (near-equal band moments or signed-cell moments), empirical November near-equal and cell duration distributions, and empirical cell time-varying winner probability with Beta backoff of 50 games. The empirical near-equal tilt applies exp(-lambda^2 t/(2 tau_ref)) to the exact observed near-equal distribution before binning, with tau_ref=sd*sqrt(3/2); deterministic common delay cancels in normalization. This last is a diagnostic semiparametric tilt, not an assertion of Brownian shape.

All data: positive plies, gap bin from -400 to +399, same rated eligible cohort. Full-move time bins 1–5,...,116–120,121+; no exact ply parity in forecasts. Joint study: 3+0 only, November cell counts >=1000 total, >=500 decisive, >=500 board decisive, near-equal band count >=2400. No target selection (other than existence of target observations to score). Board part combines mate/nonmate for direct comparison with a two-boundary exit model. Full joint hybrid: November empirical board-decisive probability; same empirical conditional law for clock W/B, board draw and clock draw in every candidate. Thus this is a matched full terminal-law benchmark holding nonboard forecasts fixed, **not** a mechanistic competing-clock model or distinct checkmate/nonmate prediction. Use a uniform 10^-6 probability mixture to avoid infinite held-out loss; also check 10^-3. Record true structural zero violations before contamination. Empirical duration histograms add 0.5 pseudocount per bin; outcome backoff is fixed, not tuned on target.

On common feasibility support, 153 signed cells, 9,793,494 October and 9,338,197 September board-decisive games; full joint denominator 13,941,837 and 13,327,289 respectively.

| Candidate | Oct board NLL | Sep board NLL | Oct full NLL | Sep full NLL |
|---|---:|---:|---:|---:|
|Empirical cell time-varying mark|3.074559|3.073904|3.828112|3.829911|
|Empirical near-equal duration|3.074702|3.074032|3.828212|3.830000|
|Empirical near-equal tilt|3.074777|3.074123|3.828265|3.830064|
|Empirical cell independent|3.074818|3.074147|3.828294|3.830081|
|Gamma cell|3.084429|3.083816|3.835046|3.836856|
|Gamma near-equal|3.084504|3.083877|3.835098|3.836898|
|Brownian uniform, zero drift|3.104186|3.103470|3.849060|3.850758|
|Brownian uniform, tilted|3.104332|3.103620|3.849162|3.850863|
|Brownian two-point, zero drift|3.384592|3.382192|4.053982|4.053910|
|Brownian two-point, tilted|3.385376|3.382975|4.054533|4.054458|
|Brownian fixed, zero drift|3.928329|3.918421|4.456890|4.450299|
|Brownian fixed, tilted|3.928993|3.919089|4.457356|4.450767|

NLL in nats per corresponding game; lower is better. Empirical near-equal duration is competitive even against gap-specific duration histograms, supporting approximate gap-insensitivity of duration conditional on rating, 3+0 and board-decisive selection. Tilting worsens its prediction and all three Brownian model variants in both months, including the 10^-3 smoothing sensitivity. Brownian models are moment-matched rather than fully optimized; the result is restricted to this calibration, shared delays and the board-selected cohort. Fixed-delay candidates put zero probability on 544,338 October and 513,330 September observed board games before contamination; uniform delay substantially reduces this to 437 and 351. This explicitly reveals why fixed positive delays are inadequate at very short durations.

The full feasible per-candidate support is also retained: 200 signed cells for empirical benchmarks, 10,838,254 Oct / 10,275,821 Sep board games, 15,521,416 / 14,754,698 all terminal games (99.80% / 99.81% of the broad 3+0 cohort).

### Mean-duration calibration

For independent common delay and fixed scale tau, the predicted mean length shift from zero drift is tau(tanh(lambda)/lambda-1) <=0. In 100–200-point gap-midpoint strata, the fixed-delay model predicts average shortening of 0.920 October / 0.928 September plies from November's near-equal band mean. Observed changes are -0.027 / +0.030 plies. At 200–400 points the observed shortening is more substantial (-1.870 / -1.547) and the prediction (-1.909 / -1.999) is closer, although this subgroup contributes only 29,686 / 27,049 observations in the training-supported signed cells. The pointwise signed-cell mean MAE is generally worse for tilt than the gap-independent near-equal benchmark. These are not a matched-player causal effect of skill; the reference is a November band mean and comparison-month distribution shifts can contribute.

The tilted CDF is checked against five analytic means for lambda=0,.1,.7,1.5,3 and the exact zero-drift third raw moment, monotonicity. Exact image and eigenfunction series are used; uniform delay integrated by 64-point Gauss–Legendre quadrature. The empirical exact-duration mean diagnostic uses observed half-moves, not bin representatives. A full gap-specific fit, arbitrary latent drift, moving bounds, starting-point heterogeneity and different selection mechanisms remain possible.

## 2. Transferable duration information conditional on termination

Across six controls, on the November-only support (1095 signed cells), score four November-trained Beta-backoff winner models on October and September: constant per cell; time-specific; cause-specific; time-and-cause-specific. The three decisive categories are checkmate, normal decisive nonmate, clock win; draw outcomes excluded. Time and cause conditional probabilities back off to the marginal cell rate with prior weight 50; time-and-cause probabilities back off to the cause-specific rate. Score difference is held-month predictive log loss gain (not a plug-in mutual information estimate, inferential significance test or causal effect).

| Month | Decisive games | Gain from time alone | Gain from time within cause | Ratio |
|---|---:|---:|---:|---:|
|October|68,300,340|.000313|.000624|1.99|
|September|64,570,745|.000310|.000599|1.93|

The within-cause gain exceeds the pooled time gain in all 12 control/month combinations. Some sparse extreme rating bands have negative held-out gains, preserved in the tables. The magnitudes are small in nats per game and should not be inflated into claims of large forecast accuracy. This supports reproducible conditional temporal structure and warns that pooling ending types obscures some of it. It does not identify a physical mechanism. Repeated-player dependence and population shocks remain unaccounted for.

## 3. Dependence work

Original extended histograms and checkpoint branches intentionally contain no player identities. The raw chunk-zero artifact for September (run 49868527002, artifact 17033483172, 536,871,364 ZIP bytes) exists and is scheduled to expire Dec 23, 2026. Connector download returned action failure. No new archive acquisition. Prepared C++ sample extractor reusing original parser, tested with synthetic complete games/reversed player roles and truncated input rejection; run-local numerical keys kept only in ephemeral CSV; username and selected game-ID map never written. Hash-based sampling optional for a full verified stream. The manually dispatched workflow uses only the already-staged byte-zero chunk, verifies the plan/chunk digest and parses one million complete early-month games. It is a chronological prefix pilot, NOT a random monthly sample. A full archive audit requires the complete verified compressed stream before artifact expiry, using uniform game-ID hashing and repeated-player clusters; no full-month interval can be inferred from the prefix. As of this report, no actual ID-based estimate reported. Do not publish raw player/sample rows.

For the two preselected 3+0 bands, use the original Phase F baseline support and November reference weights. Primary min 25 games per sign/window/gap, sensitivity min 10, return explicit insufficient-support status rather than silently discard strata. Report dyadic score-cluster variance, IID reference, sample degree concentration and diagnostic normal intervals where defined. Variances assume dyadic dependence and do not handle all shared environmental shocks. Independently validate real sample filtering against original analytical counts before claiming full-month inference.

## Reproducibility

```
python joint_benchmark.py INPUT OUT
```

Same Phase E2 INPUT paths/checksums as Phase F. Code, full cell tables, coverage, model parameters, zero probabilities, contamination sensitivity and mean calibration included. Compressed CSVs are lossless gzip. Figures generated from summaries. No new data or tests of prior frozen model gates.
