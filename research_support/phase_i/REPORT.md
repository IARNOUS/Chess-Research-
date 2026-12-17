# Phase I — Stability of emergent statistical structure under aggregation

16 December 2026. This retrospective follow-up targets the central question in the complexity-science revision: which collective regularities persist when the composition of competitive outcomes changes? The analyses were designed after inspecting September and October in earlier phases; their November-only fitting discipline does not make them untouched confirmatory tests. No prior freeze, gate, parameter or result is changed.

## 1. Design

Exact positive-length decisive-game histograms for November, October and September are hash-verified against the existing checkpoints. Use the six original time controls and 200-point mean-rating bands, the archived signed-gap bins within [-400,400), and the three recorded decisive ending categories (checkmate, normal decisive nonmate, clock win). For each mirrored gap magnitude g (in 100-point units), duration j and sign s, estimate the distribution w(j,s,c) of termination types and the conditional White-win rate q(j,s,c). The pooled probability is the weighted sum of the three rates. The finite-gap response is F(j)=[p(j,+)-p(j,-)]/(2g).

Primary support: November alone has at least 25 White wins and 25 Black wins in every included window/sign/category. The pair compares 16–20 with 46–50 full moves; the curve uses all seven consecutive five-move bins from 16–50. Both independently yield 251 mirrored gap pairs across 49 control/rating groups, and all target signed-window and category totals are positive. Repeat with >=100 per outcome (151 pairs, 42 groups) and the earlier stricter common support (196 pairs, 44 groups). The latter checks agreement with Phase H, not discovery-independent validation. Weight gap pairs with their fixed November game totals on the relevant duration support; weight duration bins equally for centered curves. Group-level pair contrast is F(late)−F(early); for seven-bin curves, subtract the seven-bin arithmetic mean from each F(j). The curve and pair weighting totals differ even when they have the same gap pairs.

All probability comparisons use November only:
- **No duration:** pooled White-win probability by signed gap, Jeffreys half-count per outcome, independent of duration.
- **Frozen composition:** November duration-specific category proportions, but category/sign win probabilities held fixed over the relevant durations.
- **Frozen full:** the same November category proportions and window-specific win probabilities, with half-counts per outcome.
- **Frozen shrink50:** window-specific category win probabilities backed off toward the November pooled category/sign rate with 50 prior games.
- **Target composition diagnostics:** replace only the frozen category proportions with the actual target proportions. These are retrospective conditional diagnostics, not independent forecasts. Category-conditional NLL is scored separately when the ending category is known.

Every frozen pooled predictor is a probability for the decisive winner conditional on realized duration, rating and clock; it does not predict future duration or the termination category before the game. The design measures out-of-month transfer on an observed terminal cohort rather than in-game forecasting. Counts and numerical summaries are included; no individual identities.

## 2. Strong separation of temporal and cross-month composition changes

For each signed gap and duration, compute the total variation distance between the three-category composition vectors. Within-month early-to-late TV is compared with across-month TV at the same duration. Fixed November weights across gap pairs, equal weighting across signs and (for cross-month) the two selected windows:

| Comparison | Weighted TV |
|---|---:|
| Early to late, November | 0.36644 |
| Early to late, October | 0.36652 |
| Early to late, September | 0.36580 |
| November–October, same duration | 0.00844 |
| November–September, same duration | 0.01042 |
| October–September, same duration | 0.00709 |

The large within-month shift is roughly 35–52 times the average same-duration intermonth shift (ratio of these weighted means). Equal-cell TV also separates the scales (within month 0.309–0.310; across months 0.013–0.016). On the seven-window support, first–last weighted TV is 0.3880–0.3886; across-month same-window distances are 0.00614–0.00937, with different November weights. Composition is highly reproducible on these supported decisive-game strata. These are conditional probability-distribution distances, not the fraction of individual players changing behavior, confidence intervals or universal constants.

![Standardized shares](figures/termination_share_curves.svg)

![Direct composition stability](figures/mixture_stability.svg)

## 3. A simple bound explaining part of the regularity

Let q0(s,c) be the fixed November pooled rate and w_m(j,s,c) the observed category shares in month m. Let osc(q0_s)=max_c q0(s,c)−min_c q0(s,c). For any two probability vectors w and v,

|sum_c (w_c−v_c)q_c| <= osc(q) TV(w,v), where TV(w,v) = (1/2) sum_c |w_c−v_c|.

