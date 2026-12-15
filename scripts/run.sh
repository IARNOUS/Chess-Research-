#!/usr/bin/env bash
set -euo pipefail
month=${1:-2026-11}
out=${2:-out}
[[ "$month" =~ ^[0-9]{4}-[0-9]{2}$ ]]
mkdir -p "$out" build
g++ -std=c++17 -O3 -Wall -Wextra src/parse.cpp -o build/parse
url="https://database.lichess.org/standard/lichess_db_standard_rated_${month}.pgn.zst"
printf '%s\n' "$url" > "$out/source_url.txt"
git rev-parse HEAD > "$out/commit.txt"
# Compute compressed-stream digest without storing the archive. Fail on a
# broken download, decoder error or parser error. No automatic stream retry.
fifo=$(mktemp -u)
mkfifo "$fifo"
trap 'rm -f "$fifo"' EXIT
sha256sum < "$fifo" > "$out/stream.sha256" &
hashpid=$!
curl --fail --location --silent --show-error "$url" | tee "$fifo" | zstd -dc | build/parse "$out"
wait "$hashpid"
if [[ -n "${EXPECTED_SHA256:-}" ]]; then
  actual=$(cut -d' ' -f1 "$out/stream.sha256")
  [[ "$actual" == "$EXPECTED_SHA256" ]]
fi
python src/audit.py "$out"
rm "$out/audit.pgn" "$out/audit.tsv"
python src/theory.py "$out"
python src/analyze.py "$out"
