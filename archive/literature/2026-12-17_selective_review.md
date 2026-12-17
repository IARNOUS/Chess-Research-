# Selective literature review — December 17, 2026

Companion to [publication plan v2](../../docs/PUBLICATION_PLAN_V2.md) and [December 16 review](2026-12-16_review.md). This archives the targeted review delivered in conversation, not a new systematic search or independent verification pass. Bibliographic leads are explicitly distinguished from previously inspected sources. All earlier references remain preserved.

## Scientific focus

Which collective statistical structures in human competition remain reproducible across observation periods and participant populations, and which are preserved or altered by aggregation over termination categories? The roadmap reports 280,158,483 raw games, 207,976,078 common-support modeled games and a September player analysis of 9,372,665 eligible games involving 1,120,105 players. These are not independent observations. January is a locked historical holdout, not a random sample or genuine calendar-forward prediction.

## Closest chess literature

Chacoma and Billoni (2025) is a central conceptual comparator: engine-derived move decisiveness and decision-tree statistics connect individual decisions to aggregate chess patterns. Our proposed distinction is conditional termination composition and robustness under participant perturbations and temporal transfer, not the first study of chess complexity. Chowdhary, Iacopini and Battiston (2023) analyzed over 120 million games and nearly one million players, documenting behavioral heterogeneity, streaks and openings. Scale alone is not novelty. Ribeiro et al. (2013) studied historical advantage dynamics and population learning; several months of stability do not establish stationarity. Blasius and Tönjes (2009) established opening popularity scaling, useful background but not an analogous termination law.

Public descriptive analyses (ChessVox, DataDriftCharts, Chessiverse; see registry) overlap directly with ending categories, ratings, controls and duration. The prior review reported approximately 1.03M September games, 92.97M November games and 78,603 human–bot games respectively; these counts need page-snapshot verification before manuscript use. They are not peer-reviewed, and shared Lichess archives do not provide independent replication. Avoid calling all decisive nonmate normal endings verified resignations.

## Aggregation and rate decomposition

Kitagawa (1955) is essential prior mathematics. For a fixed conditioning cell, let q = sum_c pi_c p_c, where pi is termination composition and p is conditional winner probability. Between two windows, the exact symmetric decomposition is

    delta q = sum_c mean(p_c) delta pi_c + sum_c mean(pi_c) delta p_c.

The two terms describe composition change and within-category probability change. This identity is established, not a new theorem. The scientific question is whether the components transfer differently across populations and periods.

For two months, the elementary bound is

    |q-q'| <= osc(p) TV(pi,pi') + sum_c pi'_c |p_c-p'_c|,

where osc(p)=max(p)-min(p)<=1. Stable composition constrains one source of aggregate variation, not all sources. The reported coarse-contrast MAE improvement versus zero change and fine conditional log-loss improvement versus composition-only are different comparisons, losses and estimands; they do not establish macro superiority or a direct head-to-head win by the simpler model on the coarse metric.

## Phase K1: baseline hierarchy

Gneiting and Raftery (2007) motivates proper scoring. Candidate nested baselines: P(C), P(C|T), P(C|T,U), P(C|T,U,R), P(C|T,U,R,G), with U control, R rating and G gap. Use the same training periods, smoothing policy, support and held-month observations; categorical log loss = negative mean log predicted category probability. Report TV, coarse contrast MAE and winner NLL separately. These are proposed exploratory refinements, not new locked gates. Shmueli (2010) distinguishes prediction from explanation.

## Phase K2: dyadic uncertainty and TV

Aronow, Samii and Assenova (2015) motivates dyadic sandwich covariance. For vector estimating contributions psi_e from games e=(i,j), a schematic covariance meat is sum_i S_i S_i^T minus sum_{i<j} S_ij S_ij^T, where S_i sums incident games and S_ij sums repeated unordered encounters. Derive influence contributions for normalized category shares and fixed weights; account for cross-group and cross-period shared players. This expression alone does not guarantee valid inference: dependence beyond shared endpoints, high-degree players, finite-sample behavior and normalization need assessment.

