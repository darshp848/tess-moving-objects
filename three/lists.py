"""Loose list of every slow track with S/N >= floor in one cleaned sector: python -m three.lists DIR [TAG] [FLOOR]

Same tiles, paths and noise units as search/stack.py, but every track keeps its own local maxima (the blind search keeps
only the best track of a pixel). Writes DIR/list_slowTAG_COLUMN.npy, sorted by save()."""
import sys, ctypes, subprocess, time, json, numpy as np
from pathlib import Path
from search import stack, geom, clean
from search.clib import ptr
H = Path(__file__).parent; so = H / '_list.so'
if not so.exists() or so.stat().st_mtime < (H / 'list.c').stat().st_mtime: subprocess.check_call(['gcc', '-O3', '-march=native', '-ffast-math', '-fopenmp', '-shared', '-fPIC', '-o', str(so), str(H / 'list.c'), '-lm'])
P, I, F_ = ctypes.c_void_p, ctypes.c_int, ctypes.c_float; L = ctypes.CDLL(str(so)); L.list3.restype = ctypes.c_long
L.list3.argtypes = [P, P, I, I, P, I, P, P, P, I, I, I, I, P, P, F_, F_, F_, P, P, F_, P, ctypes.c_long]
DT = np.dtype([('x', 'f4'), ('y', 'f4'), ('z', 'f4'), ('d', 'f4'), ('j', 'i4')])
OUT = np.dtype([('x', 'i2'), ('y', 'i2'), ('vx', 'f4'), ('vy', 'f4'), ('z', 'f4'), ('a', 'f4')])
CELL = 16


def job(a):
    d, tag, x0, y0, floor = a; F = stack.W.get('F') or stack.W.setdefault('F', stack.Field(d, 'slow', tag)); T = F.tile(x0, y0); par, _ = geom.tracks(T, F.cfg)
    _, _, _, b = stack.noise(F, T, par, 1, x0, y0, 0., 1600, 5); dmin = float(.25 * np.percentile(b.sum(1), 90)); m, sd, _, _ = stack.noise(F, T, par, 1, x0, y0, dmin)
    par = par[stack.order(par)]; p = stack.plan(F, T, par, 1); u = sd(np.hypot(par[:, 3], par[:, 4])); wt = np.ascontiguousarray(1 / u, 'f4'); off = np.array([m], 'f4'); cap = 2000000
    o = np.empty(cap, DT); n = L.list3(ptr(F.N), ptr(F.D), 2048, len(F.tb) - 1, ptr(F.tb), len(p['l1seg']), ptr(p['l1seg']), ptr(p['ds']), ptr(p['dsoff']), x0, y0, 256, len(par), ptr(p['e2']), ptr(p['ex']), clean.UN, clean.UD, dmin, ptr(wt), ptr(off), floor, o.ctypes.data, cap)
    assert 0 <= n <= cap, n; o = o[:n]; r = np.empty(n, OUT); r['x'], r['y'], r['z'] = o['x'], o['y'], o['z']; r['vx'], r['vy'] = par[o['j'], 3], par[o['j'], 4]
    g = np.load(F.d / f'norm_slow{tag}.npy')[(o['y'] // 128).astype(int), (o['x'] // 128).astype(int)]; r['a'] = np.sqrt(o['d'] * g) / u[o['j']]          # S/N of a source of 1 e/s
    return r, dict(x0=x0, y0=y0, m=m, sd=[float(sd(v)) for v in np.linspace(*F.cfg['rate'], 5)], dmin=dmin, ntrack=len(par))


def save(d, tag, C):
    """Order: cell of 16 px, then 64 steps of 0.2 px/day in vx, strongest first."""
    k = ((C['y'] // CELL).astype(int) * 128 + (C['x'] // CELL).astype(int)) * 64 + np.clip((C['vx'] + 6.4) / .2, 0, 63).astype(int); o = np.lexsort((-C['z'], k))
    for c in C: np.save(d / f'list_slow{tag}_{c}.npy', C[c][o])
    np.save(d / f'listidx_slow{tag}.npy', np.searchsorted(k[o], np.arange(128 * 128 * 64 + 1)))


def run(d, tag='', floor=2.5, procs=4):
    from multiprocessing import get_context
    from concurrent.futures import ProcessPoolExecutor
    t0 = time.time(); d = Path(d); stack.Field(d, 'slow', tag); J = [(str(d), tag, x, y, floor) for y in range(0, 2048, 256) for x in range(0, 2048, 256)]; R, M = [], []
    with ProcessPoolExecutor(procs, mp_context=get_context('spawn')) as p:
        for k, (r, m) in enumerate(p.map(job, J)):
            R.append(r); M.append(m)
            if k % 16 == 15: print(f'list {d.name}{tag} {k+1}/64 {time.time()-t0:.0f}s entries {sum(map(len, R))/1e6:.1f}M', flush=True)
    R = np.concatenate(R); C = {c: R[c].astype('f4') for c in ('x', 'y', 'vx', 'vy', 'z', 'a')}; save(d, tag, C)
    json.dump(M, open(d / f'listmeta_slow{tag}.json', 'w')); return len(R)


if __name__ == '__main__': run(sys.argv[1], *(sys.argv[2:3] or ['']), *(map(float, sys.argv[3:4])))
