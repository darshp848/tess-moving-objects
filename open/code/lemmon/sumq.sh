#!/bin/bash
# sums, one object after the other; waits until its cutouts are complete
export KEEP=${KEEP:-200} KIDS=${KIDS:-24}   # fewer trials than in the ZTF run, to save time; the planted stars go through the same search
for no in "$@"; do
 until [ -f $S/g96/cut/$no/list.json ]; do sleep 5; done
 [ -f $S/g96/res/${no}_45.json ] || nice -n 5 python3 -u gsum.py $no; done
