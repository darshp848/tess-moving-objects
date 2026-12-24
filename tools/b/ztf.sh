#!/bin/bash
# ztf.sh FIELD X Y VX VY [more peak_check options]   e.g. ztf.sh s0003_1_4 580.4 1806.8 12.24 2.12
cd "$(dirname "$0")/../.."; IFS=_ read -r s c k <<< "${1#s}"; T=$(python3 -c "import json;print(json.load(open('results/part-b/$1.json'))['tref'])"); f=$1; shift
timeout 170 ${PY:-/home/user/venv/bin/python} tools/b/peak_check.py $((10#$s)) $c $k "${@:1:4}" $T --epos 20 --evel 1 "${@:5}" 2>/dev/null | tail -1 | python3 -c "import json,sys;d=json.loads(sys.stdin.read());t=d.pop('track',[]);print('$f $*',d,'per image',[q[3] for q in t])"
