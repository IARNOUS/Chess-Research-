# Evidence and preservation register

Snapshot: 2026-12-16. Source main commit [57776d84](https://github.com/IARNOUS/Chess-Research-/commit/57776d8498c784c32513abe30cdfe5b113687e85). All pointers below are commit-pinned.

| Record | Permanent source | Status |
|---|---|---|
| Main research code, methods, locked predictions | [main snapshot](https://github.com/IARNOUS/Chess-Research-/tree/57776d8498c784c32513abe30cdfe5b113687e85) | Preserved; unchanged |
| November aggregate checkpoints | [175e276f](https://github.com/IARNOUS/Chess-Research-/tree/175e276fcbc0aeb38c3dcd740acb1b6d8aebb3a7) | Existing checkpoint branch |
| Original November analysis | [f76eb02b](https://github.com/IARNOUS/Chess-Research-/tree/f76eb02b1e22966dce8d30d8480237db5416b12c) | Existing result snapshot |
| Frozen two-mode parameters | [461bf82f](https://github.com/IARNOUS/Chess-Research-/tree/461bf82ff8bd2fcc0cff8dde7f9c80bef83a8f6d) | Existing frozen result snapshot |
| Consolidated 15 analytical output groups | [9992d175](https://github.com/IARNOUS/Chess-Research-/tree/9992d17540a1b62a7978b853aff1ef7d474864c2/saved/outputs) | Archive run [49743972905](https://github.com/IARNOUS/Chess-Research-/actions/runs/49743972905) reported success; branch and file paths inspected |
| Archive checksums | [SHA256SUMS](https://github.com/IARNOUS/Chess-Research-/blob/9992d17540a1b62a7978b853aff1ef7d474864c2/saved/SHA256SUMS) | Manifest present; not independently rehashed in this documentation pass |
| Artifact IDs | [manifest](../archive/PARTS_A_B_ARTIFACTS.tsv) | Source run and artifact IDs |
| 455 locked interval rows | [CSV](https://github.com/IARNOUS/Chess-Research-/blob/57776d8498c784c32513abe30cdfe5b113687e85/predictions/part_c_intervals.csv) | Count inspected; no target data |

Raw PGN and temporary range artifacts are not permanently backed up by this directory. Git commit links preserve provenance, but continued remote availability requires retaining the archive branches. Do not prune or rewrite them. The archive excludes large histograms from the consolidated output branch; see checkpoint branch and original workflow. The predecessor manuscript is intentionally not redistributed. Its bibliographic attribution remains pending.

## December 16 — validation handoff update

| Record | Permanent source | Status |
|---|---|---|
| November merged tables and exact distribution figures | [7a0348cc](https://github.com/IARNOUS/Emergent-Statistical-Structure-and-Competing-Termination-Dynamics-in-Chess/tree/7a0348cccd7137e0ffeba62ed92c8de7b32fc90f) | Workflow 49746278809 success; 42 files |
| November supplemental metadata | [8088976f](https://github.com/IARNOUS/Emergent-Statistical-Structure-and-Competing-Termination-Dynamics-in-Chess/tree/8088976fe8faa888a0c4aec21e885f536993f93d) | Workflow 49746357200 success; archive exists |
| October checkpoints | [5330558e](https://github.com/IARNOUS/Emergent-Statistical-Structure-and-Competing-Termination-Dynamics-in-Chess/tree/5330558e24e6bff6bd248a0eea0732d93384d574) | 48 parts; 95,395,628 raw games; extraction success |
| Part C status and provenance | [Validation workspace](PART_C_WORKSPACE.md) | Evaluation underway at snapshot; no outcomes inspected |

The November workflows verified their internal integrity gates; this documentation pass inspected metadata and branch trees, not independently every byte. October outcome tables remain unexamined by the documentation agent.

## Completed results update

- [October input archive](https://github.com/IARNOUS/Emergent-Statistical-Structure-and-Competing-Termination-Dynamics-in-Chess/tree/f18d950370d8357e4ff4552ef19f743746c5e580), successful preservation run 49850160426; checksum manifest present.
- [October original evaluator outputs](https://github.com/IARNOUS/Emergent-Statistical-Structure-and-Competing-Termination-Dynamics-in-Chess/tree/27f8c05a845a85a9ecf3ced5d8dd9f774defdbf2), run 49849866231; primary pass, secondary directional fail.
- [Model B development outputs](https://github.com/IARNOUS/Emergent-Statistical-Structure-and-Competing-Termination-Dynamics-in-Chess/tree/247d849d50794718380cfb74dfb70d07f383c54a), run 49855300090; exploratory two-month candidate fits, no confirmation claim.

## Final B and comparative atlas

- [Structured residual](https://github.com/IARNOUS/Emergent-Statistical-Structure-and-Competing-Termination-Dynamics-in-Chess/tree/a57ae68533ee60621a6de2b20849900c6e1e45b9), run 49865911856.
- [Termination tilt](https://github.com/IARNOUS/Emergent-Statistical-Structure-and-Competing-Termination-Dynamics-in-Chess/tree/f8132bea97133db01c937839d59fc388e9b2ef99), run 49866123513.
- [Anisotropic selection](https://github.com/IARNOUS/Emergent-Statistical-Structure-and-Competing-Termination-Dynamics-in-Chess/tree/4b336be175fc3d85b0ef73b1eb88a3bcf2ee766d), run 49867064308.
- [Frozen B](https://github.com/IARNOUS/Emergent-Statistical-Structure-and-Competing-Termination-Dynamics-in-Chess/tree/601e5dd1d9c031bd7b5401ff32f2265fc890bb8c), run 49867580233; training smoke 49867747448 succeeded. Main copies of predictions and selection match frozen copies; parameter hash reported by verification workflow.
- [Monthly atlas](https://github.com/IARNOUS/Emergent-Statistical-Structure-and-Competing-Termination-Dynamics-in-Chess/tree/509d6f5c1cda89d1ab403a64014820050790874a/month-figures), run 49862955850 succeeded; 25 plots, count tables and checksums.
- [September extraction](https://github.com/IARNOUS/Emergent-Statistical-Structure-and-Competing-Termination-Dynamics-in-Chess/actions/runs/49868527002) queued at inspection; no target results read.
