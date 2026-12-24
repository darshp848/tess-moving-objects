#!/bin/bash
# usage: run_fetch.sh NAME  -> bands of the four CCDs (own CCD with all frames where the track crosses an output edge)
cd "$(dirname "$0")"; S=/tmp/claude-0/-home-user-tess-moving-objects/e10fe077-4a75-5228-b0cb-12b4d2989204/scratchpad
$S/venv/bin/python - $1 <<'P' | while read c; do $S/venv/bin/python fetch.py $c || true; done
import sys; sys.argv = ['x', sys.argv[1]]
from common import *
n = sys.argv[1]; s, own = OBJ[n][:2]; P = Path_(n); q = P(np.linspace(P.tref - P.half, P.tref + P.half, 300)); q = q[(q > -.5).all(1)]
lo, hi = q[:, 1].min() - 26, q[:, 1].max() + 26; m = int(np.ceil((hi - lo) / 32)) * 32; y0 = int(max(0, (lo + hi) / 2 - m / 2)); y0 = min(y0, 2048 - m)
cross = len(set(ridx(q[:, 0])[0].tolist())) > 1
for c in (1, 2, 3, 4): print(n, s, c, y0, y0 + m, 'all' if cross and c == own else 'hourly', 8 if not cross else 4)
P
