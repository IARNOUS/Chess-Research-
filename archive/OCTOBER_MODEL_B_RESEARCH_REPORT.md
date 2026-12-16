# October validation and Model B development — archival handoff

December 16, 2026. Companion to the [Parts A–B research report](PARTS_A_B_RESEARCH_REPORT.md). This is an internal scientific record for subsequent organization and manuscript work, not a publication claim. Model A refers to the original November-only frozen two-mode model; Model B refers to the refined two-month model. This naming is independent of research stages A (replication), B (development), C (validation), D (manuscript).

## 1. Data and original external validation

November 95,146,393 raw games; October 95,395,628; total 190,542,021 distinct raw games across the two monthly archives. October staged extraction run 49744959442: all 58 range jobs and 48 statistical checkpoints successful; aggregate artifact 16986675036; archive SHA256 043906ebfade1bfeb7c00087590fac505370936c028525e4722e2dbd4986ae86; no independent expected checksum. Parser audit 20,000 games per checkpoint. Original November aggregate SHA256 6e38c29d29932374257debcf3cf8aab1c19d4aa4f5cccb798a370b9771530774. Existing monthly checkpoint branches retain aggregate inputs. No additional raw archive downloaded during Model B development.

Original Model A parameters SHA256 78fcb0d070a730161ff6eb96f58ba3bd0db12b67bcfc1e2c541473d84d82ad9f; code commit 59d26f6c1e813b9a4aa793bae369436d36470b8d; frozen result commit 461bf82ff8bd2fcc0cff8dde7f9c80bef83a8f6d. Original 455 predictions and gate remain unchanged.

October locked evaluation run 49849866231 completed successfully; permanent commit 27f8c05a845a85a9ecf3ced5d8dd9f774defdbf2. Evaluated 70,658,736 games, 67,990,217 decisive; eligible coverage .9925838221, 450/455 interval cells, .9994889562 November reference-weight coverage.

| Prespecified primary criterion | Threshold | October result |
|---|---:|---:|
| Mark NLL gain vs constant | >= .00005 | .0001026484443 |
| Mark NLL gain vs single | >= .000025 | .00006608085394 |
| Excess vs flexible | <= .00002 | .000001506938216 |
| Interval MAE | <= .08 | .05015406501 |
| Weighted sign agreement | >= .65 | .7366947538 |
| MAE gain vs single | >= .005 | .01601615014 |

All six pass. Single MAE .06617021515. Secondary hazard joint excess over empirical .009541629697 (within .015 tolerance). Secondary directional test FAILS: equally weighted checkmate bands 2000–2200 and 2200–2400 in 3+0, forecast early 13–28 +.05900398135, observed -.06271056021; forecast late 28–48 -.03131520343, observed -.11105239665. One band remains positive early (2000 +.0162753), the other strongly negative (2200 -.1416964), and both decline late (-.0976385 and -.1244663). Do not conceal failure or infer microscopic nonmonotonicity from global predictive performance.

October subgroup diagnostic on original locked intervals:

| Control | Single MAE | Two-mode MAE | Two-mode sign |
|---|---:|---:|---:|
| 60+0 | .1082204 | .0755156 | .788584 |
| 180+0 | .0549149 | .0426073 | .733699 |
| 180+2 | .0486118 | .0362398 | .707221 |
| 300+0 | .0390673 | .0375797 | .701871 |
| 600+0 | .0358863 | .0301364 | .689296 |
| 600+5 | .0474481 | .0476493 | .727142 |

By cause, MAE checkmate .0322171, normal decisive nonmate .0409296, clock win .0813266; sign agreement .810801, .649081, .811514 respectively. Extreme rating bands have weaker support and often higher errors. Five unsupported locked intervals were two low-band checkmate contrasts each in 3+0 and 3+2, plus 10+5 band 1800 early checkmate contrast. Weight counts over overlapping interval cells are not unique games.

