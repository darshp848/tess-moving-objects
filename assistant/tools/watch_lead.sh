#!/usr/bin/env bash
# Exit with one line when the cloud run needs attention: a gate file appears, or pushes stop.
# Usage: watch_lead.sh <file to wait for> <stall minutes>
want="$1"; stall_min="$2"
repo=repos/darshp848/tess-moving-objects
start=$(date -u +%s); fails=0
while true; do
  last=$(gh api "$repo/commits?sha=lead&per_page=1" --jq '.[0].commit.committer.date' 2>/dev/null)
  [[ "$last" =~ ^20[0-9]{2}-[0-9]{2}-[0-9]{2}T ]] || last=""   # gh prints error JSON to stdout on 404
  if [ -z "$last" ]; then
    fails=$((fails + 1)); [ "$fails" -ge 10 ] && { echo "CANNOT READ GITHUB: 10 failed reads in a row"; exit 0; }
    sleep 120; continue   # a failed read says nothing about the run
  else
    ref=$(date -u -d "$last" +%s); fails=0
    if gh api "$repo/contents/$want?ref=lead" --jq .name >/dev/null 2>&1; then
      echo "FOUND $want, last push $last"; exit 0
    fi
  fi
  now=$(date -u +%s); [ "$ref" -lt "$start" ] && ref=$start
  if [ $((now - ref)) -gt $((stall_min * 60)) ]; then
    echo "STALL: no push to lead for $stall_min min (last: ${last:-none}, failed reads: $fails)"; exit 0
  fi
  sleep 120
done
