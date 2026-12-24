"""False passes of the shifted sets by row band of Sector 73 (its first and fifth 256 rows are noisier). Corrects the count to the rows where the real strips lie."""
import json, sys, numpy as np
from three import joint3 as J, run
from three.rules import passes
S = [J.Sector(f) for f in J.FIELDS]; D = json.load(open('results/three/null_0.json')); lines = list(map(float, sys.argv[1:])); own = []; tot = np.zeros(8); bad = {l: np.zeros(8) for l in lines}
Y = {}
for h in run.peaks(''):
    T = J.table(S, h); y = [float(np.nanmedian(p[0][T['ok']][:, :, 0, 1])) for p in T['scan']]; Y[h['x'], h['y']] = y; own.append(y[1])
def off(k, s):
    r = np.random.default_rng([s, int(k[0]), int(k[1])]); return [(int(r.integers(-10, 11)), int(r.choice([q for q in range(-128, 129) if abs(q) >= 8 and 100 < y + 16 * q < 1948]))) for y in Y[k]][1][1]
ns = len(D) * 50 / 34; b = lambda y: int(np.clip(y // 256, 0, 7)); real = np.bincount([b(y) for y in own], minlength=8)
for k in Y:
    for s in range(500): tot[b(Y[k][1] + 16 * off(k, s))] += 1
for d in D:
    k = d['x'], d['y']; top = {}
    for v in d['res']:
        if passes(v, 0): top[v['set']] = max(top.get(v['set'], 0), v['zj'])
    for s, z in top.items():
        for l in lines: bad[l][b(Y[k][1] + 16 * off(k, s))] += z >= l
print('real strips per band', real.tolist(), 'searches per band', tot.astype(int).tolist(), 'sets done', round(ns))
for l in lines: r = bad[l] / (tot * ns / 500); print(f'line {l}: false passes {bad[l].astype(int).tolist()} per pilot, plain {bad[l].sum()/ns:.3f}, at the rows of the real strips {(r*real).sum():.3f}')
