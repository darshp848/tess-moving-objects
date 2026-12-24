"""KBMOD on images that are (a) left as they are ("straight") or (b) resampled for a guessed distance so that a body at rest
at that distance stands still (the "explicit barycentric distance" idea of KBMOD's docs, reprojection.rst).

usage: kbrun.py NAME INPUT fwd|rev straight|corr [plan|time]
 NAME s0010_1_4; INPUT: clean (our star removal, cube without fakes), clean_inj (with fakes), diff, diff_inj
Reversed: every offset from the mid-sector place, Earth's motion and own motion alike, changes sign (as in our own null).
Everything after the psi/phi images is KBMOD's own SearchRunner.run_search: search, likelihood cut, near-duplicate filter,
sigma-G, clustering. psi and phi are handed over with a 1x1 PSF: sci = psi/phi, var = 1/phi gives back psi and phi exactly.
"""
import sys, json, time, os, resource, logging, numpy as np
from pathlib import Path
sys.path.insert(0, '/opt/b/ours')
import cv2; cv2.setNumThreads(1)
from concurrent.futures import ThreadPoolExecutor
from scipy.interpolate import RectBivariateSpline, CubicSpline
from search import geom
from search.load import get_wcs
from search.known import sky2pix
DV = float(os.environ.get('KBDV', '.10'))      # px/day, the same step as our slow search
SIDE, TILE, MARG = 1024, 512, 96
CFG = json.load(open('/home/user/tess-moving-objects/bench/search/kbmod_config.json'))
FAST = os.environ.get('KBFAST', '1') == '1'      # the grid sum by kbcore.c (same lists), everything else KBMOD's own; 0: all of it KBMOD's own
CUR = {}
VAR = os.environ.get('KBVAR', '')      # extra runs, named in the file: nosg = without the sigma-G filter, fine = smaller speed step (KBDV)
if VAR.startswith('nosg'): CFG['sigmaG_filter'] = False


