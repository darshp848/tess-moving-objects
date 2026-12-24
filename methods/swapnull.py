"""Test 41: a second null that keeps the forward direction. Within a segment the shifts are those of the forward search; the offsets between
segments are exchanged between the two halves of the sector, so a real object adds up only half. Counts from the grid stage plus the usual cuts.
python -m methods.swapnull DIR MODE TAG peaks_MODE_fwd.json OUT.json"""
import search, json, sys, numpy as np
from concurrent.futures import ProcessPoolExecutor
from multiprocessing import get_context
from scipy.ndimage import maximum_filter
from search import stack, geom, cuts
SW = {}; plan0 = stack.plan


def plan(F, tile, par, sign):
    p = plan0(F, tile, par, sign)
    if SW.get('on'):
        S = len(F.tb) - 1; ex = np.roll(p['ex'], S // 2, axis=1); p['ex'] = np.ascontiguousarray(ex); p['rx'], p['ry'] = ex[..., 0].min(0).astype('i4'), ex[..., 1].min(0).astype('i4')
        w, h = [(ex[..., k].max(0) - ex[..., k].min(0) + stack.SIDE).astype('i4') for k in (0, 1)]; p['rw'], p['rh'] = (w + 31) // 32 * 32, h
    return p


def init(d, m, t): stack.init(d, m, t); stack.plan = plan


def job(a):
    x0, y0 = a; F = stack.W['F']; T = F.tile(x0, y0); par, ng = geom.tracks(T, F.cfg); tb = F.tb; S = len(tb) - 1; tm = np.array([(F.t[i] + F.t[j - 1]) / 2 for i, j in zip(tb[:-1], tb[1:])]); sg = np.searchsorted(tb, np.arange(len(F.t)), 'right') - 1; out = {}
    for name, sign, sw in (('fwd', 1, 0), ('rev', -1, 0), ('swap', 1, 1)):
        _, _, _, b = stack.noise(F, T, par, sign, x0, y0, 0., 1600, 5); dmin = float(.25 * np.percentile(b.sum(1), 90)); m, sd, n, _ = stack.noise(F, T, par, sign, x0, y0, dmin); u = 1 / sd(np.hypot(par[:, 3], par[:, 4]))
        SW['on'] = sw; Z, idx, bd = stack.stack(F, x0, y0, par, T, sign, dmin, np.ascontiguousarray(u, 'f4')); SW['on'] = 0
        yy, xx = np.where((Z == maximum_filter(Z, 9)) & (idx >= 0) & (Z >= 5.8)); H = []
        for y, x in zip(yy, xx):
            q = par[idx[y, x]]; X, Y = T.paths(q[:1], q[1:2], q[2:3]); X, Y = sign * X[0], sign * Y[0]
            if sw: O = np.c_[np.interp(tm, F.t, X), np.interp(tm, F.t, Y)]; D = np.roll(O, S // 2, axis=0) - O; X, Y = X + D[sg, 0], Y + D[sg, 1]
            a, b, z = stack.score(F, (X + x0 + x)[None], (Y + y0 + y)[None]); k = u[idx[y, x]]; z = float((z[0] - m) * k)
            n = len(F.t) // 4; mid = [[float(F.t[i] - F.tref), float(X[i] + x0 + x), float(Y[i] + y0 + y)] for i in (n, 3 * n)]
            H.append(dict(mid=mid, x=int(x0 + x), y=int(y0 + y), z0=float(Z[y, x]), z=z, seg=[float(v / np.sqrt(max(w, 1e-3)) * k) for v, w in zip(a[0], b[0])], segd=[float(w) for w in b[0]]))
        out[name] = H
    return out


if __name__ == '__main__':
    d, mode, tag, fwd, dst = sys.argv[1:6]; allp = [h for v in json.load(open(fwd)).values() for h in v['hits']]; big = [h for h in allp if h['z'] > 15]; near9 = [h for h in allp if h['z'] > 9]; A = dict(fwd=[], rev=[], swap=[])
    with ProcessPoolExecutor(3, mp_context=get_context('spawn'), initializer=init, initargs=(d, mode, tag)) as p:
        for i, r in enumerate(p.map(job, [(x, y) for y in range(0, 2048, 256) for x in range(0, 2048, 256)])):
            for k, v in r.items(): A[k] += v
            if i % 16 == 15: print('tiles', i + 1, {k: len(v) for k, v in A.items()}, flush=True)
    json.dump(A, open(dst, 'w'))
    for th in (6., 6.5, 7., 7.5):
        s = []
        for k, v in A.items():
            for cut in (0, 1):
                P = []
                for h in sorted(v, key=lambda h: -h['z0']):
                    if h['z0'] < th or (cut and not cuts.good(h, mode=mode)) or any(np.hypot(h['x'] - q['x'], h['y'] - q['y']) < 30 for q in big) or any(np.hypot(h['x'] - q['x'], h['y'] - q['y']) < 8 for q in P): continue
                    if k == 'swap' and any(np.hypot(q['x'] + q['vx'] * m[0] - m[1], q['y'] + q['vy'] * m[0] - m[2]) < 5 for q in near9 for m in h['mid']): continue
                    P.append(h)
                s.append(f"{k} {'cut' if cut else 'raw'} {len(P)}")
        print(d, mode, 'z0 over', th, '|', ', '.join(s), flush=True)
