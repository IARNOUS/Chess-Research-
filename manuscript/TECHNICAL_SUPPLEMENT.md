# Technical supplement — complexity-science revision

Companion to the [working manuscript](PART_D_WORKING_DRAFT.md).

## Cohort and notation

Let $b$ denote the lower endpoint of the mean-rating band, $R=b+100$, $r=(R-1700)/500$, $t$ the representative of a 5-move bin, $z=(t-33)/30$, and $g$ the signed gap midpoint in units of 100 rating points. In the parser the mean-rating histogram key is floor((WhiteElo+BlackElo)/100)\*50, and negative gap bins use mathematical floor rather than truncation. The 25 time representatives are 3,8,…,118,123 (last is 121+ overflow). Exclude zero lengths; November prep excludes 57 zero-move games on its pre-support eligible population. The 870 training-supported keys span 60 rating/control strata. Let C=(1_nonmate,1_clock_win) in the decisive winner model, K=(1_control=180+0,1_control=180+2,1_control=300+0,1_control=600+0,1_control=600+5), L=log((base+40inc)/180), I=40inc/(base+40inc). Intercepts are referenced to checkmate and 60+0. Juxtaposition of a vector and scalar means componentwise multiplication.

## Analysis support and measurement

| Analysis                           | Support and weights                                                                                                                                                                                                                                                                           |
|:-----------------------------------|:----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| Locked joint and mark scores       | 870 November-selected signed control/rating/gap keys, 60 control/rating groups. 66,808,865 September games, 64,295,130 decisive. No target counts select likelihood keys.                                                                                                                     |
| Locked interval response           | 455 predefined contrasts; 450 October and 444 September meet target support. Pairwise window matching: at least 100 decisive games per signed gap in each bin, at least six signed gaps in mirrored pairs. Count weighting over windows, not unique games.                                    |
| Selected response and mixture null | 44 control/rating groups on intersection across all three months and six duration specifications. Minimum 25 wins of each color for each gap sign/category/window. Fixed baseline November weights. Selected 3+0 bands retain five and three gap pairs respectively.                          |
| Duration information               | 1095 November-supported signed keys, separate broader cohort; 68,300,340 October and 64,570,745 September decisive games.                                                                                                                                                                     |
| Empirical repeatability            | 443 of the locked September contrasts after intersecting qualifying mirrored gap support with October. September count weights recomputed on intersection.                                                                                                                                    |
| Exact skewness                     | Near-equal actual rating difference below 50 points, positive-length board-decisive games. Each control/rating band has at least 2400 such games in each month. Common bands across months, weighted by board games. Clock share among all positive-length near-equal endings on these bands. |
| Restricted shape benchmark         | Eight common-feasible near-equal 3+0 rating bands, 7,237,422 October and 6,942,348 September board-decisive games.                                                                                                                                                                            |

Mapping distinct analytical supports and denominators.

Exact-ply parity is closely associated with the winner: among the eligible positive-length decisive games, the last mover is the winner in all 52,046,901 checkmates, all but 44 of 64,431,590 clock wins, and approximately 88% of 85,676,240 normal decisive nonmate games. Full-move periods reduce the deterministic association without removing all terminal selection; ceiling and floor pairings and window sensitivity are included in Phase F. In the two highlighted bands, the White-win probability center declines in later games even while the antisymmetric gap response has different signs. This is why the color-center benchmark is informative. A direct parity-shuffled null is not supplied; final ply parity is a consequence of the ending, not a pregame covariate.

## Predictive model representations

### Original model A

For fixed rating, control and decisive category, the single-mode form is $s(t)=s_0+A(1-e^{-t/\tau})$. Its change on any positive-duration interval has the sign of A. The two-mode representation is

$$s(t)=s_0+A(1-e^{-t/\tau_1})+B(1-e^{-t/\tau_2}),\quad 0<\tau_1<\tau_2.$$

Writing $F_i=e^{-t_1/\tau_i}-e^{-t_2/\tau_i}>0$, the interval change is $AF_1+BF_2$. If the amplitudes at fixed category/control are affine in $r=(R-1700)/500$, $A=a_0+a_1r$ and $B=b_0+b_1r$, a crossover rating is

$$R_c(t_1,t_2)=1700-500\frac{a_0F_1+b_0F_2}{a_1F_1+b_1F_2},$$

when the denominator is nonzero. Thus the crossover is interval-dependent in general. At most one isolated stationary point exists because the derivative is a sum of two exponentials with distinct rates; when AB\<0 the candidate stationary point is $\log[-A\tau_2/(B\tau_1)]/(1/\tau_1-1/\tau_2)$, provided it belongs to the duration domain. These identities describe the chosen basis, not an observed law of behavior.

