# Emergent Statistical Structure and Competing Termination Dynamics in Chess

Working scientific manuscript — Part D, technical revision 3. Original source attribution, final figures and author review remain to be finalized before submission. This draft is independent of repository organization and does not alter frozen model code or parameters.

## Abstract

A competitive process can terminate through different mechanisms, and the dependence of its outcome on competitor strength can vary with the duration of the process. We investigate this structure in three monthly archives of rated online chess, comprising 280,158,483 raw games. Starting from a replication of a November 2026 game-length study, we examine the limitations of a centered fixed-boundary drift–diffusion model and extend the analysis to six time controls and five observed termination categories. An exact finite-gap decomposition separates changes in within-cause winner response from changes in the composition of termination categories. A two-exponential representation of the conditional rating-gap log-odds slope permits interval-dependent crossover behavior unavailable to a single relaxation mode. The November-fitted model passes six predefined predictive criteria on both October and September. A refined model, developed exclusively on November and October and frozen before September, combines clock-rescaled relaxation, rating-regularized local logit corrections and a normalized termination distribution. On 66,808,865 selected September games, it reduces joint negative log likelihood from 4.114331 to 4.104018 nats per game relative to a pooled-data refit of the original structure, and reduces weighted interval prediction error by 32.4%. Weighted directional agreement reaches 87.9%. Empirical shrinkage nevertheless produces smaller interval absolute error, and a specific nonmonotonicity forecast fails in October despite passing in September. Retrospective robustness tests show that termination-conditioned duration improves winner log loss more than pooled duration, while fixed-boundary drift-induced shortening is poorly calibrated at intermediate rating gaps. These results support a transferable statistical representation of termination-conditioned competitive outcomes, without identifying microscopic relaxation mechanisms.

Keywords: competitive dynamics; first passage; competing risks; conditional skill sensitivity; chess; out-of-sample prediction.

## 1. Introduction

The outcome of a contest and the time required to complete it are jointly generated. Chess offers a particularly useful observational setting because each game has an outcome, a move count, a rating pair and a clock configuration. Its termination is also heterogeneous: a game can conclude on the board or because of time expiration, with either a decisive result or a draw. The observed distribution of lengths therefore depends on both competitive play and the composition of ending mechanisms.

Prior statistical-physics work has examined move-by-move chess advantage, including anomalous diffusion and an opening-phase crossover (Ribeiro et al., 2013). Large-scale chess data have also been studied using engine evaluations (Acher and Esnault, 2016). A supplied November 2026 manuscript on game-length distributions motivates the present replication and extension; it reported a substantial discrepancy between outcome-inferred and length-inferred drift, low equal-strength skewness compared with the fixed-boundary diffusion law, and a rating-dependent reversal in the duration of favorite and upset wins. Those observations are the starting point of this study, not claimed as original discoveries here. [Bibliographic blocker: supplied main.pdf was recovered and its content verified; it begins at Introduction without title or author metadata in the visible text. Obtain author, title, publication status and stable identifier or permission to cite before submission.]

Our question is whether these departures can be organized into a mathematical description of the joint distribution of duration, termination category and winner. We distinguish three tasks: identifying restrictions of a candidate stochastic mechanism, constructing a compact phenomenological model, and testing that model on data not used in fitting. The latter is important because flexible models can accommodate temporal coupling without revealing whether it transfers to another population.

The study proceeds in discovery, development-transfer and locked-comparison stages. November is used for replication and initial model development. October is used for an unchanged evaluation of the November model, then becomes development data for a refined candidate. September is reserved until both models have been frozen. Because the months precede one another in the reverse order of evaluation, this is retrospective cross-month validation, not prospective forecasting.

## 2. Observations and statistical estimands

### 2.1 Data and cohort

We use the Lichess rated standard-game archives for November, October and September 2026, containing 95,146,393, 95,395,628 and 89,616,462 raw games respectively. The archive parser retains rating, clock, result, move count and termination metadata. Bot accounts, arena/Swiss tournaments and abnormal terminations are excluded in the relevant analytical cohort. The six modeled controls, in seconds of initial time plus increment, are 60+0, 180+0, 180+2, 300+0, 600+0 and 600+5. Lichess ratings use Glicko-2 and are proxies for skill within their respective pools (Lichess FAQ). The extended histogram initially bins mean rating into 50-point intervals and retains gap magnitudes below 1000. For modeling, mean rating is regrouped into 200-point bands; the signed White-minus-Black gap is restricted to [-400,400). Gap bins have width 25 inside [-200,200) and 50 outside, with midpoint divided by 100 used as the signed predictor g. Missing or invalid ratings and unknown results are excluded. The outcome model uses duration in full moves, ceil(plies/2), rather than plies to reduce the deterministic parity association with the winner. Positive lengths are grouped into 1–5, 6–10, ..., 116–120, and 121+ moves.

