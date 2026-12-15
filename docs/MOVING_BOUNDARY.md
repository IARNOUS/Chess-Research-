# Analytical restriction on symmetric moving-boundary models

This note develops an independent deduction to guide model selection, not a novelty claim. Related time-varying diffusion literature includes https://doi.org/10.3389/fpsyg.2014.01364 and https://pmc.ncbi.nlm.nih.gov/articles/PMC5473348/. A comprehensive priority check is outstanding.

## Proposition
Let X_t=v t+sigma W_t, X_0=0, with constant v, sigma>0 and deterministic continuous symmetric absorbing boundaries +/-a(t), a(t)>0. Let T be the first exit and Y=+1/-1 indicate its side. Assume finite exit a.s. (or condition on finite exit) and finite conditional means for statements about means. For exit densities, wherever defined,

f_v^+(t)=exp(v a(t)/sigma^2-v^2 t/(2 sigma^2)) f_0^+(t),
f_v^-(t)=exp(-v a(t)/sigma^2-v^2 t/(2 sigma^2)) f_0^-(t).

Proof: on a finite time horizon the likelihood ratio of the drifted process relative to the zero-drift process is the exponential martingale exp(v X_t/sigma^2-v^2 t/(2 sigma^2)). Stop at T on bounded horizons and let the horizon increase. Continuity gives X_T=Y a(T). Reflection symmetry gives f_0^+=f_0^-. The same identity holds for exit measures if densities are unavailable. Thus

log [f_v^+(t)/f_v^-(t)] = 2 v a(t)/sigma^2,
P_v(Y=+1|T=t)=logistic(2 v a(t)/sigma^2).

For v != 0 orient Y toward the drift favorite. Its conditional win probability is q(t)=logistic(2 |v| a(t)/sigma^2). The sign of E[T|favorite]-E[T|upset] equals the sign of Cov(T,q(T)), since the difference is Cov(T,I)/(p(1-p)) and E[I|T]=q(T). For an independent copy T', 2Cov(T,q(T))=E[(T-T')(q(T)-q(T'))]. Therefore decreasing a implies shorter or equal favorite wins (longer or equal upsets); increasing a implies the converse. A constant boundary gives exact independence. Strictness requires nonconstant a on the exit-time support and nondegenerate outcomes.

## Consequences for chess
The source reports color-adjusted upsets shorter at low rating and longer at high rating. If those results replicate, a deterministic symmetric shrinking boundary with constant drift and noise cannot by itself explain both regimes. This restriction is independent of the shape or speed of collapse. It does not exclude random/state-dependent boundaries, asymmetric boundaries, noncentral starts, drift heterogeneity, time-varying drift/noise, jumps, or selective clock/draw exclusions. The reported color regression is not literally a direct within-gap test of this idealized proposition; direct joint-distribution tests are needed. Do not equate color-adjusted effects with the theorem without checking the effective favorite definition.

A second consequence: if v=c(R)*gap and a(t),sigma are independent of gap, the log odds of White winning conditional on length must factor into a signed gap times a time function (with any White edge entering the effective gap). This is testable from aggregate counts. A constant boundary predicts no gap-by-duration interaction; a shrinking boundary predicts nonincreasing gap sensitivity. With a deterministic opening shift the same restrictions hold after translating time.

The total exit density obeys f_v(t)=f_0(t) exp(-v^2 t/(2 sigma^2)) cosh(v a(t)/sigma^2). This is an additional coupling between timing and outcome; allowing arbitrary conditional odds and a gap-invariant marginal does not generally correspond to the moving-boundary diffusion. A future test can fit the joint identity rather than just the duration mean.

## Empirical diagnostic
For each 200-point rating band, aggregate White/Black wins by full move count ceil(plies/2) to avoid odd/even outcome leakage. Fit binomial logit P(White wins | length,gap) = alpha + beta*g + gamma*z + eta*g*z with g=gap-bin midpoint/100 and z standardized full-move duration. Compare against a no-duration model and color-duration-only model using two alternating held-out gap-bin folds. eta is the change in gap sensitivity with standardized length. Negative eta is consistent with collapse, positive eta inconsistent with a single common decreasing symmetric boundary under the assumptions above. This diagnostic is approximate: coarse bins, color asymmetry, clock/draw selection, linear interaction, and player dependence may affect estimates. In particular a fitted linear interaction is not a proof of monotonicity; inspect conditional log odds and nonlinear alternatives later. The no-duration model allows a free color intercept; the extended model allows color-duration terms rather than imposing exact White-edge factorization.

Code: src/outcome_coupling.py; tests/test_coupling.py. Test results and estimates are separate; no new empirical claim until successful execution.
