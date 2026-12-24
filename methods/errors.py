"""Position and speed errors of recovered injections against S/N, and recovery per class. python -m methods.errors INJ PEAKS"""
import json, sys, numpy as np
from search import cuts
I = json.load(open(sys.argv[1])); I = I['faint'] if isinstance(I, dict) else I; H = [h for v in json.load(open(sys.argv[2])).values() for h in v['hits'] if h['z'] > 6 and cuts.good(h)]
P = np.array([[h['x'], h['y'], h['vx'], h['vy'], h['z']] for h in H]); R = []
for o in I:
    d = np.hypot(P[:, 0] - o['x'], P[:, 1] - o['y']); v = np.hypot(P[:, 2] - o['vx'], P[:, 3] - o['vy']); k = np.where((d < 5) & (v < .8))[0]; j = k[P[k, 4].argmax()] if len(k) else -1
    R.append((o.get('kind', 'base'), o['V'], o['frac'], *( [P[j, 4], *(P[j, :4] - [o['x'], o['y'], o['vx'], o['vy']])] if j >= 0 else [0] * 5)))
z = np.array([r[3] for r in R]); E = np.array([r[4:] for r in R]) * 21
for a, b in ((6, 7), (7, 8.5), (8.5, 12), (12, 25), (25, 999)):
    k = (z >= a) & (z < b)
    if k.sum() > 4: q = lambda c, p: np.percentile(abs(E[k][:, c]), p); print(f'S/N {a}-{b}: n {k.sum()}, position error per axis (arcsec) 68%: {q([0,1],68):.1f} 95%: {q([0,1],95):.1f}; speed error (arcsec/day) 68%: {q([2,3],68):.2f} 95%: {q([2,3],95):.2f}')
for c in dict.fromkeys(r[0] for r in R):
    k = np.array([r[0] == c and r[2] > .7 for r in R]); print(f'class {c}: found at 7.5 {(z[k]>=7.5).sum()}/{k.sum()}, median S/N of the found {np.median(z[k][z[k]>0]):.1f}', 'missed V', sorted(round(r[1], 2) for r, q in zip(R, k) if q and r[3] < 7.5)[:12])
