# Part C — October locked external evaluation

**Result: primary PASS (6/6); secondary hazard within tolerance; secondary directional FAIL.** Retrospective transfer only; untouched confirmation pending. Source run [49849866231](https://github.com/IARNOUS/Emergent-Statistical-Structure-and-Competing-Termination-Dynamics-in-Chess/actions/runs/49849866231), immutable [all evaluator outputs](https://github.com/IARNOUS/Emergent-Statistical-Structure-and-Competing-Termination-Dynamics-in-Chess/tree/27f8c05a845a85a9ecf3ced5d8dd9f774defdbf2/results), artifact 17024580663. Extraction run 49744959442; 95,395,628 raw games; 70,658,736 scored games including 67,990,217 decisive. Evaluation code commit d6a2fc2e340008351ef8f645dcbecd5fc761a655; frozen November parameters and original gate unchanged. Total raw games across November and October: 190,542,021.

## Coverage

| Gate | Minimum | Observed | Status |
|---|---:|---:|---|
| Eligible game coverage | 95% | 99.2584% | Pass |
| Locked interval cells | 80% | 450/455 (98.9011%) | Pass |
| November reference weight | 90% | 99.9489% | Pass |

## Primary criteria

| Criterion | Threshold | Observed | Status |
|---|---:|---:|---|
| Mark NLL gain vs constant | ≥0.00005 | 0.000102648 | Pass |
| Gain vs single | ≥0.000025 | 0.000066081 | Pass |
| Excess vs flexible | ≤0.00002 | 0.000001507 | Pass |
| Interval MAE | ≤0.08 | 0.050154 | Pass |
| Weighted sign agreement | ≥65% | 73.6695% | Pass |
| MAE gain vs single | ≥0.005 | 0.016016 | Pass |

![Primary gate](../figures/14_october_primary_gate.svg)

All six criteria passed on the common locked support. Two-mode mark NLL 0.686887910 versus flexible 0.686886403; close, not superior. Absolute likelihood gains are small, not a claim of practical prediction dominance. Secondary hazard joint excess vs pooled empirical = 0.009542, below tolerance 0.015; empirical joint baseline remains better.

## Failed secondary directional forecast

| Interval | Frozen forecast | October observation |
|---|---:|---:|
| 13–28 | +0.059004 | −0.062711 |
| 28–48 | −0.031315 | −0.111052 |

![Failed directional forecast](../figures/17_october_directional_failure.svg)

Both required bands supported. The early interval has the wrong sign; the secondary directional criterion failed. Do not describe interval-dependent sign reversal as externally established. Later interval magnitude is also underestimated. Primary transfer remains a pass by the prespecified gate, not an unqualified model success.

## Calibration and preservation

![Calibration](../figures/15_october_calibration.svg)

![Residuals](../figures/16_october_residuals.svg)

Original [gate JSON](https://github.com/IARNOUS/Emergent-Statistical-Structure-and-Competing-Termination-Dynamics-in-Chess/blob/27f8c05a845a85a9ecf3ced5d8dd9f774defdbf2/results/part_c_gate.json), [target scores](https://github.com/IARNOUS/Emergent-Statistical-Structure-and-Competing-Termination-Dynamics-in-Chess/blob/27f8c05a845a85a9ecf3ced5d8dd9f774defdbf2/results/target_scores.csv), [target intervals](https://github.com/IARNOUS/Emergent-Statistical-Structure-and-Competing-Termination-Dynamics-in-Chess/blob/27f8c05a845a85a9ecf3ced5d8dd9f774defdbf2/results/target_intervals.csv), [prediction lock](https://github.com/IARNOUS/Emergent-Statistical-Structure-and-Competing-Termination-Dynamics-in-Chess/blob/27f8c05a845a85a9ecf3ced5d8dd9f774defdbf2/results/part_c_intervals.csv) and [October aggregate inputs](https://github.com/IARNOUS/Emergent-Statistical-Structure-and-Competing-Termination-Dynamics-in-Chess/tree/f18d950370d8357e4ff4552ef19f743746c5e580/validation-inputs) are permanent. Five unsupported locked cells are listed in [missing-cell table](../data/october_missing_locked_cells.csv). October scoring weights differ from November reference coverage weights. Repeated players and terminal parity remain limitations; no external diffusion superiority or physical mechanism established. The original lock requires an untouched confirmation month. September workflow has been prepared; no September analysis was inspected in this report.
