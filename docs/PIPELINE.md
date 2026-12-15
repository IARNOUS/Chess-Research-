# Pipeline
Dependencies: Linux/bash, C++17 compiler, curl, zstd and Python packages in requirements.txt.
Run from repository root:
    python -m pip install -r requirements.txt
    bash scripts/run.sh 2026-11 out
The archive is streamed. A SHA-256 digest is recorded; set EXPECTED_SHA256 to an independently obtained official digest if available. A recorded digest alone is not a verification. No download restart midstream. A truncated stream is a failed run. The first 20,000 games are checked with python-chess before statistics are produced. Raw audit samples stay transient and must not be uploaded.
Output: counts.csv, tags.tsv, hist.csv (aggregated counts and sums of exact signed gaps), replication_counts.csv, bins.csv, equal.csv, outcomes.csv, summary.json, theory.json, four initial plots, audit_result.txt, source_url.txt, commit.txt, stream.sha256.
These are initial descriptive outputs, not a reproduction of all 13 figures. Follow-up: exact paper bin membership checks, uncertainty/bootstrap, weighted length and outcome drift fits, KS/upset color regression, sensitivity to bin definitions, and fuller plots. Histogram includes clock and draws within |gap|<400; exact selection counts include wider gaps. The mean-rating bin uses floor((WhiteElo+BlackElo)/100)*50. Gap bins are half-open with width 25 on [-200,200), 50 outside, strict |gap|<400; exact equal-strength flag avoids including -50.
Public research outputs contain aggregate data only, no player names. Repeated players can induce dependence, so game-level resampling alone is not sufficient for robust inference.
