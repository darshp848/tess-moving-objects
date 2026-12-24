#!/bin/bash
# keep the largest version seen of each ZTF cutout file (two of my download loops write the same names)
cd /home/user/data/fu/review_s7/ztf
for i in $(seq 1 400); do
  for t in A B C D; do
    if [ -f cut_$t.pkl ]; then a=$(stat -c %s cut_$t.pkl); b=$(stat -c %s keep_$t.pkl 2>/dev/null || echo 0); if [ "$a" -gt "$b" ]; then cp cut_$t.pkl keep_$t.tmp && mv keep_$t.tmp keep_$t.pkl; fi; fi
  done; sleep 10
done
