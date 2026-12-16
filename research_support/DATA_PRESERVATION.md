# Time-critical data preservation — December 16, 2026

November source: [run 49701536198](https://github.com/IARNOUS/Chess-Research-/actions/runs/49701536198). At inspection all 58 raw range artifacts (30,885,485,643 compressed source bytes) were present and unexpired; expiration December 23, 2026 UTC. The merged aggregate artifact 16966519335 expires January 15, 2027 UTC. October staged run 49744959442 is active and **out of scope for exploratory supplemental extraction** until the research agent releases the locked validation data.

## Immediate preservation

[Preserve November paper data](../.github/workflows/preserve-november-paper.yml) runs on addition to main or manual dispatch. It restores the existing replication artifact (not the PGN), compresses and saves all approved aggregate CSVs, original plots, source plan, tags, provenance, and artifact inventory on a dedicated permanent branch. Large merged histograms are duplicated in compact form for paper convenience; their per-block source remains the immutable checkpoint branch. It commits the recovered files before attempting visualization, and then appends the exact count tables, distribution figures and provenance if plotting and checks pass. No source archive downloads or model fits. Inspect workflow completion and branch before asserting success.

## Raw-dependent fields worth preserving before December 23

A separate [supplemental workflow](../.github/workflows/preserve-november-metadata.yml) replays the **existing verified GitHub range artifacts only**; it never contacts Lichess for new raw bytes. The initial launch is triggered by the workflow-definition push to capture these fields before expiry; it can also be dispatched manually. A 30.9 GB replay is computationally substantial and may compete for runner capacity with the active October extraction, but uses a distinct job, November-only source and output branch. No new research models or held-out observations are accessed. The new [metadata reducer](scripts/november_metadata.cpp) keeps no game records or usernames. It uses the existing parser's filters and derives:

| Aggregate | Future paper use |
|---|---|
| Exact signed Elo gap × rating × control × terminal outcome | Cutoff/boundary audit, rating-gap composition |
| ECO opening family × control × rating × coarse gap × outcome × duration | Broad opening-stratified robustness, without individual opening sequences |
| UTC day/hour × control × terminal outcome | Temporal composition and archive diagnostics |
| Presence of clock/evaluation annotations × control × cause | Feasibility of future clock/engine-based studies |

All tables reconcile to the extended six-control eligible histogram cohort, with raw count and compressed digest verified against original extraction. ECO is a coarse A–E family (unknown preserved); 10-ply bins use 200+ overflow, 100-Elo signed gap bins, 200-Elo rating bands. Exact gap table has no duration, calendar table lacks rating, annotation flags are presence only—not clock values or evaluations. No player IDs, player dependence analysis, move sequence information or full board trajectories are preserved by this supplemental reducer. No raw games are redistributed.

## Preservation policy

Keep immutable source checkpoints and all model outputs, original source digest, code commit, source run, extraction/filter schema, count reconciliation, training/validation split and negative results. Before each temporary artifact expires, preserve its approved aggregate outputs and verify branch existence and checksum manifest. Do not inspect held-out target outcomes outside the locked validation protocol; archive its original evaluator outputs after the research agent releases them.

A truly permanent raw archive requires separate user-controlled storage; Git branches are for reduced statistics, not 30 GB raw files. If the supplemental workflow is not run before expiry, recovering its new fields would require rereading the original archive. Current status: workflow definitions committed; aggregate preservation triggered by push, supplemental replay triggered by the follow-up workflow-definition push. Do not treat unexecuted extraction as results.

## Handoff update — December 16, 16:44 UTC

Both November preservation workflows completed successfully; see [evidence register](EVIDENCE.md). October extraction is complete; its 48-part checkpoint is permanent and its locked evaluation is running. See [Part C workspace](PART_C_WORKSPACE.md) for target source, expirations and the separate input-copy workflow. No October exploratory analysis was performed in this documentation pass.
