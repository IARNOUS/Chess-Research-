# Chess termination dynamics — Parts A and B research archive

**Ibrahim Arnous | Internal research record, December 2026 | Pre-external-validation snapshot**

**Status:** November replication and exploratory model development complete. October and September have not been examined for validation at the time of this snapshot. This is a research archive, not a submitted manuscript or a claim of established physical law. The supplied predecessor manuscript is the source of the original empirical observations and baseline; its bibliographic attribution must be completed before publication. The manuscript itself is not redistributed.

## Abstract

We independently reconstructed the November 2026 rated standard Lichess archive (95,146,393 games) and reproduced the predecessor's central near-equal-strength distribution moments, color advantage, drift discrepancy and rating-dependent upset-duration reversal. We investigated mathematical limitations of symmetric fixed-boundary first-passage models, moving-boundary restrictions, latent scale mixtures, sequential exponential stages, marked Erlang pathways, low-rank probability representations and competing termination risks. Several alternatives were quantitatively insufficient; in particular, ordered two-route Erlang fits became nearly degenerate at high ratings and failed to explain the reversal reliably. A compact two-exponential skill-sensitivity model, combined with discrete competing hazards, was selected as a phenomenological candidate. Its independently varied finite timescale grid selected 20 and 40 full moves in four within-November folds and the final training fit. It nearly matched a flexible mark model while using 46 rather than 72 coefficients. A frozen prospective analysis protocol (retrospective month transfer) contains 870 supported covariate cells and 455 numerical interval predictions. No external empirical validation has occurred.

## 1. Objectives, cohort and computational provenance

A: replicate the supplied study. B: identify mathematical constraints and develop competing, falsifiable models. C: test frozen predictions on previously unexamined archives; D: prepare an attributed research paper if the evidence warrants it. The budget is at most one billion **distinct** raw games, not a goal to reach regardless of scientific value.