Model A is fitted by weighted binomial likelihood with regularization for winner marks and discrete multinomial risk-set likelihood for termination. Its two-mode mark model has 46 coefficients (constant 30, single 38, flexible 72), whereas the terminal hazard has 375 coefficient entries. The exact feature vectors, penalties, optimizer conventions and proof details are given below. It uses rating, category and time-control effects and a shared color/time baseline. The finite timescale grid is selected in November internal folds; the frozen timescales are 20 and 40 full moves. Constant, single-mode and flexible alternatives are retained as locked comparators. The grid and model class limit identifiability; the timescales should not be interpreted as measured microscopic constants.

### Refined model B

After the October transfer test, we use only November and October for development. A pooled-data refit of the original structure (A-refit) isolates the benefit of additional data. The expanded backbone uses $u=t\exp(-0.35L-0.35C_{\rm clock})$, where $L=\log[(\mathrm{base}+40\,\mathrm{increment})/180]$ and $C_{\rm clock}$ is the clock-win indicator. Its 76 coefficients allow nonlinear rating effects and rating/clock/category interactions. The 40-move clock convention is fixed rather than estimated.

The complete model adds 9,000 penalized local coefficients (60 control/rating combinations × 25 duration bins × 3 decisive causes × 2 coefficients), in addition to the 76 backbone coefficients. Specifically it adds local intercept and slope corrections, $\ell_B=\ell_{\rm clock}+\delta_\alpha+(g/4)\delta_\beta$, with graph nodes indexed by duration, rating, control and decisive category. Given design X, offset $\ell_{\rm clock}$, total counts n and White wins w, fit $\delta$ by minimizing the binomial negative log likelihood plus $\delta^\top P\delta/2$. Positive ridge ensures strict convexity. Graph penalties share information across adjacent rating and/or duration nodes. The selected affine field uses ridge 100, rating neighbor penalty 500, and duration neighbor penalty zero, in the effective-count convention of the implementation. This choice follows a fixed rule on two-month cross-validation results and is not based on September. The graph regularization is an established statistical approach (Tuck et al., 2021).

The refined terminal mass is a normalized exponential tilt of a smoothed empirical reference:

$$p_B(j,c|x)=\frac{p_0(j,c|R,L)\exp[d_0+d_1(g/4)+d_2(g/4)^2]}{\sum_{k,e}p_0(k,e|R,L)\exp[d_0(k,e)+d_1(k,e)(g/4)+d_2(k,e)(g/4)^2]}.$$

The $d$ coefficients depend on rating, duration, control and category: 22,500 penalized coefficient entries (60 × 25 × 5 × 3). Together the winner and terminal components contain 31,576 stored coefficient entries, not 31,576 independent effective degrees of freedom. The normalization cancels any common tilt across terminal cells, and regularization shrinks local coefficients. No effective-degrees-of-freedom estimate is reported. The reference distribution is pooled over training gap cells and geometrically interpolated across missing rating bands. Ridge 100 and duration/rating graph penalties 500 each are used for the selected weak tilt. The terminal law is positive and normalized; its discrete hazards are recovered by dividing each terminal mass by the total remaining mass. This is a semiparametric predictive distribution, not a model of independent latent clocks. In particular, the corrected response is not constrained to satisfy the two-mode ODE.

## Exact feature designs

Define $U=(1,r,r^2,r_+,C,K,rC)$ of length 13, $V=(U,z,zC,zr)$ of length 17, $A=(1,r,L,I,C,rC)$ of length 8, where $r_+=\max(r,0)$. The constant mark design is $[V,gU]$ (30 entries). A single mode appends $g(1-e^{-t/\tau})A$ (38 total). A two-mode design appends that block twice (46). The flexible comparator uses $W=(1,r,r^2,L,I,C,r C,K)$ of length 14 and appends g W multiplied by each of $z,z_+,(z-1)_+$ (72 total). All are affine in g. Color terms can vary over duration even for the constant-sensitivity model.

In A, outer splits hold out alternating sorted gap magnitudes within each control/rating stratum (both signs together) or alternating rating bands globally. The inner validation set for each mode uses sorted training rating bands indexed 1,4,7,… in zero-based indexing. Single tau grid {5,10,20,40,80}; two-mode grid tau1 in {5,10,20,30}, tau2 in {20,40,60,100}, subject to tau2$\geq$<!-- -->1.75 tau1. Minimize inner mark NLL; refit all coefficients on the outer training split, or all November for freezing. Frozen A single tau=5 and two taus=20,40.

