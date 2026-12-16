# Research log

## 2026-12-15 — Project initialization

Objective A: independent reproduction of the supplied chess first-passage manuscript.
Objective B: identify and test a more predictive stochastic model.
Objective C: publish an original, properly attributed extension (or a collaborative revision with the source author's agreement).

### Source benchmarks (not our empirical results)
November 2026 rated standard Lichess data; sequential selection totals:
95,146,393 all; 94,617,991 no bots; 86,912,017 no tournaments;
86,525,996 normal/time-forfeit endings; 15,277,614 180+0;
11,196,293 on-board; 10,684,588 decisive; 10,661,862 |gap|<400;
10,357,554 in 50-rating/gap bins with >=2400 games.
Reported near-equal-strength skewness 0.82, excess kurtosis 0.98,
L-skewness 0.140, L-kurtosis 0.150.
Reported sign reversal in color-adjusted upset duration and weak dependence of length on gap.

### Independent analytic check
With dX=v dt+sigma dW, boundaries +/-a, starting at zero,
tau=a^2/sigma^2 and Pe=va/sigma^2.
Solve (sigma^2/2)u''+v u'-su=0 with u(+/-a)=1.
u(0,s)=cosh(Pe)/cosh(sqrt(Pe^2+2s tau)).
At Pe=0 the cumulant generating function is -log cos(sqrt(2s tau)).
Cumulants: tau, (2/3)tau^2, (16/15)tau^3, (272/105)tau^4.
Consequently CV(T)=sqrt(2/3), skewness=4sqrt(6)/5,
excess kurtosis=204/35. A deterministic opening shift cannot alter
standardized central moments or L-moment ratios.
The equal-boundary conditional exit time laws coincide: the drifted
exit densities are the zero-drift exit densities times
exp(+/-va/sigma^2-v^2 t/(2 sigma^2)); their normalized shapes coincide.
These are analytic reproductions, not new results.

### Extension hypotheses (untested)
1. Test actual standardized distribution collapse, not just moment invariance.
2. Competing hazards: h_W=h*q, h_B=h*(1-q), allowing total termination
   intensity and outcome selection to respond differently to rating gap.
   For favorite win indicator I and p=P(I=1),
   E[T|I=1]-E[T|I=0]=Cov(T,I)/(p(1-p)).
   Test a rating-dependent duration/outcome coupling, controlling color.
3. Compare shifted gamma/phase-type models, moving boundaries, jump diffusion
   and state-dependent models. Use engine-evaluated trajectories, material,
   clocks and opening features to distinguish mechanisms.
4. Treat timeouts and draws as competing events, not automatically
   noninformative censoring. Validate on other months/time controls.
5. Check calibration, held-out log likelihood, tail residuals and
   player-cluster uncertainty; do not infer a physical phase or universality
   class from a fitted time shift or constant skewness alone.

### Reproducibility caveats
Tournament filtering is initially any Event containing 'tournament',
'arena' or 'swiss' (case insensitive); bot titles BOT; normal and time
forfeit endings retained. Audit observed tags and counts before claiming
exact equivalence. Equal-strength means strict |gap|<50, gap range strict
|gap|<400; half-open bins. Source manuscript does not specify every
implementation detail. First-pass parser and analysis require tests,
full dataset execution and comparison. Source bibliographic details and
permission to redistribute the manuscript are not established, so the
PDF is not included; cite the source explicitly in any public paper.

## Replication execution and second-stage fits

Run 49635777709: synthetic parser and independent parser comparison passed; full archive processing in progress at last inspection. No real-data counts yet. See https://github.com/IARNOUS/Chess-Research-/actions/runs/49635777709.

Added src/fit_replication.py, tests/test_fit.py and the artifact-driven statistical fit workflow. Derived exact variance, implemented joint mean/variance fitting, shared outcome edge estimation, 1000 multinomial bin replicates, 200 refits, spectral shape predictions and color-adjusted upset tests. See docs/FIT_METHODS.md. These implementations still require successful execution and numerical comparison. The second workflow is configured to run after a successful source run without downloading the raw archive again.

## Moving-boundary restriction and outcome coupling

The second-stage synthetic fit tests passed (run 49637375983; actual data fit was not triggered by that push). Full data run remains in progress at last inspection; live logs were unavailable. Derived an exact exit-side/time likelihood ratio for symmetric deterministic moving boundaries with constant drift and noise: log(f_+/f_-)=2v a(t)/sigma^2. A decreasing boundary necessarily gives longer-or-equal upset times within a fixed nonzero drift stratum; thus it cannot by itself explain the reported low-rating reversal if confirmed under comparable assumptions. See docs/MOVING_BOUNDARY.md for proof, assumptions, literature caveats and testable predictions. Added outcome_coupling.py and workflow for gap-by-duration interactions and held-out gap-bin log loss. No empirical estimates yet.

## Random-stage termination model

The coupling synthetic tests passed (49637912782). Full archive run still active at last inspection. For a fixed number of independent exponential stages, Cauchy-Schwarz implies excess kurtosis >= 1.5 skewness² regardless of rates or deterministic shifts. The source reports 115/137 bins below this curve; replication and uncertainty checks are pending. Randomizing the count can violate the bound. Example six mandatory unit-rate stages plus a seventh with probability 0.17 gives skew 0.81089 and excess kurtosis 0.98299 (theoretical illustration, not fitted data). Developed a two-pathway Erlang mixture with gap-independent pathway probabilities and pathway-specific logistic outcome marks. The longer pathway posterior is monotone in duration, and changing the pathway-specific rating sensitivity across ratings can reverse upset-duration ordering. Added held-out gap-bin duration and conditional outcome likelihood comparisons, synthetic tests and an artifact-driven workflow. See docs/STAGE_MODELS.md. Full fixed-boundary marginal likelihood and independent-month tests remain outstanding; no empirical success or priority claim.

## Literature and novelty audit

See docs/LITERATURE_NOVELTY.md for references and revised claims. Fudenberg et al. (2020) already establish the moving-boundary log-odds relation; Lindqvist (2022/2023) covers competing-risk phase-type models; Ratcliff and Rouder (1998) establish heterogeneous diffusion explanations of fast and slow errors. Our derivations are independent checks/applications, not priority claims. Chess-specific recent precedents include Chacoma & Billoni (2025), Barthelemy (2025), Samara (2026) and Zhou et al. (2026). Proposed next theoretical test: shared-boundary cross-gap geometric-mean density identity, with continuous-time binning and selection caveats. Prioritize empirical validation across termination types, months, time controls and move-level states.

## Agreed scope and stopping criterion

At most one billion distinct raw games, or fewer if we obtain a meaningful, independently validated structural result. November is replication/discovery; future datasets are used for locked quantitative predictions, not merely pooled fitting. Reserve untouched confirmatory datasets after model revisions; use retrospective transfer language for earlier months. See docs/MULTI_MONTH_DESIGN.md for proposed operational criteria, provenance and safeguards against repeated-testing bias. November archive job still active at inspection; no additional archive jobs launched yet.

## Durable checkpoint pipeline

Added checkpointed extraction in commit 83b20279828e42387627e7ee1e00a6ba24f89913. Every two million complete games, independently audited aggregate files and checksums are pushed to a dedicated monthly branch. Restart verifies the previously committed prefix and skips its C++ parsing; it still must stream and decompress the preceding bytes, since arbitrary Zstandard range resume is not safe. No raw game data in checkpoints. Final part and completion marker are gated on successful full stream and optional trusted digest. Synthetic git push/restore, changed-prefix and checksum rejection, and exact aggregate comparison are queued in run 49673106704. Original November job remains active and cannot be retrofitted; no duplicate archive run launched. See docs/CHECKPOINTS.md. Full-scale checkpoint throughput and remote permissions are unverified.

## Extended extractor v2

Checkpoint v1 synthetic recovery tests passed (49673106704). Original replication still active at inspection. Added independent v2 extractor in 64a2dca69d33bb916209c6bb29e27923a4c3efdb. Six selected controls, |gap|<1000 in extended histogram, separate checkmate, normal decisive nonmate, board draws and clock endings. Nonmate does not prove resignation. Original 180+0 outputs retained unchanged by design; tests pending. Independent legal-board audit, immutable v2 checkpoint branches and count reconciliation. No extra archive extraction initiated. See docs/EXTENDED_EXTRACTION.md.

## Original archive timeout and next extraction decision

Run 49635777709 cancelled at 01:48:40 UTC on Dec 16 (20:48 ET Dec 15), after its 340-minute job limit. Completed logs confirm 85,000,000 games reached at 01:41:10 UTC, at least 89.3% of the reported 95,146,393 games. No 90M marker. Uploaded artifact was 651 bytes, four files, no completed aggregate histograms indicated; downstream real-data jobs skipped due to cancellation. No independent empirical results recovered. Extended v2 synthetic tests passed (49685602526); full extraction was skipped, as designed. Before another expensive extraction, prioritize durable compressed-byte storage/resume or independently verified Zstandard frame indexing, since replaying an entire prefix may consume a subsequent GitHub job's runtime. V2 checkpoint recovery preserves aggregate progress but not network bandwidth. No replacement full extraction launched at this check.

## Two-layer persistence

Implemented staged 512 MiB compressed byte-range downloads in bb5f1e1a2d059d41133004e9f85ef02cde8d2dc8. Separate origin downloads from parsing; retain each verified range as a temporary artifact or persistent local file; reuse unexpired chunks across workflow runs. Strict HTTP range validation, archive validator, byte counts, per-chunk SHA-256, sequential Zstandard reconstruction, and existing v2 aggregate checkpoints. Bounded download concurrency 2. Synthetic tests queued; source range support and artifact storage capacity not yet tested. No full archive dispatched because a 30.9 GB staged archive requires significant temporary storage and account limits are unknown. See docs/STAGED_ARCHIVE.md. Local persistent spool avoids hosted job timeout and artifact storage dependency.

## Live preflight and termination composition

Live preflight 49700300901 passed: verified archive length 30,885,485,643 bytes, strong ETag, 58 x 512 MiB chunks (last shorter). Downloaded and verified 8,388,608 bytes in 2.99 s; restored artifact on second runner and decoded PGN prefix. This validates only a small range and cross-runner artifact handoff, not full archive storage or throughput. Added matched signed-gap decomposition in 374a881767a316ed2d7794a1dbaf54282620b411: exact symmetric within-cause and composition terms, explicit support coverage, synthetic sign reversal and sparse-cell tests. See docs/TERMINATION_DECOMPOSITION.md. No empirical estimates yet. Full staged download not launched; account-specific storage quota/possible charges and actual full-scale behavior remain unverified. Use persistent local spool if appropriate.

## November full empirical extraction succeeded

Staged run 49701536198 completed successfully at 05:52:30 UTC on Dec 16 (00:52 ET). All 58 compressed chunks and 48 permanent aggregate checkpoints completed. Merged 95,146,393 raw games, exactly matching reported archive count. Equal-strength weighted moments from real analysis: skew 0.8236300999293695, excess kurtosis 0.9837285994517151, L-skew 0.13985523700160918, L-kurtosis 0.1496864307532158, CV 0.44975012931058217. All match reported rounded values. Source SHA-256 computed 6e38c29d29932374257debcf3cf8aab1c19d4aa4f5cccb798a370b9771530774; no independent expected checksum supplied. Aggregate artifact 16966519335 (19,210,177 bytes), complete.json exists on checkpoint-v2-2026-11. Full dataset extraction and basic descriptive replication succeeded; detailed model fits, outcome coupling, stage model and termination decomposition still require dispatch against staged run ID 49701536198. No claims of novel empirical results yet.

## November empirical discovery and October prediction lock

Run 49736277443: coupling, stage, termination and candidate transfer all successful. All filter counts match except gap_lt_400 (10,661,834 vs 10,661,862, difference -28; zero missing ratings; cause unresolved). Final populated bins 10,357,554 exact. Coupling eta switches +0.057059 at band 1000 to -0.050597 at 2400; held-out conditional NLL 0.6863098986 independent, 0.6860696565 interaction. Stage joint NLL 4.6747833729 vs gamma interaction 4.6850379684; stage winner score slightly worse than logistic interaction. Termination reversal remains within checkmate and nonmate in 180+0; composition not primary on matched support. November frozen models SHA b8117e4d90c157cff043377907686fe9bc03d33eb9fc360394c86609bc6360ae; training games 10,544,360, 10 bands; empirical interaction is a stronger in-sample baseline, not yet held out. Archive results branch results-november-49736277443 verified at f76eb02b1e22966dce8d30d8480237db5416b12c. Fixed-boundary fit failed with optimizer ABNORMAL, scaled analytic gradient repair committed and retry 49736504080 active. October structural predictions and thresholds locked before data inspection in docs/OCTOBER_PREDICTIONS.md. Frozen evaluation workflow implemented. No October archive launched, no final confirmatory or causal claim. Dependence corrections and common-support diffusion baseline outstanding.

### Diffusion fit repair succeeded

Retry 49736504080 completed successfully. Analytic-gradient normalized likelihood and scaled color-edge parameter resolved the original optimizer error. White edge 22.2615973 Elo (nominal bootstrap SE 0.166442, different uncertainty from source); 137 qualifying bins; 105 nominal KS rejections; reduced chi-square 3.1571183. Win-implied drift 1.650529–2.860383 per 1000 rating points, length-implied drift approximately 0–1.269162 per 1000. Effective-favorite duration differences -0.630507 and -0.632435 full moves in 800–1000 and 1000–1200, +0.788380 in 2400–2600. Point estimates reproduce reported pattern; uncertainty not identical, no repeated-player correction. Completed fit artifact november-diffusion-fit-49736504080. October predictions remain unchanged; no target archive inspected or started. Structural transfer diagnostic implementation not yet exercised against a held-out archive. Next: October staged extraction and frozen evaluation, then consider September final test only after assessing development transfer.

## Part B: November-only mathematical development

October transfer deferred explicitly; previous October predictions remain preliminary and must not be treated as final. No additional archive launched. Derived geometric-mean cancellation in moving-boundary diffusion, monotone likelihood-ratio ordering for nonincreasing boundary, and exact gap-invariance obstruction (docs/PART_B_JOINT.md). Derived sharp zero-drift random-scale mixture skew infimum 1.85416913 under common opening shift, uniform finite-drift lower bound 0.99846096 for latent |Pe|<=0.21 (uniform latent bound not implied by marginal fit), and exact latent-regime covariance reversal formula D=-Cov(mu,p)/[pbar(1-pbar)], small-gap crossover Cov(mu(0),b)=0 (docs/MIXTURE_OBSTRUCTIONS.md). No novelty claim. First joint diagnostic run 49739039296 failed optimizer convergence; reference-bin reparameterization and increased iterations fixed it. Retry 49739245394 successful, synthetic joint and mixture tests passed, artifact 16971557594. For 180+0 pooled board, held-out joint NLL linear relaxed tilt 3.068373, nonlinear 3.068367, separate 3.068372, differences negligible; not a decisive rejection of moving-boundary family. Across 6 time controls, 18-to-48-move gap-logit slope difference changes sign; exploratory main high-rating crossing interpolated from 200-rating band centers: 60+0 2428 (low-band anomaly), 180+0 1814, 180+2 1609, 300+0 1699, 600+0 1653, 600+5 multiple crossings 1211 and 1577. Within 180+0 checkmate 1762, nonmate 1882. No precise or causal cross-control claim: ratings differ across speed pools, sparse tails, bins and selected outcomes matter. Next Part B: characterize standardized shape and near-zero gap response, compare latent models with random opening/sequential stages and assess crossover with clock selection and common support. Do not launch October yet.

## Part B continuation: marked pathways, rank, and clock selection

No new archive. Marked two-route Erlang model (fe8365929a1ee19157305190f06b5229ac86dabc), run 49739830828 passed. On same 10,541,556 held-out gap games, joint NLL gamma interaction 4.685030, shared-rate routes 4.674778, distinct-rate routes 4.674672, empirical-hinge 4.670758. Distinct-rate outcome score 0.686159 worse than gamma interaction 0.686068 and empirical hinge 0.685971. Long-route weights near 0.996 at high rating; cov(mu,beta) positive in all but one of 20 distinct-rate fits. Under unequal color intercept covariance is only a diagnostic, not exact observed reversal condition. Ordered Erlang restriction not an adequate unified explanation; cannot rule out all latent paths. Mathematical monotone likelihood ratio and centered probability rank <=m-1 identities documented. Rank run 49740010943 passed; rank-one weighted ALS improves over per-gap baseline in five controls except 600+5; rank-two unstable, many clipped held-out probabilities, cannot use its poor score as evidence for rank sufficiency. Need bounded regularized low-rank estimation. Clock selection run 49740138431 passed; exact matched log-odds decomposition. For 180+0 at band 800, board contrast .160170=all decisive .025724+selection .134446; at 1600 .013555=-.040223+.053778; at 2200 -.113068=-.100653-.012415. For bullet 1000 .200947=-.037944+.238891; board-only apparent positive regime can be produced or amplified by selection, especially short clocks. In 180+0 high bands reversal remains when clock wins included; 180+2 analogous. All-decisive not uncensored counterfactual; draws excluded. Exact data and test definitions in docs/PART_B_CLOCK_SELECTION.md. Next priority: joint competing termination mechanism, state-dependent skill sensitivity (nonmonotone time dependence), robust rank fit, discrete diffusion baseline and common time/rating support. Avoid adding new raw months until mechanistic model and quantitative predictions ready. No literature priority established.

## Part B continuation: competing risks and shared dynamics

November only, no additional archive. Run 49741041487 successful; 67,835,941 decisive games and 70,508,477 selected normal/time games including draws in gap-fold joint scores. Mark NLL gap/rating folds: constant .686912/.686955; shared single relaxation .686883/.686931; cause-specific single .686879/.686920; two-mode .686810/.686853; flexible .686805/.686851. Two-mode tau grid chose 20 and 60 moves in all four outer fits; ratio 3 imposed, not physical identification. Cause/time baseline is empirical pooled and identical across candidates; these scores do not validate a parametric hazard mechanism. 57 zero-move records excluded. Derived two-mode second-order ODE, stationary point restriction (at most one), interval-dependent crossover formula in docs/PART_B_RELAXATION.md. Run 49741183741 successful; exact finite-gap probability-response decomposition into within-cause, duration composition and gap composition. In 180+0 rating 1000–1200, total .031666, within .033309, duration mix -.001686, gap mix .000043; 1600–1800 total -.022767, within -.004382, duration mix -.017997, gap mix -.000388; 2200–2400 total -.042711, within -.004299, duration mix -.039011, gap mix .000600. This is distinct from board-only logit reversal and upset-duration decomposition; cannot infer causal mechanisms. 3+0 coverage .947–.993 in these three bands. Highest 2400–2600 coverage .483, unsuitable for firm interpretation. 3+2 band 2200–2400 total -.053112 mostly within -.053590 but coverage .645. Need stronger common-support tests, robust uncertainty and parametric duration/cause hazards. Next B: test independent time-constant grid and interval-dependent crossover, assess shape and competing hazards, compare exact discrete fixed-boundary baseline. No final prediction lock or external test, no novelty claim.

## Part B final consolidation and October lock

No new archive. Unified competing discrete hazards and mark model run 49742075811 succeeded (70,508,477 selected games, 67,835,941 decisive). Mark NLL gap/rating: constant .686912/.686955, single .686873/.686917, two .686808/.686851, flexible .686805/.686851. Two-mode 46 vs flexible 72 coefficients; all 4 outer fits and frozen fit selected 20,40 moves on independently varied finite grid; not physical identification. Held-rating interval weighted MAE/sign: constant .077335/.235423 (zero predictions), single .068847/.675606, two .052893/.753692, flexible .051583/.753145, 455 cells. Fitted hazard+two joint gap/rating 4.119016/4.119356 vs empirical+two 4.109688/4.133029: loses gap comparison, wins rating interpolation comparison. Prior discrete diffusion test initially failed removed np.trapz, fixed and retry 49742358129 passed. Same 10,593,285 3+0 board cases, joint NLL hazard+two 3.068870, coherent diffusion 3.205958 at eps=.01, decoupled 3.206451; candidate trains on clock/draw labels too, comparison not causal, coarse common support, no unrestricted moving-boundary rejection. Permanent frozen commit 461bf82ff8bd2fcc0cff8dde7f9c80bef83a8f6d; SHA256 78fcb0d070a730161ff6eb96f58ba3bd0db12b67bcfc1e2c541473d84d82ad9f. 870 fixed supported cells, 455 numeric interval forecasts, immutable code commit 59d26f6c1e813b9a4aa793bae369436d36470b8d. Primary October transfer lock docs/PART_C_LOCK.md and predictions/part_c_intervals.csv; secondary directional forecast corrected to two fully supported bands 2000–2200 and 2200–2400 BEFORE any target access; predicted early/late changes +.059004/-.031315. Original October preliminary protocol superseded for primary model. Part C evaluation workflow manually dispatched only after successful October extraction. Archive-block sensitivity first failed due empty high-band block cells; repair and grouped sensitivity retry 49742865187 active. Final frozen evaluator smoke test on November schema (not validation) run 49742922825 active at this checkpoint. Prior-art targeted checks documented in docs/PART_B_FINAL_METHODS.md; no exhaustive novelty proof. Remaining limitations: no player clusters, no identified microscopic chess dynamics, no external diffusion score from locked evaluator, fixed time-bin/gap approximations, rating pool differences, reference checksum not supplied, 28-game replication filter discrepancy. Part B discovery/model-selection phase is ready to close after smoke verification; external testing, possible revision and confirmatory dataset remain Part C. No October or September inspected or launched.

### Part B closure checks passed
Archive-block retry 49742865187 succeeded. Board-only pooled slope change and sign agreement across 12 four-checkpoint groups: 800–1000 +.145076 (10/12), 1000–1200 +.154524 (11/12), 2200–2400 -.116063 (12/12), 2400–2600 -.101819 (10/12). Cause-specific consistency weaker; groups not independent players. Frozen evaluator smoke run 49742922825 passed with exact source schema and prediction lock, coverage .991632, all 455 intervals matched, training MAE .052017 and sign .769865. These are training smoke results, not external validation. Secondary predicted means +.059004 and -.031315, November observed +.016833 and -.043062. Part B discovery closed; Part C October retrospective development transfer is next. Model and gate are locked, no unseen archive inspected. User must dispatch staged October extraction, then Part C locked external evaluation with its successful run ID. No novel physical-law or publication-ready claim; dependence, prior-art priority and microscopic interpretation remain unresolved.
