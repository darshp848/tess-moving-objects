"""Test 42: weighted segment test (methods/wcut.py) against the present cuts on the unseen injections of tests 36 and 38."""
import search, json, numpy as np
from search import cuts, inject
from methods.wcut import good_w
G = dict(present=lambda h, v=None: cuts.good(h, mode='slow'), weighted=lambda h, v=None: good_w(h)); T = {}
for n, r in (('S19 1-2', 'floor'), ('S23 1-2', 'floor_s0023_1_2')):
    R = json.load(open(f'/home/user/runs/{r}/5.0.json')); I = json.load(open(f'/home/user/runs/{r}/inj.json')); sp = np.array([o['rate'] for o in I])
    for thr in (7.5, 6.5):
        a = inject.match(I, R['1'], 'slow', thr) > 0; b, c = [inject.match(I, R['1'], 'slow', thr, need=g) > 0 for g in G.values()]
        rev = [len({(round(h['x'] / 8), round(h['y'] / 8)) for v in R['-1'].values() for h in v['hits'] if h['z'] >= thr and g(h)}) for g in G.values()]
        k = [a.sum(), b.sum(), c.sum(), (a & ~b).sum(), (a & ~b & c).sum(), (b & ~c).sum(), *rev]; T[thr] = np.array(T.get(thr, 0)) + k
        print(n, 'over', thr, dict(zip(('no cuts', 'present', 'weighted', 'lost by present', 'of these back', 'lost by weighted', 'reversed present', 'reversed weighted'), map(int, k))), 'speeds of the lost', np.round(sp[a & ~b], 1).tolist())
print({k: v.tolist() for k, v in T.items()})
