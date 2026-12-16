# Model B — two-month development record

**Exploratory candidate comparison, not confirmation.** Successful run [49855300090](https://github.com/IARNOUS/Emergent-Statistical-Structure-and-Competing-Termination-Dynamics-in-Chess/actions/runs/49855300090), immutable [complete result branch](https://github.com/IARNOUS/Emergent-Statistical-Structure-and-Competing-Termination-Dynamics-in-Chess/tree/247d849d50794718380cfb74dfb70d07f383c54a/results), analysis code commit 2b05e64d7da938013df6ad177402fd2e2dd69709. November and October are both used in candidate development. No September access was reported by the source code. Original Model A locked October pass and directional failure are retained separately.

## Candidate comparison

Source: [mark CV](https://github.com/IARNOUS/Emergent-Statistical-Structure-and-Competing-Termination-Dynamics-in-Chess/blob/247d849d50794718380cfb74dfb70d07f383c54a/results/mark_cv.csv). Lower MAE/NLL and higher sign agreement are better within a split. Selected rows below are illustrative, not a new selection rule.

| Candidate | Parameters | Nov→Oct MAE | Oct→Nov MAE | Rating fold 0 MAE | Rating fold 1 MAE |
|---|---:|---:|---:|---:|---:|
| A_refit | 46 | 0.050170 | 0.050915 | 0.043966 | 0.051900 |
| B_curvature | 54 | 0.052435 | 0.051233 | 0.046914 | 0.050429 |
| B_interactions | 76 | 0.047002 | 0.045230 | 0.040836 | 0.045548 |
| B_clock_slow | 76 | 0.046856 | 0.046166 | 0.041681 | 0.046010 |
| B_clock_fast | 76 | 0.053141 | 0.051735 | 0.047332 | 0.052356 |
| B_clock_inverse | 76 | 0.058420 | 0.059820 | 0.052632 | 0.061618 |
| B_three | 99 | 0.047723 | 0.045669 | 0.041057 | 0.046816 |
| flexible | 72 | 0.051347 | 0.049017 | 0.048206 | 0.046999 |
| empirical_50 | empirical | 0.031700 | 0.031168 | 0.043966 | 0.051900 |
| empirical_200 | empirical | 0.031620 | 0.032499 | 0.043966 | 0.051900 |
| empirical_1000 | empirical | 0.034236 | 0.036616 | 0.043966 | 0.051900 |
| empirical_5000 | empirical | 0.040233 | 0.042465 | 0.043966 | 0.051900 |

![Development MAE](../figures/18_model_b_development_mae.svg)

The clock-slow candidate improves mark NLL over A_refit in all four reported splits and sign agreement in all four; interval MAE also improves, but interactions-only is better on both held-rating folds. Empirical shrinkage candidates beat parametric candidates on the two month-transfer splits; in held-rating splits their results equal A_refit, so they are not independent evidence of empirical extrapolation. No candidate declared final by this documentation pass. All candidates, including weaker ones, remain in [parameter archive](https://github.com/IARNOUS/Emergent-Statistical-Structure-and-Competing-Termination-Dynamics-in-Chess/blob/247d849d50794718380cfb74dfb70d07f383c54a/results/model_b_candidates.json) and [full interval CV](https://github.com/IARNOUS/Emergent-Statistical-Structure-and-Competing-Termination-Dynamics-in-Chess/blob/247d849d50794718380cfb74dfb70d07f383c54a/results/interval_cv.csv).

## Duration/cause alternatives

![Hazard comparison](../figures/19_model_b_hazard_comparison.svg)

Source: [hazard CV](https://github.com/IARNOUS/Emergent-Statistical-Structure-and-Competing-Termination-Dynamics-in-Chess/blob/247d849d50794718380cfb74dfb70d07f383c54a/results/hazard_cv.csv). Pooled empirical is competitive for cross-month transfer; fitted hazard is better than pool in held-rating folds. Shrinkage effects are small and vary with split. These are not external confirmation outcomes. Do not call the revised model validated on October after using October to develop it. Freeze candidate choice and thresholds before September access; preserve the original Model A lock independently.
