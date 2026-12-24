#!/usr/bin/env bash
# Exit with one line when the helper sessions need a look: a new alert from the reviewer, a cloud result on the 2025 image, a helper
# branch that never appeared (25 minutes after the start), or no push for 80 minutes. The app's own commits (local time zone) are ignored.
# One light fetch each 5 minutes. Usage: watch_fable.sh [time of the last alert handled]
cd "./tess-moving-objects" || { echo "NO CLONE"; exit 1; }
seen="${1:-0}"; end=$(date -u -d "2026-12-24T19:50:00Z" +%s); fails=0; from=$(date -u +%s)
while [ "$(date -u +%s)" -lt "$end" ]; do
  if git fetch -q origin 2>/dev/null; then fails=0; else fails=$((fails + 1)); fi
  [ "$fails" -ge 6 ] && { echo "CANNOT READ GITHUB for 30 minutes"; exit 0; }
  now=$(date -u +%s)
  a=$(git log -1 --format=%ct origin/fable-review -- ALERT-FABLE.md 2>/dev/null)
  [ -n "$a" ] && [ "$a" -gt "$seen" ] && { echo "ALERT from fable-review, commit time $a"; exit 0; }
  for b in lead fable-review; do
    r=$(git log --since="@$((from - 600))" --format='%cI %h %s' "origin/$b" 2>/dev/null | grep -E '^[^ ]*Z ' | grep -i -E 'june 2025|2025 (image|chip|decam)|250601|peak 3.*2025' | head -1)
    [ -n "$r" ] && { echo "RESULT on the 2025 image, on $b: $r"; exit 0; }
  done
  for b in fable-followup fable-review survey-h survey-j fable-followup-2 known-desk linker; do
    p=$(git log -1 --format=%ct "origin/$b" 2>/dev/null)
    if [ -z "$p" ]; then [ $((now - from)) -gt 1800 ] && { echo "MISSING: $b has not appeared"; exit 0; }
    else [ $((now - (p > from ? p : from))) -gt 4800 ] && { echo "STALL: no push on $b for 80 minutes"; exit 0; }; fi
  done
  sleep 300
done
echo "END: the helper sessions' time is over"