Post-test diagnostic: directly carrying November's observed interval slopes (from interval_cv.csv, not target-fitted parameters) to October yields weighted MAE .03313582867 and sign .8486337865 on 450 common cells, outperforming original model .05015406501. This was not a prespecified primary benchmark. It motivated Model B and makes claims of best possible prediction inappropriate. October remains successful qualified retrospective transfer, not independent players or forward prediction.

## 2. Model fork and development design

Preserve A exactly. A-refit fits the original 46-coefficient mark structure and hazard on pooled November/October with fixed timescales 20/40 moves. It separates structural improvement from increased training data. B-clock fits expanded amplitudes, clock-dependent relaxation; B adds regularized residual and new termination law. Empirical baselines remain necessary. All models use original 870 training-supported control/rating/gap keys; common support verified in both months. 141,167,213 selected games across the two months; 135,826,158 decisive. Raw dataset size not the fitted sample size. Development tests: both month directions, alternating whole-rating-band folds, and paired gap-magnitude folds holding both signs together (the first round used month/rating only). These are model-selection diagnostics, not untouched external evidence; the same months informed the new candidate design.

## 3. Clock-rescaled relaxation and nonlinear amplitudes

Let g be signed gap in hundreds of Elo; r=(R-1700)/500 for rating-band center; L=log[(base+40 increment)/180], I=40 increment/(base+40 increment). Clock-win indicator C. Use effective time u=t exp(-k_L L-k_C C). Candidate winning structured backbone B_clock_slow fixes k_L=k_C=.35, tau=(20,40) full moves. Logit = color(t,r,control,cause)+g[s0+A(1-exp(-u/20))+B(1-exp(-u/40))]. Nonlinear amplitude terms include r^2, positive rating hinge, cause-specific rating curvature, rL,rI, cause/control interactions and control indicators. Time scales in moves become tau exp(.35L+.35C) within the backbone; they are phenomenological and not uniquely identified. 76 mark coefficients compared with A's 46. Other fixed scaling directions, curvature alone, no scaling, flexible hinge model and three modes (8,24,72) tested. Three-mode uses 99 coefficients and did not win. First round successful run 49855300090.

| Candidate | Mean cross-month mark NLL | Mean interval MAE |
|---|---:|---:|
| A-refit design | .686849136 | .050542690 |
| Curvature | .686830248 | .051833756 |
| Interactions | .686795272 | .046115880 |
| Clock slow | .686782220 | .046511169 |
| Clock fast | .686785384 | .052438337 |
| Clock inverse | .686820382 | .059119622 |
| Three modes | .686793934 | .046696012 |
| Flexible | .686846720 | .050181994 |
| Empirical shrinkage 200 | .686440665 | .032059874 |

Averages are unweighted over the two direction-level metric estimates, not pooled game-weighted estimates. Round-to-round small MAE differences reflect evaluation implementation and numerical precision. Empirical shrinkage p=(w+k q_Arefit)/(n+k) uses training cells only (k=50,200,1000,5000); falls back to prior if cell absent. Winner benchmark beats compact model in familiar populations; flexible does not mean maximum possible accuracy.

## 4. Graph-regularized residual model

For each (control,cause,rating,time) node, introduce offset and slope corrections to backbone logit:
ell_B=ell_clock+delta_alpha+ (g/4) delta_beta. Optional quadratic/cubic gap residuals tested and discarded (negligible gain). For parameter vector delta, design X, count n and white wins w, exact convex binomial negative log likelihood plus (delta^T P delta)/2. P is ridge plus graph Laplacian penalties across adjacent 200-Elo rating nodes and adjacent five-move bins, no ordinary adjacency to overflow. Separate control/cause graphs, missing rating neighbors not invented. Higher gap powers receive fourfold penalty. Gradient X^T[n sigmoid(ell_clock+X delta)-w]+P delta. Strict convexity from positive ridge; linearization at backbone yields (X^T diag(n q(1-q)) X+P) delta = X^T(w-n q). This is a screened graph-Laplacian smoothing equation, not physical reaction-diffusion. A held-out rating node with no direct observations satisfies the homogeneous penalized graph equation and borrows residual information from its adjacent observed nodes. This is interpolation across omitted known support, not proof of extrapolation beyond support. Corrected logit is still affine in gap; corrected slope not constrained by the original two-mode ODE.

