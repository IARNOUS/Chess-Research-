#!/usr/bin/env bash
set -euo pipefail
ulimit -c 0
m="${1:?nov,oct,sep,jan}"
P=research_support/phase_o
work=$(mktemp -d)
cleanup() {
  rc=$?
  if (( rc != 0 )); then
    echo "Phase O replay failed (exit $rc). Last extractor diagnostics:" >&2
    if [[ -f "$work/scan.log" ]]; then tail -n 40 "$work/scan.log" >&2; fi
  fi
  rm -rf "$work"
  exit "$rc"
}
trap cleanup EXIT
mkdir -p "$work"/{plan,original,players} build oresults
case "$m" in
  nov) run=49701536198; date=2026.11; histsha=b30548367b9d3d663d811fab41374769b7bde2051ebb61d756d6b6fd93fe8bd6; digest=6e38c29d29932374257debcf3cf8aab1c19d4aa4f5cccb798a370b9771530774; raw=95146393;;
  oct) run=49744959442; date=2026.10; histsha=92f18ffbd83493c5c619f3ceef8e5d610578de41526141d6a2b65a52cea47442; digest=043906ebfade1bfeb7c00087590fac505370936c028525e4722e2dbd4986ae86; raw=95395628;;
  sep) run=49868527002; date=2026.09; histsha=3a4cc3410f67d19f6e3ec7f8ec0cbd5821535a014d41a0a2cc56244d9de37bf2; digest=1de8eb64fed443f4be310c779e8d60a13bcfc6e3b104bcb39a018eb056edec89; raw=89616462;;
  jan) run=50111522806; date=2026.01; histsha=87537935e348a11d657c87d3c119e302ffe18debed4e8b81fee5618769826183; digest=53388f5c5be7eb2c3ce4d5071d7453a35ada6cea4f965bc6118cf1edb05e40e5; raw=94604722;;
  *) exit 2;;
esac
gh run download "$run" --repo "$GITHUB_REPOSITORY" --name archive-plan --dir "$work/plan"
if [[ "$m" == jan ]]; then
 gh run download "$run" --repo "$GITHUB_REPOSITORY" --name phase-j-jan-50111522806-1 --dir "$work/original"
 gzip -dc "$work/original/provenance/extended_hist.csv.gz" > "$work/original/extended_hist.csv"
else
 gh run download "$run" --repo "$GITHUB_REPOSITORY" --name "replication-$run" --dir "$work/original"
fi
hist="$work/original/extended_hist.csv"
[[ "$(sha256sum "$hist" | cut -d' ' -f1)" == "$histsha" ]]
python - "$work/plan/archive_plan.json" "$date" <<'PY'
import json,sys
p=json.load(open(sys.argv[1]));assert p['url'].endswith('_'+sys.argv[2].replace('.','-')+'.pgn.zst')
PY
python "$P/gradient_audit.py" test | tee oresults/synthetic_test.txt
g++ -std=c++17 -O3 "$P/gradient_extract.cpp" -o build/gradient_extract
build/gradient_extract --test-site-ids
mkfifo "$work/hash"
sha256sum < "$work/hash" > "$work/compressed.sha256" &
hashpid=$!
python src/range_archive.py stream --plan "$work/plan/archive_plan.json" --repo "$GITHUB_REPOSITORY" --runs "$run" | tee --output-error=exit "$work/hash" | zstd -dc | build/gradient_extract "$work/players" 2>"$work/scan.log"
wait "$hashpid"
tail -n 5 "$work/scan.log"
[[ "$(cut -d' ' -f1 "$work/compressed.sha256")" == "$digest" ]]
sed -n 's/^REPLAY_RECEIPT //p' "$work/scan.log" > "$work/receipt.json"
python "$P/gradient_audit.py" evaluate "$hist" "$histsha" "$work/players" "$work/receipt.json" oresults "$raw"
cp "$work/compressed.sha256" oresults/stream.sha256
cp "$work/plan/archive_plan.json" oresults/archive_plan.json
git rev-parse HEAD > oresults/code_commit.txt