The five observed terminal categories are checkmate, normal decisive nonmate, board draw, clock win and clock draw. Normal decisive nonmate is a metadata category and is not synonymous with verified resignation. The November selection establishes 870 supported (control, rating band, gap midpoint) keys across 60 control/rating combinations. Each retained signed gap has at least 2,400 games, its mirror also qualifies, and each control/rating combination has at least four qualifying gap magnitudes. The support is set only in November. The 121+ overflow category uses the nominal representative 123, not the mean duration of its contents. The target is evaluated on that fixed support, without target-frequency filtering for likelihood scores. Interval-response measurements additionally require sufficient mirrored gap counts in both duration bins. The primary score denominator is the selected cohort, not the entire raw archive.

| Archive | Raw games | Common-support modeled games | Decisive marks |
|---|---:|---:|---:|
| November | 95,146,393 | 70,508,477 | 67,835,941 |
| October | 95,395,628 | 70,658,736 | 67,990,217 |
| September | 89,616,462 | 66,808,865 | 64,295,130 |

The three rows total 207,976,078 modeled games and 200,121,288 decisive marks. Archive checksums computed locally, checkpoint manifests, software tests and result commits are recorded in the repository. A computed checksum is not independent source-checksum verification. The raw archives are public, but aggregate counts cannot account for repeated-player dependence.

### 2.2 Conditional skill response and competing termination

Let J denote the duration bin, C the terminal category, and Y the winner when C is decisive. Write x for the observed rating and time-control covariates, including g, the signed rating-gap midpoint in units of 100 points. Define the probability of a White win conditional on duration and decisive termination by q_c(j,x). For an affine conditional logit,

\[
\operatorname{logit}q_c(t,x)=\alpha_c(t,R,L)+g s_c(t,R,L),
\]

the coefficient s_c is the conditional log-odds response per 100-point gap. It is an observational response, not the causal effect of changing a player's skill. The duration-dependent intercept accommodates color effects. The term winner prediction below always means a conditional terminal-mark probability, not a prediction before a game starts or at an intermediate move. The joint distribution can instead be marginalized over duration and terminal categories to obtain unconditional outcome probabilities, but their performance is not separately evaluated here.

For discrete cause-specific hazards h_jc(x), write S_j(x)=prod_{i<j}(1-sum_c h_ic(x)). Then the terminal mass is P(J=j,C=c|x)=S_j h_jc. For decisive categories multiply this mass by q_c for White or 1-q_c for Black. Draw categories have no additional winner mark. The last duration bin is forced to absorb the remaining probability.

This is the established competing-risk factorization (see Tutz and Schmid, 2016; Heyard et al., 2020). It yields a proper joint distribution on observed terminal events. The risk set is conditional on the selected cohort; excluded events are not treated as independently censored observations.

## 3. Restrictions of first-passage descriptions

### 3.1 Centered diffusion and symmetric boundaries

Consider X_t=vt+sigma W_t, X_0=0, with deterministic continuous symmetric boundaries ±a(t), a(t)>0. Let T be the first exit and Y its sign. On each bounded time horizon, the change of drift from zero to v has likelihood ratio exp(vX_t/sigma^2-v^2t/(2sigma^2)). On the event of exit at time t, continuity implies X_T=±a(t). By stopping on bounded horizons and then taking their union, the joint exit densities (or corresponding measures) satisfy

\[
 f_v^\pm(t)=f_0^\pm(t)\exp\left(\pm va(t)/\sigma^2-v^2t/(2\sigma^2)\right).
\]