def fast_module(kb):
    """A stand-in for kbmod.search inside run_search.py whose StackSearch.search_all uses kbcore.c. All other methods are KBMOD's."""
    import ctypes, types
    from kbmod.filters.clustering_grid import apply_trajectory_grid_filter_columns
    lib = ctypes.CDLL('/opt/b/search/kbcore.so'); pt = lambda a: a.ctypes.data_as(ctypes.c_void_p); f = ctypes.c_float

    class SS(kb.StackSearch):
        def set_min_lh(s, v): s._lh = v; super().set_min_lh(v)
        def set_min_obs(s, v): s._no = v; super().set_min_obs(v)
        def set_results_per_pixel(s, v): s._k = v; super().set_results_per_pixel(v)
        def set_start_bounds_x(s, a, b): s._x = (a, b); super().set_start_bounds_x(a, b)
        def set_start_bounds_y(s, a, b): s._y = (a, b); super().set_start_bounds_y(a, b)
        def search_all(s, cand, on_gpu=False):
            P, F, M = CUR['P'], CUR['F'], CUR['M']; T, H, W = P.shape; S = s._x[1] - s._x[0]; K = s._k; z = np.asarray(s.zeroed_times)
            vx, vy = np.array([[c.vx, c.vy] for c in cand], 'f4').T; sx, sy = [np.ascontiguousarray(np.floor(v[:, None].astype(float) * z + .5), 'i4') for v in (vx, vy)]
            lh, bv, fl, no = np.full((S * S, K), s._lh, 'f4'), np.full((S * S, K), -1, 'i4'), np.zeros((S * S, K), 'f4'), np.zeros((S * S, K), 'i4')
            lib.kbcore(pt(P), pt(F), pt(M), T, H, W, s._x[0], s._y[0], S, pt(sx), pt(sy), len(vx), K, f(s._lh), s._no, pt(lh), pt(bv), pt(fl), pt(no))
            i, k = np.where((bv >= 0) & (no >= s._no)); o = np.argsort(-lh[i, k], kind='stable'); i, k = i[o], k[o]; v = bv[i, k]; c = [i % S + s._x[0], i // S + s._y[0], vx[v], vy[v], lh[i, k]]; s.nraw = len(i)
            if len(i):      # KBMOD's own near-duplicate filter, applied here on columns (run_search applies it again, without effect): fewer Python objects
                u = np.asarray(apply_trajectory_grid_filter_columns(*c, CFG['near_dup_thresh'], np.max(z) - np.min(z))); i, k = i[u], k[u]; c = [q[u] for q in c]
            out = [kb.Trajectory(x=a, y=b, vx=e, vy=g, flux=h, lh=l, obs_count=m) for a, b, e, g, l, h, m in zip(*[q.tolist() for q in c], fl[i, k].tolist(), no[i, k].tolist())]; print('raw results', s.nraw, 'after near-duplicate filter', len(out), flush=True)
            if os.environ.get('KBDEBUG'): print('top raw', [(t.x, t.y, round(t.vx, 2), round(t.vy, 2), round(t.lh, 1), t.obs_count) for t in out[:12]], flush=True)
            s.set_results(out)
    m = types.ModuleType('kbf'); m.__dict__.update({k: getattr(kb, k) for k in dir(kb)}); m.StackSearch = SS; return m


class Frame:
    """Place on the chip at time t of the point that is at p at tref, for a body at rest at distance D (None: straight)."""
    def __init__(s, w, obs, t, tref, D, x0, y0, sign):
        s.t, s.tref, s.D, s.sign = np.asarray(t), tref, D, sign; m = 96; s.gx = np.arange(x0 - m, x0 + SIDE + m + 1, 32.); s.gy = np.arange(y0 - m, y0 + SIDE + m + 1, 32.)
        X, Y = np.meshgrid(s.gx, s.gy); s.off = np.zeros((len(t), *X.shape, 2))
        if D:
            sk = np.deg2rad(w.all_pix2world(np.c_[X.ravel(), Y.ravel()], 0)); n = np.c_[np.cos(sk[:, 1]) * np.cos(sk[:, 0]), np.cos(sk[:, 1]) * np.sin(sk[:, 0]), np.sin(sk[:, 1])]
            P = obs(tref) + D * n
            for i, q in enumerate(t):
                v = P - obs(q); a, d = np.rad2deg(np.arctan2(v[:, 1], v[:, 0])) % 360, np.rad2deg(np.arcsin(v[:, 2] / np.linalg.norm(v, axis=1))); x, y = sky2pix(w, a, d)
                bad = ~np.isfinite(x) | ~np.isfinite(y); x[bad] = -9999; y[bad] = -9999
                s.off[i, ..., 0] = x.reshape(X.shape) - X; s.off[i, ..., 1] = y.reshape(X.shape) - Y
        s.off *= sign
        s.sp = [[RectBivariateSpline(s.gy, s.gx, s.off[i, ..., k]) for k in (0, 1)] for i in range(len(t))] if D else None

    def maps(s, i, xs, ys):
        if not s.D: return None
        X, Y = np.meshgrid(xs, ys); return (X + s.sp[i][0](ys, xs)).astype('f4'), (Y + s.sp[i][1](ys, xs)).astype('f4')

    def path(s, x, y, vx, vy, tz, ts):
        """Chip places at times ts of a straight line in the frame, x, y at time tz. Shape (len(ts), 2)."""
        k = np.linspace(0, len(s.t) - 1, 60).astype(int); t = s.t[k]; px, py = x + vx * (t - tz), y + vy * (t - tz)
        if not s.D: return np.c_[x + vx * (ts - tz), y + vy * (ts - tz)]
        o = np.array([[s.sp[j][0](b, a)[0, 0], s.sp[j][1](b, a)[0, 0]] for j, a, b in zip(k, px, py)]); C = CubicSpline(t, o)(ts)
        return np.c_[x + vx * (ts - tz), y + vy * (ts - tz)] + C


def curvature(T, tk, D):
    k = np.c_[np.ones(len(tk)), tk - T.tref]; p = T.path(D, 0., 0., tk, R=T.obsR); return p - k @ np.linalg.lstsq(k, p, rcond=None)[0]


def distances(T, tk, lo=20., hi=160., tol=1.0):
    """Fewest guessed distances (uniform in curvature) so that a body between two of them bends by less than tol/2 px too much or too little."""
    g = np.geomspace(1 / hi, 1 / lo, 400); C = np.array([curvature(T, tk, 1 / q) for q in g]); out = []; i = 0
    while i < len(g):
        j = i
        while j + 1 < len(g) and np.abs(C[j + 1] - C[i]).max() <= tol: j += 1
        m = i + int(np.argmin([max(np.abs(C[q] - C[i]).max(), np.abs(C[q] - C[j]).max()) for q in range(i, j + 1)])); out.append((1 / g[m], 1 / g[j], 1 / g[i])); i = j + 1
    return out


def velocities(T, tk, Dg, lo, hi, cfg):
    """All mean speeds, in the frame of guessed distance Dg, of the bound forward orbits between lo and hi that our search also covers
    (detector speed 0.8 to 6.4 px/day), on a square grid of DV."""
    r0 = geom.linear(tk, T.path(Dg, 0., 0., tk, R=T.obsR), T.tref) if Dg else np.zeros(2); S = set()
    for D in np.geomspace(lo, hi, max(4, int(np.log(hi / lo) * 12))):
        a, b = T.grid(D, DV * .7); v = geom.linear(tk, T.path(D, a, b, tk, R=T.obsR), T.tref); s = np.hypot(*v.T); v = v[(s >= cfg['rate'][0]) & (s <= cfg['rate'][1])] - r0
        S |= set(map(tuple, np.rint(v / DV).astype(int)))
    return np.array(sorted(S)).reshape(-1, 2) * DV


def setup(name):
    d = f'/opt/b/ours/data/{name}'; meta = json.load(open(f'{d}/meta.json')); reg = json.load(open(f'/opt/b/data/{name}/region.json')); t = np.array(json.load(open(f'/opt/b/data/{name}/meta.json'))['btjd_3h'])
    t1 = np.array([b['btjd'] for b in meta['bins']]); w = get_wcs(meta); obs = geom.observer(t1); tref = float((t[0] + t[-1]) / 2)
    T = geom.Tile(w, reg['x0'] + SIDE / 2, reg['y0'] + SIDE / 2, t, obs, tref); tk = t[np.linspace(0, len(t) - 1, 40).astype(int)]; T.obsR = obs(tk)
    return d, meta, reg, t, w, obs, tref, T, tk


def plan(name, mode):
    d, meta, reg, t, w, obs, tref, T, tk = setup(name); cfg = geom.RANGES['slow']
    if mode == 'straight': return [(None, velocities(T, tk, None, *cfg['delta'], cfg))]
    return [(D, velocities(T, tk, D, lo, hi, cfg)) for D, lo, hi in distances(T, tk)]


def images(name, inp, x0, y0, x1, y1):
    """psi, phi of the region with room for the paths, as memory maps or arrays: functions (i, rows, cols)."""
    d = f'/opt/b/ours/data/{name}'
    if inp.startswith('clean'):
        tag = '_inj' if inp.endswith('_inj') else ''; N = np.load(f'{d}/N_slow{tag}.npy', mmap_mode='r'); D = np.load(f'{d}/D_slow{tag}.npy', mmap_mode='r'); g = np.load(f'{d}/norm_slow{tag}.npy')
        G = np.kron(g, np.ones((128, 128), 'f4'))[y0:y1, x0:x1]
        Q = np.sqrt(G).astype('f4') / 10; G = (G / 24).astype('f4'); return lambda i, a, b, c, e: (N[i, y0 + a:y0 + b, x0 + c:x0 + e] * Q[a:b, c:e], D[i, y0 + a:y0 + b, x0 + c:x0 + e] * G[a:b, c:e])
    # simple difference images: 3 h mean minus the pixel's median over the sector; variance = (robust spread of the pixel) x (noise of the bin)^2,
    # then KBMOD's psi = (sci/var) * PSF and phi = (1/var) * PSF^2 with the TESS PRF of the region centre
    from search import prf, clean
    meta = json.load(open(f'{d}/meta.json')); G = clean.groups(meta, 3); idx = np.array([b['bin'] for b in meta['bins']]); tn = np.array([b['noise'] for b in meta['bins']]); C = np.load(f'{d}/cube{"_inj" if inp.endswith("_inj") else ""}.npy', mmap_mode='r')
    nz = np.array([np.sqrt((tn[g] ** 2).sum()) / len(g) for g in G]); nz = nz / np.median(nz); im = lambda i: np.mean([C[k, y0:y1, x0:x1].astype('f4') for k in idx[G[i]]], 0); f = f'/opt/b/search/{name}/{inp}_{x0}_{y0}.npz'
    if not os.path.exists(f):
        A = np.empty((len(G), y1 - y0, x1 - x0), 'f2')
        for i in range(len(G)): A[i] = im(i)
        md = np.empty(A.shape[1:], 'f4'); sg = md.copy()
        for r in range(0, len(md), 64): q = A[:, r:r + 64].astype('f4'); md[r:r + 64] = np.median(q, 0); sg[r:r + 64] = 1.4826 * np.median(abs(q - md[r:r + 64]) / nz[:, None, None], 0)
        np.savez(f, md=md, sg=np.maximum(sg, .6 * np.percentile(sg, 20))); del A
    q = np.load(f); md, sg = q['md'], q['sg']; K = prf.kernel(prf.model(meta['sector'], meta['cam'], meta['ccd'], (x0 + x1) / 2, (y0 + y1) / 2), 3).astype('f4')
    ok = sg < 3 * np.median(sg)      # pixels on bright stars are masked, as in difference-image work
    def one(i, a, b, c, e): v = ok[a:b, c:e] / (sg[a:b, c:e] * nz[i]) ** 2; return cv2.filter2D((np.mean([C[k, y0 + a:y0 + b, x0 + c:x0 + e].astype('f4') for k in idx[G[i]]], 0) - md[a:b, c:e]) * v, -1, K), cv2.filter2D(v, -1, K * K)
    return one


def main(name, inp, direc, mode, what='run'):
    import kbmod.search as kb
    from kbmod.configuration import SearchConfiguration
    from kbmod.core.image_stack_py import ImageStackPy
    from kbmod.run_search import SearchRunner
    from kbmod.trajectory_generator import TrajectoryGenerator
    from kbmod.search import Trajectory

    class ListSearch(TrajectoryGenerator):
        """The velocities of `velocities()`; subclassing is KBMOD's documented way to add a strategy."""
        def __init__(s, V, **k): super().__init__(**k); s.V = V
        def __len__(s): return len(s.V)
        def generate(s, *a, **k):
            for v in s.V: yield Trajectory(vx=float(v[0]), vy=float(v[1]))
    if FAST: import kbmod.run_search as rs; rs.kb = fast_module(kb)
    sign = 1 if direc == 'fwd' else -1; d, meta, reg, t, w, obs, tref, T, tk = setup(name); X0, Y0 = reg['x0'], reg['y0']; PL = plan(name, mode)
    od = Path(f'/opt/b/search/{name}'); od.mkdir(exist_ok=True); f = od / f'{"kbf" if FAST else "kb"}_{inp}_{mode}{VAR}_{direc}.json'; R = json.load(open(f)) if f.exists() else dict(done=[], hits=[], times=[])
    pad = 330; xa, xb, ya, yb = max(0, X0 - pad), min(2048, X0 + SIDE + pad), max(0, Y0 - pad), min(2048, Y0 + SIDE + pad); get = images(name, inp, xa, ya, xb, yb)
    ids = list(range(len(t))); ts9 = np.linspace(t[0], t[-1], 9)
    for D, V in PL:
        key = f'{D or 0:.1f}'
        fr = None
        for ty in range(0, SIDE, TILE):
            for tx in range(0, SIDE, TILE):
                k = f'{key}_{tx}_{ty}'
                if k in R['done'] or (what == 'time' and (tx or ty)): continue
                a = time.time(); fr = fr or Frame(w, obs, t, tref, D, X0, Y0, sign); xs = np.arange(X0 + tx - MARG, X0 + tx + TILE + MARG, dtype=float); ys = np.arange(Y0 + ty - MARG, Y0 + ty + TILE + MARG, dtype=float); G = []
                def one(i):
                    m = fr.maps(i, xs, ys); near = m is None
                    if near: m = np.meshgrid(xs.astype('f4'), ys.astype('f4'))
                    c, e, g, h = [int(v) for v in (max(m[0].min() - xa - 12, 0), min(m[0].max() - xa + 14, xb - xa), max(m[1].min() - ya - 12, 0), min(m[1].max() - ya + 14, yb - ya))]; n, p = get(i, g, h, c, e)      # only the part that is needed
                    n = cv2.remap(n.astype('f4'), m[0] - xa - c, m[1] - ya - g, cv2.INTER_NEAREST if near else cv2.INTER_LANCZOS4, borderMode=cv2.BORDER_CONSTANT, borderValue=0); p = cv2.remap(p.astype('f4'), m[0] - xa - c, m[1] - ya - g, cv2.INTER_NEAREST if near else cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=0); return n, p
                with ThreadPoolExecutor(4) as pool: G = list(pool.map(one, ids))
                # images with more than half of the pixels masked would be dropped by run_search (max_masked_pixels), so they are left out here, and the
                # one nearest mid-sector among the others comes first: KBMOD counts time from the first image of the list
                lim = .02 * np.median([np.median(p) for _, p in G if np.median(p) > 0]); bad = [p < lim for _, p in G]; good = [i for i in ids if bad[i].mean() < .5]; mid = min(good, key=lambda i: abs(t[i] - tref)); tz = t[mid]; order = [mid] + [i for i in good if i != mid]
                CUR.clear(); q = (len(order), len(ys), len(xs)); CUR.update(P=np.zeros(q, 'f4'), F=np.zeros(q, 'f4'), M=np.zeros(q, 'u1')); sci, var = [], []
                for j, i in enumerate(order):
                    n, p = G[i]; G[i] = None; k_ = bad[i]; CUR['P'][j] = np.where(k_, 0, n); CUR['F'][j] = np.where(k_, 0, p); CUR['M'][j] = ~k_; p[k_] = np.nan; n[k_] = np.nan; sci.append(n / p); var.append(1 / p); del n, p
                del G
                st = ImageStackPy(times=60000 + (t[order] - t[mid]), sci=sci, var=var, psfs=[np.ones((1, 1), 'f4')] * len(order)); del sci, var; b = time.time(); c = resource.getrusage(resource.RUSAGE_SELF)
                VV = V[::max(1, len(V) // int(os.environ.get('NV', 60)))] if what == 'time' else V
                cfg = SearchConfiguration.from_dict(dict(CFG, num_obs=int(len(order) // 2), x_pixel_bounds=[MARG, MARG + TILE], y_pixel_bounds=[MARG, MARG + TILE], cpu_only=True))
                rn = SearchRunner(); res = rn.run_search(cfg, st, ListSearch(sign * VV)); e = resource.getrusage(resource.RUSAGE_SELF); assert st.num_times == len(order)
                H = []
                for q in res:
                    x, y = float(q['x']) + xs[0], float(q['y']) + ys[0]; vx, vy = float(q['vx']), float(q['vy']); P9 = fr.path(x, y, vx, vy, tz, np.r_[ts9, tref]); v = geom.linear(ts9, P9[:9], tref)
                    H.append(dict(x=float(P9[9, 0]), y=float(P9[9, 1]), vx=float(v[0]), vy=float(v[1]), z=float(q['likelihood']), flux=float(q['flux']), nobs=int(q['obs_count']), D=D, p9=np.round(P9[:9], 2).tolist()))
                tm = dict(phases={q: round(z[1] - z[0], 1) for q, z in rn.phase_times.items() if z[1]}, key=k, nvel=len(VV), n_images=len(order), prep_wall=b - a, wall=time.time() - b, cpu=e.ru_utime + e.ru_stime - c.ru_utime - c.ru_stime, peak_mb=e.ru_maxrss / 1024, nhits=len(H))
                print(json.dumps(tm), 'top', [round(h['z'], 1) for h in sorted(H, key=lambda h: -h['z'])[:4]], flush=True)
                if what == 'time': json.dump(dict(t=tm, H=H), open(od / f'check_{"fast" if FAST else "own"}_{key}.json', 'w')); continue
                R['done'].append(k); R['hits'] += H; R['times'].append(tm); q = str(f) + '.tmp'; json.dump(R, open(q, 'w')); os.replace(q, f)


if __name__ == '__main__':
    a = sys.argv[1:]
    if a[-1] == 'plan':
        for D, V in plan(a[0], a[3]): print(D, len(V), 'v range', V.min(0), V.max(0))
    else: main(*a)
