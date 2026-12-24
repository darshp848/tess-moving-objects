"""Test 40: how much of a peak's z sits in its strongest bins?  python -m methods.topbins DIR MODE RUN.json INJ.json   (cleaned cubes with tag _f)"""
import search, json, sys, numpy as np
from search import stack, geom, cuts, inject, clean
from search.clib import direct
K = (2, 4)


def frac(F, h, sign):
    """z after the K largest contributions are taken out, over z. Contribution of a bin: N / sqrt(sum D)."""
    T = F.tile_of(h); X, Y = T.paths(np.array([h['delta']]), np.array([h['va']]), np.array([h['vb']])); n = len(F.t); g = np.arange(n, dtype=F.g.dtype)
    a, b = direct(F.N, F.D, sign * X + h['x'], sign * Y + h['y'], g, n, clean.UN, clean.UD); a, b = a[0], b[0]; z = a.sum() / np.sqrt(b.sum()); o = np.argsort(-a / 1.)
    return [float((a.sum() - a[o[:k]].sum()) / np.sqrt(b.sum() - b[o[:k]].sum()) / z) for k in K]


def places(P, thr, mode):
    H = sorted((h for v in P.values() for h in v['hits'] if h['z'] >= thr and cuts.good(h, mode=mode)), key=lambda h: -h['z']); out = []
    for h in H:
        if all(np.hypot(h['x'] - q['x'], h['y'] - q['y']) > 8 for q in out): out.append(h)
    return out


if __name__ == '__main__':
    d, mode, run, injf = sys.argv[1:5]; F = stack.Field(d, mode, '_f'); R = json.load(open(run)); I = json.load(open(injf)); A = dict(inj=[], fwd=[], rev=[])
    for h in places(R['1'], 6.5, mode):
        m = any(np.hypot(h['x'] - o['x'], h['y'] - o['y']) < 3 and np.hypot(h['vx'] - o['vx'], h['vy'] - o['vy']) < .35 for o in I)
        A['inj' if m else 'fwd'].append((h['z'], *frac(F, h, 1)))
    for h in places(R['-1'], 6.5, mode): A['rev'].append((h['z'], *frac(F, h, -1)))
    A = {k: np.array(v) for k, v in A.items()}; json.dump({k: v.tolist() for k, v in A.items()}, open(run.replace('.json', '_top.json'), 'w')); i = A['inj']
    for j, k in enumerate(K):
        c = np.percentile(i[i[:, 0] >= 6.5, 1 + j], 1); print(d, mode, f'top {k} bins out: cut that loses 1% of {len(i)} injections: {c:.3f}', '| removed: reversed %d of %d, reversed 7+ %d of %d, forward unexplained or known %d of %d' % ((A['rev'][:, 1 + j] < c).sum(), len(A['rev']), ((A['rev'][:, 1 + j] < c) & (A['rev'][:, 0] > 7)).sum(), (A['rev'][:, 0] > 7).sum(), (A['fwd'][:, 1 + j] < c).sum(), len(A['fwd'])), '| medians inj %.3f rev %.3f' % (np.median(i[:, 1 + j]), np.median(A['rev'][:, 1 + j])))
