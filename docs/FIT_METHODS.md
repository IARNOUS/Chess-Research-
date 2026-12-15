# Second-stage replication

This stage reuses the aggregate histogram instead of downloading the 30.9 GB archive again. Automatic execution follows a successful full replication; manual dispatch can point to a successful source run. A push tests analytic and synthetic recovery only.

For p=Pe, Var(T)/tau² = [tanh(p)-p sech²(p)]/p³, with limit 2/3. The code fits the mean and variance jointly using bootstrap standard errors. A shared White edge is estimated by binomial likelihood; outcome and duration drift coefficients are compared. Drift coefficients are reported in units of 10^-3 per rating point. The model's third and fourth standardized moments are computed independently from the spectral density at unit tau.

Per populated 200-rating-band/gap bin: 1000 multinomial draws, then 200 conditional length refits. Outcome-fit uncertainty is estimated with a separate 200-draw binomial parametric bootstrap. Length bootstrap holds the outcome-derived White edge fixed; fitted chi-square ignores mean-variance covariance as in a diagonal weighted fit. No player-cluster correction yet. The outcome likelihood, edge estimation, and band/near-equal selection are explicit independent implementation choices; differences from the source paper's unspecified weighting details may remain. The variance formula refers to stochastic duration, unchanged by deterministic opening shift.

Upset duration: full moves = ceil(plies/2). Estimate Black-minus-White duration difference as color + sign(effective gap)*upset. Nominal KS p-values use the continuous asymptotic approximation despite tied discrete lengths; report effect sizes and do not overinterpret nominal significance. The fitted band color and upset terms are weighted by estimated variances. The source manuscript also reports a pooled color effect; this remains to be replicated.

Outputs: parameter_fits.csv, band_statistics.csv, upset_fits.csv, fit_summary.json, four diagnostic figures and source/analysis provenance. L-moment analysis is in the first stage. Additional original figures, L-moment model tracks, free-edge length fit, clock/draw maps and robust uncertainties remain follow-up tasks.

No empirical results are claimed before successful full archive processing, real-game parser audit and comparison to source values.
