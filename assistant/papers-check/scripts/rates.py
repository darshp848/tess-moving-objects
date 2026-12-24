"""Speeds of the known objects, V50 by speed and by distance, bright objects missed."""
import json, numpy as np
from pathlib import Path
from scipy.optimize import minimize
rows = json.load(open(Path(__file__).parent / 'known_rows.json'))


def fit(v, h):
    def L(p):
        c = 1 / (1 + np.exp(-np.clip(p[2], -30, 30))); q = np.clip(c / (1 + np.exp(np.clip((v - p[0]) / np.exp(p[1]), -50, 50))), 1e-9, 1 - 1e-9)
        return -(h * np.log(q) + (1 - h) * np.log(1 - q)).sum()
    b = min((minimize(L, [a, -1.2, 2.5], method='Nelder-Mead', options=dict(maxiter=4000)) for a in (21.5, 22, 22.5)), key=lambda r: r.fun)
    c = 1 / (1 + np.exp(-np.clip(b.x[2], -30, 30))); return b.x[0] + np.exp(b.x[1]) * np.log(max(2 * c - 1, 1e-9)), c


rng = np.random.default_rng(2)


def rep(n, s):
    v = np.array([x[1] for x in s]); h = np.array([x[2] >= 7.5 for x in s], float)
    if len(v) < 25: print(n, len(v), 'too few'); return
    B = [fit(v[q], h[q])[0] for q in (rng.integers(0, len(v), len(v)) for _ in range(60))]; f = fit(v, h); b = v < 21
    print(f'{n}: n {len(v)}, V50 {f[0]:.2f} +- {np.std(B):.2f}, ceiling {f[1]:.2f}, brighter than 21: {int(h[b].sum())} of {b.sum()}')


for m in ('slow', 'fast'):
    s = [x for x in rows if x[0] == m]; r = np.array([x[3] for x in s]); print(m, 'speed percentiles 2 10 50 90 98', np.percentile(r, [2, 10, 50, 90, 98]).round(1), 'distance', np.percentile([x[4] for x in s], [2, 10, 50, 90, 98]).round(1))
S = [x for x in rows if x[0] == 'slow']; F = [x for x in rows if x[0] == 'fast']
for a, b in ((2.7, 3.7), (3.7, 4.7), (4.7, 6.4)): rep(f'slow {a}-{b}', [x for x in S if a <= x[3] < b])
for a, b in ((5.6, 8), (8, 12), (12, 18.4)): rep(f'fast {a}-{b}', [x for x in F if a <= x[3] < b])
rep('fast, r under 30', [x for x in F if x[4] < 30]); rep('fast, r 4.5 to 6 (Trojans, Hildas)', [x for x in F if x[4] < 6]); rep('fast, r 6 to 30', [x for x in F if 6 <= x[4] < 30])