Run 49865911856 validated positive-definite graph penalty, convex objective reduction, valid probabilities. Month, rating and gap fold results:

| Candidate | Month NLL / MAE | Rating NLL / MAE | Gap NLL / MAE |
|---|---|---|---|
| A-refit | .686849 / .050523 | .686877 / .047920 | .686343 / .050556 |
| B-clock | .686782 / .046535 | .686818 / .043839 | .686271 / .047068 |
| Local affine | .686354 / .032726 | .686818 / .043839 | .685835 / .033363 |
| Weak smooth affine | .686385 / .038854 | .686487 / .039339 | .685866 / .040006 |
| Medium smooth affine | .686447 / .043324 | .686539 / .041885 | .685931 / .044190 |
| Strong smooth affine | .686539 / .045528 | .686616 / .043180 | .686026 / .046164 |
| Weak smooth cubic | .686384 / .038833 | .686487 / .039334 | .685865 / .039985 |
| Empirical 50 | .686446 / .031434 | .686877 / .047920 | .686343 / .050556 |
| Empirical 200 | .686441 / .032059 | .686877 / .047920 | .686343 / .050556 |

Local affine has no neighbor smoothing; weak symmetric smoothing improves withheld ratings but sacrifices time structure. Cubic improvement not worth complexity. This motivated anisotropic graph refinement. Run 49867064308 selected rating_only_500 (dimension 2, ridge 100, duration penalty 0, rating penalty 500). This is the minimum of the committed selection objective: unweighted average of three fold-type mean mark NLLs, subject to improvement over A-refit in every fold type for mark and no worse MAE. Rankings: rating_only_500 .686213356077; anisotropic_20_500 .686214741745; anisotropic_100_500 .686220703940; rating_only_2000 .686221158397; anisotropic_20_2000 .686222478605; rating_only_100 .686223276992; weak_reference .686246274637; local_reference .686335429494.

Final selected B mark development results:

| Fold type | A-refit NLL | B NLL | A-refit MAE | B MAE | B sign |
|---|---:|---:|---:|---:|---:|
| Month | .6868491364 | .6863626149 | .0505230462 | .0339907569 | .8590071 |
| Rating | .6868767929 | .6864343162 | .0479195521 | .0350339578 | .8399815 |
| Gap | .6863430089 | .6858431371 | .0505562542 | .0357587700 | .8577961 |

B has lower mark NLL than empirical shrinkage in the month folds, but higher interval MAE than both empirical 50 and 200. Local affine has slightly better month/gap mark NLL; selected B is a better three-type tradeoff, not best in each metric. No added smoothing along duration selected; this permits temporal heterogeneity but does not prove a physical timescale or a fundamental discontinuity.

## 5. Normalized termination tilt

Let p0(j,c|R,L) be training-pooled duration/cause probabilities with .5-cell smoothing, interpolated geometrically between neighboring training rating bands (nearest boundary). Define
P_B(j,c|R,g,L)=p0 exp[d0+d1(g/4)+d2(g/4)^2]/Z(R,g,L).
Learn d by multinomial likelihood and positive graph penalty, which fixes normalization gauge; predictions positive and normalized. Recover discrete cause hazard as h_jc=P(j,c)/sum_{k>=j,d}P(k,d). No causal or microscopic clock claim. Weak tilt uses ridge 100, time and rating neighbor penalties 500 each; medium/strong comparisons retained. Run 49866123513.

| Fold type | Original hazard duration+cause NLL | Nearest empirical | Interpolated empirical | Weak tilt |
|---|---:|---:|---:|---:|
| Month | 3.456773702 | 3.447372438 | 3.447372438 | 3.447317395 |
| Rating | 3.456955957 | 3.470555680 | 3.448188233 | 3.448140444 |
| Gap | 3.457120677 | 3.447438237 | 3.447438237 | 3.447377286 |

