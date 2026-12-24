#!/bin/sh
# measures every chip whose three files are there and that has no result yet; three at a time. Usage: runall.sh WORKDIR
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
python3 - "$1" <<'P' | xargs -r -P 3 -n 1 python3 meas.py "$1"
import json,sys,os
W=sys.argv[1]
for k,t in sorted({(o['key'],f"{o['expnum']}-{o['chip']}") for o in json.load(open(W+'/dat/list.json')) if not o['before']}):
    if all(os.path.exists(W+f'/img/{q}_{t}.fits') for q in('im','dq','iv')) and not os.path.exists(W+f'/dat/res_{k}.json'): print(k)
P
