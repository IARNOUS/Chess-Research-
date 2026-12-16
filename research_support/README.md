# Research support desk

This directory is the documentation and visualization workspace. It is separate from research code, extraction, parameter fitting, workflows, tests, and the frozen validation gate. No original paths have been moved or deleted.

## Start here

- [Executive research brief](reports/2026-12-16_discovery_brief.md)
- [Figure atlas](FIGURES.md)
- [Evidence and preservation register](EVIDENCE.md)
- [Part C validation workspace](PART_C_WORKSPACE.md)
- [Part C reporting template](reports/PART_C_REPORT_TEMPLATE.md)
- [Original consolidated Parts A–B report](../archive/PARTS_A_B_RESEARCH_REPORT.md)
- [Chronological research log](../docs/RESEARCH_LOG.md)
- [Part C lock](../docs/PART_C_LOCK.md)

## Working agreement

Research agent owns scientific design, model selection, code, numerical experiments and validation. Documentation agent owns this directory: organize, summarize, visualize and trace results to source artifacts. Never initiate experiments, change locked gates, alter code, move files used by workflows, or overwrite checkpoints. Any change to research methods must originate from the research agent or project owner.

Use append-only dated reports for new milestones. Record source commit, run ID, artifact path and units, cohort and support, denominator, status (discovery / frozen forecast / external test / confirmation), limitations and negative results. New charts must cite machine-readable sources. Keep draft claims distinct from demonstrated findings. Do not publish unpublished source manuscripts, raw private files or credentials; this repository is public.

When a new run completes, first verify successful status and source artifact identity, then prepare a new report and figures. A failed or cancelled run is retained in the log, not represented as evidence. Do not repeat computational work just to prepare documentation.

## Reproducible distribution plotting

See [checkpoint distribution reproduction](DISTRIBUTION_REPRODUCTION.md) for the read-only plotting script, exact count outputs and integrity checks. November execution completed successfully; see the [exact distribution archive](https://github.com/IARNOUS/Emergent-Statistical-Structure-and-Competing-Termination-Dynamics-in-Chess/tree/7a0348cccd7137e0ffeba62ed92c8de7b32fc90f/paper-data/distributions).

## Time-critical preservation

See [data preservation plan](DATA_PRESERVATION.md) for the aggregate archive recovery and supplemental November metadata replay before raw range expiry.

## Completed results

[Consolidated results index](RESULTS_INDEX.md) links original outputs, the October locked evaluation and the subsequent exploratory Model B development separately.

[Final Model B handoff](reports/2026-12-16_model_b_frozen.md) · [Completed two-month atlas](reports/2026-12-16_cross_month_comparison.md).