Reflection symmetry gives f_0^+=f_0^-. Therefore the conditional log odds are 2va(t)/sigma^2, and the total density equals f_0(t)exp(-v^2t/(2sigma^2))cosh(va(t)/sigma^2). A constant boundary implies independence of duration and exit side, conditional on eventual exit. If the boundary is nonincreasing and v is nonzero, the conditional probability of the drift-favored side is nonincreasing with time. Its covariance with T is consequently nonpositive; when conditional means are finite, favorite wins are no longer than upsets. A nondecreasing boundary reverses this inequality.

These identities are related to the established drift-diffusion characterization literature (Fudenberg et al., 2020). Our use of them is to specify the restrictions to be compared against chess data, not to claim priority over general diffusion results. The observations do not reject arbitrary heterogeneous, asymmetric, state-dependent or nonstationary diffusion processes. In particular, excluding time endings and draws changes the conditional population.

### 3.2 A scale-mixture restriction

For zero drift, centered fixed boundaries and a common deterministic opening shift, write T=t0+tau Z where Z is the standardized Brownian exit time, independent of positive tau. The Laplace transform of Z is sech(sqrt(2s)), giving first three raw moments 1, 5/3 and 61/15. Assume finite third moments and rescale E[tau]=1. Put A=E[tau^2]≥1. Cauchy–Schwarz implies E[tau^3]≥A^2, hence

\[
\operatorname{skew}(T)\ge
\frac{(61/15)A^2-5A+2}{((5/3)A-1)^{3/2}}.
\]

Minimization over A≥1 gives A=357/305 and lower bound 113 sqrt(3538)/3625 = 1.854169... . This is an infimum: a two-point scale distribution approaching a zero scale realizes the limiting moment inequality, whereas strictly positive nonconstant scales cannot attain equality. The replicated weighted mean of the within-rating equal-strength skewness estimates, approximately 0.824, is below this bound. It is not the skewness of a single distribution pooled over all ratings. This observation motivates alternatives to common-shift scale mixtures but does not by itself exclude arbitrary latent drift, opening shifts, coarse length bins or selection effects. A bounded-drift extension is retained in the mathematical supplement; the latent drift bound cannot be inferred merely from marginal win probabilities.

In November discovery, a discretized board-only diffusion benchmark also had higher held-gap joint loss than the competing-hazard/two-mode model on the common 3+0 sample. The better-performing model used additional clock/draw information in training, and this comparison was not a separately frozen external test. We therefore do not claim general out-of-sample superiority over diffusion.

### 3.3 Exact invariance at three drift magnitudes

Suppose the conditional finite-exit-time laws in Sec. 3.1 agree at three distinct magnitudes of drift under a common deterministic positive symmetric boundary and constant diffusion coefficient. Then the finite-exit-time law must be degenerate. To see this, put \(x=v^2\), \(b(t)=a(t)/\sigma^2\), and \(\kappa=1/(2\sigma^2)\). Equality of the three normalized density ratios implies that for almost all pairs of exit times \(t_1,t_2\) under the zero-drift finite-exit measure,

\[
H(x)=\log\cosh(b(t_1)\sqrt{x})-\log\cosh(b(t_2)\sqrt{x})-\kappa(t_1-t_2)x
\]

takes the same value at three distinct points. For \(u>0\), \(\sqrt{x}\tanh(u\sqrt{x})\) is strictly concave in \(x\ge0\): its derivative is \((u/2)[\tanh(y)/y+\operatorname{sech}^2(y)]\), \(y=u\sqrt{x}\), with both summands strictly decreasing for positive \(y\). The difference of the log-cosh terms is the integral of this strictly concave function from \(b(t_2)\) to \(b(t_1)\). Unless those bounds coincide, \(H\) is strictly concave or strictly convex, excluding equal values at three points. If they coincide, equality at two points implies \(t_1=t_2\). Therefore the reference exit-time measure is supported on a singleton. An independent finite nonnegative delay of common distribution across drifts cannot restore exact invariance, by cancellation of its positive Laplace transform. This is an internal derivation requiring independent review and priority clearance. It is an exact restriction, not a quantitative approximation theorem for rating bins or a test of all diffusion models.

The scale-mixture bound in Sec. 3.2 also does not exclude an independent random delay. For nonnegatively skewed independent delay \(S\) and a positive scale mixture \(X\) satisfying skewness lower bound \(\gamma_*\), the third cumulant of \(S+X\) implies \(\operatorname{Var}(S)/\operatorname{Var}(S+X)\ge 1-(\gamma/\gamma_*)^{2/3}\) for nonnegative observed skewness \(\gamma\) when the right side is positive. This is conditional on the assumed model, not a measured fraction of opening time. Symmetric two-point nonnegative delay distributions can match the first three observed moments in all 11 supported near-equal 3+0 bands. Full duration comparison is consequently more informative than skewness alone.