This follows by subtracting min(q) from q (since the weights' difference sums to zero) and bounding the positive and negative parts by osc(q) times their common mass. For the late-minus-early response R_mix(m), apply this to the four combinations of duration and sign and then the triangle inequality:

|R_mix(m)−R_mix(n)| <= [sum_{j in {early,late},s in {−,+}} osc(q0_s) TV(w_m(j,s),w_n(j,s))]/(2g).

The inequality also survives averaging on fixed positive November weights, taking the weighted mean of the per-gap bounds. This elementary bound is not claimed as a new general theorem. It shows precisely why a stable composition law combined with fixed category-specific rating response implies a stable aggregated response. It does not bound actual cross-month response changes when q varies. All per-gap and group inequalities are checked numerically.

For the 49-group primary support, Oct–Sep weighted absolute group change in the conditional composition-only contrast is 0.000343, with weighted upper bound 0.001903. The corresponding observed contrast changes by 0.013730 (see repeatability.csv). The conditional mix contrast is highly stable in part by construction (q0 fixed); the direct TV diagnostic independently demonstrates that the weights themselves are stable.

## 4. What is transferable, and at what resolution?

### Aggregate pair contrast (49 groups, 251 gap pairs)

| November-trained predictor | Oct weighted MAE | Sep weighted MAE |
|---|---:|---:|
| No duration change | 0.014562 | 0.015348 |
| Frozen composition | 0.012213 | 0.011085 |
| Frozen full | 0.013322 | 0.014022 |
| Frozen shrink50 | 0.013249 | 0.013956 |
| Target composition only | 0.012336 | 0.011099 |

Frozen composition reduces weighted error by 16.13% and 27.78% against zero, with November-weighted sign agreement 70.11% and 85.71%. Equal-group MAE improves more modestly (0.02623→0.02483, 0.03443→0.03025). It beats the zero-change reference in 11 of 12 control/month weighted comparisons; the exception is September 10+5. Full or shrinkage time-specific rates can improve some controls, but do not improve overall pair contrast MAE against frozen composition. The direct target mix provides almost no extra improvement over frozen November mixture, consistent with direct TV stability. Both >=100 and original common-support sensitivities preserve the aggregate ranking of composition against full and zero. The combined pair cohorts contain 9,914,317 Oct and 9,372,665 Sep decisive games.

October–September weighted observed group contrast difference is 0.01373 (weighted correlation 0.549). Counterfactually standardizing recorded winner rates to fixed November duration-pooled category proportions gives difference 0.01899 (correlation 0.284). The composition-only residual difference is 0.01380 (correlation 0.424). Standardization is descriptive, not a causal decomposition or evidence that termination is exogenous. This provides evidence that part of the repeatable aggregate pattern comes from composition, while within-category variation is less transferable at the contrast level.

### Seven-bin temporal profiles and probability scores

On 49 groups and 343 group-duration points, the seven-bin centered-curve weighted MAE ranking is less consistent than for the coarse pair contrast: October frozen shrink50 0.00716 vs frozen composition 0.00735; September frozen composition 0.00697 vs frozen shrink50 0.00712. Equal-group curve MAE often favors composition, with zero competitive. Do not claim universal composition dominance.

Seven-bin winner probabilities, October 49,691,765 and September 47,195,765 decisive games:

| Frozen predictor | Oct pooled NLL | Sep pooled NLL |
|---|---:|---:|
| No duration | 0.68831495 | 0.68834202 |
| Composition only | 0.68829124 | 0.68831861 |
| Composition + within-category time (shrink50) | 0.68820520 | 0.68822589 |

With observed category as a conditioning variable, the category-specific constant model NLL is 0.68808076 / 0.68810235 and the category-specific shrink50 time-varying model 0.68790065 / 0.68791589. The gains are small per game but consistent across both held months and the >=100 support threshold. The seven-bin time-varying model also improves the pooled NLL on the two selected windows in both months, even though it worsens aggregate contrast accuracy. This distinction between a collective functional and the proper probability score is scientifically meaningful: a simpler mixture may transfer coarse statistical structure better than a flexible model without adequately predicting all conditional outcomes. It is not proof of universal low-dimensional dynamics or superior pre-game prediction.

![Aggregate contrast and outcome scoring](figures/aggregate_vs_outcome.svg)

## 5. Publication interpretation and remaining limits

**Proposed central claim:** Online chess exhibits reproducible collective statistical structure in conditional terminal outcomes. Across supported configurations, termination composition shifts much more over game duration than between months. A frozen composition-only response captures part of the cross-month aggregate rating association, even when duration-specific changes in conditional winning probabilities are excluded. Nevertheless within-category duration information remains useful for predicting the observed decisive winner. The two observations can coexist; the choice of aggregation and predictive target matters.

The evidence is descriptive and held-month comparative. Realized duration and recorded terminal category are outcomes of play, not exogenous treatments. No causal changes in player skill, physical phase transition, universal law across competitions, or inferential significance is asserted. Raw game count is not independent sample size. Previous months informed the present design, despite November-only fitting; player-dependence uncertainty requires raw identifiers in a verified, non-published analytical stream. The earlier bounded pilot remains unrun; there is no empirical dyadic interval. Original source attribution and the 28-game selection discrepancy remain open. No new archive acquired.

## 6. Reproduction and forward freeze

```
python aggregation_transfer.py HIST_ROOT PHASE_F_TIME_COMMON_CELLS RESULTS
python mixture_stability.py RESULTS
python stability_bound.py RESULTS
python figures.py RESULTS FIGURES
```

The Phase F common support observed contrast reproduces to <1e-12, with identical November weights. All input hashes are recorded. Replay of the forward evaluator on each historical held month reproduces the primary metrics to <3e-16, allowing for CSV roundoff. All numerical results can be regenerated from the exact checkpoint inputs; compressed artifact tables retain source values losslessly. See FORWARD_LOCK.md for the frozen follow-up protocol.