Weak tilt wins over interpolated empirical in all six development folds, but gains only ~.00005 nats/game over that strong baseline. Most joint improvement relative to original hazards is due to empirical reference and rating interpolation; do not attribute the entire improvement to dynamical theory. Gap shrinkage baseline tried prior strengths 1,000,10,000,100,000. Separate duration and cause scores preserved.

## 6. Frozen final Model B and September protocol

Freeze run 49867580233 succeeded. Immutable commit 601e5dd1d9c031bd7b5401ff32f2265fc890bb8c (branch model-b-frozen-v1). Training-only smoke run 49867747448 succeeded, 455 exact contrasts, source/model/code hashes, normalization and scoring verified. No September results inspected or extracted by these jobs. Numerical predictions and complete coefficients permanently stored. Source code hashes checked in evaluator; original A parameter hash preserved.

Model B JSON SHA256 f9e9f317f569a44766c10820bc6b8e201d683405a70732d6591a7e08c9c60d19.
Predictions CSV SHA256 0c622acfc919736c0a370f42ca86546e15d6a3ba9de909051bd7fbdf5eda3b94.

Selected B predicts high 3+0 checkmate interval slopes as follows (not a retroactive replacement of A's failed October forecast):

| Rating band | Interval | A | A-refit | B |
|---|---|---:|---:|---:|
| 2000–2200 | 13–28 | .0609314 | .0590505 | .0363328 |
| 2000–2200 | 18–48 | .0019631 | -.0003499 | -.0545135 |
| 2000–2200 | 28–48 | -.0248012 | -.0260020 | -.0618995 |
| 2200–2400 | 13–28 | .0570766 | .0550486 | -.0284615 |
| 2200–2400 | 18–48 | -.0148813 | -.0172593 | -.1432825 |
| 2200–2400 | 28–48 | -.0378292 | -.0390227 | -.1061188 |

B still predicts positive equal-band mean early (~.003936), close to zero, and negative late (~-.084009). No claim that failed secondary prediction has been resolved. B-specific primary thresholds against A-refit: mark gain >=.0002 nats/decisive game, joint gain >=.005 nats/all game, interval MAE gain >=.005, sign >=.65. Coverage >=.95 eligible games, >=.80 locked cells and >=.90 reference weights. All four must pass otherwise failure or insufficient support inconclusive. A's original six criteria and directional secondary are evaluated unchanged. Compare A, A-refit, B-clock, B and empirical 50/200 on same support; native joint and common-duration joint both reported. Empirical interval projections use common target design weights, not refit model. No tuning on September. September remains retrospective external test; if used for selection/refinement, reserve another untouched month (e.g. August) before claiming final confirmation.

## 7. Limitations and next step

Original two-mode mark is a compact mathematical model and passed October primary transfer, but a specific secondary forecast failed. B improves predictive accuracy using many node-specific coefficients; it is a semiparametric extension, not a stronger proof of two physical relaxation modes. Neither model identifies microscopic chess mechanisms. Repeated-player dependence, selection of board vs clock terminations, rating pools, parity and coarse gap/time binning still matter. No causal inference, priority or universality claim. Model B thresholds are practical criteria calibrated on development results, not p-values. No additional downloads needed to reproduce development. One billion games ceiling remains. The next step is staged September extraction (2026-09), followed by the common locked A/B comparison, not modification of either model.

## 8. Permanent archive handoff

See [artifact and code index](OCTOBER_MODEL_B_ARTIFACTS.tsv). All detailed interval-level CSVs, score tables, parameter candidates (including discarded variants), training sufficient statistics and selected frozen parameters already reside in the permanent Git commits listed there. Preserve those refs; do not replace them with screenshots or only summaries. The original A–B archive is separate. The repository organizer may make figures, reports and index pages without altering locked source, predictions or results. This document summarizes source-backed results and is not a substitute for the original machine-readable records.