## 4. Decomposition of the rating response

For a decisive ending at a fixed duration, let w_c(g) be the conditional probability of category c and q_c(g) the conditional probability of a White win given that category. Then q(g)=sum_c w_c(g) q_c(g). On smooth support, differentiation separates within-category response from composition:

\[
q'(g)=\sum_c w_c(g)q'_c(g)+\sum_c q_c(g)w'_c(g).
\]

For empirical paired gap bins, differentiation is unnecessary. At g>0 define qbar_c=(q_c(+g)+q_c(-g))/2, wbar_c analogously, s_c^F=(q_c(+g)-q_c(-g))/(2g), and u_c=(w_c(+g)-w_c(-g))/(2g). The exact product difference gives

\[
F(t)=\frac{q(t,+g)-q(t,-g)}{2g}
=\sum_c\bar w_c s_c^F+\sum_c\bar q_c u_c.
\]

For two duration windows, denote their difference by Delta and their average by angle brackets. Then

\[
\Delta F=\sum_c\langle\bar w_c\rangle\Delta s_c^F
+\sum_c\Delta\bar w_c\langle s_c^F\rangle
+\Delta\sum_c\bar q_c u_c.
\]

This identity separates within-category response, duration-associated composition, and gap-associated composition. It is descriptive algebra, not a causal mediation analysis. The finite-gap probability slopes in this equation are distinct from the logit slopes of the predictive models.

In November 3+0 games, the 1000–1200 band had total probability-response change +.031666, within-category +.033309, duration-composition -.001686, and gap-composition +.000043 between the two selected windows. For the 2200–2400 band the corresponding estimates were -.042711, -.004299, -.039011 and +.000600. The windows are 16–20 and 46–50 full moves; each mirrored gap/cause/window requires at least 25 wins of each color. The matched-support coverage is approximately 99.3% and 94.7% for these two bands. Terms are rounded. The contributions demonstrate that a reversal of the aggregate response can reflect different combinations of within-category variation and composition. These are matched-cell discovery estimates, not external confirmations of this specific decomposition. Other bands, sparse support and the log-odds clock-selection analysis belong in the supplement.

## 5. Phenomenological relaxation and predictive models

### 5.1 Original model A

For fixed rating, control and decisive category, the single-mode form is s(t)=s0+A(1-exp(-t/tau)). Its change on any positive-duration interval has the sign of A. The two-mode representation is

\[
s(t)=s_0+A(1-e^{-t/\tau_1})+B(1-e^{-t/\tau_2}),\quad 0<\tau_1<\tau_2.
\]

Writing F_i=e^{-t_1/\tau_i}-e^{-t_2/\tau_i}>0, the interval change is A F_1+B F_2. If the amplitudes at fixed category/control are affine in r=(R-1700)/500, A=a0+a1 r and B=b0+b1 r, a crossover rating is

\[
R_c(t_1,t_2)=1700-500\frac{a_0F_1+b_0F_2}{a_1F_1+b_1F_2},
\]

when the denominator is nonzero. Thus the crossover is interval-dependent in general. At most one isolated stationary point exists because the derivative is a sum of two exponentials with distinct rates; when AB<0 the candidate stationary point is log[-A tau2/(B tau1)]/(1/tau1-1/tau2), provided it belongs to the duration domain. The trajectory satisfies

\[
s''+(\tau_1^{-1}+\tau_2^{-1})s'+(s-s_\infty)/(\tau_1\tau_2)=0
\]

with s_infty=s0+A+B. The ODE is a consequence of the chosen reduced representation, not an independently observed law of player behavior.

Model A is fitted by weighted binomial likelihood with regularization for winner marks and discrete multinomial risk-set likelihood for termination. Its two-mode mark model has 46 coefficients (constant 30, single 38, flexible 72), whereas the terminal hazard has 375 coefficient entries. The exact feature vectors, penalties, optimizer conventions and proof details are given in the technical supplement. It uses rating, category and time-control effects and a shared color/time baseline. The finite timescale grid is selected in November internal folds; the frozen timescales are 20 and 40 full moves. Constant, single-mode and flexible alternatives are retained as locked comparators. The grid and model class limit identifiability; the timescales should not be interpreted as measured microscopic constants.

