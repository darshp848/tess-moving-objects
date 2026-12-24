#!/bin/bash
# one round: fetch, link new pairs of lists, look ahead, publish, push.   tools/p/round.sh [procs]
cd "$(dirname "$0")/../.."; export NUMBA_NUM_THREADS=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1; PY=/home/user/venv/bin/python; D=data/linker
git fetch -q origin; rm -f $D/run.new $D/ahead.new
nice -n 5 $PY tools/p/link_all.py $D/run.new ${1:-2} 10 > $D/run.log 2>&1 && mv $D/run.new $D/run.json && nice -n 5 $PY tools/p/ahead.py $D/run.json $D/ahead.new > $D/ahead.log 2>&1 && mv $D/ahead.new $D/ahead.json && git fetch -q origin && nice -n 5 $PY tools/p/publish.py $D/run.json $D/ahead.json > $D/publish.log 2>&1 || { echo ROUND FAILED; tail -n 4 $D/run.log $D/ahead.log $D/publish.log 2>/dev/null; exit 1; }
for q in LINKS.md NEXT-FIELDS.md NEXT-FIELDS-OLD.md BOXES.csv CLAIMS-P.csv STATUS-P.md results/part-linker results/part-p tools/p; do [ -e $q ] && git add $q; done
git commit -qm "Linker round $(date -u +%H:%M) UTC

Co-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>
Claude-Session: https://claude.ai/code/session_01T1ZLNE2DzY9hAV5mvgCsMf"
for i in 1 2 3 4; do git push -q origin linker 2>/dev/null && break; sleep $((2**i)); done; date -u +"round done %H:%M:%S"; cat $D/publish.log; tail -n 1 $D/run.log