A-refit uses the same 46-feature basis, fixed 20,40, with both development months. B-clock uses $u=t\exp(-0.35L-0.35C_{\rm clock})$, the same V and U and the expanded amplitude $A_*=(A,r^2,r_+,r^2 C,rL,rI,LC,IC,K)$ of length 23. Two blocks $g(1-e^{-u/\tau})A_*$ produce 76 entries. The clock scaling constants are candidate values, not independently estimated physical times. The original A and B backbone fits minimize average binomial NLL + $(10^{-6}/2)\|\theta\|^2$ in count-weighted RMS standardized feature coordinates. RMS floor $10^{-4}$; back-transform coefficients before saving. Implementations: part_b_final.py, competing_relaxation.py, model_b.py.

Terminal hazard design has 75 entries: 25 one-hot duration intercepts, H=(r,r²,r\_+,g/4,(g/4)²,K) of length 10, and 40 entries from (z,z\_+,(z-1)\_+,log(t/33)) $\otimes$ H. The five cause logits each use this design, with continuation logit zero except the last category where continuation is forced to numerical zero probability. At-risk counts are reverse cumulative terminal counts; continuing counts equal at risk minus all terminations in that bin. Risk-set multinomial objective is normalized by summed risk-set counts (not games), with the same standardized ridge as above. There are 375 stored coefficient entries. This likelihood telescopes to the complete terminal-time/cause likelihood before adding the penalty.

## Penalized local fields

Each mark node is (control,b,j,decisive cause). There are 4,500 nodes and two local parameters per node. Denote the unpenalized clock-backbone logit by ell_0 and the local correction by X delta=delta0+(g/4)delta1. Let n,w denote total decisive and White-win cell counts. The objective in original coordinates is

$$\Phi(\delta)=\sum_i [n_i\log(1+e^{\ell_{0i}+(X\delta)_i})-w_i(\ell_{0i}+(X\delta)_i)]+\tfrac12\delta^\top P\delta.$$

For each coefficient coordinate, $P=L_{\rm graph}+100I$, with rating edges of weight 500 between adjacent available 200-point bands at fixed control/cause/time, and no duration edges in the selected model. The objective’s graph energy is the sum over unordered edges of their weight times squared coefficient differences, plus ridge times squared coefficients. Its Hessian is $X^\top\operatorname{diag}(nq(1-q))X+P$, positive definite because P$\geq$<!-- -->100 I. The gradient is $X^\top(nq-w)+P\delta$. This is an established convex graph-regularized stratified regression construction, not a physical lattice diffusion.

Development folds are two month directions, two alternating rating folds, and two paired-gap folds. For each of eight affine candidate penalties require lower mean mark NLL and no higher mean interval MAE than A-refit in all three fold types. Then minimize the unweighted mean of the three fold-type mean mark NLLs. The tuple records the number of polynomial coefficients per node (2, hence affine), ridge penalty, duration penalty, and rating penalty. The selected tuple (2,100,0,500) corresponds to 0.6862133560774737. Runner-up (2,100,20,500) scores 0.6862147417454914; the small difference does not demonstrate unique identification of a smoothing penalty.

Terminal nodes instead include all five causes (7,500 nodes); three coefficients at each node give 22,500 entries. The empirical reference is formed from training terminal counts pooled across signed gap cells, with 0.5 added per time/cause cell before normalization. For a missing rating stratum use normalized interpolation of the log probabilities of the lower and upper observed bands at the same control; outside the training range use nearest observed band. Given log reference offset and x=g/4, each cell log tilt is d0+d1 x+d2 x², with softmax across the 125 terminal cells of each covariate key. The selected weak tilt has ridge 100 and edge weights 500 in rating and duration. Duration edges join adjacent finite bins, never the 121+ overflow. Graphs for different control/cause pairs are disconnected. The normalized multinomial NLL is convex; the ridge makes it strictly convex even in the presence of softmax common-shift redundancy. Both local fits use a diagonal Hessian preconditioner and parameter-count-normalized objective; these scalings change numerical optimization, not the unscaled penalized optimum. L-BFGS-B is used with saved gradient checks. Implementations: model_b_smooth.py, model_b_duration.py, model_b_anisotropic.py.

The empirical mark comparators use q_hat=(w_train+k q_Arefit)/(n_train+k), k=50 or 200, separately for each duration/cause/gap/stratum. Unobserved training cells use the prior. Their native terminal law is the empirical reference, without tilt. All predictions are fixed before the September archive inspection; interval evaluation of nonlinear comparator logits uses the target design weights, not a target-refitted predictive model.

## Validation design and results