### 5.2 Refined model B

After the October transfer test, we use only November and October for development. A pooled-data refit of the original structure (A-refit) isolates the benefit of additional data. The expanded backbone uses u=t exp(-.35 L-.35 C_clock), where L=log[(base+40 increment)/180] and C_clock is the clock-win indicator. Its 76 coefficients allow nonlinear rating effects and rating/clock/category interactions. The 40-move clock convention is fixed rather than estimated.

The complete model adds 9,000 penalized local coefficients (60 control/rating combinations × 25 duration bins × 3 decisive causes × 2 coefficients), in addition to the 76 backbone coefficients. Specifically it adds local intercept and slope corrections, ell_B=ell_clock+delta_alpha+(g/4)delta_beta, with graph nodes indexed by duration, rating, control and decisive category. Given design X, offset ell_clock, total counts n and White wins w, fit delta by minimizing the binomial negative log likelihood plus delta^T P delta/2. Positive ridge ensures strict convexity. Graph penalties share information across adjacent rating and/or duration nodes. The selected affine field uses ridge 100, rating neighbor penalty 500, and duration neighbor penalty zero, in the effective-count convention of the implementation. This choice follows a fixed rule on two-month cross-validation results and is not based on September. The graph regularization is an established statistical approach (Tuck et al., 2021).

The refined terminal mass is a normalized exponential tilt of a smoothed empirical reference:

\[
p_B(j,c|x)=\frac{p_0(j,c|R,L)\exp[d_0+d_1(g/4)+d_2(g/4)^2]}{\sum_{k,e}p_0(k,e|R,L)\exp[d_0(k,e)+d_1(k,e)(g/4)+d_2(k,e)(g/4)^2]}.
\]

The d coefficients depend on rating, duration, control and category: 22,500 penalized coefficient entries (60 × 25 × 5 × 3). Together the winner and terminal components contain 31,576 stored coefficient entries, not 31,576 independent effective degrees of freedom. The normalization cancels any common tilt across terminal cells, and regularization shrinks local coefficients. No effective-degrees-of-freedom estimate is reported. The reference distribution is pooled over training gap cells and geometrically interpolated across missing rating bands. Ridge 100 and duration/rating graph penalties 500 each are used for the selected weak tilt. The terminal law is positive and normalized; its discrete hazards are recovered by dividing each terminal mass by the total remaining mass. This is a semiparametric predictive distribution, not a model of independent latent clocks. In particular, the corrected response is not constrained to satisfy the two-mode ODE.

## 6. Validation design and results

The joint negative log likelihood is L_J+L_{C|J}+(D/N)L_Y, where the first two terms are averaged over all selected games and the decisive winner loss is averaged over the D decisive games among N selected games. We report it alongside each component. All logarithms are natural. Negative log likelihood is a proper probabilistic scoring criterion (Gneiting and Raftery, 2007); the numerical evaluator clips tiny probabilities for stability. Its sample average does not require an independence assumption for arithmetic, but statistical uncertainty would require a dependence-aware analysis. We measure predicted changes in conditional logit slope over the locked 13–28, 18–48 and 28–48 representative-move contrasts. Empirical slopes are estimated separately from matched signed gap cells with at least 100 decisive games per gap/cause/window and at least six mirrored gap bins. For affine models the predicted contrast is a direct coefficient evaluation; nonlinear empirical comparator probabilities are projected on the common target design weights to define the same estimand. The weighted absolute error and sign agreement use the total count in each contrast's two duration bins. These overlapping contrast weights are not counts of unique games.

### 6.1 Original model: two external months

| Quantity | Locked requirement | October | September |
|---|---:|---:|---:|
| Mark gain vs constant | ≥ .000050 | .000102648 | .000102145 |
| Mark gain vs single | ≥ .000025 | .000066081 | .000066666 |
| Excess vs flexible | ≤ .000020 | .000001507 | -.000000817 |
| Interval MAE | ≤ .080 | .050154 | .051586 |
| Weighted sign agreement | ≥ .65 | .736695 | .720053 |
| MAE gain vs single | ≥ .005 | .016016 | .014882 |
| Eligible-game coverage | ≥ .95 | .992584 | .993016 |
| Supported prediction cells | ≥ 80% of 455 | 450 | 444 |
| November weight coverage | ≥ .90 | .999489 | .998629 |