Source: [Lichess November 2026 rated standard archive](https://database.lichess.org/standard/lichess_db_standard_rated_2026-11.pgn.zst). Successful run [49701536198](https://github.com/IARNOUS/Chess-Research-/actions/runs/49701536198) finished Dec 16 at 05:52 UTC. Compressed size 30,885,485,643 bytes, 58 range chunks, 48 aggregate checkpoints (2 million games each except final). Independent legal-board audit of first 20,000 games per checkpoint: 960,000 games, no failures reported. Full computed SHA-256:

    6e38c29d29932374257debcf3cf8aab1c19d4aa4f5cccb798a370b9771530774

No independently supplied expected digest. [Permanent checkpoint snapshot](https://github.com/IARNOUS/Chess-Research-/tree/175e276fcbc0aeb38c3dcd740acb1b6d8aebb3a7) is the durable aggregate source; temporary raw range artifacts are not permanent or committed. Original timed-out run 49635777709 recovered no completed aggregate; v2 staged pipeline solved this problem. Duplicate November run 49737623022 was canceled; it contributes no new distinct games. See [checkpoint methods](../docs/CHECKPOINTS.md), [staged extraction](../docs/STAGED_ARCHIVE.md), [extended extractor](../docs/EXTENDED_EXTRACTION.md).

The legacy sample is 180+0, decisive normal board endings, strict absolute raw Elo gap below 400. Extended data record six controls (60+0, 180+0, 180+2, 300+0, 600+0, 600+5) and gaps below 1000 in absolute value; many later analyses use coarse half-open gap cells [-400,400), which include exact -400. Mean-rating bands are typically 200 Elo; gap midpoints approximate individual gaps. Durations are plies in legacy moment replication; later analyses use ceil(plies/2) full moves, frequently coarsened to five-move bins. Normal decisive nonmate does not prove resignation. Draws and clock endings are not noninformative censoring.

## 2. Part A: independent replication

### 2.1 Sequential selection counts

| Stage | Predecessor | Independent result |
|---|---:|---:|
| Raw games | 95,146,393 | 95,146,393 |
| No bots | 94,617,991 | 94,617,991 |
| No tournaments | 86,912,017 | 86,912,017 |
| Normal/time endings | 86,525,996 | 86,525,996 |
| 180+0 | 15,277,614 | 15,277,614 |
| Board endings | 11,196,293 | 11,196,293 |
| Decisive | 10,684,588 | 10,684,588 |
| Strict gap cutoff | 10,661,862 | 10,661,834 |
| Populated cells | 10,357,554 | 10,357,554 |

The 28-game cutoff discrepancy remains unresolved; no missing ratings were found in that stage. Do not claim exact equivalence of every filter.

| Near-equal-strength weighted statistic | Reported | Independent |
|---|---:|---:|
| Skewness | 0.82 | 0.823630100 |
| Excess kurtosis | 0.98 | 0.983728599 |
| L-skewness | 0.140 | 0.139855237 |
| L-kurtosis | 0.150 | 0.149686431 |
| CV | 0.45 | 0.449750129 |

### 2.2 Fixed-boundary analytic baseline

For $dX=v\,dt+\sigma\,dW$, starting at zero with boundaries $\pm a$, define $p=va/\sigma^2$, $\tau=a^2/\sigma^2$. Solve the backward equation $(\sigma^2/2)u''+vu'-su=0$ with unit boundary values. Then

$$
E[e^{-sT}]=\frac{\cosh p}{\cosh\sqrt{p^2+2s\tau}},\qquad P(W)=\operatorname{logistic}(2p).
$$

The mean is $\tau\tanh(p)/p$; variance is $\tau^2(\tanh p-p\operatorname{sech}^2p)/p^3$. At zero drift the first four cumulants are $\tau,2\tau^2/3,16\tau^3/15,272\tau^4/105$. Thus skewness $4\sqrt6/5=1.959592$, excess kurtosis $204/35=5.828571$, and unshifted CV $\sqrt{2/3}$. Deterministic opening shift alters the mean and CV, not standardized central moments or L-moment ratios. The normalized conditional exit-time densities for the two boundaries coincide, so this model cannot yield a conditional winner–duration association at fixed drift. These are analytic reproductions of established theory.

### 2.3 Fitted diffusion comparison

[Successful repaired fit](https://github.com/IARNOUS/Chess-Research-/actions/runs/49736504080) (original optimizer failed; scaled analytic gradient repaired it). 1,000 multinomial histogram draws, 200 conditional refits, nominal independent-game uncertainties.

| Quantity | Independent result |
|---|---:|
| White edge | 22.261597 Elo |
| Nominal bootstrap SE of edge | 0.166442 Elo |
| Qualifying gap cells | 137 |
| Nominal KS rejections | 105 |
| Reduced chi-square | 3.157118 |
| Outcome-implied drift coefficient per 1000 Elo | 1.650529–2.860383 |
| Length-implied drift coefficient per 1000 Elo | approximately 0–1.269162 |
| Color-adjusted upset minus favorite duration, 800–1000 | -0.630507 moves |
| Same, 1000–1200 | -0.632435 moves |
| Same, 2400–2600 | +0.788380 moves |

Point estimates closely reproduce the reported white edge (22.3), drift ranges, and reversal (-0.63 to +0.79); uncertainty is not identical and repeated-player dependence is not accounted for. See [fit methods](../docs/FIT_METHODS.md).

## 3. Part B: mathematical restrictions

### 3.1 Moving boundaries and a cross-gap identity

For shared symmetric deterministic absorbing boundaries $\pm a(t)$, central start, constant $v,\sigma$, the first-exit change of measure gives

$$
f_v^\pm(t)=\tfrac12 f_0(t)\exp[\pm va(t)/\sigma^2-v^2t/(2\sigma^2)].
$$

The exit log odds are $2va(t)/\sigma^2$ (established DDM theory). The geometric mean eliminates boundary geometry:

$$
\log\frac{2\sqrt{f_v^+(t)f_v^-(t)}}{f_0(t)}=-v^2t/(2\sigma^2).
$$

With $v=cg$, $b(t)=ca(t)/\sigma^2$, $\kappa=c^2/(2\sigma^2)$, the total density is $f_g=f_0e^{-\kappa g^2t}\cosh(gb(t))$. Under differentiability/integrability, the near-zero derivative of mean duration with respect to $g^2$ is $\operatorname{Cov}_0(T,b(T)^2/2)-\kappa\operatorname{Var}_0(T)$. For nonincreasing positive boundaries this is negative for nondegenerate durations. More generally the density ratio for increasing absolute drift decreases in time, since $\log\cosh(g_2b)-\log\cosh(g_1b)$ increases with $b\ge0$ for $g_2>g_1\ge0$. This gives monotone likelihood-ratio ordering.

Exact gap-invariant density on an open interval around zero contradicts the second- and fourth-order coefficients of $\log\cosh(gb)$ for positive times and nonzero $c$. Even allowing a gap-dependent normalizer forces $b(t)^4$ constant, then $t$ constant. Approximate invariance remains possible. For favorite probability $q(t)=\operatorname{logistic}(2|v|a(t)/\sigma^2)$, the favorite-minus-upset mean duration is $\operatorname{Cov}(T,q(T))/[P(F)P(U)]$; a decreasing boundary predicts longer upsets. These restrictions concern ideal exits, not arbitrary selected chess outcomes.

### 3.2 Scale-mixture obstruction

At zero drift write $T=t_0+\tau Z$, common deterministic shift, positive random scale independent of standard exit variable $Z$. Raw moments $EZ=1$, $EZ^2=5/3$, $EZ^3=61/15$. Normalize $E\tau=1$ and set $A=E\tau^2\ge1$. By Cauchy–Schwarz, $E\tau^3\ge A^2$:

$$
\operatorname{Skew}(T)\ge\frac{61A^2/15-5A+2}{(5A/3-1)^{3/2}}.
$$

Differentiation gives derivative sign $A(305A-357)$; the minimum occurs at $A=357/305$, giving infimum $113\sqrt{3538}/3625=1.85416913$. A two-point scale distribution with one scale tending to zero approaches equality. Strictly positive nonconstant scales cannot attain equality. This greatly exceeds observed near-equal skew 0.82363.

Bounded nonzero drift extension: assume every latent regime has $|p|\le0.21$, common shift, finite third moment. $Z_p$ is the exponential tilt of $Z$ by $p^2/2$. Its mean is at least $1-p^2/3$, second raw moment at most $5/3$; Jensen under the cubic size-biased law with $EZ^4=277/21$ bounds the third moment from below. Normalize the conditional mean scale $U=\tau E[Z_p]$ to mean one. Conditional raw-moment ratios satisfy $r_2\le1.72$, $r_3\ge3.77$. For $A=EU^2\ge1$ the skewness is at least

$$
\frac{3.77A^2-5.16A+2}{(1.72A-1)^{3/2}}\ge0.998460964.
$$

The bound allows dependence of latent drift and timescale. A marginal small-gap drift fit is not a uniform latent drift bound. Random opening shifts, starting positions, larger drifts and outcome selection remain outside this conclusion. [Full derivations](../docs/MIXTURE_OBSTRUCTIONS.md).

### 3.3 Fixed-stage and latent-path constraints

For a fixed number of independent exponential stages of means $b_i$, cumulants $\kappa_j=(j-1)!\sum b_i^j$. Cauchy–Schwarz yields excess kurtosis $\ge1.5\,\mathrm{skew}^2$; equality for equal rates. Random stage count can violate this: six mandatory unit-rate stages plus a seventh with probability 0.17 gives skew 0.810891 and excess kurtosis 0.982991 (illustration chosen near the data, not a fit). The predecessor reports 115/137 bins below the fixed-stage curve; this archive does not claim an independently confirmed count.

For a latent regime $K$ with weights $w_i$, mean duration $\mu_i$ and favorite-win probability $p_i$, conditional independence of duration and winner implies

$$
E[T|U]-E[T|F]=-\frac{\operatorname{Cov}_w(\mu_i,p_i)}{\bar p(1-\bar p)}.
$$

For $p_i=\operatorname{logistic}(2gb_i)$ and $\mu_i(g)=\mu_i(0)+O(g^2)$, the small-gap limit is $-2g\operatorname{Cov}_w(\mu_i(0),b_i)+O(g^3)$. Thus a candidate crossover condition is zero covariance, not proof of latent regimes. Varying drift alone with fixed barrier/noise/shift predicts longer upsets.

For ordered Erlang pathways ($k_2\ge k_1,\theta_2\ge\theta_1$), $\log(f_2/f_1)=\mathrm{const}+(k_2-k_1)\log t+(1/\theta_1-1/\theta_2)t$ is nondecreasing. Posterior long-path weight $r(t)$ is monotone, including on ordered duration bins. $q(t,g)=p_1(g)+r(t)(p_2(g)-p_1(g))$ is therefore monotone at fixed gap. With unequal color intercepts slope ordering alone does not determine monotonicity.

For $m$ gap-independent duration pathways, $Q_{tj}=\sum_i r_i(t)p_i(g_j)$ has rank at most $m$, and columnwise time-centering gives rank at most $m-1$ because the weights sum to one. This is a probability-space restriction, not logit rank. Low rank does not identify actual physical pathways. [Stage model](../docs/STAGE_MODELS.md), [marked routes](../docs/PART_B_MARKED_PATHWAYS.md), [rank test](../docs/PART_B_RANK.md).

## 4. Empirical discoveries and negative results

All results below use November only. NLL is negative natural-log likelihood per game, lower better. Each table compares models on identical support **within that table**, not across tables with differing bins or cohorts.

### 4.1 Outcome-duration coupling and board termination

Model $\operatorname{logit}P(W)=\alpha+\beta g+\gamma z+\eta gz$, with $g$ signed gap in hundreds of Elo, $z$ standardized duration. Across 10,544,360 held-out gap games: rating-only NLL 0.68630990, duration 0.68610105, interaction 0.68606966.

| Mean rating center | Interaction $\eta$ | Upset-minus-favorite duration (matched board cells, moves) | Within-category component | Composition component |
|---:|---:|---:|---:|---:|
| 700 | .044398 | -.505160 | -.301406 | -.203754 |
| 900 | .049991 | -.674477 | -.648663 | -.025814 |
| 1100 | .057059 | -.638570 | -.536690 | -.101879 |
| 1300 | .027793 | -.307255 | -.283312 | -.023943 |
| 1500 | .023799 | -.295060 | -.296479 | .001418 |
| 1700 | .005561 | -.043815 | -.066981 | .023165 |
| 1900 | -.018777 | .291387 | .224879 | .066508 |
| 2100 | -.024597 | .362061 | .386277 | -.024215 |
| 2300 | -.042818 | .624510 | .521895 | .102615 |
| 2500 | -.050597 | .859487 | .742031 | .117457 |

The interaction and matched upset-duration decomposition are different estimands. For the latter, using conditional termination shares $p_{U,c},p_{F,c}$ and means $\mu_{U,c},\mu_{F,c}$, symmetric decomposition gives within $\sum_c(p_{U,c}+p_{F,c})(\mu_{U,c}-\mu_{F,c})/2$ and composition $\sum_c(\mu_{U,c}+\mu_{F,c})(p_{U,c}-p_{F,c})/2$. In both checkmate and other decisive board categories the reversal appears in matched cells, so changing proportions of these two categories do not primarily explain it. Raw favorite definition and support differ from original color-adjusted regression. See [termination decomposition](../docs/TERMINATION_DECOMPOSITION.md); [run 49736277443](https://github.com/IARNOUS/Chess-Research-/actions/runs/49736277443).

### 4.2 Moving-boundary diagnostic and speed dependence

A relaxed discrete moving-boundary tilt (free baseline duration, color and gap hinge terms, constrained quadratic gap-time tilt) yielded 3+0 joint NLL 3.068373 vs nonlinear 3.068367 vs separate 3.068372. Differences negligible. **No decisive empirical rejection of moving-boundary family.** The approximate discrete diagnostic is not exact integrated moving-boundary diffusion.

For duration-dependent gap-logit slope, contrast 48 vs 18 full moves, exploratory linear interpolation of rating-band centers yielded principal crossover estimates: 1+0 ~2428, 3+0 ~1814, 3+2 ~1609, 5+0 ~1699, 10+0 ~1653. 10+5 had multiple sign changes; 1+0 had a low-band anomaly. In 3+0, checkmate ~1762, nonmate ~1882. Do not interpret these as precise or comparable physical critical points: time-control rating pools and support differ. [Joint diagnostic](../docs/PART_B_JOINT.md), [run 49739245394](https://github.com/IARNOUS/Chess-Research-/actions/runs/49739245394).

### 4.3 Sequential-path model comparisons

Initial shared-rate random-stage model: joint NLL 4.674783 vs gamma + independent 4.685278 and gamma + interaction 4.685038. Outcome mark alone worse than flexible interaction. Final joint marked-Erlang comparison on 10,541,556 held-out gap games (full-move bins 1–200 and 201+):

| Model | Duration | Outcome | Joint |
|---|---:|---:|---:|
| Gamma + interaction | 3.998962 | .686068 | 4.685030 |
| Shared-rate two routes | 3.988629 | .686149 | 4.674778 |
| Distinct-rate two routes | 3.988513 | .686159 | 4.674672 |
| Empirical duration + hinge mark | 3.984786 | .685971 | 4.670758 |

Long-route weight rises to ~0.996 at highest band; latent covariance positive in 19/20 distinct-rate fits. The more flexible route rates do little; model does not reliably reproduce reversal. **Reject as primary unified candidate**, not all latent pathways. [Run 49739830828](https://github.com/IARNOUS/Chess-Research-/actions/runs/49739830828).

### 4.4 Low-rank diagnostic

Held-out duration/gap cell completion (not unseen duration or gap coordinates), weighted least squares:

| Control | Rank zero | Rank one | Rank two |
|---|---:|---:|---:|
| 1+0 | .686662 | .686270 | .699619 |
| 3+0 | .686491 | .686254 | .713855 |
| 3+2 | .686698 | .686439 | .740522 |
| 5+0 | .688292 | .688079 | .699339 |
| 10+0 | .686854 | .686591 | .721042 |
| 10+5 | .687633 | .704609 | .742184 |

Rank one improved prediction in five controls. Rank two had substantial out-of-range probabilities, clipped for scoring; rank one also unstable for 10+5. **No evidence that rank one suffices** based on unstable rank-two fits. Need bounded regularized estimator. [Run 49740010943](https://github.com/IARNOUS/Chess-Research-/actions/runs/49740010943).

### 4.5 Clock selection and competing-risk decomposition

Bayes gives the exact identity for board selection $B$ within observed decisive games:

$$
\ell_B(t,g)=\ell_{\mathrm{all}}(t,g)+\log\frac{P(B|W,t,g)}{P(B|\mathrm{Black},t,g)}.
$$

Slope projection with common weights and duration contrast preserves additivity. Matched 16–20 vs 46–50 full-move windows, 3+0:

| Rating band | Board contrast | All decisive | Selection |
|---|---:|---:|---:|
| 800–1000 | .160170 | .025724 | .134446 |
| 1000–1200 | .160830 | .076987 | .083843 |
| 1200–1400 | .064548 | .014818 | .049730 |
| 1400–1600 | .076416 | .035689 | .040727 |
| 1600–1800 | .013555 | -.040223 | .053778 |
| 1800–2000 | -.021032 | -.096815 | .075783 |
| 2000–2200 | -.041556 | -.126577 | .085022 |
| 2200–2400 | -.113068 | -.100653 | -.012415 |
| 2400–2600 | -.100947 | -.073436 | -.027511 |

For bullet 1000–1200, board .200947 = all -.037944 + selection .238891. Exclusion can amplify or reverse coupling. This is not counterfactual de-censoring. [Run 49740138431](https://github.com/IARNOUS/Chess-Research-/actions/runs/49740138431).

A separate exact finite-gap **probability-scale** decomposition: write $q(t,g)=\sum_c w_c(t,g)q_c(t,g)$. For mirrored gaps define $s_c=(q_c^+-q_c^-)/(2g)$, $u_c=(w_c^+-w_c^-)/(2g)$ and bars as averages over signs. Then $F(t)=\sum_c\bar w_cs_c+\sum_c\bar q_cu_c$. Across windows,

$$
\Delta F=\sum_c\operatorname{avg}_t(\bar w_c)\Delta s_c
+\sum_c\Delta\bar w_c\operatorname{avg}_t(s_c)
+\Delta\sum_c\bar q_cu_c.
$$

| 3+0 rating band | Total | Within cause | Duration mix | Gap mix | Coverage |
|---|---:|---:|---:|---:|---:|
| 1000–1200 | .031666 | .033309 | -.001686 | .000043 | .983408 |
| 1600–1800 | -.022767 | -.004382 | -.017997 | -.000388 | .992609 |
| 2200–2400 | -.042711 | -.004299 | -.039011 | .000600 | .946838 |

At high ratings duration composition accounts for much of the negative aggregate response. This is compatible with the board-only upset-duration finding because populations and estimands differ. 2400–2600 coverage .483 is inadequate for firm conclusions. 3+2 2200–2400 mostly within-cause but coverage .645. At symmetric zero gap with common $q_c=1/2$, logit-slope aggregate equals weighted cause slopes; its time derivative is mean within-cause slope derivative plus covariance with time derivative of log cause weights. [Run 49741183741](https://github.com/IARNOUS/Chess-Research-/actions/runs/49741183741), [proof](../docs/PART_B_RISK_RESPONSE.md).

## 5. Selected phenomenological model

### 5.1 Competing termination hazards

For five terminal causes (mate, nonmate decisive, board draw, clock decisive, clock draw), define $\mathcal S(t)=\exp[-\int_0^t\sum_c\lambda_c(u)du]$. Joint exit density is $\mathcal S(t)\lambda_c(t)p_c(y|t)$. Actual final implementation uses discrete multinomial hazards on 25 duration categories 1–5,...,116–120,121+; last bin forced absorption. For hazards $h_{jc}$,

$$
P(J=j,C=c,Y=y)=\prod_{i<j}(1-\sum_dh_{id})h_{jc}p_c(y|j).
$$

The risk-set multinomial model includes time-category intercepts, rating/gap polynomials, control indicators and time-basis interactions. Winner marks are conditional on decisive causes; draws have no binary winner. This is a normalized statistical model of observed terminations, not a fitted physical advantage SDE. Empirical train-pooled cause/duration distributions are retained as strong baselines.

### 5.2 Two-mode sensitivity

$$
\ell_c(t,R,g,L,I)=\alpha_c(t,R,L,I)+g\,s_c(t,R,L,I),\quad
s_c=s_{0,c}+A_c(1-e^{-t/\tau_1})+B_c(1-e^{-t/\tau_2}).
$$

Here $r=(R-1700)/500$, $L=\log[(b+40i)/180]$, $I=40i/(b+40i)$ with base seconds $b$ and increment $i$. The 40-move clock convention is fixed. Each amplitude uses affine rating and control terms and cause interactions. Initial sensitivity and color intercept have their own covariates. There is no separately fitted crossover parameter per rating band.

The one-mode solution obeys $s'=(s_\infty-s)/\tau$; at fixed cause/control its crossover is independent of the duration interval. The two-mode solution obeys

$$
s''+(\tau_1^{-1}+\tau_2^{-1})s'+(s-s_\infty)/(\tau_1\tau_2)=0.
$$

For $\tau_1<\tau_2$, $s'$ has at most one zero unless identically zero. If $AB<0$ and $-A\tau_2/(B\tau_1)>1$, stationary time $t_*=\log[-A\tau_2/(B\tau_1)]/(\tau_1^{-1}-\tau_2^{-1})$. Let $F_i=e^{-t_1/\tau_i}-e^{-t_2/\tau_i}$. If $A=a_0+a_1r$, $B=b_0+b_1r$, the interval-dependent crossover is

$$
R_c(t_1,t_2)=1700-500\frac{a_0F_1+b_0F_2}{a_1F_1+b_1F_2},
$$

when denominator nonzero. Not necessarily inside observed support. This restriction motivates the locked early/late sign-change forecast.

Initial grid with fixed ratio three selected 20/60 moves. Final finite grid independently varied $\tau_1\in\{5,10,20,30\}$, $\tau_2\in\{20,40,60,100\}$, with separation $\tau_2\ge1.75\tau_1$. Inner held-out rating bands selected **20/40** in all four outer folds and full November. Finite-grid agreement is not identification of unique physical timescales.

### 5.3 Final quantitative comparison

70,508,477 selected normal/time games, including 67,835,941 decisive and 2,672,536 draws; 57 zero-move games excluded in eligible selection. All six controls, paired gap cells with >=2400 games per sign and >=4 matched magnitudes. Outer paired-gap and alternating whole-rating folds; no external data.

| Winner model | Gap NLL | Rating NLL | Interval MAE | Weighted interval sign agreement |
|---|---:|---:|---:|---:|
| Constant | .686912 | .686955 | .077335 | .235423 |
| Single | .686873 | .686917 | .068847 | .675606 |
| Two modes | .686808 | .686851 | .052893 | .753692 |
| Flexible | .686805 | .686851 | .051583 | .753145 |

Interval diagnostics on 455 supported held-rating cause/control/band/time-interval cells. Constant mark predicts zero change; numerical roundoff makes its sign fraction uninformative. Two modes use 46 mark coefficients versus 72 for flexible, plus shared hazard parameters; no claim of absolute parsimony relative to diffusion.

| Joint model (two-mode mark) | Gap fold | Rating fold |
|---|---:|---:|
| Empirical duration/cause | 4.109688 | 4.133029 |
| Fitted competing hazards | 4.119016 | 4.119356 |

Empirical baseline wins gap interpolation; hazard model wins rating interpolation against nearest-training-band empirical baseline. Retain both. [Final run 49742075811](https://github.com/IARNOUS/Chess-Research-/actions/runs/49742075811), [methods](../docs/PART_B_FINAL_METHODS.md).

### 5.4 Common-support fixed-boundary likelihood

128-term spectral survival approximation with explicit small-time approximation and uniform contamination to avoid zero early-game probabilities. Coherent ties drift in duration and outcome; decoupled permits independent drift. Conditional board-only 3+0 evaluation on 10,593,285 games, common five-move bins:

| Model | Duration NLL | Mark NLL | Joint NLL |
|---|---:|---:|---:|
| Coherent diffusion, epsilon=.001 | 2.537016 | .686168 | 3.223185 |
| Coherent diffusion, epsilon=.01 | 2.519741 | .686217 | 3.205958 |
| Decoupled diffusion, epsilon=.001 | 2.537224 | .686791 | 3.224015 |
| Decoupled diffusion, epsilon=.01 | 2.519960 | .686491 | 3.206451 |
| Competing hazard + two modes | 2.382895 | .685974 | 3.068870 |

Joint improvement ~.137 nats over best tested coherent model, mainly duration. Candidate uses clock/draw labels in training and more parameters; not proof of microscopic dynamics. Exact unrestricted moving-boundary likelihood not tested. Initial NumPy test failed due removed trapz; repaired retry passed. [Run 49742358129](https://github.com/IARNOUS/Chess-Research-/actions/runs/49742358129).

### 5.5 Block sensitivity

48 existing checkpoints grouped into 12 sets of four; near-zero raw gaps [-200,200), 16–20 vs 46–50 moves, board-only response:

| Rating band | Pooled slope change | 2M blocks with same sign | Four-block groups with same sign |
|---|---:|---:|---:|
| 800–1000 | .145076 | 33/48 | 10/12 |
| 1000–1200 | .154524 | 36/48 | 11/12 |
| 2200–2400 | -.116063 | 38/48 | 12/12 |
| 2400–2600 | -.101819 | 35/48 | 10/12 |

Cause-specific signs weaker (e.g. lowest nonmate 6/12, highest checkmate 7/12; no individual high checkmate block met minimum sample). First block run failed on empty quantile; repaired by explicit missing support and grouped analysis. Not an independent-player bootstrap. [Run 49742865187](https://github.com/IARNOUS/Chess-Research-/actions/runs/49742865187).

## 6. Part C — frozen predictions and gate

Model code commit [59d26f6c](https://github.com/IARNOUS/Chess-Research-/tree/59d26f6c1e813b9a4aa793bae369436d36470b8d); permanent [frozen result snapshot](https://github.com/IARNOUS/Chess-Research-/tree/461bf82ff8bd2fcc0cff8dde7f9c80bef83a8f6d). Frozen parameter JSON SHA256:

    78fcb0d070a730161ff6eb96f58ba3bd0db12b67bcfc1e2c541473d84d82ad9f

The [455 numerical interval predictions](../predictions/part_c_intervals.csv) and [final protocol](../docs/PART_C_LOCK.md) supersede preliminary October candidates. Fixed 870 support cells; no refit, no target standardization. All six primary tests must pass subject to coverage gates:

| Metric | Criterion |
|---|---:|
| Two-mode mark NLL gain vs constant | >= .00005 |
| Gain vs single | >= .000025 |
| Excess vs flexible | <= .00002 |
| Interval MAE | <= .08 |
| Weighted interval sign agreement | >= 65% |
| Interval MAE gain vs single | >= .005 |

Require >=95% eligible target-game coverage, >=80% locked interval-cell coverage, >=90% November reference weight; otherwise inconclusive. Secondary hazard joint excess vs empirical <=.015 (tolerance, not superiority). Secondary directional prediction: 3+0 checkmate, equally average 2000–2200 and 2200–2400 bands, 13–28 slope change +.059004; 28–48 change -.031315. Both bands must be supported. Higher band originally considered lacked early-window support and was corrected before target access. The primary 455 predictions did not change.

November software smoke test [49742922825](https://github.com/IARNOUS/Chess-Research-/actions/runs/49742922825) passed, all 455 prediction entries verified, training coverage .991632, MAE .052017, sign .769865. It is a training-schema check, not a held-out validation result. Do not use it as Part C evidence. October is retrospective development transfer, not forward chronological prediction; September (or another untouched archive) reserved for independent confirmation, particularly if revisions follow October.

## 7. Scientific assessment, limitations and future decisions

| Candidate | Disposition |
|---|---|
| Fixed-boundary diffusion | Poor joint fit; exact winner-duration independence conflicts with data under comparable assumptions |
| Random scale/modest drift heterogeneity | Analytic skew limits under stated assumptions |
| Symmetric moving boundary | Relaxed diagnostic competitive; not ruled out |
| Fixed sequential exponential stages | Moment restriction; random counts can evade it |
| Ordered two-Erlang pathways | Better duration than gamma but degenerate and inadequate reversal |
| Low-rank latent response | Rank-one useful; rank-two comparison unstable |
| Single relaxation | Modest improvement; interval-independent sign |
| Two-mode relaxation + competing hazards | Selected compact phenomenological candidate |
| Empirical/flexible baselines | Strong; retained for external test |

The project has not identified a microscopic chess mechanism, established unique timescales or a physical phase transition, proven mathematical novelty, corrected repeated-player dependence, matched speed-pool ratings, fully audited terminal parity effects, established standardized distribution collapse, or performed an exact unrestricted moving-boundary comparison. The 28-game filter discrepancy and independent archive digest remain unresolved. The frozen external evaluator does not include a separately frozen diffusion fit; its primary claim concerns winner sensitivity, not external superiority to diffusion. Low-dimensional model success could reflect approximation rather than actual physical modes. Future engine-evaluated trajectories, clocks, material, opening and fragility data could discriminate mechanisms; do not silently substitute such unperformed analyses. No new months inspected in this snapshot.

### Prior art and attribution

[Existing literature audit](../docs/LITERATURE_NOVELTY.md) is targeted, not systematic. Relevant established work includes Fudenberg et al. (2020), [Testing the drift-diffusion model](https://doi.org/10.1073/pnas.2011446117); Ratcliff and Rouder (1998), [two-choice response times](https://doi.org/10.1111/1467-9280.00067); Lindqvist (2023), [phase-type competing risks and identifiability](https://doi.org/10.1007/s10985-022-09547-7); Ribeiro et al. (2013), [chess advantage dynamics](https://doi.org/10.1371/journal.pone.0054165); Sigman et al. (2010), [rapid chess decision times](https://pmc.ncbi.nlm.nih.gov/articles/PMC2965049/); Chowdhary et al. (2023), [large-scale chess performance](https://doi.org/10.1038/s41598-023-27735-9); and Chacoma and Billoni (2025), [chess decision complexity](https://doi.org/10.1038/s41598-025-06335-9). References reproduced from repository's prior literature record, not newly verified in compiling this report. The general methods and elementary identities are not priority claims. Candidate contribution is the chess-specific combination of restrictions, decompositions and independently tested forecasts; the last step is still pending. Credit the supplied predecessor explicitly in a publication; collaborative revision requires the author's agreement.

## 8. Archive index and reproducibility

- [Chronological research log](../docs/RESEARCH_LOG.md) retains decisions, errors, repairs and run identifiers.
- [Permanent original analysis snapshot](https://github.com/IARNOUS/Chess-Research-/tree/f76eb02b1e22966dce8d30d8480237db5416b12c); [permanent final model](https://github.com/IARNOUS/Chess-Research-/tree/461bf82ff8bd2fcc0cff8dde7f9c80bef83a8f6d).
- [All consolidated machine-readable analytical outputs](https://github.com/IARNOUS/Chess-Research-/tree/archive-parts-a-b-2026-12-16) (separate preservation workflow; check branch availability).
- [Part C locked workflow](../.github/workflows/part-c-evaluate.yml), [staged extraction workflow](../.github/workflows/staged.yml).
- [Artifact provenance manifest](PARTS_A_B_ARTIFACTS.tsv) identifies successful source run and exact artifact names. Raw data are excluded from permanent analysis output archive; use existing checkpoints for large histograms. Source artifact retention is finite.
- This report is the pre-target snapshot. New external results belong in a separate Part C report, not retroactively inserted into this frozen discovery record.
