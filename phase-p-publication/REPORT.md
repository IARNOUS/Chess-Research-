# Phase P held-out archive evaluation

Source: [GitHub Actions run 50358066170](https://github.com/IARNOUS/Emergent-Statistical-Structure-and-Competing-Termination-Dynamics-in-Chess/actions/runs/50358066170).

- Raw games independently reconciled: **87,049,890**.
- Combined development and holdout raw games: 461,813,095 (not the eligible modeled sample).
- Gate A, shared board-odds model: **PASS**.
- Gate B, opposing pooled gradients: **PASS**.
- Fixed sensitivity complete: True.
- Joint frozen gate: True; reporting integrity ready: True.
- No target refit. Previously uninspected historical archive on the same platform, not calendar-forward prediction or an independent player population.

## A. Shared scalar transfer
Shared mean TV: 0.02831219; local: 0.02337454; sharing cost: 0.00493765; controls improved: 6/6.

## B. Opposing gradients
Selected gradient cohort: 15,620,421 games; distinct selected players: 1,173,128; unordered dyads: 15,013,952.

| Channel | Pooled gradient | 97.5% dyadic interval | Expected control signs |
|---|---:|---:|---:|
| Board decisive | -0.00330818 | [-0.00425403, -0.00236232] | 6/6 |
| Clock win | +0.00265277 | [+0.00088627, +0.00441927] | 5/6 |

The pooled intervals form the specified Bonferroni pair. Control-level intervals are marginal; they are not simultaneous tests.

## Interpretation
Both frozen gates passed; discuss the bounded joint claim.
The outcomes are conditioned on terminal duration and ending category. This is not a causal mechanism, an exact universal coefficient, or a demonstration that clock arithmetic cannot produce the associations.

## Files
All original checked aggregate outputs are under results/, including unfavorable or incomplete diagnostics. Reporting tables and figures are under figures/. The original frozen receipt is authoritative; this report does not introduce new acceptance tests.
