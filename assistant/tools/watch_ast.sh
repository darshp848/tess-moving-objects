#!/bin/bash
# Ends with one line when branch asteroid-control has its result, never appears, or has no push for 45 minutes.
cd "./tess-moving-objects" || exit 1
B=asteroid-control; T0=$(date +%s); last=""; since=$T0
while :; do
  now=$(date +%s); h=$(git ls-remote origin "refs/heads/$B" 2>/dev/null) && ok=1 || ok=0
  if [ $ok = 1 ]; then
    h=${h%%[[:space:]]*}
    if [ -z "$h" ]; then
      [ $((now - T0)) -gt 1500 ] && { echo "NOT STARTED: no branch $B after 25 minutes"; exit 0; }
    else
      [ "$h" != "$last" ] && { last=$h; since=$now; git fetch -q origin "$B:refs/remotes/origin/$B" 2>/dev/null; }
      git ls-tree -r --name-only "origin/$B" 2>/dev/null | grep -q "results/checks/asteroid_control.md" && { echo "RESULT is in on $B ($h)"; exit 0; }
      [ $((now - since)) -gt 2700 ] && { echo "STALL: no push on $B for 45 minutes, last $h"; exit 0; }
    fi
  fi
  [ $((now - T0)) -gt 14400 ] && { echo "watcher ends after 4 hours"; exit 0; }
  sleep 90
done
