#!/usr/bin/env bash
set -euo pipefail
ulimit -c 0
P=research_support/phase_o
Q=research_support/phase_p
work=$(mktemp -d)
cleanup() {
  rc=$?
  if (( rc != 0 )); then
    echo "Phase P failed (exit $rc). Parser progress:" >&2
    for f in "$work/hist.log" "$work/scan.log"; do [[ ! -f "$f" ]] || grep -E 'Games read:|^REPLAY_RECEIPT |^Games scanned:' "$f" | tail -n 4 >&2 || true; done
  fi
  for pid in ${hashpid:-} ${histpid:-}; do kill "$pid" 2>/dev/null || true; done
  rm -rf "$work"
  exit "$rc"
}
trap cleanup EXIT
mkdir -p "$work"/{players,hist,spool} build presults/{board,gradient,sensitivity,provenance}
raw=87049890
python src/range_archive.py plan --plan "$work/archive_plan.json" --url https://database.lichess.org/standard/lichess_db_standard_rated_2025-09.pgn.zst
python "$Q/spool.py" first "$work/archive_plan.json" "$work/spool"
python "$Q/site_preflight.py" "$work/archive_plan.json" "$work/spool" 2025-09
cp preflight-results/sample_check.json presults/provenance/
g++ -std=c++17 -O3 "$P/gradient_extract.cpp" -o build/gradient_extract
g++ -std=c++17 -O3 "$P/src/parse_extended.cpp" -o build/aggregate
build/gradient_extract --test-site-ids
mkfifo "$work/hash" "$work/hist_input"
sha256sum < "$work/hash" > "$work/compressed.sha256" &
hashpid=$!
build/aggregate "$work/hist" < "$work/hist_input" 2>"$work/hist.log" &
histpid=$!
python "$Q/spool.py" stream "$work/archive_plan.json" "$work/spool" | tee --output-error=exit "$work/hash" | zstd -dc | tee --output-error=exit "$work/hist_input" | build/gradient_extract "$work/players" 2>"$work/scan.log"
wait "$hashpid"
unset hashpid
wait "$histpid"
unset histpid
sed -n 's/^REPLAY_RECEIPT //p' "$work/scan.log" > "$work/receipt.json"
python - "$work" "$raw" <<'PY'
import csv,json,sys
from pathlib import Path
p=Path(sys.argv[1]);n=int(sys.argv[2])
r=json.loads((p/'receipt.json').read_text())
with (p/'hist/counts.csv').open() as f:c={i['stage']:int(i['count']) for i in csv.DictReader(f)}
assert r['raw']==c['all']==n,(r['raw'],c['all'],n)
print("Both raw counts match official archive listing:",n)
PY
hist="$work/hist/extended_hist.csv"
histsha=$(sha256sum "$hist" | cut -d' ' -f1)
cp "$work/compressed.sha256" presults/provenance/stream.sha256
cp "$work/archive_plan.json" "$work/spool/range_manifest.json" presults/provenance/
cp "$work/hist/counts.csv" "$work/hist/control_counts.csv" presults/provenance/
git rev-parse HEAD > presults/provenance/code_commit.txt
printf '%s\n' "$histsha" > presults/provenance/histogram.sha256
gzip -n -c "$hist" > presults/provenance/extended_hist.csv.gz
# Run every fixed analysis even if a statistical support condition fails.
board_ok=0;gradient_ok=0;sensitivity_ok=0
python "$P/score_board.py" "$hist" "$histsha" presults/board && board_ok=1 || true
python "$P/gradient_audit.py" evaluate "$hist" "$histsha" "$work/players" "$work/receipt.json" presults/gradient "$raw" && gradient_ok=1 || true
# Raw records no longer needed.
rm -rf "$work/players" "$work/hist/audit.pgn" "$work/hist/audit.tsv"
python "$Q/sensitivity.py" "$hist" "$histsha" presults/sensitivity && sensitivity_ok=1 || true
python "$Q/receipt.py" "$board_ok" "$gradient_ok" "$sensitivity_ok" "$raw"
