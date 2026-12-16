# Literature and novelty audit — 2026-12-15

Scope: targeted web literature search on chess game length, conditional outcomes, advantage diffusion, chess error dynamics, first passage with time-varying bounds, and competing-risk phase-type models. This is not a systematic database review or an exhaustive priority clearance. Some sources were inspected through abstracts and indexed passages only. The supplied manuscript is our immediate predecessor: its reported empirical findings must be attributed, not represented as ours. Bibliographic identity/permission remains to be established.

## Closest chess literature

- Blasius & Tönjes (2009), Zipf's law in the popularity distribution of chess openings, PRL 103 218701. https://doi.org/10.1103/PhysRevLett.103.218701 — opening-tree universality; not termination-time universality.
- Sigman et al. (2010), Response Time Distributions in Rapid Chess: A Large-Scale Decision Making Experiment. https://pmc.ncbi.nlm.nih.gov/articles/PMC2965049/ — nonstationary move-level decision time and correlations, stage and skill differences; distinguish response time from total game length.
- Ribeiro et al. (2013), Move-by-Move Dynamics of the Advantage in Chess Matches Reveals Population-Level Learning of the Game. https://doi.org/10.1371/journal.pone.0054165 — non-Gaussian advantage fluctuations, anomalous diffusion, long-range anticorrelations, advantage distribution collapse, opening crossover, length tails and late decisive fluctuations. Do not claim novelty for these phenomena.
- Acher & Esnault (2016), Large-scale Analysis of Chess Games with Chess Engines: A Preliminary Report. https://arxiv.org/abs/1607.04186 — ~4.78M games, game length versus Elo gap, engine evaluation infrastructure.
- Anderson, Kleinberg & Mullainathan (2016), Assessing Human Error Against a Benchmark of Perfection. https://www.kdd.org/kdd2016/subtopic/view/assessing-human-error-against-a-benchmark-of-perfection — skill, clock, decision difficulty and errors; position difficulty is a major predictor.
- McIlroy-Young et al. (2020), Aligning Superhuman AI with Human Behavior: Chess as a Model System. https://arxiv.org/abs/2006.01855 — skill-conditioned human-like move and error prediction (Maia).
- Chowdhary, Iacopini & Battiston (2023), Quantifying human performance in chess. https://doi.org/10.1038/s41598-023-27735-9 — 123M Lichess games, opening specialization, repeated players and career/streak dynamics. Dataset size alone is not novel.
- Barthelemy (2025), Fragility of chess positions: Measure, universality, and tipping points. https://doi.org/10.1103/PhysRevE.111.014314 — network-based fragility, universal average profiles and decisive turning points. Test fragility as a predictor of termination, not claim first critical-point analysis.
- Chacoma & Billoni (2025), Emergent complexity in the decision-making process of chess players. https://doi.org/10.1038/s41598-025-06335-9 — engine-based decisiveness, skill-dependent decisions, tipping points, microscopic tree-walk model for macroscopic patterns. Closest recent complex-systems mechanistic precedent.
- Samara (online Dec 19 2025; Electronics 2026 15(1) 1), Machine Learning Approaches for Classifying Chess Game Outcomes: A Comparative Analysis of Player Ratings and Game Dynamics. https://doi.org/10.3390/electronics15010001 — rating gap and completed game duration as outcome predictors, nonlinear classifiers. Our duration-by-gap regression is not a new outcome-prediction concept; target interpretable constraints and joint distributions rather than post-game classifier accuracy. Audit possible terminal-parity leakage independently.
- Zhou, Fu & Yang (2026), Accelerating Skill Assessment in Chess: A Drift-Diffusion-Enhanced Elo Rating System. https://arxiv.org/abs/2606.26267 ; conference DOI https://doi.org/10.1109/COG67430.2026.11778875 — DDM-inspired move-level skill updates, not our absorption-time problem. Do not claim first DDM application in chess.
- Cerioli, Lee & Servedio (2026), Artificial intelligence sustains higher strategic tension than humans in chess. https://doi.org/10.1103/63cv-52fj — human/AI tension trajectories, skill and time-control dependence. Useful for direct microscopic validation.
- Errors in chess impair subsequent performance of novices but not experts across one million games (2026). https://doi.org/10.1038/s41598-026-82917-5 — post-error behavior differs by skill; candidate evidence for nonstationary errors.
- Descriptive non-peer-reviewed prior work: https://datadriftcharts.com/chess/stats/ (November 2026 lengths/end modes/rating); https://trueelo.app/stats/resignation-timing (large-scale resignation durations). These also motivate separating termination types.

## Established mathematical literature (critical corrections)

