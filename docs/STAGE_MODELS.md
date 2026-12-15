# Random-stage termination with pathway-dependent outcomes

## Fixed-stage obstruction
For independent exponential stages with means b_i>0 and fixed count k,
cumulants satisfy kappa_n=(n-1)! sum b_i^n. Cauchy-Schwarz gives
(sum b_i^3)^2 <= (sum b_i^2)(sum b_i^4), hence excess kurtosis >=
1.5*skewness^2. Equality iff all rates equal. A constant shift does not
change this inequality. The source reports 115/137 bins below the line;
if confirmed, a fixed sequence of independent exponential stages cannot
describe those population moments exactly. Sampling uncertainty matters.
This is an elementary inequality, not a claimed new probability theorem.

## Two-pathway stochastic alternative
Select C=0 (probability 1-w) or C=1 (probability w), independent of the
rating gap within a mean-rating band. Conditional on C, duration T is a sum
of k or k+m iid exponential stages of common mean theta. Thus
f(t)=(1-w) f_k(t)+w f_(k+m)(t).
The posterior long-path probability satisfies
logit P(C=1|T=t)=logit(w)+m log(t/theta)+log Gamma(k)-log Gamma(k+m).
It increases strictly with t (m>0). This also holds after common ordered
interval binning by the monotone likelihood-ratio property.

Conditional on C and signed rating gap g, mark the final outcome White
with probability q_C(g)=logistic(alpha_C+beta_C*g), beta_C>=0.
Then P(W|t,g)=(1-r(t))*q_0(g)+r(t)*q_1(g).
This yields gap-independent marginal duration exactly while allowing
different conditional outcome-duration trends. In the color-symmetric
case (alpha_C=0), for any nonzero gap the sign of
E[T|favorite]-E[T|upset] is the sign of beta_1-beta_0. Indeed the
posterior r(t) increases, and favorite probability in the longer pathway
increases with beta. More generally the sign is that of the difference
in the favorite probabilities between pathways. A sign reversal across
ratings may result from a reversal of pathway-specific rating sensitivity.
This is a statistical generative hypothesis, not identification of actual
chess phases or a novelty claim.

For m=1, N=k+Bernoulli(w); the random-sum cumulants at theta=1 are
K1=E N, K2=E N+Var N,
K3=2 E N+3 Var N+kappa3(N),
K4=6 E N+11 Var N+6 kappa3(N)+kappa4(N).
For example k=6,w=0.17 yields skew ~0.81089, excess kurtosis ~0.98299,
below the fixed-stage bound. This is a theoretical illustration selected
to be near the reported moments; it is not a fit. It does not establish
that this model matches the L-moments or the full empirical distribution.

## Predictive protocol
Use full moves ceil(plies/2) to avoid color leakage. Model continuous
positive duration with integer observation M=ceil(T); integrate gamma
densities over (M-1,M]. No arbitrary hard opening shift. For each
200-rating band use alternating held-out gap-bin folds (>=2400 games per
gap, >=8 bins). Fit pooled duration on training bins only. Compare gamma
with a two-Erlang mixture (k=2..10,m=1..4, common scale, mixture weight).
Select integer stage counts by training likelihood only, with no test
leakage. Estimate conditional outcome parameters using training counts and
posterior pathway probability at each duration. Compare out-of-sample
duration loss and conditional outcome loss separately, and joint loss
(their sum). Also evaluate a flexible linear gap-by-duration logit with
a gamma duration baseline. A fixed-boundary diffusion has no conditional
duration dependence, but its full marginal likelihood is not implemented
in this stage; compare against the no-duration conditional baseline.
Only gap-bin generalization is tested here, not independent months.

Limitations: gap midpoints approximate exact gaps; excluding draws and
timeouts may induce selection. Model has no direct observations of latent
pathways; mixture parameters can be weakly identified. Nonnegative
pathway slopes and common rate are deliberately restrictive. No opening
shift or player-level effects; fit may fail at low ratings. Conditional
and marginal fits are staged rather than jointly optimized. Probability
floor 1e-300 is only numerical protection; report any floor hits. The
model is falsifiable by held-out duration and outcome likelihood and by
failure to reproduce measured shape. Do not infer physical stages from
a statistical fit alone.
