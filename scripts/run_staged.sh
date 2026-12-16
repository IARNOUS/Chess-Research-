#!/usr/bin/env bash
set -euo pipefail
month="${1:-2026-11}"
plan="${2:?plan JSON required}"
[[ "$month" =~ ^[0-9]{4}-[0-9]{2}$ ]]
mkdir -p out build
g++ -std=c++17 -O3 src/parse_extended.cpp -o build/parse_extended
branch="checkpoint-v2-$month"
store="$(mktemp -d)/store"
git config user.name "Chess Research checkpoint bot"
git config user.email "41898282+github-actions[bot]@users.noreply.github.com"
if git ls-remote --exit-code --heads origin "refs/heads/$branch" >/dev/null; then
  git fetch origin "refs/heads/$branch"
  git worktree add --detach "$store" FETCH_HEAD
else
  git worktree add --detach "$store" HEAD
  git -C "$store" switch --orphan "$branch"
fi
url="https://database.lichess.org/standard/lichess_db_standard_rated_${month}.pgn.zst"
python -c 'import json,sys; assert json.load(open(sys.argv[1]))["url"]==sys.argv[2]' "$plan" "$url"
if [[ ! -f "$store/complete.json" ]]; then
  fifo="$(mktemp -d)/hash"
  mkfifo "$fifo"
  trap 'rm -f "$fifo"' EXIT
  sha256sum < "$fifo" > out/stream.sha256 &
  hashpid=$!
  if [[ -n "${ARCHIVE_ROOT:-}" ]]; then
    stream=(python src/range_archive.py stream --plan "$plan" --root "$ARCHIVE_ROOT")
  else
    stream=(python src/range_archive.py stream --plan "$plan" --repo "$GITHUB_REPOSITORY" --runs "$ARCHIVE_RUNS")
  fi
  "${stream[@]}" | tee "$fifo" | zstd -dc | python src/checkpoint_extended.py extract --store "$store" --branch "$branch" --source "$url"
  wait "$hashpid"
  python src/checkpoint_extended.py finalize --store "$store" --branch "$branch" --expected "${EXPECTED_SHA256:-}"
fi
python src/checkpoint_extended.py merge --store "$store"
if [[ -n "${EXPECTED_SHA256:-}" ]]; then
  [[ "$(cut -d' ' -f1 out/stream.sha256)" == "$EXPECTED_SHA256" ]]
fi
git rev-parse HEAD > out/commit.txt
git -C "$store" rev-parse HEAD > out/checkpoint_commit.txt
cp "$plan" out/archive_plan.json
python src/theory.py out
if [[ "$month" == 2026-11 ]]; then python src/analyze.py out; fi
