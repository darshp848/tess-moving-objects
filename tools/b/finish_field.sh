#!/bin/bash
# Wait for new finished fields, vet them, renew the status table, push.  finish_field.sh SCRATCH SECONDS
S=$1; end=$((SECONDS+$2)); cd "$(dirname "$0")/../.." || exit 1; touch $S/vetted
while [ $SECONDS -lt $end ]; do
  for n in $(grep -oE 'done s[0-9_]+' $S/part.log | cut -d' ' -f2); do
    grep -qx $n $S/vetted && continue
    echo "== $n"; grep -A12 "done $n" $S/part.log | grep -E 'FIELD' | cut -c1-330; bash tools/b/vet_field.sh $n $S/lead $S/D/tools/d /home/user/tess_cache/D | awk '{split($0,a,"z "); z=a[2]+0} z>=7.5 || /MATCH/' | cut -c1-260; echo $n >> $S/vetted; new=1
  done
  if [ "$new" ]; then
    python3 - "$(date -u +%H:%M)" <<'P'
import subprocess, sys, re
s = open('STATUS-B.md').read(); s = re.sub(r'Updated \d\d:\d\d UTC', f'Updated {sys.argv[1]} UTC', s); i = s.index('## Peaks at z 7.5') if '## Peaks at z 7.5' in s else s.index('## Results so far')
open('STATUS-B.md', 'w').write(s[:i] + '## Results so far\n' + subprocess.run([sys.executable, 'tools/b/summary.py'], capture_output=True, text=True).stdout)
P
    git add -A STATUS-B.md results/part-b tools; git commit -qm "Worker B: vetting and status

Co-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>
Claude-Session: https://claude.ai/code/session_01T1ZLNCmooV41UPb32NcZwP"; git push -q origin HEAD:survey-b || echo PUSHFAIL; exit 0
  fi
  pgrep -f run_part.py > /dev/null || { echo "RUNNER STOPPED"; tail -5 $S/part.log; exit 1; }
  sleep 10
done; date -u; tail -1 $S/part.log
