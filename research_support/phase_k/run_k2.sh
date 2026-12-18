#!/usr/bin/env bash
set -euo pipefail
month="${1:?sep or jan}"
P=research_support/phase_k
pred=research_support/phase_i/results/forward_frozen_predictions.csv.gz
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
mkdir -p "$work"/{plan,previous,original,players} build kresults
if [[ "$month" == sep ]]; then
  run=49868527002
  date=2026.09
  gh run download "$run" --repo "$GITHUB_REPOSITORY" --name replication-49868527002 --dir "$work/original"
  gh run download 49983658544 --repo "$GITHUB_REPOSITORY" --name phase-j-sep-49983658544 --dir "$work/previous"
  hist="$work/original/extended_hist.csv"
  digest=$(cut -d' ' -f1 "$work/original/stream.sha256")
  [[ "$digest" == 1de8eb64fed443f4be310c779e8d60a13bcfc6e3b104bcb39a018eb056edec89 ]]
elif [[ "$month" == jan ]]; then
  run=50111522806
  date=2026.01
  gh run download "$run" --repo "$GITHUB_REPOSITORY" --name phase-j-jan-50111522806-1 --dir "$work/previous"
  gzip -dc "$work/previous/provenance/extended_hist.csv.gz" > "$work/original/extended_hist.csv"
  hist="$work/original/extended_hist.csv"
  digest=$(cut -d' ' -f1 "$work/previous/provenance/stream.sha256")
else
  exit 2
fi
gh run download "$run" --repo "$GITHUB_REPOSITORY" --name archive-plan --dir "$work/plan"
python - "$work/plan/archive_plan.json" "$date" <<'PY'
import json,sys
p=json.load(open(sys.argv[1]));assert p['url'].endswith('_'+sys.argv[2].replace('.','-')+'.pgn.zst')
PY
python "$P/composition_uncertainty.py" test | tee kresults/synthetic_test.json
python research_support/phase_j/phase_j.py prepare "$pred" "$work/support.tsv"
g++ -std=c++17 -O3 "$P/composition_extract.cpp" -o build/composition_extract
mkfifo "$work/hash"
sha256sum < "$work/hash" > "$work/compressed.sha256" &
hashpid=$!
python src/range_archive.py stream --plan "$work/plan/archive_plan.json" --repo "$GITHUB_REPOSITORY" --runs "$run" | tee "$work/hash" | zstd -dc | build/composition_extract "$work/support.tsv" "$work/players" "$date" 2>"$work/scan.log"
wait "$hashpid"
[[ "$(cut -d' ' -f1 "$work/compressed.sha256")" == "$digest" ]]
sed -n 's/^PHASE_J_RECEIPT //p' "$work/scan.log" > "$work/receipt.json"
python "$P/composition_uncertainty.py" evaluate "$pred" "$hist" "$work/players" kresults "$work/receipt.json" "$work/previous/phase_j/receipt.json"
cp "$work/compressed.sha256" kresults/stream.sha256
cp "$work/plan/archive_plan.json" kresults/archive_plan.json
git rev-parse HEAD > kresults/code_commit.txt