The joint negative log likelihood is $L_J+L_{C\mid J}+(D/N)L_Y$, where the first two terms are averaged over all selected games and the decisive winner loss is averaged over the D decisive games among N selected games. We report it alongside each component. All logarithms are natural. Negative log likelihood is a proper probabilistic scoring criterion (Gneiting and Raftery, 2007); the numerical evaluator clips tiny probabilities for stability. Its sample average does not require an independence assumption for arithmetic, but statistical uncertainty would require a dependence-aware analysis. We measure predicted changes in conditional logit slope over the locked 13–28, 18–48 and 28–48 representative-move contrasts. Empirical slopes are estimated separately from matched signed gap cells with at least 100 decisive games per gap/cause/window and at least six mirrored gap bins. For affine models the predicted contrast is a direct coefficient evaluation; nonlinear empirical comparator probabilities are projected on the common target design weights to define the same estimand. The weighted absolute error and sign agreement use the total count in each contrast’s two duration bins. These overlapping contrast weights are not counts of unique games.

### Original model: two held months

| Quantity                   | Locked requirement |    October |   September |
|:---------------------------|-------------------:|-----------:|------------:|
| Mark gain vs constant      |     $\geq$ .000050 | .000102648 |  .000102145 |
| Mark gain vs single        |     $\geq$ .000025 | .000066081 |  .000066666 |
| Excess vs flexible         |     $\leq$ .000020 | .000001507 | -.000000817 |
| Interval MAE               |        $\leq$ .080 |    .050154 |     .051586 |
| Weighted sign agreement    |         $\geq$ .65 |    .736695 |     .720053 |
| MAE gain vs single         |        $\geq$ .005 |    .016016 |     .014882 |
| Eligible-game coverage     |         $\geq$ .95 |    .992584 |     .993016 |
| Supported prediction cells |  $\geq$ 80% of 455 |        450 |         444 |
| November weight coverage   |         $\geq$ .90 |    .999489 |     .998629 |

Original model A: frozen predictive requirements and evaluation on two comparison months. All six primary criteria and three coverage requirements pass.

Both months pass all six primary criteria and the three coverage conditions. The secondary hazard tolerance (excess joint loss over empirical duration/cause $\leq$ .015) also passes in both months, but the hazard model is inferior to the empirical reference. The thresholds are practical discovery-calibrated tolerances, not formal tests of statistical significance.

A separately locked secondary prediction concerns equally weighted 2000–2200 and 2200–2400 rating bands for 3+0 checkmate endings. Model A predicts +.059004 for 13–28 moves and -.031315 for 28–48 moves. October yields -.062711 and -.111052, failing the early sign. September yields +.114164 and -.096631, passing both signs but not closely reproducing their magnitudes. We therefore cannot claim a month-invariant nonmonotonic response in this particular population.

### Refined model: September comparison

<div class="longtable">

@ \>

p(- 10) \* \>p(- 10) \* \>p(- 10) \* \>p(- 10) \* \>p(- 10) \* \>p(- 10) \* @

  

Candidate

&

Winner NLL

&

Native joint NLL

&

Common B duration joint NLL

&

Interval MAE

&

Weighted sign

  
A & .686879060 & 4.114592120 & 4.104454804 & .051586380 & .720053  
A-refit & .686875070 & 4.114330855 & 4.104450964 & .051072999 & .714860  
B-clock & .686811347 & 4.104389639 & 4.104389639 & .047570232 & .835414  
B & .686425498 & 4.104018308 & 4.104018308 & .034547428 & .879050  
Empirical 50 & .686471455 & 4.104125704 & 4.104062536 & .030312902 & .864569  
Empirical 200 & .686463787 & 4.104118324 & 4.104055156 & .031205641 & .863845  

</div>

The empirical marks shrink training cell winner counts toward A-refit probabilities with prior counts 50 or 200, and use the pooled empirical terminal law for native joint scores. Comparing under the same B duration distribution isolates the mark loss. All models use the same 66,808,865 September games, including 64,295,130 decisive games, with 444 interval cells and identical reference-weight coverage.

The four locked B criteria relative to A-refit pass: mark improvement .000449571 (required $\geq$ .0002), joint improvement .010312547 ($\geq$ .005), interval MAE gain .016525571 ($\geq$ .005) and weighted sign agreement .879050 ($\geq$ .65). The MAE reduction is 32.36%. The B-clock mark gain over A-refit is .000063723, and the additional residual-field mark gain is .000385848. Neither constitutes a causal decomposition of player behavior.

The native joint gain over A-refit decomposes exactly by the scoring rule into .002163043 from duration, .007716848 from termination category conditional on duration, and .000432656 from the decisive mark contribution weighted by D/N. Thus 95.8% of the gain comes from the terminal distribution, and the improvement cannot be attributed primarily to relaxation dynamics. Relative to the stronger empirical baselines, B’s native joint gains are only .000107396 and .000100016, respectively. B gives better winner likelihood and weighted sign agreement than both baselines, but worse interval MAE. Model B is not uniformly dominant.

### Post-lock subgroup diagnostics

