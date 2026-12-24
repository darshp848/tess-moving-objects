#!/bin/bash
# Known-object check of one finished field with worker D's tool.  vet_field.sh sSSSS_C_D CODE_DIR D_TOOL_DIR D_DATA
# Writes results/part-b/sSSSS_C_D_{known,slow_known}.json and prints forward peaks from z 7.0, reversed from 7.5.
n=$1; code=$2; dt=$3; data=$4; repo=$(cd "$(dirname "$0")/../.." && pwd); cd "$code" || exit 1
for m in "" _slow; do
  d=data/small/$n; [ -f "$d/meta.json" ] || d=data/$n; r=results/part-b/$n$m.json; [ -f "$r" ] || continue
  NUMBA_NUM_THREADS=1 nice /home/user/venv/bin/python "$dt/field_check.py" "$data" "$r" "$d" 7.0 2>&1 | grep -E '^(fwd|rev)|Error' | sed "s/^/$n$m /" | cut -c1-600
  cp "results/part-b/$n${m}_known.json" "$repo/results/part-b/" 2>/dev/null
done
