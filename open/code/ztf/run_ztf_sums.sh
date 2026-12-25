#!/bin/bash
# sums in the given order; a signal whose cutouts are not ready is passed over and tried again in the next round
cd $S/ztf
for round in $(seq 200); do for no in $(cat order.txt); do
  [ -f res/${no}_32.json ] && continue; [ -f res/$no.failed ] && continue; [ -f cut/$no.done ] || continue
  mkdir lock/$no 2>/dev/null || continue
  python3 -u $R/code/ztf/zsum.py $no 32 >> sum.log 2>&1 || touch res/$no.failed; continue 2
done; sleep 10; done
