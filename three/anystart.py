"""Planted objects only: start from the peaks of any of the three sectors. python -m three.anystart LINE..."""
import sys, json, numpy as np
from three.evaluate import *
from three.rules import passes
A = best(J('../../data/s0019_1_4/summary_inj.json')['fwd'], Tr[0]); b, c = [best(J(f'blind_s{s:04d}.json'), t) for s, t in ((59, Tr[1]), (73, Tr[2]))]; P = (A >= 6.5) & (np.maximum(b, c) >= 6.5); two = (A >= 6.5).astype(int) + (b >= 6.5) + (c >= 6.5) >= 2
D = [J('plant.json'), J('start_59.json'), J('start_73.json')]
for d in D[1:]:
    for q in d:
        for v in q['res']: v['places'].sort(key=lambda p: p['sector'])
rng = np.random.default_rng(5); K = [rng.integers(n, size=n) for _ in range(300)]


def hit(D, l):
    f = np.zeros(n, bool); xy = [np.array([[t['x'], t['y'], t['vx'], t['vy']] for t in T]) for T in Tr]
    for d in D:
        for v in d['res']:
            if not passes(v, l): continue
            g = np.ones(n, bool)
            for k in range(3): p = np.r_[v['places'][k]['xy'], v['places'][k]['v']]; g &= (np.hypot(*(xy[k][:, :2] - p[:2]).T) < 3) & (np.hypot(*(xy[k][:, 2:] - p[2:]).T) < .35)
            f |= g
    return f


V0 = {}
for nm, g in (('first and one later 6.5', P), ('any two 6.5', two)): V0[nm] = v50(g, V)[0], np.array([v50(g[k], V[k])[0] for k in K]); print(nm, g.sum(), round(V0[nm][0], 3))
for l in map(float, sys.argv[1:]):
    f1 = hit(D[0], l); f2 = f1 | hit(D[1], l); f = f2 | hit(D[2], l)
    for nm, g in (('start S19', f1), ('start S19 or S59', f2), ('start any', f), ('start any or any two 6.5', f | two)):
        x = np.array([v50(g[k], V[k])[0] for k in K]); print(f'line {l} {nm:26} {g.sum()} found V50 {v50(g, V)[0]:.3f} ', '  '.join(f'against {q}: {v50(g, V)[0]-V0[q][0]:+.3f} +- {np.nanstd(x-V0[q][1]):.3f}' for q in V0), flush=True)
