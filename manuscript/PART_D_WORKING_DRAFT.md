# Emergent Statistical Structure in Human Competition: Evidence from Large-Scale Chess Data

Working manuscript, complexity-science revision (December 2026). Submission requires resolution of source attribution and independent scientific review. See the [technical supplement](TECHNICAL_SUPPLEMENT.md).

## Abstract

Competitive outcomes depend on the interaction of individual ability, strategic behavior and the rules that bring a contest to an end. We use online chess to investigate how these interactions generate population-level statistical structure. Three monthly archives contain 280,158,483 raw rated games, of which 207,976,078 belong to the fixed common-support modeling cohort. We characterize the association between rating difference and victory conditional on game length, skill level, clock configuration and recorded termination category. In selected three-minute rating bands, the association changes in opposite directions between early and late endings. This contrast is reproduced across three months and several duration definitions, but is not universal across rating strata. A symmetric decomposition and a composition-only benchmark show that shifts in the distribution of ending categories can reproduce the two highlighted signs without a time-varying within-category rating response; they cannot adequately reproduce the magnitudes. More generally, the held-month reduction in winner log loss attributable to duration is approximately twice as large when ending category is distinguished as when it is pooled, consistently across six clock controls. A November-trained reduced response model improves on duration-invariant and one-mode alternatives in October and September. A more flexible joint distribution, frozen before inspecting September, improves joint log loss over a pooled-data refit, while empirical shrinkage attains lower interval error. These findings demonstrate reproducible, composition-dependent statistical structure in human competition. They do not establish a universal dynamical law, causal changes in individual ability or a unique microscopic mechanism.

Keywords: complex systems; human competition; emergent statistical structure; chess; competing risks; conditional response; validation.

## 1. Introduction

How does predictable statistical structure arise from complex competitive behavior? A contest between two humans comprises an intricate interaction of decisions, capabilities and constraints. Yet at the population level, one may observe comparatively simple relationships between the participants' strengths, the duration of competition and its outcome. Our interest is in identifying those relationships, determining their stability and understanding how the aggregation of different ending mechanisms changes what is observed.

Chess is particularly well suited to this question. The rules are standardized, competence is summarized by rating, outcomes are recorded, and the clock can be varied without changing the game's strategic objective. Human players nevertheless encounter different trajectories and reasons for terminating play. The resulting archive permits a study of many contests at different absolute rating levels and rating differences, rather than assuming that the same temporal response holds at all levels.

Large competitive datasets have revealed common scoring patterns across team sports (Merritt and Clauset, 2014). Chess research has examined move-level advantage (Ribeiro et al., 2013), engine-based analysis of games (Acher and Esnault, 2016), decision complexity (Chacoma and Billoni, 2025), and the relation between decision speed and quality (Sunde et al., 2026). These studies motivate the search for population-level patterns but address different observables from the terminal length, ending category and rating response studied here. A prior unpublished analysis of the November archive reported a discrepancy between win-inferred and length-inferred drift, low equal-strength duration skewness, and a rating-dependent reversal in the lengths of favorite and upset wins. These observations motivated our replication and extension; they are not claimed as original discoveries. Its bibliographic identification remains outstanding.

The present study asks three related questions. First, how does the association between rating difference and outcome vary with duration, absolute rating and termination category? Second, to what extent can changes in the mix of categories account for a pooled response? Third, which aspects of the response can be predicted on held-month data using models of increasing flexibility? We use a simple first-passage model as a reference for the limits of stochastic reduction, not as a presumed physical description. The central contribution is the characterization and validation of composition-dependent statistical structure.

## 2. Data and statistical framework

### Data and cohort

We use the public Lichess rated standard-game archives for September, October and November 2026. The parser retains rating, time control, final result, move count and termination metadata. Relevant cohorts exclude bot accounts, arena/Swiss tournaments, invalid ratings or outcomes and abnormal terminations. Ratings are Glicko-2 ratings in their respective pools and should be interpreted as proxies for competitive ability, not measured invariant individual skills. The six analyzed clock configurations are 1+0, 3+0, 3+2, 5+0, 10+0 and 10+5 (initial minutes plus increment in seconds).

