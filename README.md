# Chess Research

Independent replication and extension of a study of chess game termination using Lichess data.

- **A. Replication:** reconstruct selection counts, distributions, moments and drift–diffusion tests from the raw archive using independent code.
- **B. Extension:** test distributional invariance, competing termination hazards, moving boundaries, jump processes and microscopic advantage dynamics.
- **C. Publication:** develop an attributed original research paper with held-out validation, reproducibility and a literature audit.

## Status
Analytic zero-drift baseline independently derived. Initial parser, audit, and descriptive statistics code committed. Empirical replication is not established until the workflow completes and its outputs are compared with the source benchmarks. Full model fits, bootstraps and all figures remain outstanding.

## Run on GitHub
[Chess replication workflow](https://github.com/IARNOUS/Chess-Research-/actions/workflows/replicate.yml): choose Run workflow, month 2026-11, optionally supply an independently verified SHA-256. The workflow first performs synthetic tests, then streams the complete archive, audits the first 20,000 games against python-chess, computes initial statistics and uploads aggregate artifacts. No raw archive is stored on GitHub. Inspect the logs and download artifacts under the run summary. A failed or incomplete run is not a replication.

## Run locally (Linux/WSL)
Install a C++17 compiler, curl, zstd, Python 3.12 and dependencies:
```bash
python -m pip install -r requirements.txt
bash scripts/run.sh 2026-11 out
```
The raw stream is not written to disk. A stable connection and sufficient runtime are required; GitHub-hosted jobs have a runtime limit. See [pipeline notes](docs/PIPELINE.md) for output definitions and checks.

## Research record
- [Research log](docs/RESEARCH_LOG.md): source benchmarks, derivation, hypotheses and limitations.
- [Parser](src/parse.cpp): streaming PGN aggregation.
- [Audit](src/audit.py): independent legal-move PGN parser comparison.
- [Theory](src/theory.py): analytic reference values.
- [Analysis](src/analyze.py): initial empirical moments and plots.
- [Synthetic tests](tests/check.py): selection and ply-count checks.

## Data and attribution
[Lichess open database](https://database.lichess.org/) (CC0), [November 2026 archive](https://database.lichess.org/standard/lichess_db_standard_rated_2026-11.pgn.zst). The supplied source manuscript is not redistributed; bibliographic attribution must be completed before publication. All source benchmarks are reported values, not results independently measured by us. This repository is public; avoid adding private manuscripts, personal information or unreviewed claims of novelty.
