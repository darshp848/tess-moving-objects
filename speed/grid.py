import sys, time, os, numpy as np, search
from search import stack, geom, fast, clean
from search.clib import L, ptr
d, mode, x0, y0 = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]); fast.slib(); L.omp_set_num_threads(1); F = stack.Field(d, mode); T = F.tile(x0, y0); par, ng = fast.tracks(T, F.cfg)
_, sd, _, b = fast.noise(F, T, par, 1, x0, y0, 0., 1600, 5); dmin = float(.25 * np.percentile(b, 90)); wt = 1 / sd(np.hypot(par[:, 3], par[:, 4])); o = stack.order(par); q = stack.plan(F, T, par[o], 1); w = np.ascontiguousarray(wt[o], 'f4')
def run(fn, *extra):
    best = np.zeros((256, 256), 'f4'); idx = np.full((256, 256), -1, 'i4'); bd = np.zeros((256, 256), 'f4'); tm = np.zeros(4); a = time.time()
    assert fn(ptr(F.N), ptr(F.D), 2048, len(F.tb) - 1, ptr(F.tb), len(q['l1seg']), *[ptr(q[k]) for k in ('l1seg', 'ds', 'dsoff')], x0, y0, 256, len(par), ptr(q['e2']), ptr(q['ex']), clean.UN, clean.UD, dmin, ptr(w), stack.FLOOR - 1e-3, ptr(best), ptr(idx), ptr(bd), ptr(tm)) == 0
    print(f'{time.time()-a:.2f} s', tm.round(2)); return best, idx, bd
if __name__ == '__main__':
    A = run(L.search2); A = run(L.search2); e, ex = q['e2'], q['ex'].astype(int); S = e.shape[1]; n = len(q['l1seg']); lo = np.full((n, 2), 9999); hi = -lo; [(np.minimum.at(lo, e[:, s], ex[:, s]), np.maximum.at(hi, e[:, s], ex[:, s])) for s in range(S)]; r = hi - lo; area = (r[:, 0] + 256 + 31) // 32 * 32 * (r[:, 1] + 256); print('entries', n, 'mean box', r.mean(0), 'area sum M', area.sum() / 1e6, 'level-1 G adds', area.sum() * len(F.t) / S * 2 / 1e9, 'level-2 G', len(par) * 65536 * S / 1e9, 'dmin', dmin, 'W90', np.percentile(b, 90))
    if hasattr(fast.slib(), 'search3'):
        import ctypes; f = (ctypes.CDLL(os.environ["LIB3"]) if "LIB3" in os.environ else fast.slib()).search3; f.argtypes = L.search2.argtypes; B = run(f); B = run(f); print('same map', np.array_equal(A[0], B[0]), 'same index', (A[1] == B[1]).mean(), np.abs(A[0] - B[0]).max())