For modeling, the mean of White and Black ratings is grouped into 200-point bands. The signed White-minus-Black rating difference is restricted to $[-400,400)$ rating points, with 25-point bins in $[-200,200)$ and 50-point bins outside it. We express the midpoint $g$ in units of 100 rating points. Game length is measured in plies (individual half-moves) for exact-duration analyses, and in full-move periods $t=\lceil \mathrm{plies}/2\rceil$ for outcome models. Full-move periods are grouped into five-move bins up to 120, with a 121+ overflow. This reduces but does not eliminate the dependence of final-ply parity on the winner. All duration windows below refer to full-move periods unless explicitly marked as plies.

Recorded termination has five categories: checkmate, normal decisive nonmate, board draw, clock win and clock draw. The nonmate category does not imply verified resignation. The November modeling support contains 870 (control, rating band, signed-gap midpoint) keys across 60 control/rating combinations, selected using mirrored gap counts and minimum support. Neither October nor September frequencies select keys for the likelihood evaluation. Some other analyses use distinct, explicitly documented supports (Supplement).

| Month | Raw archive | Fixed-support modeled | Decisive marks |
|---|---:|---:|---:|
| November | 95,146,393 | 70,508,477 | 67,835,941 |
| October | 95,395,628 | 70,658,736 | 67,990,217 |
| September | 89,616,462 | 66,808,865 | 64,295,130 |
| Total | 280,158,483 | 207,976,078 | 200,121,288 |

The raw-game count indicates data scale, not the number of independent observations. Repeated players occur throughout the archive.

### Observables

Let $J$ denote the duration bin, $C$ the recorded ending category and $Y$ the White-win indicator when the outcome is decisive. The covariates $x$ comprise the mean rating band, signed gap and time control. For decisive category $c$, set $q_c(j,x)=P(Y=1\mid J=j,C=c,x)$. The conditional logit representation is

$$
\operatorname{logit}q_c(t,x)=\alpha_c(t,R,L)+g s_c(t,R,L),
$$

where $R$ identifies rating level and $L$ summarizes clock configuration. The coefficient $s_c$ measures the conditional log-odds association with a 100-point rating difference. It is not a causal effect of changing ability. Because $J$ and $C$ are realized at the end of play, conditional mark prediction is a statistical characterization, not a forecast available before or during a game.

The joint law is factored into duration and ending-category probabilities and a conditional winner mark for decisive endings. With discrete cause-specific hazards $h_{jc}(x)$, the terminal mass is

$$
p_{jc}(x)=h_{jc}(x)\prod_{i<j}\left(1-\sum_e h_{ie}(x)\right).
$$

A decisive event has mass $p_{jc}q_c$ or $p_{jc}(1-q_c)$; a draw has mass $p_{jc}$. The last bin absorbs the remaining probability. This is the established discrete competing-risk construction (Tutz and Schmid, 2016; Heyard et al., 2020), used to organize observable terminal outcomes. It does not assert independent latent clocks.

## 3. Emergent structure of the rating response

### 3.1 Separating within-category response and composition

At a fixed duration, consider decisive endings and let $w_c(g)$ be the conditional fraction of category $c$. The aggregated White-win probability is $q(g)=\sum_c w_c(g)q_c(g)$. Its dependence on signed rating gap can therefore arise from the response within categories, changes in their proportions, or both.

For matched gaps $\pm g$, $g>0$, define $\bar q_c=(q_c(+g)+q_c(-g))/2$ and $\bar w_c$ analogously. Set $s_c^F=[q_c(+g)-q_c(-g)]/(2g)$ and $u_c=[w_c(+g)-w_c(-g)]/(2g)$. Then the finite-gap probability response is exactly

$$
F(t)=\frac{q(t,+g)-q(t,-g)}{2g}
    =\sum_c\bar w_c s_c^F+\sum_c\bar q_c u_c .
$$

For two duration windows, let $\Delta$ denote late minus early and angle brackets the average across the two windows. Applying the symmetric product-difference identity a second time gives