Both months pass all six primary criteria and the three coverage conditions. The secondary hazard tolerance (excess joint loss over empirical duration/cause ≤ .015) also passes in both months, but the hazard model is inferior to the empirical reference. The thresholds are practical discovery-calibrated tolerances, not formal tests of statistical significance.

A separately locked secondary prediction concerns equally weighted 2000–2200 and 2200–2400 rating bands for 3+0 checkmate endings. Model A predicts +.059004 for 13–28 moves and -.031315 for 28–48 moves. October yields -.062711 and -.111052, failing the early sign. September yields +.114164 and -.096631, passing both signs but not closely reproducing their magnitudes. We therefore cannot claim a month-invariant nonmonotonic response in this particular population.

### 6.2 Refined model: September comparison

| Candidate | Winner NLL | Native joint NLL | Common B duration joint NLL | Interval MAE | Weighted sign |
|---|---:|---:|---:|---:|---:|
| A | .686879060 | 4.114592120 | 4.104454804 | .051586380 | .720053 |
| A-refit | .686875070 | 4.114330855 | 4.104450964 | .051072999 | .714860 |
| B-clock | .686811347 | 4.104389639 | 4.104389639 | .047570232 | .835414 |
| B | .686425498 | 4.104018308 | 4.104018308 | .034547428 | .879050 |
| Empirical 50 | .686471455 | 4.104125704 | 4.104062536 | .030312902 | .864569 |
| Empirical 200 | .686463787 | 4.104118324 | 4.104055156 | .031205641 | .863845 |

The empirical marks shrink training cell winner counts toward A-refit probabilities with prior counts 50 or 200, and use the pooled empirical terminal law for native joint scores. Comparing under the same B duration distribution isolates the mark loss. All models use the same 66,808,865 September games, including 64,295,130 decisive games, with 444 interval cells and identical reference-weight coverage.

The four locked B criteria relative to A-refit pass: mark improvement .000449571 (required ≥ .0002), joint improvement .010312547 (≥ .005), interval MAE gain .016525571 (≥ .005) and weighted sign agreement .879050 (≥ .65). The MAE reduction is 32.36%. The B-clock mark gain over A-refit is .000063723, and the additional residual-field mark gain is .000385848. Neither constitutes a causal decomposition of player behavior.

The native joint gain over A-refit decomposes exactly by the scoring rule into .002163043 from duration, .007716848 from termination category conditional on duration, and .000432656 from the decisive mark contribution weighted by D/N. Thus 95.8% of the gain comes from the terminal distribution, and the improvement cannot be attributed primarily to relaxation dynamics. Relative to the stronger empirical baselines, B's native joint gains are only .000107396 and .000100016, respectively. B gives better winner likelihood and weighted sign agreement than both baselines, but worse interval MAE. Model B is not uniformly dominant.

### 6.3 Post-lock subgroup diagnostics

The following September subgroup summaries are descriptive after the evaluation, not additional acceptance criteria. B lowers interval MAE relative to A-refit in every time control: 1+0 (.070238→.041321), 3+0 (.051115→.034388), 3+2 (.037265→.033996), 5+0 (.041386→.034121), 10+0 (.028982→.018122), 10+5 (.054593→.050615). It also improves all three decisive categories. The empirical-50 baseline is better than B in four of six control-specific MAEs, whereas B wins for 10+0 and 10+5. B predicts the wrong early sign for the 2200–2400 checkmate band in September, despite its successful global gate. That observation reinforces the need to distinguish global predictive performance from local dynamical accuracy.

### 6.4 Equal-weighted sensitivity of interval diagnostics

To examine dependence on population weighting after the locked evaluation, we also report the arithmetic mean absolute error across the 444 common interval cells, median absolute error, and unweighted fraction with the correct sign.

| Candidate | Equal-cell MAE | Median absolute error | Equal-cell sign agreement |
|---|---:|---:|---:|
| A | .063855 | .046187 | .725225 |
| A-refit | .063411 | .046552 | .729730 |
| B-clock | .057917 | .040893 | .808559 |
| B | .048860 | .035580 | .851351 |
| Empirical 50 | .046374 | .033432 | .826577 |
| Empirical 200 | .046520 | .034092 | .824324 |

