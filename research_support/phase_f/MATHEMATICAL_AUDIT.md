# Phase F — First-passage restrictions and qualifications

16 December 2026. Internal derivations; priority not established. These statements concern idealized laws, not exact finite-bin empirical invariance.

## 1. Exact equality at three drift magnitudes already implies degeneracy

**Proposition.** Let X_t = c g t + sigma W_t, with sigma > 0, c != 0, initial value zero, and shared deterministic continuous positive symmetric boundaries +/- a(t). Write T_g for its first exit time, conditional on finite exit (with positive finite-exit probability). If the conditional exit-time laws agree at three distinct values of |g|, then they are all point masses at the same time. Hence such exact agreement is impossible in the nondegenerate case.

**Proof.** Use the zero-drift finite-exit law mu as reference. The stopped Cameron–Martin likelihood, after summing the equiprobable exit signs under zero drift, gives the normalized density ratio

    f_x(t) = exp(-kappa*x*t) cosh(b(t)*sqrt(x))/Z_x,
    x = g^2, kappa = c^2/(2*sigma^2), b(t) = |c|a(t)/sigma^2.

For unbounded exit times the identity first holds on bounded exit events and extends to finite times by monotone convergence. All ratios are positive for finite t. Equality at x1 < x2 < x3 implies that for mu-almost all pairs t1,t2,

    H(x) = log cosh(b1 sqrt(x)) - log cosh(b2 sqrt(x)) - kappa (t1-t2)x

has the same value at the three points. If b1 > b2, the first difference equals the integral from b2 to b1 of h_u(x)=sqrt(x)tanh(u sqrt(x)). For u>0, h_u is strictly concave on x>=0. Indeed, writing y=u sqrt(x),

    h_u'(x) = (u/2)[tanh(y)/y + sech(y)^2].

Both summands strictly decrease on y>0; for the first this follows from tanh(y)-y sech(y)^2>0, whose derivative is 2y sech(y)^2 tanh(y)>0 and whose value at zero is zero. The derivative extends continuously to zero. Thus H is strictly concave if b1>b2, strictly convex if b1<b2, and cannot take the same value at three distinct points. Consequently b1=b2, and H is linear with equality at distinct x only if t1=t2. The reference finite-exit law is then a point mass, as are the equivalent tilted laws. QED.

**Corollary.** An independent finite nonnegative random delay S with common law at all gaps cannot restore exact invariance: the Laplace transform of S+T_g factors, and L_S(s)>0 for real s>=0. Cancel it and use uniqueness of the Laplace transform, then apply the proposition.

This improves the existing S4.1 continuum-invariance argument to three distinct magnitudes. It does not bound approximate equality, explain coarse-bin invariance, or constrain arbitrary asymmetric/stochastic boundaries, gap-dependent delays, latent drift heterogeneity, or conditioning on a chess termination mechanism.

## 2. Sharp skewness bound for independent positive scale mixtures

Let Z>0 be a nondegenerate random variable, U>0 independent, with finite third moments. Normalize E[Z]=E[U]=1. Set a=E[Z^2]>1, b=E[Z^3], A=E[U^2]>=1. Cauchy–Schwarz yields E[U^3]>=A^2, hence

    skew(U Z) >= F(A) = (b A^2 - 3 a A + 2)/(a A - 1)^(3/2).

The sign of F'(A) is the sign of A(ab A + 3a^2 - 4b)/2. The sharp infimum is F(A*) with A*=max(1,(4b-3a^2)/(ab)). For A*=1 choose deterministic U; otherwise the nonnegative two-point law U in {0,A*} (probability 1/A* at A*) saturates the moment inequality, and strictly positive rescaled approximations attain the infimum in the limit.

For standard Brownian exit from (-1,1), E[Z]=1, E[Z^2]=5/3, E[Z^3]=61/15. Thus A*=357/305 and the sharp infimum is

    gamma_min = 113 sqrt(3538)/3625 = 1.85416913263.

This recovers the prior special-case result in a general moment framework.

## 3. Quantified limitation and counterexample with random delay

Let T=S+X with independent terms, X an independent positive scale mixture of standard centered Brownian exit, and S having nonnegative third centered moment. Variances and third cumulants add:

    gamma_T >= gamma_min (Var X / Var T)^(3/2).

For gamma_T>=0 this implies

    Var S / Var T >= max(0, 1 - (gamma_T/gamma_min)^(2/3)).

A negative gamma_T is incompatible with the assumptions. Applying the inequality within each empirical near-equal 3+0 board-decisive rating band gives game-weighted averages of the within-band minimum fractions 0.4180 (November), 0.4193 (October), 0.4204 (September). These are conditional model implications, NOT measured fractions of opening time or of the variance explained by an actual delay.

The stronger claim that skewness refutes every diffusion-plus-delay model is false. Given empirical mean m, standard deviation s and positive skew g, let

    tau = s*(15*g/16)^(1/3),
    v = s^2 - (2/3)*tau^2,
    E[S] = m-tau.

If v>=0 and m-tau>=sqrt(v), the independent delay S with equal probability at m-tau +/- sqrt(v) matches all three moments of T=S+tau Z. Uniform S with half-width sqrt(3v) likewise works when its lower endpoint is nonnegative. On the November data the two-point option is feasible in 11/11 supported bands and uniform in 8/11. This is a constructive moment match, not evidence that either delay occurs in the actual game process.

## 4. Literature and scope

Variable nondecision time is already established in diffusion models, so it is not our novelty. Relevant references include Ratcliff and McKoon (2008), https://pmc.ncbi.nlm.nih.gov/articles/PMC2474742/; Ratcliff (2013), https://pmc.ncbi.nlm.nih.gov/articles/PMC3975928/; Srivastava, Holmes and Simen (2016), https://doi.org/10.1016/j.jmp.2016.03.005 (first-three-moment and nondecision time analysis; full text not verified here). Fudenberg et al. (2020), https://doi.org/10.1073/pnas.2011446117, characterize drift-diffusion decision behavior, including time-varying bounds. A targeted review did not settle priority for the exact three-magnitude proposition or the general moment inequality. They require external mathematical review and a broader priority search before a novelty claim.