$$
\Delta F=\sum_c\langle\bar w_c\rangle\Delta s_c^F
+\sum_c\Delta\bar w_c\langle s_c^F\rangle
+\Delta\sum_c\bar q_c u_c.
$$

This is an application of the established symmetric rate-decomposition principle (Kitagawa, 1955), not a new general mathematical identity. The three terms describe within-category response, duration-associated composition, and gap-associated composition. They are not causal mediation terms. These probability slopes also differ from the logit slopes used in the predictive model.

### 3.2 An observed reversal across rating levels

We compare 16--20 and 46--50 full moves for 3+0 games. Within each control/rating group, mirrored gaps require at least 25 wins of each color in each sign, category and window. November discovery highlights mean-rating bands 1000--1200 and 2200--2400. The total finite-gap response increases by 0.0317 in the lower band but decreases by 0.0427 in the higher band, on the original November matched support. The lower-band contrast is primarily a within-category change (+0.0333); the higher-band contrast is primarily duration composition (-0.0390). In other words, similar-looking aggregate differences across duration can arise in different ways.

For a stricter comparison, intersect matched support across all three months and six duration definitions and fix baseline November weights. The baseline contrast is positive in the lower band in November (+0.0321), October (+0.0211) and September (+0.0137); it is negative in the higher band (-0.0508, -0.0085, -0.0648). Across the six duration specifications, the lower-band sign is preserved in all 18 month/specification comparisons and the higher-band sign in 17 of 18. Other rating strata and finer 100-point bands show mixed results; across 44 supported control/rating groups, weighted three-month sign agreement ranges about 49--68% depending on the duration definition. These are robust selected contrasts rather than a universal transition or an estimate of a critical rating.

![Figure 1: Three-month decomposition of the early-to-late finite-gap response for the selected 3+0 bands. Common matched support, fixed November weights. The components are descriptive, not causal.](../research_support/phase_h/figures/risk_crossover_components.svg)

**Figure 1.** Three-month decomposition of the early-to-late finite-gap response for the selected 3+0 bands. Common matched support, fixed November weights. The components are descriptive, not causal.

### 3.3 Can changing termination composition reproduce the reversal?

To distinguish a nontrivial within-category response from changing proportions, we construct a composition-only benchmark, retrospectively. For each matched signed gap and decisive category, estimate $q^0_c(\pm g)$ from November outcomes pooled over both windows using a half-count per outcome. Hold this probability fixed across duration and months. Insert the observed month- and window-specific category proportions into

$$
q^{\mathrm{mix}}(t,\pm g)=\sum_c w_c(t,\pm g)q^0_c(\pm g).
$$

Compute $\Delta F^{\mathrm{mix}}$ on exactly the common support above and with the same November weights. Because the benchmark uses realized termination proportions, it is a conditional diagnostic, not a frozen prediction of the entire joint distribution. A second benchmark fixes the November within-category logit contrast between signed gaps but fits a free color-center intercept to the observed combined wins across signs in each target window and category. This checks whether duration-dependent color imbalance alone could explain discrepancies, without freely adapting the rating contrast. It uses target outcomes for the nuisance intercept and is not an independent prediction.

| Rating band | Month | Observed | Mix only | Mix + color center |
|---|---|---:|---:|---:|
| 1000--1200 | Nov | +0.03211 | +0.00489 | +0.00486 |
| | Oct | +0.02115 | +0.00552 | +0.00512 |
| | Sep | +0.01371 | +0.00479 | +0.00504 |
| 2200--2400 | Nov | -0.05077 | -0.03332 | -0.03148 |
| | Oct | -0.00851 | -0.03272 | -0.03205 |
| | Sep | -0.06480 | -0.03352 | -0.03162 |

![Figure 2: Observed response and composition-only benchmarks, on identical support across all three months and six duration specifications. The color-center version is a descriptive nuisance-adjusted comparison. Both nulls reproduce the signs, not the magnitudes.](../research_support/phase_h/figures/selection_only.svg)

**Figure 2.** Observed response and composition-only benchmarks, on identical support across all three months and six duration specifications. The color-center version is a descriptive nuisance-adjusted comparison. Both nulls reproduce the signs, not the magnitudes.

