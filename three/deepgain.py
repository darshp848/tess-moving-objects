"""Gain with a lower first line, planted objects only: python -m three.deepgain LINE"""
import sys, json, numpy as np
from three.evaluate import *
from three.rules import passes
A = J('../../data/s0019_1_4/summary_inj.json')['fwd']; a = best(A, Tr[0]); b, c = [best(J(f'blind_s{s:04d}.json'), t) for s, t in ((59, Tr[1]), (73, Tr[2]))]; P = (a >= 6.5) & (np.maximum(b, c) >= 6.5); D0, D1 = J('plant.json'), J('plantdeep.json'); rng = np.random.default_rng(5); K = [rng.integers(n, size=n) for _ in range(300)]; v0 = v50(P, V)[0]; b0 = np.array([v50(P[k], V[k])[0] for k in K])
for L in map(float, sys.argv[1:]):
    for seg in (True, False):
        f0, _ = triple(D0, lambda v: passes(v, L, seg=seg)); 
        for lo in (6., 5.5, 5.):
            f = f0 | triple([d for d in D1 if d['z'] >= lo], lambda v: passes(v, L, seg=seg))[0]; o = []
            for nm, g in (('alone', f), ('with the present rule', f | P)): d = np.array([v50(g[k], V[k])[0] for k in K]) - b0; o.append(f'{nm}: {g.sum()} found, V50 {v50(g, V)[0]:.3f}, gain {v50(g, V)[0]-v0:+.3f} +- {np.nanstd(d):.3f}')
            print(f'line {L} segments test {seg} first line {lo}:', ' | '.join(o), flush=True)
