"""planted_sum.py KEY.json SCREEN.json WIDE.json PAIRS.json WIDEFIT.json OUT.json"""
import sys, json; from collections import Counter
I, A, B, P, F = (json.load(open(f)) for f in sys.argv[1:6]); out = {}; J = {(r['ours'], r['name']): r for r in P}
for k in sorted({v['object'] for v in I.values()}):
    mine = {n for n, v in I.items() if v['object'] == k}; r = A[k]['lists']['planted_itf']; g = {x['key'] for x in r['kept']} & mine; near = {x['key'] for x in r['close_but_other_motion']} & mine; q = dict(planted=len(mine), first_screen=len(g), missed_by_motion_only=len(near - g)); T = {n for n in mine if n in g or A[k]['S_arcsec'] and True}
    q['joint_fits'] = dict(Counter(J[k, n]['verdict'] for n in g if (k, n) in J)); lost = sorted(mine - g); q['not_kept'] = [(round(2000 + (I[n]['jd'] - 2451545) / 365.25, 1), I[n]['station']) for n in lost][:60]
    if k in B: w = {x['key'] for x in B[k]['lists']['planted_itf']['kept']} & mine; f = {x['key'] for x in F[k]['planted_itf']['passes']}; q.update(wide_screen=len(w), wide_joint_fit_passes=len(f & mine), wide_not_kept=[(round(2000 + (I[n]['jd'] - 2451545) / 365.25, 1), I[n]['station']) for n in sorted(mine - w)])
    out[k] = q; print(k, json.dumps(q))
json.dump(out, open(sys.argv[6], 'w'), indent=0)
