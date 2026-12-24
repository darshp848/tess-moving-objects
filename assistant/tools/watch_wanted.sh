#!/usr/bin/env bash
# Exit with one line when a cloud session asks for something from NOIRLab's archive (WANTED.md), or when one of the three normal cloud
# sessions has pushed nothing 45 minutes after the start. One light fetch each 4 minutes. Usage: watch_wanted.sh [time of the last one handled]
cd "./tess-moving-objects" || { echo "NO CLONE"; exit 1; }
seen="${1:-0}"; from=$(date -u +%s); end=$(date -u -d "2026-12-24T19:30:00Z" +%s)
while [ "$(date -u +%s)" -lt "$end" ]; do
  git fetch -q origin 2>/dev/null
  for b in $(git for-each-ref --format='%(refname:lstrip=3)' refs/remotes/origin | grep -v -E '^(HEAD|main)$'); do
    w=$(git log -1 --format=%ct "origin/$b" -- WANTED.md 2>/dev/null); [ -n "$w" ] && [ "$w" -gt "$seen" ] && { echo "WANTED on $b, commit time $w"; exit 0; }
  done
  for b in archive-hunt survey-m survey-n; do
    git rev-parse -q --verify "origin/$b" >/dev/null || { [ $(( $(date -u +%s) - from )) -gt 2700 ] && { echo "MISSING: $b has pushed nothing in 45 minutes"; exit 0; }; }
  done
  sleep 240
done
echo "END of the watch"