The simple composition benchmark reproduces both selected signs in all three months. The low-rating increase is nevertheless much larger than the benchmark in every month. At higher rating, the observed negative response is much weaker than the benchmark in October and stronger in November and September. Allowing the color center to vary produces almost the same picture. Thus the sign reversal alone cannot establish changing conditional responses or a physical transition: it can emerge through aggregation. The magnitude and its month-to-month variation contain additional structure not captured by the benchmark. This difference is not evidence for any particular causal mechanism; it may include residual selection, differences in player composition or measurement effects. The benchmark is deliberately restrictive and is not a universal null of all heterogeneous competitive systems.

### 3.4 Duration carries information within ending categories

We also examine a broader set of 1095 November-supported signed rating/control cells, using November-trained empirical winner probabilities with fixed 50-game prior shrinkage. Four representations distinguish marginal cell winner rates, duration, category, and duration conditional on category. Let held-month log-loss gain from duration be the difference between constant-cell and duration-specific winner scores; the conditional gain instead compares category-specific and duration-and-category-specific scores. All are conditional on observed events and scored per decisive game.

| Month | Decisive games | Duration only (nats) | Within category (nats) |
|---|---:|---:|---:|
| October | 68,300,340 | 0.00031324 | 0.00062365 |
| September | 64,570,745 | 0.00030992 | 0.00059857 |

The within-category log-loss gain exceeds the pooled gain in all twelve control/month combinations, approaching a factor of two in the overall comparison. Absolute per-game gains are small and some sparse extreme-rating groups have negative gain. These are held-month comparative scores, not plug-in conditional mutual information or a per-player causal effect. The result reinforces the preceding observation: suppressing termination heterogeneity can obscure the structure of duration-dependent competitive outcomes. Final parity and color effects remain relevant and are discussed in the Supplement.

![Figure 3: Held-month winner log-loss gain from duration, with or without conditioning on recorded decisive termination category, across six controls. Models trained on November.](../research_support/phase_h/figures/duration_information.svg)

**Figure 3.** Held-month winner log-loss gain from duration, with or without conditioning on recorded decisive termination category, across six controls. Models trained on November.

## 4. Statistical representation and locked comparisons

### 4.1 Reduced model and flexible model

The data suggest a need for a response that permits, but does not force, non-monotonic dependence on duration. A simple reduced representation (Model A) allows the conditional logit slope to vary as

$$
s(t)=s_0+A(1-e^{-t/\tau_1})+B(1-e^{-t/\tau_2}),\qquad 0<\tau_1<\tau_2.
$$

One exponential yields monotone variation at fixed covariates; two can represent opposite contributions. The amplitudes vary with rating, ending category and time control. The original 46-coefficient fit uses 20 and 40 full moves, selected from a finite training grid. The constant-sensitivity, one-mode and 72-coefficient flexible alternatives are retained; even the constant-sensitivity model allows a time-dependent color intercept. The two exponentials should be understood as a compact basis, not identified relaxation processes. Exact design and restricted mathematical results are in the Supplement.

Model B is a richer statistical benchmark developed after the October test, using November and October only. It combines an expanded 76-coefficient clock-scaled backbone with rating-regularized affine logit corrections (9,000 stored coefficients) and a regularized normalized tilt of an empirical terminal distribution (22,500 entries). Positive ridge and graph-Laplacian penalties control the local fields (Tuck et al., 2021). We retain a pooled-data refit of A (A-refit), the clock-scaled backbone without residual mark corrections (B-clock), and empirical winner shrinkage with 50 or 200 prior games. The empirical comparators use a pooled empirical terminal law for native joint scores. The richer model is not a low-dimensional dynamical law, and its effective degrees of freedom have not been estimated.

### 4.2 Retrospective held-month validation

The analysis sequence is November discovery, unchanged October evaluation, October/November development of B, then locked September comparison. September was held out from the fitting and selection of both A and B; the calendar order is reversed, so this tests cross-month stability, not prospective forecasting or generalization to another player population. Subsequent diagnostics in Section 3 use all three inspected months and do not amend the frozen comparison.