The following September subgroup summaries are descriptive after the evaluation, not additional acceptance criteria. B lowers interval MAE relative to A-refit in every time control: 1+0 (.070238$\to$.041321), 3+0 (.051115$\to$.034388), 3+2 (.037265$\to$.033996), 5+0 (.041386$\to$.034121), 10+0 (.028982$\to$.018122), 10+5 (.054593$\to$.050615). It also improves all three decisive categories. The empirical-50 baseline is better than B in four of six control-specific MAEs, whereas B wins for 10+0 and 10+5. B predicts the wrong early sign for the 2200–2400 checkmate band in September, despite its successful global gate. That observation reinforces the need to distinguish global predictive performance from local dynamical accuracy.

### Equal-weighted sensitivity of interval diagnostics

To examine dependence on population weighting after the locked evaluation, we also report the arithmetic mean absolute error across the 444 common interval cells, median absolute error, and unweighted fraction with the correct sign.

<div class="longtable">

@ \>

p(- 6) \* \>p(- 6) \* \>p(- 6) \* \>p(- 6) \* @

  

Candidate

&

Equal-cell MAE

&

Median absolute error

&

Equal-cell sign agreement

  
A & .063855 & .046187 & .725225  
A-refit & .063411 & .046552 & .729730  
B-clock & .057917 & .040893 & .808559  
B & .048860 & .035580 & .851351  
Empirical 50 & .046374 & .033432 & .826577  
Empirical 200 & .046520 & .034092 & .824324  

</div>

The B-versus-A-refit MAE reduction persists under equal weighting (22.95%, versus 32.36% under the locked count weighting). B lowers absolute error in 279 of 444 cells relative to A-refit; those cells carry 64.92% of the contrast weight. It improves 221 cells relative to empirical 50, carrying 45.18% of weight. Empirical shrinkage still wins both mean and median absolute-error comparisons; B retains the best sign agreement. This supports the aggregate comparison without implying pointwise superiority. Equal-cell and count-weighted summaries represent different estimands; sparse cells are not necessarily as precisely measured. These are descriptive sensitivity diagnostics derived from the same archived September predictions, not a second independent validation or a revised gate.

## Restrictions of first-passage descriptions

### Centered diffusion and symmetric boundaries

Consider $X_t=vt+\sigma W_t$, $X_0=0$, with deterministic continuous symmetric boundaries $\pm a(t)$, $a(t)>0$. Let $T$ be the first exit and $Y$ its sign. On each bounded time horizon, the change of drift from zero to v has likelihood ratio $\exp(vX_t/\sigma^2-v^2t/(2\sigma^2))$. On the event of exit at time t, continuity implies $X_T=\pm a(t)$. By stopping on bounded horizons and then taking their union, the joint exit densities (or corresponding measures) satisfy

$$f_v^\pm(t)=f_0^\pm(t)\exp\left(\pm va(t)/\sigma^2-v^2t/(2\sigma^2)\right).$$

Reflection symmetry gives $f_0^+=f_0^-$. Therefore the conditional log odds are $2va(t)/\sigma^2$, and the total density equals $f_0(t)\exp(-v^2t/(2\sigma^2))\cosh(va(t)/\sigma^2)$. A constant boundary implies independence of duration and exit side, conditional on eventual exit. If the boundary is nonincreasing and v is nonzero, the conditional probability of the drift-favored side is nonincreasing with time. Its covariance with T is consequently nonpositive; when conditional means are finite, favorite wins are no longer than upsets. A nondecreasing boundary reverses this inequality.

These identities are related to the established drift-diffusion characterization literature (Fudenberg et al., 2020). Our use of them is to specify the restrictions to be compared against chess data, not to claim priority over general diffusion results. The observations do not reject arbitrary heterogeneous, asymmetric, state-dependent or nonstationary diffusion processes. In particular, excluding time endings and draws changes the conditional population.

### A scale-mixture restriction

For zero drift, centered fixed boundaries and a common deterministic opening shift, write $T=t_0+\tau Z$ where $Z$ is the standardized Brownian exit time, independent of positive $\tau$. The Laplace transform of $Z$ is $\operatorname{sech}(\sqrt{2s})$, giving first three raw moments 1, 5/3 and 61/15. Assume finite third moments and rescale $\mathbb{E}[\tau]=1$. Put $A=\mathbb{E}[\tau^2]\geq 1$. Cauchy–Schwarz implies $\mathbb{E}[\tau^3]\geq A^2$, hence

$$\operatorname{skew}(T)\ge
\frac{(61/15)A^2-5A+2}{((5/3)A-1)^{3/2}}.$$

