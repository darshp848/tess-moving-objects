#!/bin/bash
# run2.sh FOLDER_OF_ADDED OUTFOLDER NAMEPREFIX  : everything for part 2
cd $WORK; PY=python; export SPLITS=$WORK/tools-1/tools SPLITS_CACHE=$CACHE CODE=$WORK/mpc-final-2/mpc-final-2/code OMP_NUM_THREADS=1; mkdir -p $2
one(){ f=$1/$3$4.psv; [ -f $f ] || return; o=$2; n=$4
$PY code/part2.py $REPO/assistant/report/mpc-final/TMOA$n.psv $f compare.json second-2/second-2/positions.json headers.json arcs-1/arcs/positions.json $o/all$n.psv $o/check$n.json > $o/check$n.log 2>&1
$PY $CODE/run_splits.py $o/all$n.psv $o/s$n.json > $o/s$n.log 2>&1
ep=$($PY -c "import json;print(json.load(open('$o/s$n.json'))['epoch_jd_tdb'])")
$PY $CODE/shift10.py $CODE $o/all$n.psv $o/s$n.json $o/g$n.json > $o/g$n.log 2>&1 &
for e in cartesian; do timeout 170 $LAYUP_PYTHON $CODE/run_layup.py $o/all$n.psv $o/l$n.json $ep $e $o/s$n.json > $o/l$n.log 2>&1; done; wait; }
for n in 19 32 05 24; do one $1 $2 $3 $n & done; wait
tail -n 12 $2/check*.log; tail -n 1 $2/s*.log $2/l*.log | cut -c1-330; cat $2/g*.log | cut -c1-420
