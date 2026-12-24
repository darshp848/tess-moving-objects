"""Blind shift-and-stack of one cleaned cube, forward and reversed.

python -m search.stack DIR MODE [tile ...]   writes DIR/peaks_MODE_{fwd,rev}.json, one tile at a time, resumable.
"""
import json, sys, time, numpy as np
from pathlib import Path
from scipy.ndimage import maximum_filter
from . import geom, clean
from .clib import L, ptr, direct
from .load import get_wcs
SIDE = 256
NG = 8     # segments reported per candidate


class Field:
    def __init__(self, d, mode, tag=''):
        self.d = Path(d); self.mode = mode; self.meta = json.load(open(self.d / 'meta.json')); self.cfg = geom.RANGES[mode]
        self.t = np.array(json.load(open(self.d / f't_{mode}.json'))); self.w = get_wcs(self.meta)
        self.N = np.load(self.d / f'N_{mode}{tag}.npy', mmap_mode='r'); self.D = np.load(self.d / f'D_{mode}{tag}.npy', mmap_mode='r')
        self.obs = geom.observer(np.array([b['btjd'] for b in self.meta['bins']])); self.tref = float((self.t[0] + self.t[-1]) / 2)
        T = len(self.t); self.eg = np.linspace(self.t[0], self.t[-1] + 1e-6, NG + 1); self.g = np.clip(np.searchsorted(self.eg, self.t, 'right') - 1, 0, NG - 1)
        n = self.cfg['nseg']; e = np.linspace(self.t[0], self.t[-1] + 1e-6, n + 1); tb = np.searchsorted(self.t, e); tb[0] = 0; tb[-1] = T
        self.tb = np.unique(tb).astype('i4')      # empty segments vanish

    def tile_of(self, h):
        """The tile whose frame (delta, va, vb) of this hit belong to."""
        return self.tile(h['tx'], h['ty']) if 'tx' in h else self.tile(int(np.clip(h['x'], 0, 2047)) // SIDE * SIDE, int(np.clip(h['y'], 0, 2047)) // SIDE * SIDE)

    def tile(self, x0, y0): return geom.Tile(self.w, x0 + SIDE / 2, y0 + SIDE / 2, self.t, self.obs, self.tref)


def plan(F, tile, par, sign):
    """Integer shifts: track j = segment velocity cell + offset at the segment centre."""
    t, tb, cfg = F.t, F.tb, F.cfg; S = len(tb) - 1; nt = len(par)
    tm = np.array([(t[a] + t[b - 1]) / 2 for a, b in zip(tb[:-1], tb[1:])]); R = F.obs(tm)
    hd = .3; off = np.empty((nt, S, 2)); vel = np.empty((nt, S, 2))
    for d in np.unique(par[:, 0]):
        k = np.where(par[:, 0] == d)[0]
        p0 = tile.path(d, par[k, 1], par[k, 2], tm, R=R); off[k] = p0
        p1 = tile.path(d, par[k, 1], par[k, 2], tm - hd, R=F.obs(tm - hd)); p2 = tile.path(d, par[k, 1], par[k, 2], tm + hd, R=F.obs(tm + hd))
        vel[k] = (p2 - p1) / (2 * hd)
    off *= sign; vel *= sign
    ex = np.rint(off).astype('i2'); q = cfg['seg_dv']; iv = np.rint(vel / q).astype(int)
    l1seg, ds, dsoff = [], [], []; e2 = np.empty((nt, S), 'i4'); n = 0; pos = 0
    rx, ry, rw, rh = [np.empty(S, 'i4') for _ in range(4)]
    for s in range(S):
        u, inv = np.unique(iv[:, s] @ np.array([10000, 1]), return_inverse=True); first = np.zeros(len(u), int); first[inv] = np.arange(nt)
        e2[:, s] = inv + n; dt = t[tb[s]:tb[s + 1]] - tm[s]
        for f in first:
            l1seg.append(s); dsoff.append(pos); ds.append(np.rint(dt[:, None] * iv[f, s] * q)); pos += len(dt); n += 1
        rx[s], ry[s] = ex[:, s].min(0); rw[s], rh[s] = ex[:, s].max(0) - ex[:, s].min(0) + SIDE
    return dict(l1seg=np.array(l1seg, 'i4'), ds=np.concatenate(ds).astype('i2'), dsoff=np.array(dsoff, 'i8'), e2=e2, ex=ex,
                rx=rx, ry=ry, rw=(rw + 31) // 32 * 32, rh=rh)


def order(par, h=.14):
    """Neighbours in velocity follow each other (Z-order), so their level-1 sums stay in the cache. Used inside stack() only."""
    i = np.floor((par[:, 3:5] - par[:, 3:5].min(0)) / h).astype(np.int64); k = np.zeros(len(par), np.int64)
    for b in range(12): k |= ((i[:, 0] >> b) & 1) << (2 * b) | ((i[:, 1] >> b) & 1) << (2 * b + 1)
    return np.lexsort((par[:, 0], k))


def stack(F, x0, y0, par, tile, sign, dmin, wt):
    """Best grid track per pixel. The map holds only values over FLOOR; everything else stays 0."""
    from . import fast
    if fast.on('search'): o, p = fast.plan(F, tile, par, sign)
    else: o = order(par); p = plan(F, tile, par[o], sign)
    wt = np.ascontiguousarray(wt[o]); best = np.zeros((SIDE, SIDE), 'f4'); idx = np.full((SIDE, SIDE), -1, 'i4'); bd = np.zeros((SIDE, SIDE), 'f4')
    r = (fast.slib().search3 if fast.on('search') and len(F.tb) > 4 else L.search2)(ptr(F.N), ptr(F.D), F.N.shape[1], len(F.tb) - 1, ptr(F.tb), len(p['l1seg']), *[ptr(p[k]) for k in ('l1seg', 'ds', 'dsoff')],
                  x0, y0, SIDE, len(par), ptr(p['e2']), ptr(p['ex']), clean.UN, clean.UD, dmin, ptr(wt), FLOOR - 1e-3, ptr(best), ptr(idx), ptr(bd), None)
    assert r == 0; idx[idx >= 0] = o[idx[idx >= 0]]
    return best, idx, bd


def score(F, px, py, nan=False):
    a, b = direct(F.N, F.D, px, py, F.g, NG, clean.UN, clean.UD)
    return a, b, a.sum(1) / np.sqrt(np.maximum(b.sum(1), 1e-3))


def noise(F, tile, par, sign, x0, y0, dmin, n=9000, seed=1):
    """Spread of random track sums as a function of speed: the empirical S/N unit of the tile."""
    r = np.random.default_rng(seed); s = np.hypot(par[:, 3], par[:, 4]); lo, hi = F.cfg['rate']; f = (s - lo) / (hi - lo)
    # equal numbers per speed quarter
    j = np.concatenate([r.choice(k, n // 4) for k in (np.where((f >= i / 4) & (f <= (i + 1) / 4))[0] for i in range(4)) if len(k)]); n = len(j)
    X, Y = tile.paths(par[j, 0], par[j, 1], par[j, 2])
    a, b, z = score(F, sign * X + r.uniform(x0, x0 + SIDE, n)[:, None], sign * Y + r.uniform(y0, y0 + SIDE, n)[:, None])
    k = b.sum(1) > dmin; z, g = z[k], f[j][k]; sd = np.full(4, np.nan); m = float(np.median(z))
    for i in range(4):
        q = z[(g >= i / 4) & (g <= (i + 1) / 4)]
        if len(q) > 200: sd[i] = 1.4826 * np.median(abs(q - m))
    ok = np.isfinite(sd); c = (np.arange(4) + .5) / 4
    if not ok.any(): return m, lambda v: np.ones_like(np.asarray(v, float)), 0, b
    P = np.polyfit(c[ok], sd[ok], 1 if ok.sum() > 1 else 0); lim = np.nanmin(sd) * .9, np.nanmax(sd) * 1.1
    return m, lambda v: np.clip(np.polyval(P, (np.asarray(v, float) - lo) / (hi - lo)), *lim), int(k.sum()), b


def refine(F, tile, p, sign, xy, dv):
    """Pattern search with interpolated sums over mean position, mean velocity and log distance. A distance step
    keeps the mean position and velocity on the detector, so it only changes the shape of the path."""
    pxrad = np.linalg.norm(tile.co[1:3], axis=1).mean() * 100; J = tile.co[1:3].T * 100 / pxrad      # (e, n) px -> detector px
    def model(C):
        dl = np.exp(C[:, 4]); q = tile.reflex(C[:, 4]); ue, un = C[:, 2] - q[:, 2], C[:, 3] - q[:, 3]
        o = C[:, :2] - sign * q[:, :2] @ J.T
        return dl, ue * dl / pxrad, un * dl / pxrad, o
    q0 = tile.reflex(np.log(p[0:1]))[0]; cur = np.r_[np.array(xy, float) + sign * J @ q0[:2], p[1] / p[0] * pxrad + q0[2], p[2] / p[0] * pxrad + q0[3], np.log(p[0])]
    step = np.array([.5, .5, dv * .5, dv * .5, .08]); lim = np.log([F.cfg['delta'][0] * .85, F.cfg['delta'][1] * 1.2])
    def ev(C):
        dl, va, vb, o = model(C); X, Y = tile.paths(dl, va, vb); a, b, z = score(F, sign * X + o[:, :1], sign * Y + o[:, 1:])
        rh = np.linalg.norm(tile.R0 + dl[:, None] * tile.n, axis=1); sp = np.hypot(C[:, 2], C[:, 3]); lo, hi = F.cfg['rate']      # stay bound and inside the speed range
        return a, b, np.where((va**2 + vb**2 > 1.95 * geom.GM / rh) | (sp < lo - .15) | (sp > hi + .15), -9., z)
    a, b, z = ev(cur[None]); best = z[0]; seg = (a[0], b[0])
    for it in range(24):
        C = np.array([cur + s * step * np.eye(5)[i] for i in range(5) for s in (-1, 1)]); C[:, 4] = np.clip(C[:, 4], *lim)
        a, b, z = ev(C); k = z.argmax()
        if z[k] > best + 1e-4: cur, best, seg = C[k], z[k], (a[k], b[k])
        else: step = step / 2
        if step[0] < .06: break
    dl, va, vb, o = model(cur[None]); return (o[0, 0], o[0, 1], float(dl[0]), float(va[0]), float(vb[0])), float(best), seg


FLOOR, CAP = 6.0, 250     # every local grid peak above FLOOR is refined, CAP is a safety limit


def one_tile(F, x0, y0, sign, par, T, ng, top):
    from . import fast
    noise, ref = globals()['noise'], None
    if fast.on('search'): noise = fast.noise
    _, _, _, b = noise(F, T, par, sign, x0, y0, 0., 1600, 5); dmin = float(.25 * np.percentile(b.sum(1), 90))
    m, sd, n, _ = noise(F, T, par, sign, x0, y0, dmin); wt = np.ascontiguousarray(1 / sd(np.hypot(par[:, 3], par[:, 4])), 'f4')
    Z, idx, bd = stack(F, x0, y0, par, T, sign, dmin, wt)
    pk = (Z == maximum_filter(Z, 9)) & (idx >= 0) & (Z >= FLOOR); yy, xx = np.where(pk); o = np.argsort(-Z[yy, xx]); npk = len(o); o = o[:top]
    hits = []; nout = 0
    if fast.on('search'): ref = fast.refine(F, T, par[idx[yy[o], xx[o]]], sign, np.c_[x0 + xx[o], y0 + yy[o]])
    for i, k in enumerate(o):
        p = par[idx[yy[k], xx[k]]]; (x, y, dl, va, vb), s, (a, b) = ref[i] if ref else refine(F, T, p, sign, (x0 + xx[k], y0 + yy[k]), F.cfg['dv'])
        X, Y = T.paths(np.array([dl]), np.array([va]), np.array([vb])); q = np.c_[sign * X[0] + x, sign * Y[0] + y]; v = geom.linear(F.t, q, F.tref); u = float(sd(np.hypot(*v)))
        z = (s - m) / u; rh = np.linalg.norm(T.R0 + dl * T.n); sp = np.hypot(*v); lo, hi = F.cfg['rate']
        if z < 5.5: continue
        # refinement may walk out of the searched range or to an unbound path: such tracks are counted and dropped
        if va * va + vb * vb > 2 * geom.GM / rh or not lo - .2 <= sp <= hi + .2: nout += 1; continue
        hits.append(dict(tx=int(x0), ty=int(y0), u=round(u, 4), x=float(x), y=float(y), vx=float(v[0]), vy=float(v[1]), delta=dl, va=va, vb=vb, z0=float(Z[yy[k], xx[k]]), z=z, d=float(b.sum()),
                         seg=[round(float(f / np.sqrt(max(w, 1e-3)) / u), 2) for f, w in zip(a, b)], segd=[round(float(w), 1) for w in b], ends=q[[0, -1]].round(1).tolist()))
    hits.sort(key=lambda h: -h['z'])
    return dict(mean=m, sd=[round(float(sd(v)), 3) for v in np.linspace(*F.cfg['rate'], 5)], ntrack=len(par), nshape=ng, dmin=dmin, npeak=npk, nout=nout, hits=hits)


W = {}


def init(d, mode, tag):
    L.omp_set_num_threads(1); W['F'] = Field(d, mode, tag)


def job(a):
    x0, y0, signs, top = a; F = W['F']; T = F.tile(x0, y0); from . import fast; par, ng = (fast if fast.on('search') else geom).tracks(T, F.cfg)
    return f'{x0}_{y0}', {s: one_tile(F, x0, y0, s, par, T, ng, top) for s in signs}


def run(d, mode='fast', signs=(1, -1), only=None, tag='', top=CAP, out=None, procs=4):
    """Resumable: finished tiles are kept in the peaks files."""
    from multiprocessing import get_context
    from concurrent.futures import ProcessPoolExecutor, as_completed
    out = Path(out or d); t0 = time.time(); grid = only or [(x, y) for y in range(0, 2048, SIDE) for x in range(0, 2048, SIDE)]
    Field(d, mode, tag)          # makes the observer cache once
    fs = {s: out / f'peaks_{mode}{tag}_{"fwd" if s > 0 else "rev"}.json' for s in signs}; done = {s: json.load(open(f)) if f.exists() else {} for s, f in fs.items()}
    todo = [(x, y, signs, top) for x, y in grid if any(f'{x}_{y}' not in done[s] for s in signs)]
    with ProcessPoolExecutor(procs, mp_context=get_context('spawn'), initializer=init, initargs=(d, mode, tag)) as p:
        for i, f in enumerate(as_completed([p.submit(job, a) for a in todo])):
            key, r = f.result()
            for s in signs: done[s][key] = r[s]
            if i % 4 == 3 or i == len(todo) - 1:
                for s in signs:
                    q = Path(str(fs[s]) + '.tmp'); json.dump(done[s], open(q, 'w')); q.rename(fs[s])
                print(f'{time.time()-t0:.0f}s search {mode}{tag} tiles {i+1}/{len(todo)} top', {s: round(max((h["z"] for h in r[s]["hits"]), default=0), 1) for s in signs}, flush=True)
    return done


if __name__ == '__main__': run(sys.argv[1], sys.argv[2])
