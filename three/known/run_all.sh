#!/bin/bash
# All screens of job 1 for one orbit file, one command:
#   run_all.sh ORBITS.json POSITIONS.json WORK OUT     (needs $PY and $Q_DL; WORK holds the prepared lists, see lists.sh; OUT is a new folder)
# ORBITS: layout of ours0.json (keys A33, A34, A35 are used), POSITIONS: layout of ../positions.json; both are copied to OUT first. A step whose output is there is not run again, so the same command goes on after a stop.
# OWN=file: take the test of all orbits at our own dates from an earlier run (it takes 10 minutes and hardly depends on the orbit). COPIES: moved copies, default 200.
K=$(dirname $(readlink -f $0)); W=$(readlink -f $3); mkdir -p $4; R=$(readlink -f $4); export NUMBA_NUM_THREADS=2 OPENBLAS_NUM_THREADS=1; N=${COPIES:-200}
say(){ echo "$(date -u +%H:%M:%S) $*"; }
[ -s $R/positions.json ] || cp $2 $R/positions.json; [ -s $R/o.json ] || $PY -c "import json; d=json.load(open('$1')); json.dump({k: d[k] for k in ('A33','A34','A35')}, open('$R/o.json','w'))"
P=$R/positions.json; O=$R/o.json; L="itf.npz cmt.npz unn.npz new.npz sift.npz giorgi.npz circ.npz sky.npz"; cd $W
s(){ f=$R/$1.json; p=$K/$2; shift 2; [ -s $f ] && return; say $(basename $f); $PY $p "$@" > ${f%.json}.txt 2> ${f%.json}.err || { say FAILED $(basename $f); tail -2 ${f%.json}.err; }; }
s region region.py $O $R/region.json
s pos screen_pos.py $O $R/pos.json $N $L
s pairs pairs.py $O $R/pos.json $R/pairs.json $P $W
s orb_mpc screen_orb.py $O $R/orb_mpc.json $N mpc
s orb_jpl screen_orb.py $O $R/orb_jpl.json $N jpl.csv
s orb_gio screen_orb.py $O $R/orb_gio.json $N gio_orb.csv
s wide wide.py $O A34 $P $R/wide.json 100 $L
s wide_fit wide_fit.py $O A34 $P $R/wide_fit.json 100 itf.npz
s wide_orb wide_orb.py $O A34 $P $R/wide_orb.json 20
s wide_pairs pairs.py $O $R/wide.json $R/wide_pairs.json $P $W
s comets comets.py $O $P $R/comets.json jpl.csv gio_orb.csv
$PY $K/planes.py $O jpl.csv gio_orb.csv sky_orb.csv circ_orb.csv rare_orb.csv > $R/planes.txt
mapfile -t A < <($PY $K/near_list.py $R/orb_mpc.json $R/orb_jpl.json $R/orb_gio.json $R/comets.json); s nearest nearest.py $O $R/nearest.json $P $W "${A[@]}"
s leave_out leave_out.py $P $O $R/leave_out.json $R/left.json
if [ $(stat -c %s $R/left.json) -gt 5 ]; then s left_pos screen_pos.py $R/left.json $R/left_pos.json 0 $L; s left_pairs pairs.py $R/left.json $R/left_pos.json $R/left_pairs.json $P $W; fi
if [ ! -s $R/planted_sum.json ]; then
s planted_key planted.py $O itf.npz planted_itf.npz $R/planted_key.json 40; s planted_pos screen_pos.py $O $R/planted_pos.json 0 planted_itf.npz; s planted_wide wide.py $O A34 $P $R/planted_wide.json 0 planted_itf.npz; s planted_fit wide_fit.py $O A34 $P $R/planted_fit.json 0 planted_itf.npz; s planted_pairs pairs.py $O $R/planted_pos.json $R/planted_pairs.json $P $W
s planted_sum planted_sum.py $R/planted_key.json $R/planted_pos.json $R/planted_wide.json $R/planted_pairs.json $R/planted_fit.json $R/planted_sum.json; rm -f planted_itf.npz; fi
[ -n "$OWN" ] && [ ! -s $R/own.json ] && cp $OWN $R/own.json
s own own_dates.py $O $P $R/own.json jpl.csv gio_orb.csv sky_orb.csv
say collect; $PY $K/collect.py $R $R/small; say done