The B-versus-A-refit MAE reduction persists under equal weighting (22.95%, versus 32.36% under the locked count weighting). B lowers absolute error in 279 of 444 cells relative to A-refit; those cells carry 64.92% of the contrast weight. It improves 221 cells relative to empirical 50, carrying 45.18% of weight. Empirical shrinkage still wins both mean and median absolute-error comparisons; B retains the best sign agreement. This supports the aggregate comparison without implying pointwise superiority. Equal-cell and count-weighted summaries represent different estimands; sparse cells are not necessarily as precisely measured. These are descriptive sensitivity diagnostics derived from the same archived September predictions, not a second independent validation or a revised gate.

### 6.5 Post-lock measurement and mechanistic diagnostics

We investigated the finite-gap probability contrast, separately from the locked logit-response forecasts, across the three inspected months. With identical common support and November weights across six duration specifications (alternative full-move pairing, earlier/later windows and narrower/wider windows), the selected 1000–1200 3+0 contrast was positive in 18 of 18 month-specification comparisons, while the 2200–2400 contrast was negative in 17 of 18. Finer 100-point rating strata give mixed signs, and cross-month weighted agreement over all control/rating strata varies by specification. Therefore this is evidence of a robust selected contrast, not a universal transition rating. Duration parity reveals the winner mechanically in nearly all mate and clock victories, and for approximately 88% of normal decisive nonmate games. The full-move binning mitigates rather than eliminates this issue. Both highlighted bands exhibit a negative conditional White probability-center shift at later durations; the antisymmetric finite-gap slope is not synonymous with an increase or decrease in both favorite orientations. The paired decomposition is descriptive.

Following the predecessor’s outcome-versus-length drift discrepancy, we tested fixed-boundary Brownian duration laws against empirical and gamma benchmarks in the 3+0 board-decisive cohort. Marginal White-win probability in a November signed-gap/rating cell sets the dimensionless drift \(\lambda=\operatorname{logit}(p_W)/2\). The normalized duration density is tilted by \(\cosh(\lambda)\exp(-\lambda^2 t/2)\) in standardized time; the mean relative to zero drift shifts by \(\tau[\tanh(\lambda)/\lambda-1]\). Delay and scale are matched to November near-equal band moments. On common feasibility support (9,793,494 October and 9,338,197 September board-decisive games), empirical near-equal duration plus constant cell winner probability yields joint board loss 3.074702 and 3.074032 nats/game; gamma near-equal 3.084504 and 3.083877; Brownian with uniform delay 3.104332 and 3.103620. The matched zero-drift duration variants outperform the corresponding tilted forms in both months. The nonboard part of the full joint benchmark is identical and empirical across these alternatives. In the 100–200 point gap-midpoint range, the model's mean shortening relative to November near-equal duration was 0.920 and 0.928 plies, versus observed changes of -0.027 and +0.030 plies. At larger gaps, shortening is more pronounced. These are retrospective moment-matched comparisons, not optimized fits of all possible diffusion models.

Finally, across six controls and 1095 November-supported signed cells, using fixed 50-game prior shrinkage, a time-varying winner forecast improves held-month loss relative to a constant-cell winner rate by .000313 (October) and .000310 (September) nats per decisive game. Conditional on terminal category, time-varying winner prediction improves the cause-only forecast by .000624 and .000599, respectively. The latter gain exceeds the former in all 12 control-month combinations, while some sparse extreme rating subgroups have negative gain. The comparison covers 68,300,340 and 64,570,745 decisive target games. It measures conditional forecast improvement, not causal information or a significance test. All these analyses were performed after both target archives had been inspected; they support robustness but do not reset the original validation protocol. Full new analyses and numeric tables are archived in Phases F/G.

## 7. Discussion and limitations

The most robust result is transferable duration-dependent conditional rating response: the constrained two-mode representation improves on constant and single-mode alternatives in both held-out months. Its two timescales are descriptive. The richer model improves predictive accuracy on a third-month test relative to an identical-structure pooled-data refit, while empirical alternatives remain competitive. The mathematical restriction and response decomposition clarify why simple first-passage or one-mode descriptions may be inadequate and why the aggregate response alone does not identify a single mechanism.