For $N$ selected games, $D$ decisive, joint negative log likelihood (NLL in nats per game) decomposes as

$$
L_{\rm joint}=L_J+L_{C\mid J}+(D/N)L_Y .
$$

The final term is winner NLL per decisive game, weighted by its frequency. This proper-score decomposition establishes which component drives comparative performance (Gneiting and Raftery, 2007). We additionally compare the observed changes in conditional logit slope over locked 13--28, 18--48 and 28--48 full-move contrasts. Empirical slopes use mirrored gap support and common target weights. The Supplement specifies the coverage, thresholds and exact fits.

The November-fitted A improves on constant and one-mode sensitivity in both held months: gains over the constant are 0.00010265 and 0.00010215 nats/decisive game in October and September; against the one-mode alternative they are 0.00006608 and 0.00006667. The flexible alternative is essentially tied (differences within $2\times10^{-6}$ nats). A meets its six discovery-calibrated practical gates in both months, but a predeclared secondary 3+0 high-rating checkmate sign forecast fails the early contrast in October. The September signs pass; the predicted magnitudes remain imperfect. Passing the gates is not a significance test.

### 4.3 Model B and strong empirical baselines

On September's 66,808,865 common-support games, B improves the native joint NLL over A-refit by 0.01031255 nats/game. The 0.00216304 duration gain and 0.00771685 conditional termination-category gain together account for 95.8%; only 0.00043266 is the weighted winner component. The B-clock backbone improves winner NLL by 0.00006372 nats/decisive game relative to A-refit, and the remaining mark gain is attributable to the residual field under the model comparison. The joint result is chiefly evidence that modeling how competition ends matters, not that the two-mode basis drives the improvement.

| Model | Winner NLL | Native joint NLL | Weighted interval MAE | Sign agreement |
|---|---:|---:|---:|---:|
| A | 0.686879 | 4.114592 | 0.051586 | 0.7201 |
| A-refit | 0.686875 | 4.114331 | 0.051073 | 0.7149 |
| B-clock | 0.686811 | 4.104390 | 0.047570 | 0.8354 |
| B | 0.686425 | 4.104018 | 0.034547 | 0.8791 |
| Empirical 50 | 0.686471 | 4.104126 | 0.030313 | 0.8646 |
| Empirical 200 | 0.686464 | 4.104118 | 0.031206 | 0.8638 |
| Zero change | -- | -- | 0.073432 | -- |

![Figure 4: Weighted interval MAE for the locked September comparison (444 matched contrasts). Zero-change is a retrospective reference on the same contrast weights. Lower is better.](../research_support/phase_h/figures/interval_baselines.svg)

**Figure 4.** Weighted interval MAE for the locked September comparison (444 matched contrasts). Zero-change is a retrospective reference on the same contrast weights. Lower is better.

B reduces weighted interval error by 32.36% relative to A-refit and 52.95% relative to predicting zero interval change. On equal-cell weighting the corresponding MAEs are 0.048860 for B, 0.063411 for A-refit and 0.081931 for zero change. Empirical shrinkage nonetheless has lower weighted and equal-cell MAE. Its NLL differences from B are tiny: the native joint advantage over empirical 50 is 0.00010740 nats/game and the winner advantage 0.00004596 nats/decisive game. No clustered uncertainty quantifies these differences, so they do not establish inferential superiority. All candidates retain their original support, fitting and score definitions.

A separate descriptive diagnostic reconstructs all 444 September observed contrasts from exact histograms and intersects their mirrored gaps with October. Across the 443 surviving contrasts the October--September observed difference has September-weighted MAE 0.034265 and equal-cell MAE 0.053346. This is of comparable scale to B's interval error, not a mathematical noise floor or an exactly identical weighting/support comparison. The empirical month-to-month variation is an important scale against which predictive errors should be interpreted.

## 5. Limits of a simple stochastic reference