- Ratcliff & Rouder (1998), Modeling Response Times for Two-Choice Decisions. https://doi.org/10.1111/1467-9280.00067 — across-trial parameter variability can produce both fast and slow errors. Include random starting point and drift as rival mechanisms, rather than asserting that reversal proves latent pathways or jumps.
- Ratcliff & McKoon (2008), The Diffusion Decision Model: Theory and Data for Two-Choice Decision Tasks. https://pmc.ncbi.nlm.nih.gov/articles/PMC2474742/ — classical DDM framework, conditional correct/error distributions.
- Time-varying boundaries for diffusion models of decision making and response time (2014). https://pmc.ncbi.nlm.nih.gov/articles/PMC4260487/ — moving bounds, inverse inference and model equivalence.
- Fudenberg, Strack & Strzalecki (2018), Speed, Accuracy, and the Optimal Timing of Choices. https://doi.org/10.1257/aer.20150742 — joint time/choice dynamics and accuracy timing.
- Fudenberg, Newey, Strack & Strzalecki (2020), Testing the drift-diffusion model. https://doi.org/10.1073/pnas.2011446117 ; https://arxiv.org/abs/1908.05824 — general symmetric time-varying boundary identification and characterization. Our log conditional exit odds = 2v a(t)/sigma² identity is established prior theory, NOT novel. Apply their test and cite directly.
- Lindqvist (online 2022; issue 2023), Phase-type models for competing risks, with emphasis on identifiability issues. https://doi.org/10.1007/s10985-022-09547-7 — multiple absorbing states and nonunique latent representations. Our marked Erlang mixture is a special phase-type model, not a new family. Fixed-stage moment inequality is elementary Cauchy-Schwarz, not a new probability theorem.

## Proposed stronger cross-gap diagnostic (derived; novelty not cleared)

At fixed mean rating assume X_t=v(g)t+sigma W_t, X_0=0, shared deterministic symmetric bounds +/-a(t), identical sigma and opening shift, v(g)=c g, with effective signed rating gap g. Let f_g^± be joint exit densities and f_0 total zero-drift density. Girsanov gives:
f_g^±(t)=f_0(t)/2 exp(±c g a(t)/sigma² - c² g² t/(2 sigma²)).
Consequently log odds ell_g(t)=2 c g a(t)/sigma² (rank-one matrix over gap and time); and
log(2 sqrt(f_g^+(t) f_g^-(t))/f_0(t)) = -c² g² t/(2 sigma²).
Equivalently, with f_g=f_g^++f_g^- and q_g=f_g^+/f_g,
log(f_g/f_0)+log(2 sqrt(q_g(1-q_g))) = -c² g² t/(2 sigma²).
This necessary cross-gap constraint cancels arbitrary deterministic boundary geometry. It is an algebraic consequence of known theory; possible novelty lies in a rigorous multiple-gap chess test, not the change-of-measure identity. Need check prior multi-condition DDM tests, handle time binning via integrated density likelihood (identity is continuous pointwise), color/asymmetric starts, uncertain ratings, selection due to clocks/draws, and opening shift. With total marginal invariant in an open interval of g around zero and c nonzero, cosh(cga/sigma²)exp(-c²g²t/(2sigma²))=1. The second-order coefficient forces a²=sigma² t, whereas the fourth-order coefficient in log cosh is nonzero at positive t,a. Thus exact invariance across a continuum of gaps is incompatible with this model; approximate invariance requires quantitative testing, not categorical rejection.

## Strongest empirical direction

1. Exact independent replication, then held-out months and time controls. Full standardized distribution distances, not just constant moments. Account for uncertainty and repeated players; compare with flexible empirical baselines.
2. Test cross-gap joint density restrictions; compare heterogeneous fixed-boundary DDM, moving-boundary DDM, phase-type, and competing hazards on the SAME observation units and held-out splits. Current workflow does not yet include full diffusion marginal likelihood.
3. Separate checkmate, resignation, time-forfeit, draw. Board-ending winner need not be last mover in a resignation: ceil(plies/2) alone does not guarantee elimination of parity/turn-taking effects. Audit with final SAN/board, distinguish incomplete full moves, condition on termination cause. Analyze all endpoints and avoid treating timeouts as independent censoring.
4. Use engine-evaluated trajectories, material, fragility, time budgets and error recovery to identify whether the observed reversal is within termination types or caused by changing composition. Use at-risk denominators (not only surviving or winning games); selection of user-analyzed games must be checked with randomly engine-analyzed controls.
5. A candidate new contribution is a validated chess-specific theory of joint termination and outcome across skill, mismatch and clock conditions, including microscopic discrimination among competing explanations. No exact equivalent located in targeted search; this does not establish priority.

## Publication decision
The current elementary derivations and flexible distribution fits alone are insufficient for a strong theoretical physics paper. A well-controlled replicated reversal, cross-gap falsification with uncertainty, and independent microscopic validation would materially strengthen the case. Credit the supplied manuscript for its initial empirical observations and baseline; collaborative revision requires the author's agreement. No empirical validation or definitive novelty claim yet.

## Follow-up

The [December 16 literature review](../archive/literature/2026-12-16_review.md) updates this historical snapshot after October validation and final Model B development, including current chess papers and the closest statistical precedents. Original audit text above is preserved.
