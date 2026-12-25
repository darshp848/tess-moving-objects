#!/bin/bash
# All screens of job 1 for one orbit file, one command:
#   run_all.sh ORBITS.json POSITIONS.json WORK OUT     (needs $PY and $Q_DL; WORK holds the prepared lists, see lists.sh; OUT is a new folder)
# ORBITS: layout of ours0.json (keys A33, A34, A35 are used). About 15 minutes with two processes.
K=$(dirname $(readlink -f $0)); O=$(readlink -f $1); P=$(readlink -f $2); W=$(readlink -f $3); mkdir -p $4; R=$(readlink -f $4); cd $W; export NUMBA_NUM_THREADS=2 OPENBLAS_NUM_THREADS=1; N=${COPIES:-200}
say(){ echo "$(date -u +%H:%M:%S) $*"; }
$PY -c "import json; d=json.load(open('$O')); json.dump({k: d[k] for k in ('A33','A34','A35')}, open('$R/o.json','w'))"; L="itf.npz cmt.npz unn.npz new.npz sift.npz giorgi.npz circ.npz sky.npz"
say places; $PY $K/region.py $R/o.json $R/region.json > $R/region.txt; $PY $K/screen_pos.py $R/o.json $R/pos.json $N $L > $R/pos.txt
say pairs; $PY $K/pairs.py $R/o.json $R/pos.json $R/pairs.json $P $W > $R/pairs.txt
say orbits; $PY $K/screen_orb.py $R/o.json $R/orb_mpc.json $N mpc > $R/orb_mpc.txt; $PY $K/screen_orb.py $R/o.json $R/orb_jpl.json $N jpl.csv > $R/orb_jpl.txt; $PY $K/screen_orb.py $R/o.json $R/orb_gio.json $N gio_orb.csv > $R/orb_gio.txt
say own dates; $PY $K/own_dates.py $R/o.json $P $R/own.json jpl.csv gio_orb.csv sky_orb.csv > $R/own.txt 2>&1
say wide; $PY $K/wide.py $R/o.json A34 $P $R/wide.json 100 $L > $R/wide.txt; $PY $K/wide_fit.py $R/o.json A34 $P $R/wide_fit.json 100 itf.npz > $R/wide_fit.txt; $PY $K/pairs.py $R/o.json $R/wide.json $R/wide_pairs.json $P $W > $R/wide_pairs.txt
say comets; $PY $K/comets.py $R/o.json $P $R/comets.json jpl.csv gio_orb.csv > $R/comets.txt; $PY $K/planes.py $R/o.json jpl.csv gio_orb.csv sky_orb.csv circ_orb.csv rare_orb.csv > $R/planes.txt
say nearest; $PY $K/nearest.py $R/o.json $R/nearest.json $P $W $($PY $K/near_list.py $R/orb_mpc.json $R/orb_jpl.json $R/orb_gio.json $R/comets.json) > $R/nearest.txt 2>&1
say nights left out; $PY $K/leave_out.py $P $R/o.json $R/leave_out.json $R/left.json > $R/leave_out.txt; [ $(stat -c %s $R/left.json) -gt 5 ] && $PY $K/screen_pos.py $R/left.json $R/left_pos.json 0 $L > $R/left_pos.txt && $PY $K/pairs.py $R/left.json $R/left_pos.json $R/left_pairs.json $P $W > $R/left_pairs.txt
say planted; $PY $K/planted.py $R/o.json itf.npz planted_itf.npz $R/planted_key.json 40 && $PY $K/screen_pos.py $R/o.json $R/planted_pos.json 0 planted_itf.npz > /dev/null && $PY $K/wide.py $R/o.json A34 $P $R/planted_wide.json 0 planted_itf.npz > /dev/null && $PY $K/wide_fit.py $R/o.json A34 $P $R/planted_fit.json 0 planted_itf.npz > /dev/null && $PY $K/pairs.py $R/o.json $R/planted_pos.json $R/planted_pairs.json $P $W > /dev/null; $PY $K/planted_sum.py $R/planted_key.json $R/planted_pos.json $R/planted_wide.json $R/planted_pairs.json $R/planted_fit.json $R/planted_sum.json > $R/planted_sum.txt; rm -f planted_itf.npz
say collect; $PY $K/collect.py $R $R/small; say done