A common reduced stochastic picture treats a contest as a noisy biased process that ends when it reaches one of two boundaries. Under fixed symmetric boundaries, centered Brownian diffusion predicts that the sign of the exit and its duration are conditionally independent and that increasing drift shortens the expected exit time. It also constrains the zero-drift standardized duration distribution. These properties provide useful null expectations, but chess may have variable delay, heterogeneous drift, clock and draw selection, and many other violations of this restricted model.

In the exact near-equal 3+0 board-decisive cohort, the November weighted within-band skewness is 0.8232 with exact plies, 0.8240 with exact full moves and 0.8118 with five-move bins. Thus the result does not depend on the model's 121+ overflow coding. For the restricted model of a common deterministic opening shift and an independent positive Brownian scale mixture, the sharp lower bound is 1.854169 (derivation in Supplement). A post-lock check using common rating bands across all months finds similar observed skewness even in longer controls with substantially fewer clock endings.

![Figure 5: Exact-ply skewness of near-equal board-decisive games, weighted within rating bands common to the three months. The dashed line is the lower bound for the restricted uncensored Brownian scale mixture, not a general censoring-adjusted test.](../research_support/phase_h/figures/skew_exact.svg)

**Figure 5.** Exact-ply skewness of near-equal board-decisive games, weighted within rating bands common to the three months. The dashed line is the lower bound for the restricted uncensored Brownian scale mixture, not a general censoring-adjusted test.

This weakens an explanation based solely on short clock settings or overflow coding; it does not eliminate competing-event selection. Flagging can alter the board-decisive conditional duration distribution, and draw exclusion and latent heterogeneity also matter. A censoring-aware model with a jointly modeled clock process is not fitted here. We therefore do not interpret this comparison as a formal rejection of the broad diffusion class.

On 3+0 near-equal board-decisive duration distributions, November-trained gamma and empirical references outperform moment-matched shifted Brownian alternatives in October and September (Supplement). For signed gaps of 100--200 points, the fixed-boundary outcome-inferred drift predicts mean shortening of 0.920 and 0.928 plies relative to November near-equal means; the observed changes are -0.027 and +0.030 plies. At 200--400 points the predicted shortening is 1.909 and 1.999 plies and observed shortening 1.870 and 1.547, with substantially fewer observations (29,686 and 27,049). The discrepancy is gap-dependent, but neither these broad bins nor the retrospective calibration identify a sharp threshold. These comparisons illustrate the limitations of a simple reduced picture and motivate the composition-sensitive empirical framework, rather than supplying evidence of physical relaxation.

## 6. Discussion

The results identify three related features of the population-level response. First, the relation between rating difference and decisive outcome varies across duration and recorded termination. Second, aggregation itself can generate opposing duration responses at different skill levels, even when category-specific rating response is fixed. Our composition-only construction reproduces the signs of the two highlighted contrasts but not their magnitudes; a single explanation based on either the pooled response or a two-mode formula is therefore inadequate. Third, this conditional structure is reproducible enough to improve held-month statistical predictions, although flexible empirical alternatives remain strong. These are observational statements about the distribution of contests, not claims that individual players' competence evolves along the fitted curves.

There is a broader implication for the quantitative study of competition: when a process can end through multiple channels, statistics conditioned on its endpoint can be qualitatively different from statistics pooled over those channels. A reduced description should account for both within-channel response and the changing composition of terminal events. Chess provides a system in which this proposition can be measured at scale. We do not infer universality across games or other human systems from one platform; the framework provides a testable comparison for such systems.

### Limitations and future tests

Endogenous matchmaking, rating noise, distinct rating pools, terminal parity and repeated-player membership complicate interpretation. Termination metadata does not reveal microscopic reasons for every ending. Specific bands and duration windows were selected during analysis; robustness across variants is not equivalent to independent replication. The conditional joint scores do not measure live-game or pregame prediction. The three archives share a platform and player population and the calendar months are inspected retrospectively. Player identifiers are absent from the stored histograms but available in original PGNs; a player-cluster analysis is necessary for inferential precision, especially comparisons with empirical shrinkage. A bounded dependence pilot is prepared but not executed. The December archive would permit genuinely forward-time evaluation using frozen definitions and candidates, but is not yet available.

