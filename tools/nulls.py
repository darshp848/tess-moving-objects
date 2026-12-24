"""Random wrong orbits around a claimed TESS signal: the real scatter of the S/N near it, and how often chance does as well.

Idea borrowed from skydex, findings/followups/tic-375035131/code/harmonic-refit-and-holdout/controls.py (thousands of wrong
period and phase pairs folded through the same data). MIT License, Copyright (c) 2026 skydex contributors, see tools/THIRD-PARTY.md.
Written anew for moving objects; it needs the packages search/ and methods/ of branch `methods` on PYTHONPATH and a cleaned strip.

    F = Strip('data/s23a', 'slow'); r = test(F, dict(x=, y=, delta=, va=, vb=, tx=, ty=), avoid=[...])

Two chances are given, each like for like:
 raw    one fixed random orbit against the claim. The claim was maximised, so this one flatters the claim. Its use is the scatter.
 best   every random orbit is first maximised over the neighbourhood a blind peak is maximised over (9 x 9 px, one grid step in
        velocity and distance; the blind search itself tries far more orbits, so this chance is too low; then the same pattern search as search.stack.refine). The claim goes through the same function.
Neither counts that the blind search looked at the whole chip: a low chance here does not replace the reversed search.
"""
import json, sys, numpy as np
from pathlib import Path
import search
from search import geom, stack, known

NEAR, BINS = 4., 3        # a wrong orbit is dropped if it is within 4 px of the claimed (or a known) track in more than 3 bins
BOX = 100.                # half width of the area for random places, px


class Strip(stack.Field):
    def __init__(self, d, mode):
        super().__init__(d, mode); self.rows = self.meta.get('blocks', [0, 2048]); self._c = {}

    def ctx(self, tx, ty, sign=1):
        """Tile geometry, orbit list and S/N unit exactly as search.stack.one_tile makes them."""
        k = tx, ty, sign
        if k not in self._c:
            T = self.tile(tx, ty); par, _ = geom.tracks(T, self.cfg); b = stack.noise(self, T, par, sign, tx, ty, 0., 1600, 5)[3]
            dmin = float(.25 * np.percentile(b.sum(1), 90)); m, sd, _, _ = stack.noise(self, T, par, sign, tx, ty, dmin); self._c[k] = Ctx(self, T, par, sign, dmin, m, sd)
        return self._c[k]

    def tracks_known(self, vmax=22.5):
        """Pixel tracks (T, 2) at the bin times of known objects that move at under 25 px/day."""
        m = self.meta; o = []
        for z in known.load_known(m['sector'], m['cam'], m['ccd']):
            if z['V'] <= vmax and z['rate_px_day'] < 25 and len(z.get('track', ())) > 1:
                A = np.array(z['track'], float); o.append((z['name'], z['V'], np.c_[[np.interp(self.t, A[:, 0], A[:, i], np.nan, np.nan) for i in (1, 2)]].T))
        return o


