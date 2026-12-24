"""Time of the grid stage for one tile and different track orders; the best map must not change.
python -m methods.speed DIR TAG [procs]"""
import search, sys, time, numpy as np
from concurrent.futures import ProcessPoolExecutor
from search import stack, geom


def old(F, x0, y0, par, tile, sign, dmin, wt):
    B = 256; p = stack.plan(F, tile, par, sign); best = np.zeros((B, B), 'f4'); idx = np.full((B, B), -1, 'i4'); bd = np.zeros((B, B), 'f4'); P = stack.ptr
    assert stack.L.search(P(F.N), P(F.D), F.N.shape[1], len(F.tb) - 1, P(F.tb), len(p['l1seg']), *[P(p[k]) for k in ('l1seg', 'ds', 'dsoff', 'rx', 'ry', 'rw', 'rh')],
                 x0, y0, B, len(par), P(p['e2']), P(p['ex']), stack.clean.UN, stack.clean.UD, dmin, P(wt), P(best), P(idx), P(bd)) == 0
    return best, idx, bd


def morton(v, h):
    i = np.floor((v - v.min(0)) / h).astype(np.int64); k = np.zeros(len(v), np.int64)
    for b in range(12): k |= ((i[:, 0] >> b) & 1) << (2 * b) | ((i[:, 1] >> b) & 1) << (2 * b + 1)
    return k


def order(par, how):
    if how == 'present': return np.arange(len(par))
    if how == 'random': return np.random.default_rng(0).permutation(len(par))
    if how == 'morton': return np.lexsort((par[:, 0], morton(par[:, 3:5], .14)))
    if how == 'cells': return np.lexsort((par[:, 0], morton(par[:, 3:5], .8)))


def go(a):
    d, tag, x0, y0, hows = a; F = stack.Field(d, 'fast', tag); stack.L.omp_set_num_threads(1); T = F.tile(x0, y0); t0 = time.time(); par, ng = geom.tracks(T, F.cfg); tt = time.time() - t0; out = {}
    m, sd, n, b = stack.noise(F, T, par, 1, x0, y0, 0.); dmin = float(.25 * np.percentile(b.sum(1), 90)); ref = None
    wt = np.ascontiguousarray(1 / sd(np.hypot(par[:, 3], par[:, 4])), 'f4'); f = np.array(F.N[:, y0:y0 + 1]).sum()
    for h in ['present'] + hows:
        o = order(par, h); t1 = time.time(); p = stack.plan(F, T, par[o], 1); t2 = time.time()
        Z, idx, bd = old(F, x0, y0, par[o], T, 1, dmin, np.ascontiguousarray(wt[o])); t3 = time.time(); ref = Z if ref is None else ref
        out[h] = (t2 - t1, t3 - t2 - (t2 - t1), float(abs(Z - ref).max()))
    for h, rb in (('morton', '8'), ('morton', '4'), ('morton', '16'), ('morton', '32')):
        import os; os.environ['RB'] = rb; import ctypes; ctypes.CDLL(None).setenv(b'RB', rb.encode(), 1)
        o = order(par, h); p = stack.plan(F, T, par[o], 1); w = np.ascontiguousarray(wt[o]); b = np.zeros((256, 256), 'f4'); ix = np.full((256, 256), -1, 'i4'); bd = b.copy(); tm = np.zeros(2); P = stack.ptr; fl = 5.5; t2 = time.time()
        assert stack.L.search2(P(F.N), P(F.D), F.N.shape[1], len(F.tb) - 1, P(F.tb), len(p['l1seg']), *[P(p[k]) for k in ('l1seg', 'ds', 'dsoff')], x0, y0, 256, len(par), P(p['e2']), P(p['ex']), stack.clean.UN, stack.clean.UD, dmin, P(w), fl, P(b), P(ix), P(bd), P(tm)) == 0
        k = (ref > fl) | (b > 0); out['new ' + h + ' RB' + rb] = (tm[0], tm[1], float(abs(b[k] - ref[k]).max()))
    return tt, len(par), len(p['l1seg']), out


if __name__ == '__main__':
    d, tag = sys.argv[1:3]; n = int(sys.argv[3]) if len(sys.argv) > 3 else 1; tiles = [(768, 768), (1280, 768), (512, 1280), (1792, 0)][:n]
    with ProcessPoolExecutor(n) as p: R = list(p.map(go, [(d, tag, *t, ['morton']) for t in tiles]))
    print('tracks', R[0][1], 'level-1 entries', R[0][2], 'track list %.1f s' % R[0][0])
    for h in R[0][3]: print(f'{h:16s} plan {np.mean([r[3][h][0] for r in R]):5.1f} s   C code {np.mean([r[3][h][1] for r in R]):5.1f} s   largest change of the map {max(r[3][h][2] for r in R):.4f}')
