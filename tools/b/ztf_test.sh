#!/bin/bash
# The ZTF test of one peak: whole stack, even and odd images, two sets of injections.
# ztf_test.sh SEC CAM CCD X Y VX VY BTJD DMIN DMAX DAYS RMAG1 RMAG2 LOG
cd "$(dirname "$0")/../.."; L=${14}; : > $L; PY=${PY:-/home/user/venv/bin/python}
r() { timeout 900 $PY tools/b/peak_check.py "${@}" 2>>$L.err | tail -1 | python3 -c "import json,sys;d=json.loads(sys.stdin.read());t=d.pop('track',[]);print(sys.argv[1],d,[q[3] for q in t])" "$TAG" >> $L 2>>$L.err; }
B=($1 $2 $3 $4 $5 $6 $7 $8 --dist $9 ${10} --epos 12 --evel 0.5 --days ${11} --nmax 200)
TAG=all r "${B[@]}"; TAG=even r "${B[@]}" --skip 0 2 & TAG=odd r "${B[@]}" --skip 1 2 & wait
TAG="inject ${12}" r "${B[@]}" --inject ${12} & TAG="inject ${13}" r "${B[@]}" --inject ${13} & wait; echo finished >> $L
