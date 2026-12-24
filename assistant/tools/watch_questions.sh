#!/usr/bin/env bash
# Exit with one line when a cloud run needs the assistant in the app: a question for Astra without an answer, a new alert
# from the checker, or GitHub cannot be read. One light fetch each 5 minutes. Stops after the run's end (21:15 UTC, 24 Dec 2026).
# Usage: watch_questions.sh [unix time of the last alert already handled]
cd "./tess-moving-objects" || { echo "NO CLONE"; exit 1; }
seen="${1:-0}"; end=$(date -u -d "2026-12-24T21:15:00Z" +%s); fails=0
while [ "$(date -u +%s)" -lt "$end" ]; do
  if git fetch -q origin 2>/dev/null; then fails=0; else fails=$((fails + 1)); fi
  [ "$fails" -ge 6 ] && { echo "CANNOT READ GITHUB for 30 minutes"; exit 0; }
  for b in $(git for-each-ref --format='%(refname:lstrip=3)' refs/remotes/origin | grep -v -E '^(HEAD|main)$'); do
    q=$(git log -1 --format=%ct "origin/$b" -- QUESTION-FOR-ASTRA.md); a=$(git log -1 --format=%ct "origin/$b" -- ANSWER-FROM-ASTRA.md)
    if [ -n "$q" ] && [ "$q" -gt "${a:-0}" ] && git cat-file -e "origin/$b:QUESTION-FOR-ASTRA.md" 2>/dev/null; then echo "QUESTION on $b"; exit 0; fi
  done
  w=$(git log -1 --format=%ct origin/checker -- ALERT.md 2>/dev/null)
  if [ -n "$w" ] && [ "$w" -gt "$seen" ]; then echo "ALERT from the checker, commit time $w"; exit 0; fi
  sleep 300
done
echo "END of the run's time, nothing open"
