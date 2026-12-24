"""All hits of every tile, before the cuts: python speed/raw_hits.py DIR_A DIR_B"""
import json, sys, numpy as np
a, b = sys.argv[1:3]; K = ('z', 'x', 'y', 'vx', 'vy')
for q in ('fast_fwd', 'fast_rev', 'slow_fwd', 'slow_rev'):
    A, B = [json.load(open(f'{d}/peaks_{q}.json')) for d in (a, b)]; n = m = 0; d = 0; alone = []
    for t in A:
        x, y = [np.array([[h[k] for k in K] for h in X[t]['hits']]).reshape(-1, 5) for X in (A, B)]; n += len(x); m += len(y)
        for p, r, w in ((x, y, 'old'), (y, x, 'new')):
            for h in p:
                e = np.abs(r - h).max(1).min() if len(r) else 9
                if e > .001: alone.append((w, t, h.round(3).tolist(), 'nearest differs by', round(float(e), 3)))
                else: d = max(d, e)
    print(q, 'hits', n, m, 'largest difference of any number', f'{d:.1e}', 'only in one list:', alone)