Minimization over $A\geq1$ gives $A=357/305$ and lower bound $113\sqrt{3538}/3625=1.854169\ldots$ . This is an infimum: a two-point scale distribution approaching a zero scale realizes the limiting moment inequality, whereas strictly positive nonconstant scales cannot attain equality. The replicated weighted mean of the within-rating equal-strength skewness estimates, approximately 0.824, is below this bound. It is not the skewness of a single distribution pooled over all ratings. This observation motivates alternatives to common-shift scale mixtures but does not by itself exclude arbitrary latent drift, opening shifts, coarse length bins or selection effects. Latent drift cannot be bounded merely from marginal win probabilities.

In November discovery, a discretized board-only diffusion benchmark also had higher held-gap joint loss than the competing-hazard/two-mode model on the common 3+0 sample. The better-performing model used additional clock/draw information in training, and this comparison was not a separately frozen external test. We therefore do not claim general out-of-sample superiority over diffusion.

### Exact invariance at three drift magnitudes

Suppose the conditional finite-exit-time laws in the centered diffusion case above agree at three distinct magnitudes of drift under a common deterministic positive symmetric boundary and constant diffusion coefficient. Then the finite-exit-time law must be degenerate. To see this, put $x=v^2$, $b(t)=a(t)/\sigma^2$, and $\kappa=1/(2\sigma^2)$. Equality of the three normalized density ratios implies that for almost all pairs of exit times $t_1,t_2$ under the zero-drift finite-exit measure,

$$H(x)=\log\cosh(b(t_1)\sqrt{x})-\log\cosh(b(t_2)\sqrt{x})-\kappa(t_1-t_2)x$$

takes the same value at three distinct points. For $u>0$, $\sqrt{x}\tanh(u\sqrt{x})$ is strictly concave in $x\ge0$: its derivative is $(u/2)[\tanh(y)/y+\operatorname{sech}^2(y)]$, $y=u\sqrt{x}$, with both summands strictly decreasing for positive $y$. The difference of the log-cosh terms is the integral of this strictly concave function from $b(t_2)$ to $b(t_1)$. Unless those bounds coincide, $H$ is strictly concave or strictly convex, excluding equal values at three points. If they coincide, equality at two points implies $t_1=t_2$. Therefore the reference exit-time measure is supported on a singleton. An independent finite nonnegative delay of common distribution across drifts cannot restore exact invariance, by cancellation of its positive Laplace transform. This is an internal derivation requiring independent review and priority clearance. It is an exact restriction, not a quantitative approximation theorem for rating bins or a test of all diffusion models.

The scale-mixture bound in the scale-mixture section above also does not exclude an independent random delay. For nonnegatively skewed independent delay $S$ and a positive scale mixture $X$ satisfying skewness lower bound $\gamma_*$, the third cumulant of $S+X$ implies $\operatorname{Var}(S)/\operatorname{Var}(S+X)\ge 1-(\gamma/\gamma_*)^{2/3}$ for nonnegative observed skewness $\gamma$ when the right side is positive. This is conditional on the assumed model, not a measured fraction of opening time. Symmetric two-point nonnegative delay distributions can match the first three observed moments in all 11 supported near-equal 3+0 bands. Full duration comparison is consequently more informative than skewness alone. In the retrospective near-equal 3+0 board-decisive comparison, moment-matched shifted Brownian models had larger distribution errors than the gamma and empirical November baselines on all-model common feasibility support (eight rating bands; 7,237,422 October and 6,942,348 September games). Figure <a href="#fig:duration" data-reference-type="ref" data-reference="fig:duration">1</a> gives the weighted Wasserstein distances. The empirical reference is not a low-parameter mechanistic model.

![Near-equal 3+0 board-decisive duration distributions: November-trained predictions in October and September. Weighted Wasserstein-1 distance in plies; eight common-feasible rating bands. Lower is better. Gamma and empirical references outperform the tested moment-matched Brownian models. This analysis is post-lock.](../research_support/phase_h/figures/duration_benchmark.svg)

*Near-equal 3+0 board-decisive duration distributions: November-trained predictions in October and September. Weighted Wasserstein-1 distance in plies; eight common-feasible rating bands. Lower is better. Gamma and empirical references outperform the tested moment-matched Brownian models. This analysis is post-lock.*

## Mathematical verification

### Normalized moving-boundary tilt

For centered $X=vt+\sigma W$ with deterministic continuous positive symmetric boundaries, let P_v denote the law. On finite horizon H, the Radon–Nikodym derivative is the exponential martingale $M_H=\exp(vX_H/\sigma^2-v^2H/(2\sigma^2))$ under P_0. For events in the stopped sigma field at T$\wedge$H, bounded optional sampling gives M\_{T$\wedge$H}. On T$\leq$H, substitute X_T=Y a(T). Taking H increasing establishes the relation of finite-exit measures. Under reflection the zero-drift two exit-side measures agree. If conditioning on eventual exit is needed, the side ratio is unaffected; the unconditional finite-exit mass is not automatically one.