Several limitations also define useful extensions. A constrained selection model using only pregame covariates could test how much of the composition pattern can be forecast, rather than conditioning on its realized weights. Position and clock trajectories could distinguish population selection from individual decision processes. Cross-platform or cross-game validation would test generality. These goals do not require interpreting the fitted statistical basis as a physical law.

## 7. Reproducibility and data availability

The [Lichess open database](https://database.lichess.org/) provides the game archives. The [research repository](https://github.com/IARNOUS/Emergent-Statistical-Structure-and-Competing-Termination-Dynamics-in-Chess) records parser and checkpoint manifests, the original A and B freezes (commits `461bf82ff8bd2fcc0cff8dde7f9c80bef83a8f6d` and `601e5dd1d9c031bd7b5401ff32f2265fc890bb8c`), October result `27f8c05a845a85a9ecf3ced5d8dd9f774defdbf2`, and September result `7206b5147b391dbb0200894fb7d1a239b1399757`. Derived post-lock analyses are in [Phase F](../research_support/phase_f/), [Phase G](../research_support/phase_g/) and [Phase H](../research_support/phase_h/REPORT.md). No frozen model, prediction, gate or historical source record has been changed. Attribution of the motivating predecessor and an unresolved 28-game November strict-gap selection discrepancy are tracked as open issues.

## References

- Merritt, S., & Clauset, A. (2014). Scoring dynamics across professional team sports: tempo, balance and predictability. EPJ Data Science 3, 4. https://doi.org/10.1140/epjds29
- Ribeiro, H. V., Mendes, R. S., Lenzi, E. K., del Castillo-Mussot, M., & Amaral, L. A. N. (2013). Move-by-Move Dynamics of the Advantage in Chess Matches Reveals Population-Level Learning of the Game. PLOS ONE 8, e54165. https://doi.org/10.1371/journal.pone.0054165
- Acher, M., & Esnault, F. (2016). Large-scale Analysis of Chess Games with Chess Engines: A Preliminary Report. arXiv:1607.04186. https://arxiv.org/abs/1607.04186
- Chacoma, A., & Billoni, O. V. (2025). Emergent complexity in the decision-making process of chess players. Scientific Reports 15, 23234. https://doi.org/10.1038/s41598-025-06335-9
- Sunde, U., Zegners, D., & Strittmatter, A. (2026). Speed and quality of complex strategic decisions. PNAS. https://doi.org/10.1073/pnas.2531472123
- Kitagawa, E. M. (1955). Components of a Difference Between Two Rates. Journal of the American Statistical Association 50, 1168--1194. https://doi.org/10.1080/01621459.1955.10501299
- Tutz, G., & Schmid, M. (2016). Modeling Discrete Time-to-Event Data. Springer. https://doi.org/10.1007/978-3-319-28158-2
- Heyard, R., Timsit, J.-F., Held, L., & COMBACTE-MAGNET consortium (2020). Validation of discrete time-to-event prediction models in the presence of competing risks. Biometrical Journal 62(3), 643--657. https://doi.org/10.1002/bimj.201800293
- Tuck, J., Barratt, S., & Boyd, S. (2021). A Distributed Method for Fitting Laplacian Regularized Stratified Models. JMLR 22(60), 1--37. https://jmlr.org/papers/v22/19-345.html
- Gneiting, T., & Raftery, A. E. (2007). Strictly Proper Scoring Rules, Prediction, and Estimation. JASA 102, 359--378. https://doi.org/10.1198/016214506000001437
- Fudenberg, D., Newey, W., Strack, P., & Strzalecki, T. (2020). Testing the drift-diffusion model. PNAS 117, 33141--33148. https://doi.org/10.1073/pnas.2011446117
- Aronow, P. M., Samii, C., & Assenova, V. A. (2015). Cluster--Robust Variance Estimation for Dyadic Data. Political Analysis 23(4), 564--577. https://doi.org/10.1093/pan/mpv018
- Lichess FAQ and ratings: https://lichess.org/faq and https://lichess.org/page/rating-systems
- Motivating unpublished November analysis: complete bibliographic attribution pending. Other related references are registered in archive/literature/core_references.bib.
