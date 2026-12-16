# Part D technical review, round 2

Reviewed the original November-frozen model code, pooled model and graph/tilt code, locked evaluator, extended parser, archived A and September predictions/scores. All locked numerical validation decisions remain unchanged.

Corrections and additions:
- Specify Glicko-2 rating proxy, exact gap/mean-rating bins, training support and overflow representative.
- Distinguish terminal-conditional mark score from pregame prediction and joint terminal probability.
- State exact basis, standardized penalties, graph nodes, normalized terminal law, fitting and selection rules. Expose raw parameter count: A 46 mark + 375 terminal; B 76 backbone + 9000 local mark + 22500 terminal. These are stored entries, not effective degrees of freedom.
- Supply derivations and assumptions of the restricted diffusion, sharp mixture-skewness, product-decomposition and two-mode results. Exact invariance argument included as a restricted theorem; no general rejection of diffusion or proof of causal mechanism.
- Distinguish weighted mean of equal-strength within-rating skew estimates from pooled distribution skewness.
- Add equal-cell and median interval diagnostics and paired-cell comparisons from unchanged September outputs. Weighted and unweighted results agree on direction of aggregate B improvement over A-refit; empirical baselines remain better at absolute error.
- Independently confirmed bibliographic metadata for Ribeiro et al. (2013), Fudenberg et al. (2020), Tuck et al. (2021), Acher & Esnault (2016), Heyard et al. (2020), Gneiting & Raftery (2007), Aronow et al. (2015), and Lichess FAQ via publisher/index pages. Tutz/Schmid retained from existing registry. No complete priority proof.
- The first-draft citation of the supplied predecessor is still unresolved: searches for distinctive terms did not identify a stable publication. Do not invent title or authors. The file begins with its introduction rather than title metadata.

Remaining limitations: no player-cluster inference, retrospective single-platform validation, strong empirical baselines, October directional secondary failure, unknown latent diffusion heterogeneity, unresolved predecessor attribution, author review and figure integration. No new archive download, model fitting, or code/gate change. The new supplementary theorem derivations are internal mathematical checks, not a formal peer review.