For a finite exit conditional distribution, let p=P(favoritefinite exit) and q(T)=P(favoriteT). Then Cov(T,q(T))=p(1-p)\[E(Tfavorite)-E(Tupset)\], so the covariance sign follows from the independent-copy formula 2Cov(T,q(T))=E\[(T-T’)(q(T)-q(T’))\]. This proves the claimed monotonic-boundary sign restriction with integrable T and 0\<p\<1.

For completeness there is a stronger restricted-model obstruction. Suppose v=cg, c$\ne$<!-- -->0, fixed sigma and a(t), with gap-independent zero-drift reference, and the normalized finite-exit time law is exactly independent of g on an open neighborhood of zero. Put b(t)=c a(t)/sigma² and kappa=c²/(2sigma²)\>0. The density tilt is exp(-kappa g²t)cosh(g b(t)) divided by a scalar normalizer. For two times in the reference support, equality of the normalized laws implies the difference of log tilts vanishes. At order g<sup>4</sup>, using log cosh(x)=x²/2-x<sup>4</sup>/12+O(x<sup>6</sup>), $b(t)^4$ must be equal; at order g², this gives kappa(t1-t2)=0. More formally choose a countable dense sequence of g values approaching zero, intersect their full-measure equality sets, then use continuity/analyticity for each pair of finite times. The support must therefore be degenerate. This excludes exact gap invariance under those assumptions only; observed near-invariance is not exact and does not establish this rejection.

### Scale-mixture skewness

For unit diffusion on \[-1,1\], solve (1/2)u’ ’=s u with u($\pm$<!-- -->1)=1 to obtain $u(0)=\operatorname{sech}(\sqrt{2s})$. Its Taylor expansion through cubic order is 1-s+(5/6)s²-(61/90)s³. Thus E Z=1, E Z²=5/3, E Z³=61/15. If U=tau/E tau independent of Z, A=E U²$\geq$<!-- -->1 and C=E U³$\geq$A² from $\mathbb E U^2=\mathbb E(U^{1/2}U^{3/2})$ and Cauchy–Schwarz. The centered third moment of U Z is (61/15)C-5A+2 and variance (5/3)A-1. The derivative of the lower bound has numerator $A(305A-357)/90$ after extracting $((5/3)A-1)^{-5/2}$, so the unique minimum for A$\geq$<!-- -->1 is $A_*=357/305$. Evaluation gives $113\sqrt{3538}/3625$. At fixed $A_*$, a variable taking $0$ and $A_*$ with probabilities $1-1/A_*$ and $1/A_*$ attains the Cauchy bound, but is excluded by strict positivity. Replace zero by epsilon and choose the other value and probabilities to preserve E U=1 and $\mathbb E U^2=A_*$, then take epsilon$\to$<!-- -->0. This establishes sharpness as an infimum. A common deterministic shift and common positive rescaling preserve skewness. Near-equal observed games do not literally satisfy the assumptions; the comparison is not a hypothesis test.

### Finite-gap product identity and two-mode ODE

For any $a_+,a_-,b_+,b_-$, $$a_+b_+-a_-b_- = \tfrac{a_++a_-}{2}(b_+-b_-)+\tfrac{b_++b_-}{2}(a_+-a_-).$$ Apply to w_c q_c across the gap signs, divide by 2g, then apply the same identity to the within-cause product across windows. The three-term decomposition follows without smoothness or color-symmetry assumptions.

For two distinct positive relaxation times, $s-s_\infty=-A e^{-t/\tau_1}-B e^{-t/\tau_2}$. The differential operator $(D+1/\tau_1)(D+1/\tau_2)$ annihilates each mode. The derivative has at most one isolated zero because multiplying it by $e^{t/\tau_2}$ produces an affine function of $\exp[-t(1/\tau_1-1/\tau_2)]$, which is strictly monotone if A$\ne$<!-- -->0. If A=B=0, the derivative is identically zero. A finite interior critical time requires opposing amplitudes and the stated time-domain condition. These deductions describe the representation; the B field is not constrained by this ODE, and no individual trajectory is observed.

## Reviewer-response diagnostics

The frozen September interval archive gives a zero-change weighted MAE of 0.07343212475 and equal-cell MAE of 0.08193059524. The script reconstructs all 444 observed slopes by grouped logistic regression on matched signed gaps separately for each window and reproduces the weights exactly (maximum slope error below $10^{-6}$). Recompute the paired-window slopes on the qualifying gap intersection with October; 443 contrasts survive, with weighted and equal-cell differences 0.03426465597 and 0.05334567433. These are comparable scales rather than an independent or irreducible error estimate.

