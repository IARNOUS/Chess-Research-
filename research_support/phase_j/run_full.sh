#!/usr/bin/env bash
set -euo pipefail
mode="${1:?jan or sep}"
[[ "$mode" == jan || "$mode" == sep ]]
P=research_support/phase_j
pred=research_support/phase_i/results/forward_frozen_predictions.csv.gz
mkdir -p results/phase_j results/provenance build target
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
mkdir -p "$work/players" "$work/checkpoint"
python "$P/phase_j.py" test
python "$P/phase_j.py" prepare "$pred" "$work/support.tsv"
g++ -std=c++17 -O3 "$P/dependence_extract.cpp" -o build/dependence_extract
g++ -std=c++17 -O3 src/parse_extended.cpp -o build/parse_extended
mkfifo "$work/hash" "$work/players.fifo"
sha256sum < "$work/hash" > out_stream.sha256 &
hashpid=$!
build/dependence_extract "$work/support.tsv" "$work/players" < "$work/players.fifo" 2>"$work/player.log" &
playerpid=$!
if [[ "$mode" == jan ]]; then
  # Stage separately to survive download job timeouts; parse one verified
  # sequential compressed stream, without exporting player records.
  export EXPECTED_SHA256=""
  mkdir -p out
  if [[ -n "${JAN_ARCHIVE_PLAN:-}" ]]; then
    test -n "${JAN_ARCHIVE_RUNS:-}"
    python - "$JAN_ARCHIVE_PLAN" <<'PYPLAN'
import json,sys
p=json.load(open(sys.argv[1]))
assert p['url']=='https://database.lichess.org/standard/lichess_db_standard_rated_2026-01.pgn.zst'
PYPLAN
    cp "$JAN_ARCHIVE_PLAN" results/provenance/archive_plan.json
    python src/range_archive.py stream --plan "$JAN_ARCHIVE_PLAN" --repo "$GITHUB_REPOSITORY" --runs "$JAN_ARCHIVE_RUNS" | tee "$work/hash" | zstd -dc | tee "$work/players.fifo" | python src/checkpoint_extended.py extract --store "$work/checkpoint" --source "https://database.lichess.org/standard/lichess_db_standard_rated_2026-01.pgn.zst"
  else
    # Legacy direct-stream mode: retained for reproducibility, not the retry.
    python "$P/stream_once.py" results/provenance/archive_plan.json | tee "$work/hash" | zstd -dc | tee "$work/players.fifo" | python src/checkpoint_extended.py extract --store "$work/checkpoint" --source "https://database.lichess.org/standard/lichess_db_standard_rated_2026-01.pgn.zst"
  fi
  wait "$hashpid";wait "$playerpid"
  cp out_stream.sha256 out/stream.sha256
  python src/checkpoint_extended.py finalize --store "$work/checkpoint" --expected ""
  python src/checkpoint_extended.py merge --store "$work/checkpoint"
  cp out/{counts.csv,extended_hist.csv,checkpoint_manifest.json,stream.sha256,audit_result.txt} target/
  [[ "$(cat target/audit_result.txt)" == "Parser audit passed: 20000 games" ]]
else
  # Use existing September compressed chunks; do not download archive from Lichess again.
  mkdir -p "$work/plan"
  gh run download 49868527002 --repo "$GITHUB_REPOSITORY" --name archive-plan --dir "$work/plan"
  cp "$work/plan/archive_plan.json" results/provenance/archive_plan.json
  gh run download 49868527002 --repo "$GITHUB_REPOSITORY" --name replication-49868527002 --dir target
  python src/range_archive.py stream --plan "$work/plan/archive_plan.json" --repo "$GITHUB_REPOSITORY" --runs 49868527002 | tee "$work/hash" | zstd -dc | cat > "$work/players.fifo"
  wait "$hashpid";wait "$playerpid"
  [[ "$(cut -d' ' -f1 out_stream.sha256)" == "1de8eb64fed443f4be310c779e8d60a13bcfc6e3b104bcb39a018eb056edec89" ]]
  [[ "$(sha256sum target/extended_hist.csv | cut -d' ' -f1)" == "3a4cc3410f67d19f6e3ec7f8ec0cbd5821535a014d41a0a2cc56244d9de37bf2" ]]
fi
sed -n 's/^PHASE_J_RECEIPT //p' "$work/player.log" > "$work/receipt.json"
python - "$work/receipt.json" <<'PY'
import json,sys
r=json.load(open(sys.argv[1])); m=json.load(open('target/checkpoint_manifest.json'))
assert r['raw']==m['total'] and r['selected']>0 and r['groups']==49
assert m['compressed_sha256']==open('out_stream.sha256').read().split()[0]
PY
python "$P/phase_j.py" evaluate "$pred" target/extended_hist.csv "$work/players" results/phase_j "$work/receipt.json"
cp target/{checkpoint_manifest.json,stream.sha256,counts.csv,audit_result.txt} results/provenance/
sha256sum target/extended_hist.csv > results/provenance/extended_hist.sha256
git rev-parse HEAD > results/provenance/code_commit.txt
# Publish aggregate histogram in January only as gzip; contains no IDs. No raw player output.
if [[ "$mode" == jan ]]; then
  gzip -n -c target/extended_hist.csv > results/provenance/extended_hist.csv.gz
  rc_i=0;rc_ab=0
  python research_support/phase_i/evaluate_forward.py target/extended_hist.csv "$pred" results/phase_i --expected-sha256 "$(sha256sum target/extended_hist.csv | cut -d' ' -f1)" --label 2026-01 || rc_i=$?
  python "$P/evaluate_january_ab.py" target original/results/part_b_frozen.json locked/results predictions/part_c_intervals.csv results/ab || rc_ab=$?
  printf 'phase_i_exit=%s\na_b_exit=%s\n' "$rc_i" "$rc_ab" | tee results/provenance/evaluation_status.txt
fi
rm -rf "$work/players"