Fang and Santos (2019) is relevant to nondifferentiable TV. For delta=pi-pi', TV=0.5 sum |delta_c|. Its directional derivative in direction h is 0.5 times the sum of sign(delta_c) h_c over nonzero components plus |h_c| over zero components. Ordinary smooth delta-method and bootstrap approximations can fail at ties. Jensen gives E[TV(hat delta)] >= TV(E[hat delta]); comparison with population TV requires unbiased component estimates, which ratio estimators need not exactly satisfy. Jiao, Han and Weissman (2018) is relevant to L1 estimation bias, but IID minimax theory cannot be applied mechanically to repeated-player games.

Early–late TV near 0.366 and cross-month TV near 0.007–0.010 occupy different regimes. Assess sampling bias and dependence before interpreting tiny distances. Prefer fixed signed contrasts, simultaneous component-share intervals or justified nonsmooth inference; synthetic coverage checks and participant-subset repeatability are useful. If defensible intervals cannot be obtained, retain descriptive TV. Existing dyadic uncertainty concerns outcome contrasts, not composition TV.

## Phase K3: relative versus absolute termination rates

Competing-risk literature (Andersen et al. 2012 and earlier registry) distinguishes terminal composition from hazards. At exact duration t and identical conditioning/support, h_c(t)=P(T=t,C=c|T>=t), h=sum h_c, S(t)=product_{s<t}(1-h(s)), and P(C=c|T=t)=h_c(t)/h(t) when h(t)>0. A shared multiplier h_c^m(t)=a_m(t)b_c(t) leaves composition unchanged while total hazard may vary, provided hazards remain valid. For duration windows, use consistent risk sets and survival-weighted aggregation; decisive-only selection describes that selected cohort, not all games.

Optional bounded exploratory comparison using archived histograms: compare relative composition and absolute total hazard on common support. Both stable implies broader descriptive reproducibility; only composition stable implies relative structure more robust; only total hazard stable permits compensating categories; neither stable narrows the claim. This is not evidence of latent causal clocks. Do not add to January gates or launch another acquisition solely for this test.

## Emergence and coarse-graining

Anderson (1972), Hoel et al. (2013), Barzel and Barabási (2013), and Bareinboim and Pearl (2016) offer conceptual context, not direct evidence of causal emergence, network universality or transportability. Define robustness operationally under specified participant and period perturbations. Different losses for coarse and fine observables do not demonstrate information-theoretic causal emergence.

## Manuscript priorities

1. Temporal reproducibility: compare within-duration cross-month differences with early–late differences, fixed support and weights.
2. Participant robustness: removal, inverse incidence and disjoint-player subsets; distinguish descriptive sensitivity from independent external replication.
3. Observable-dependent predictive fidelity: retain exact comparisons, small absolute gains and empirical baselines that win.
4. Supporting material: restricted first-passage failures, A/B development and negative results; no general rejection of diffusion.
5. Attribution: identify the supplied predecessor manuscript before submission; do not invent bibliographic details.

Suggested title: Robustness of Collective Statistical Observables in Human Competition: Evidence from Chess. Other candidates: Robust Collective Statistical Structure in Competitive Human Behavior; Population Robustness and Temporal Reproducibility of Termination Dynamics in Chess; Stable Collective Structure amid Heterogeneous Competitive Behavior; Temporal Stability and Participant Robustness of Competitive Termination Processes.

Novelty is promising at the intersection of participant robustness, temporal reproducibility and transfer of aggregate versus conditional observables. It is not established priority. January and Phase K must be reported even if they weaken the claim. No changes to models, locks, roadmap or scientific code are made by this archive.

See [selective references](2026-12-17_selective_references.tsv) and [claim-to-citation matrix](2026-12-17_claim_matrix.md).