class Ctx:
    """Vectorised form of the model inside search.stack.refine: C = mean x, mean y, mean velocity east, north (px/day), log distance."""
    def __init__(s, F, T, par, sign, dmin, m, sd):
        s.F, s.T, s.par, s.sign, s.dmin, s.m, s.sd = F, T, par, sign, dmin, m, sd; s.px = np.linalg.norm(T.co[1:3], axis=1).mean() * 100; s.J = T.co[1:3].T * 100 / s.px
        s.lim = np.log([F.cfg['delta'][0] * .85, F.cfg['delta'][1] * 1.2]); s.lo, s.hi = F.cfg['rate']; s.dv = F.cfg['dv']

    def pack(s, d, va, vb, x, y):
        d, va, vb, x, y = np.broadcast_arrays(*map(np.atleast_1d, (d, va, vb, x, y))); q = s.T.reflex(np.log(d)); return np.c_[np.c_[x, y] + s.sign * q[:, :2] @ s.J.T, va / d * s.px + q[:, 2], vb / d * s.px + q[:, 3], np.log(d)]

    def paths(s, C):
        dl = np.exp(C[:, 4]); q = s.T.reflex(C[:, 4]); va, vb = (C[:, 2] - q[:, 2]) * dl / s.px, (C[:, 3] - q[:, 3]) * dl / s.px; o = C[:, :2] - s.sign * q[:, :2] @ s.J.T; X, Y = s.T.paths(dl, va, vb)
        r = np.linalg.norm(s.T.R0 + dl[:, None] * s.T.n, axis=1); sp = np.hypot(C[:, 2], C[:, 3]); bad = (va**2 + vb**2 > 1.95 * geom.GM / r) | (sp < s.lo - .15) | (sp > s.hi + .15)
        return s.sign * X + o[:, :1], s.sign * Y + o[:, 1:], sp, bad

    def z(s, X, Y, sp):
        a, b, z = stack.score(s.F, X, Y); w = b.sum(1); return np.where(w > s.dmin, (z - s.m) / s.sd(sp), -9.), w

    def zc(s, C):
        X, Y, sp, bad = s.paths(C); return np.where(bad, -9., s.z(X, Y, sp)[0])

    def best(s, C, chunk=100):
        """Local grid, then the pattern search of stack.refine, for many orbits at once."""
        g = np.arange(-4, 5.); gx, gy = [a.ravel() for a in np.meshgrid(g, g)]; V = np.array([(a, b, c) for a in (-1, 0, 1) for b in (-1, 0, 1) for c in (-.16, 0, .16)]) * [s.dv, s.dv, 1]; out = []
        for i in range(0, len(C), chunk):
            c = C[i:i + chunk]; n = len(c); K = np.repeat(c, 27, 0); K[:, 2:] += np.tile(V, (n, 1)); K[:, 4] = np.clip(K[:, 4], *s.lim); X, Y, sp, bad = s.paths(K)
            z = s.z((X[:, None] + gx[None, :, None]).reshape(-1, X.shape[1]), (Y[:, None] + gy[None, :, None]).reshape(-1, X.shape[1]), np.repeat(sp, 81))[0].reshape(n * 27, 81); z[bad] = -9.; z = z.reshape(n, -1); k = z.argmax(1)
            q = K.reshape(n, 27, 5)[np.arange(n), k // 81].copy(); q[:, 0] += gx[k % 81]; q[:, 1] += gy[k % 81]; out.append(q)
        cur = np.concatenate(out); best = s.zc(cur); n = len(cur); st = np.tile([.5, .5, s.dv / 2, s.dv / 2, .08], (n, 1)); on = np.ones(n, bool); E = np.array([sg * np.eye(5)[i] for i in range(5) for sg in (-1, 1)])
        for _ in range(24):
            j = np.where(on)[0]
            if not len(j): break
            K = cur[j, None] + E[None] * st[j, None]; K[..., 4] = np.clip(K[..., 4], *s.lim); z = s.zc(K.reshape(-1, 5)).reshape(len(j), 10); k = z.argmax(1); v = z[np.arange(len(j)), k]; up = v > best[j] + 1e-4
            cur[j[up]] = K[np.arange(len(j)), k][up]; best[j[up]] = v[up]; st[j[~up]] /= 2; on[j] = st[j, 0] >= .06
        return cur, best


def close(X, Y, tr, rad=NEAR):
    """True for paths that stay within rad px of one of the tracks (T, 2) in more than BINS bins."""
    k = np.zeros(len(X), bool)
    for q, r in tr: k |= (np.hypot(X - q[:, 0], Y - q[:, 1]) < r).sum(1) > BINS
    return k


def draw(F, c, x, y, n, rng, tr, par=None):
    """n random orbits of the search list at random places within BOX of (x, y); those near one of the tracks are left out."""
    out = []; m = 0; y0, y1 = F.rows
    for _ in range(40):
        p = (c.par if par is None else par); p = p[rng.integers(len(p), size=n)]; u = np.c_[rng.uniform(max(0, x - BOX), min(2047, x + BOX), n), rng.uniform(max(y0, y - BOX), min(y1 - 1, y + BOX), n)]
        C = c.pack(p[:, 0], p[:, 1], p[:, 2], u[:, 0], u[:, 1]); X, Y, sp, bad = c.paths(C); w = c.z(X, Y, sp)[1]; C = C[~bad & (w > c.dmin) & ~close(X, Y, tr)]; out.append(C); m += len(C)
        if m >= n: break
    return np.concatenate(out)[:n]


def stat(z, v):
    k = int((z >= v).sum()); return dict(n=len(z), mean=float(z.mean()), sd=float(z.std()), mad=float(1.4826 * np.median(abs(z - np.median(z)))), p99=float(np.percentile(z, 99)), max=float(z.max()), claim=float(v), claim_in_sd=float((v - z.mean()) / z.std()), as_high=k, chance=(k + 1) / (len(z) + 1))


def test(F, h, sign=1, avoid=(), n_raw=4000, n_best=2000, seed=11, own=True):
    """h: x, y, delta, va, vb and the corner tx, ty of the tile whose frame they refer to (left out: the tile of x, y).
    avoid: list of (track (T, 2), radius). Returns the claim's z, both null distributions, and a third set: the claim's own orbit moved about."""
    tx, ty = (h['tx'], h['ty']) if 'tx' in h else (int(h['x']) // 256 * 256, int(h['y']) // 256 * 256); c = F.ctx(tx, ty, sign); rng = np.random.default_rng(seed); C = c.pack(h['delta'], h['va'], h['vb'], h['x'], h['y']); X, Y, sp, _ = c.paths(C); z0 = float(c.z(X, Y, sp)[0][0])
    tr = list(avoid) + ([(np.c_[X[0], Y[0]], NEAR)] if own else []); N = draw(F, c, h['x'], h['y'], n_raw, rng, tr); zr = c.zc(N); o = dict(z=z0, unit=float(c.sd(sp[0])), speed=float(sp[0]), raw=stat(zr, z0))
    s = np.hypot(N[:, 2], N[:, 3]); k = abs(s - sp[0]) < 1; o['raw_same_speed'] = stat(zr[k], z0) if k.sum() > 100 else None
    M = draw(F, c, h['x'], h['y'], n_raw // 2, rng, tr, par=np.array([[h['delta'], h['va'], h['vb']]])); o['own_orbit_moved'] = stat(c.zc(M), z0) if len(M) > 100 else None
    if n_best:
        q, zb = c.best(N[:n_best]); X, Y, _, _ = c.paths(q); k = ~close(X, Y, tr) & (zb > -9); o['best_dropped'] = int((~k).sum()); o['best'] = stat(zb[k], float(c.best(C)[1][0]))
    return o


def avoid_list(F, peaks=(), skip=None):
    """Known objects (4 px; 8 px if V < 18) and the given strong peaks of the blind list. skip = (x, y): the claim itself."""
    A = [(q, 8. if V < 18 else NEAR) for _, V, q in F.tracks_known()]
    for h in peaks:
        if skip and np.hypot(h['x'] - skip[0], h['y'] - skip[1]) < 3: continue
        A.append((F.tile_of(h).path(h['delta'], h['va'], h['vb']) + [h['x'], h['y']], NEAR))
    return A


if __name__ == '__main__':          # python tools/nulls.py DIR MODE X Y DELTA VA VB [TX TY]
    a = sys.argv; F = Strip(a[1], a[2]); h = dict(zip(('x', 'y', 'delta', 'va', 'vb'), map(float, a[3:8])))
    if len(a) > 9: h.update(tx=int(a[8]), ty=int(a[9]))
    print(json.dumps(test(F, h, avoid=avoid_list(F)), indent=1))
