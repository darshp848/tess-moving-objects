#!/bin/bash
# runs known_check.py and recovery.py on every finished field (both ranges) that has no check yet
cd "$(dirname "$0")/.."; PY=${PY:-python3}
while true; do
  for f in results/part-p/s*_slow.json; do
    n=$(basename "$f" _slow.json); [ -f "results/part-p/$n.json" ] || continue
    grep -q "$n done" survey-p/logs/desk.done 2>/dev/null && continue
    set -- $(echo "$n" | sed 's/^s0*//; s/_/ /g'); nice -n 10 $PY survey-p/known_check.py "$@" > "/home/user/plog/desk_$n.log" 2>&1; nice -n 10 $PY survey-p/recovery.py "$@" >> "/home/user/plog/desk_$n.log" 2>&1
    echo "$n done $(date -u +%H:%M)" >> survey-p/logs/desk.done; echo "$n checked"
  done; sleep 10
done
