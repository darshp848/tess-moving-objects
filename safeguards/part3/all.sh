#!/bin/bash
# waits for the bands of each field, runs the tests, deletes the bands. usage: all.sh NAME...
cd "$(dirname "$0")"; S=/tmp/claude-0/-home-user-tess-moving-objects/e10fe077-4a75-5228-b0cb-12b4d2989204/scratchpad
for n in "$@"; do
  until ls $S/dl3/${n}_{1,2,3,4}.npz >/dev/null 2>&1; do sleep 5; done; sleep 3
  OMP_NUM_THREADS=2 $S/venv/bin/python g12.py $n && echo "OK $n $(date -u +%H:%M)" && mv $S/dl3/${n}_?.npz $S/dl3/old/
done
