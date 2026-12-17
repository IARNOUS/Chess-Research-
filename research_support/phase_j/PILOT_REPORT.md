# September bounded-prefix player-dependence pilot

**Diagnostic only.** Run [49982732165](https://github.com/IARNOUS/Emergent-Statistical-Structure-and-Competing-Termination-Dynamics-in-Chess/actions/runs/49982732165), artifact 17084086387, was completed on 17 December 2026. The first million complete chronological games in the existing September archive's verified first compressed range were inspected. This is not a random or full-month sample. It selected 2,949 eligible decisive games for 3+0 and two 200-point average-rating bands (3,636 unique run-local players across both; zero invalid records). The exact three aggregate JSON files are included under `pilot/`; no game-level records or player IDs were exported.

| Average rating band | Selected games | Distinct players | Repeated-player incidence | Top 1% player incidence | Maximum games by one player |
|---|---:|---:|---:|---:|---:|
| 1000–1200 | 1,662 | 2,215 | 52.83% | 5.51% | 13 |
| 2200–2400 | 1,287 | 1,421 | 66.51% | 5.94% | 15 |

Incidence means a player endpoint of a game, counting both endpoints. Repeated-player incidence is the fraction contributed by players appearing more than once in the selected band. Top 1% is the ceiling of 1% of the distinct players in the pilot; the full Phase J protocol includes ties at the cutoff.

Neither band meets the primary minimum of 25 games per signed gap/window cell: minima are 6 and 21, respectively. The lower band also fails the secondary 10-game cutoff. At the secondary cutoff only, the higher band has 1,156 fixed-support games (1,288 players, 1,127 dyads), a finite-gap late-minus-early contrast estimate of −0.106502, dyadic SE 0.150255 versus IID-reference SE 0.147345, variance ratio 1.039897, and approximate normal diagnostic interval [−0.401003, 0.187999]. This is inconclusive and does not establish statistical independence, a nonzero contrast, or its sign. The smaller support and chronological sampling prohibit extrapolation.

The primary result of the pilot is that repeated participants are empirically present and cannot be ignored simply because the archive is large. Full within-group dyadic inference and activity sensitivity are necessary. The January and September full-archive jobs were launched in [run 49983658544](https://github.com/IARNOUS/Emergent-Statistical-Structure-and-Competing-Termination-Dynamics-in-Chess/actions/runs/49983658544) using the earlier locked protocol in `JANUARY_LOCK.md`. At the time of this note neither full result is available. No frozen prediction or threshold has been revised. No publication claim is based on the pilot.

