#!/bin/bash
# Runs ZTF tests one after the other. zqueue.sh DIR ; each DIR/NAME.job holds: FIELDNAME MODE X   (nearest forward peak is used)
D=$1; cd "$(dirname "$0")/../.."
while true; do
  j=$(ls $D/*.job 2>/dev/null | head -1); [ -z "$j" ] && { sleep 10; continue; }
  read -r F M X < "$j"; mv "$j" "${j%.job}.run"
  A=$(python3 - "$F" "$M" "$X" <<'P'
import json, sys
f, m, x = sys.argv[1], sys.argv[2], float(sys.argv[3]); d = json.load(open(f'results/part-b/{f}{"" if m == "fast" else "_slow"}.json')); h = min(d['peaks']['fwd'], key=lambda h: (abs(h['x'] - x), -h['z']))
s, c, k = f[1:].split('_'); V = h.get('vet', {}).get('V', 22.2); r = round(V - .5, 1)
print(int(s), c, k, h['x'], h['y'], h['vx'], h['vy'], d['tref'], *((4.5, 45) if m == 'fast' else (10, 80)), 13, r, round(r + .3, 1))
P
); echo "$(date -u +%H:%M) $F $M $X : $A" >> $D/log; bash tools/b/ztf_test.sh $A "${j%.job}.out"; mv "${j%.job}.run" "${j%.job}.done"; echo "$(date -u +%H:%M) finished $F $M $X" >> $D/log
done