For the mixture diagnostic, fix the November probability for each category/sign/gap after pooling the two windows and adding a half-count per winner color. Multiply by target category shares within each sign/window. The relaxed diagnostic estimates the logit half-difference between positive and negative gaps from these November rates; at each target time and category, solve for the intercept so that the aggregate number of White wins across signs matches the observed count, holding the half-difference fixed. Each calculation is scored with the same November weights and support across months. These are retrospective conditional contrasts, not a generative model for ending shares or an inferential test of no residual effect. Both reproduce the signs of the selected aggregate contrasts; they do not match the magnitudes.

Clock shares are computed from all positive-length near-equal games within the fixed common bands, rather than only board-decisive games. The board-only skewness remains between 0.922 and 0.934 for 10+5 with roughly 9.8–10.1% clock endings, and between 0.818 and 0.823 for 3+0 with roughly 26.6–26.9% clock endings. Thus longer controls weaken, but do not eliminate, a selection-only explanation for the first-passage disparity. A full competing-clock model is not fitted.

All Phase H code, complete category/sign support tables, exact skew summaries and reconstructed interval contrasts are archived under `research_support/phase_h`. None is a new holdout or changes the prior score criteria.

## Reproducibility and independent audit limits

Frozen A commit `461bf82ff8bd2fcc0cff8dde7f9c80bef83a8f6d` (JSON hash `78fcb0d070a730161ff6eb96f58ba3bd0db12b67bcfc1e2c541473d84d82ad9f`). Frozen B commit `601e5dd1d9c031bd7b5401ff32f2265fc890bb8c` (JSON `f9e9f317f569a44766c10820bc6b8e201d683405a70732d6591a7e08c9c60d19`; predictions `0c622acfc919736c0a370f42ca86546e15d6a3ba9de909051bd7fbdf5eda3b94`). September result commit `7206b5147b391dbb0200894fb7d1a239b1399757`. The successful evaluator asserts frozen parameter and code hashes, original prediction lock hash, target month, differing source digest, prediction equality at tolerance $10^{-10}$ and the raw game ceiling. The archive digest is independently computed, not independently checked against a publisher reference checksum.

Sensitivity arithmetic uses `results/comparison_intervals.csv` at the September commit; 444 rows for each candidate, 2,664 total. Keys control,band,cause,t1,t2 are common and observed slope and weight agree for all models. Total contrast weight 36,632,822, with games potentially counted repeatedly across contrasts. Equal-weight MAE = sum(abs(observed-predicted))/444; median computed on the 444 absolute errors; equal-weight sign = sum(sign(observed)==sign(predicted))/444. Pairwise B improves over A-refit in 279 cells; over empirical 50 in 221. All are post-lock, no confidence intervals or new decisions based on September.

Open items for review: attribution of the earlier analysis, independent mathematical and code review, the exact source mismatch of 28 November strict gap-count games, and dependence-aware follow-up. A bounded pilot has been prepared but not run; it cannot establish full-month dependence by itself. No player identifiers in the aggregate histogram; a true dyadic uncertainty estimate cannot be recovered from it. Nominal game count cannot establish significance. No new data are required for the descriptive locked comparison.

## Supplemental empirical diagnostics

The October near-equal 3+0 board-decisive duration distributions become more similar after centering and rescaling by each target rating band’s own mean and standard deviation (Fig. <a href="#fig:collapse" data-reference-type="ref" data-reference="fig:collapse">2</a>). This is descriptive target-moment normalization, not a predictive fit or proof of universal scaling. The duration-response contrast also varies considerably by rating band and time control (Fig. <a href="#fig:map" data-reference-type="ref" data-reference="fig:map">3</a>); unsupported cells are left blank.

![October empirical duration CDFs for near-equal 3+0 decisive board endings, displayed in original plies and target-band standardized units. The normalization uses target moments and is only a descriptive shape comparison.](../research_support/phase_h/figures/duration_collapse.svg)

*October empirical duration CDFs for near-equal 3+0 decisive board endings, displayed in original plies and target-band standardized units. The normalization uses target moments and is only a descriptive shape comparison.*

![Three-month statistical response map. Cells contain late-minus-early finite-gap probability sensitivity for 16–20 and 46–50 full moves with fixed November weights and common support; blanks denote insufficient support. The selected crossover is not a universal transition across controls or ratings.](../research_support/phase_h/figures/risk_regime_map.svg)

*Three-month statistical response map. Cells contain late-minus-early finite-gap probability sensitivity for 16–20 and 46–50 full moves with fixed November weights and common support; blanks denote insufficient support. The selected crossover is not a universal transition across controls or ratings.*