Several limitations restrict interpretation. Ratings are noisy, rating pools differ by time-control class, and games are not independent draws from distinct players. Repeated-player membership makes the data dyadic, so naïve game-level standard errors would not establish inferential precision (Aronow et al., 2015). Termination categories reflect recorded metadata, not all underlying reasons for a game ending. Complete-case selection conditions the population. Time and gap binning obscure local structure. The same months used for candidate selection cannot be counted as independent confirmation of B. The September test is retrospective, one-platform, and lacks player-cluster uncertainty estimates. There is no direct observation of board advantage or evidence that the fitted modes represent unique physical processes. The small absolute improvements relative to strong empirical baselines are reported in nats rather than inflated percentage claims. The number of raw games is not the number of independent observations.

The manuscript should distinguish the original replicated observations from the present contribution. Further research could evaluate actual board-advantage trajectories, player-level dependence, and truly later archives. Additional raw data are not required to report the completed experiment. If September informs a new model or selection, another untouched archive is required for a fresh validation.

## 8. Reproducibility and references

Lichess database: https://database.lichess.org/

Original frozen A: commit 461bf82ff8bd2fcc0cff8dde7f9c80bef83a8f6d; protocol docs/PART_C_LOCK.md and predictions/part_c_intervals.csv. October transfer: commit 27f8c05a845a85a9ecf3ced5d8dd9f774defdbf2. Frozen B: commit 601e5dd1d9c031bd7b5401ff32f2265fc890bb8c; protocol docs/MODEL_B_LOCK.md. September scores, exact gate, intervals and manifest: commit 7206b5147b391dbb0200894fb7d1a239b1399757, run 49929273034. All result records are immutable commit references. Revision 3 adds the retrospective Phase F/G analyses and internal mathematical audit, but no new archive and no change to locked acceptance criteria. See research_support/phase_f and research_support/phase_g for code, exact support, checksums and numeric results.

Verified contextual references for this draft:
- Ribeiro, H. V., Mendes, R. S., Lenzi, E. K., del Castillo-Mussot, M., & Amaral, L. A. N. (2013). Move-by-Move Dynamics of the Advantage in Chess Matches Reveals Population-Level Learning of the Game. PLOS ONE 8, e54165. https://doi.org/10.1371/journal.pone.0054165
- Fudenberg, D., Newey, W., Strack, P., & Strzalecki, T. (2020). Testing the drift-diffusion model. PNAS 117, 33141–33148. https://doi.org/10.1073/pnas.2011446117
- Tuck, J., Barratt, S., & Boyd, S. (2021). A Distributed Method for Fitting Laplacian Regularized Stratified Models. JMLR 22(60), 1–37. https://jmlr.org/beta/papers/v22/19-345.html
- Acher, M., & Esnault, F. (2016). Large-scale Analysis of Chess Games with Chess Engines: A Preliminary Report. arXiv:1607.04186. https://arxiv.org/abs/1607.04186.
- Tutz, G., & Schmid, M. (2016). Modeling Discrete Time-to-Event Data. Springer. https://doi.org/10.1007/978-3-319-28158-2
- Heyard, R., Timsit, J.-F., Held, L., & COMBACTE-MAGNET consortium (2020). Validation of discrete time-to-event prediction models in the presence of competing risks. Biometrical Journal 62(3), 643–657. https://doi.org/10.1002/bimj.201800293
- Gneiting, T., & Raftery, A. E. (2007). Strictly Proper Scoring Rules, Prediction, and Estimation. JASA 102, 359–378. https://doi.org/10.1198/016214506000001437
- Aronow, P. M., Samii, C., & Assenova, V. A. (2015). Cluster–Robust Variance Estimation for Dyadic Data. Political Analysis 23(4), 564–577. https://doi.org/10.1093/pan/mpv018
- Lichess FAQ: https://lichess.org/faq ; ratings: https://lichess.org/page/rating-systems
- Additional chess decision-time and related literature is indexed in archive/literature/core_references.bib. A complete priority review and verification of the supplied source attribution remain outstanding.

Drafting note: final manuscript requires author review of derivations and source attribution, review of the exact methods specification now recorded in the technical supplement, figure selection from existing figure archive, and a journal-specific disclosure statement where applicable. No claim of novel general-purpose statistical methods, universal chess dynamics or newly established microscopic law is made.
