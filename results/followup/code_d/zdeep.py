"""ZTF search over +-45 days, where the orbit cloud is too long for one brute-force stack.
Every region (the target and the control places around it) gets the same steps:
 1 all tracks x all places within REG arcsec in the near window; the KEEP best combinations go on
 2 wider windows: each combination is varied with differences of neighbouring tracks, the best stay; repeated with smaller steps
The result is the best S/N over all images. Controls are rigid shifts of the whole cloud. Injections go through all steps.
  python zdeep.py NAME [--known DES] [--blind] [--inject ..]"""
import sys, json, pickle, argparse, time
import numpy as np
from numba import njit
from scipy.spatial import cKDTree
from zs import D0, f, known, orbit, Z, known_cloud, true_xy
from zs2 import orbits
from concurrent.futures import ThreadPoolExecutor
REG, INN, KEEP, SPAN = 14, 266, 3000, 45


@njit(fastmath=True, cache=True)
def near(psi, phi, org, st, wd, use, sx, sy, cx, cy, reg, K):
    """Exhaustive near-window search round (cx, cy). Returns the K best (value, track, dx, dy)."""
    m = 2 * reg + 1; val = np.full(K, -99., np.float32); tr = np.zeros(K, np.int64); px = np.zeros(K, np.int64); py = np.zeros(K, np.int64); a = np.zeros((m, m), np.float32); b = np.zeros((m, m), np.float32); lo = 0
    for t in range(sx.shape[0]):
        a[:] = 0; b[:] = 0
        for i in use:
            x0 = sx[t, i] + cx - reg - org[i, 0]; y0 = sy[t, i] + cy - reg - org[i, 1]
            for y in range(m):
                q = st[i] + (y0 + y) * wd[i] + x0
                for x in range(m): a[y, x] += psi[q + x]; b[y, x] += phi[q + x]
        for y in range(m):
            for x in range(m):
                if (x - reg)**2 + (y - reg)**2 <= reg * reg and b[y, x] > 0:
                    v = a[y, x] / np.sqrt(b[y, x])
                    if v > val[lo]: val[lo] = v; tr[lo] = t; px[lo] = x - reg; py[lo] = y - reg; lo = np.argmin(val)
    return val, tr, px, py


@njit(fastmath=True, cache=True)
def score(psi, phi, org, st, wd, ht, use, E, N, cx, cy):
    """S/N of free tracks (bilinear)."""
    out = np.empty(len(E), np.float32)
    for t in range(len(E)):
        a = 0.; b = 0.
        for i in use:
            x = E[t, i] + cx - org[i, 0]; y = N[t, i] + cy - org[i, 1]; ix = int(np.floor(x)); iy = int(np.floor(y))
            if ix < 0 or iy < 0 or ix > wd[i] - 2 or iy > ht[i] - 2: continue
            u = x - ix; v = y - iy; q = st[i] + iy * wd[i] + ix; w1 = (1 - u) * (1 - v); w2 = u * (1 - v); w3 = (1 - u) * v; w4 = u * v
            a += w1 * psi[q] + w2 * psi[q + 1] + w3 * psi[q + wd[i]] + w4 * psi[q + wd[i] + 1]; b += w1 * phi[q] + w2 * phi[q + 1] + w3 * phi[q + wd[i]] + w4 * phi[q + wd[i] + 1]
        out[t] = a / np.sqrt(b) if b > 0 else -99.
    return out


class Deep:
    def __init__(self, S, rows, cache, log=print):
        self.S = S; C = f.Cloud(S, 4000, -60, 60, seed=3, h=2.); t0 = self.t0 = C.T0 - 2400000.5; self.ra0, self.de0, _, _ = C.middle(t0, 'ztf'); cache.mkdir(parents=True, exist_ok=True); z = []
        for r in rows: t = r['mjd'] + r['exptime'] / 2 / 86400; ra, de, _, _ = C.middle(t, 'ztf'); E, N = f.offsets(C.at(t, 'ztf'), ra, de); z.append(dict(r, t=t, ra=ra, dec=de, box=[int(v) for v in (np.percentile(E, .2) - 8, np.percentile(E, 99.8) + 8, np.percentile(N, .2) - 8, np.percentile(N, 99.8) + 8)]))
        def one(r):
            fn = cache / f"{r['image']}.npz"; x0, x1, y0, y1 = r['box']; M = INN + REG + 6; half = max(abs(v) for v in r['box']) + M
            if not fn.exists():
                try: a, b = Z.load(r, r['ra'], r['dec'], half); s = np.s_[y0 - M + half:y1 + M + half + 1, x0 - M + half:x1 + M + half + 1]; np.savez(fn, a=np.array([a[s], b[s]], 'f4'))
                except Exception as e: np.savez(fn, e=str(e)[:60])
            q = np.load(fn)
            if 'e' in q.files: return str(q['e'])
            a, b = q['a']; s = a / np.sqrt(np.maximum(b, 1e-12)); g = b > .3 * np.median(b[b > 0]) if (b > 0).any() else b > 0
            if g.mean() < .3: return 'mostly blank'
            n = 1.48 * np.median(np.abs(s[g]))
            if not .6 < n < 1.6: return f'noise scale {n:.2f}'
            m = np.abs(s) > 8 * n; return np.where(m, 0, a / n**2).astype('f4'), np.where(m, 0, b / n**2).astype('f4'), (x0 - M, y0 - M)
        ok, P, F, O, self.why = [], [], [], [], []
        with ThreadPoolExecutor(3) as p:
            for i, (r, q) in enumerate(zip(z, p.map(one, z))):
                if i % 15 == 0: log(f'  image {i}/{len(z)}', flush=True)
                if isinstance(q, str): self.why.append((r['image'][4:18], q)); continue
                ok.append(r); P.append(q[0]); F.append(q[1]); O.append(q[2])
        w = np.array([np.median(b) for b in F]); c = np.minimum(1, .15 * w.sum() / w); self.w = w * c / (w * c).sum(); self.ok = ok; self.day = np.array([r['day'] for r in ok])
        self.wd = np.array([p.shape[1] for p in P]); self.ht = np.array([p.shape[0] for p in P]); self.st = np.r_[0, np.cumsum(self.wd * self.ht)[:-1]]; self.org = np.array(O); self.psi = np.concatenate([p.ravel() * k for p, k in zip(P, c.astype('f4'))]); self.phi = np.concatenate([p.ravel() * k for p, k in zip(F, c.astype('f4'))])
        self.depth = float(25 - 2.5 * np.log10(5 / np.sqrt((np.array([np.median(b) for b in F]) * c).sum())))
        log('images', len(ok), 'memory MB', round(self.psi.nbytes * 2 / 1e6), 'depth5', round(self.depth, 2), flush=True)

    def tracks(self, n, seed, jitter=.15):
        C = orbits(self.S, n, seed, jitter); E, N = zip(*[f.offsets(C.at(r['t'], 'ztf'), r['ra'], r['dec']) for r in self.ok]); e, m = f.offsets(C.at(self.t0, 'ztf'), self.ra0, self.de0); return np.array(E).T, np.array(N).T, e, m

    def library(self, wins, n=120000, tol=1.1, log=print):
        self.wins = [np.where((self.day >= a) & (self.day <= b))[0] for a, b in wins]; E, N, e, m = [np.concatenate(v) for v in zip(*[self.tracks(20000, 100 + k) for k in range(n // 20000)])]; E, N = (E - e[:, None]).astype('f4'), (N - m[:, None]).astype('f4'); self.E, self.N = E, N
        def feat(u): w = self.w[u] / self.w[u].sum(); a, b = E[:, u], N[:, u]; F = np.c_[a - (a @ w)[:, None], b - (b @ w)[:, None]] * np.sqrt(np.r_[w, w]); return F @ np.linalg.svd(F[::7] - F.mean(0), full_matrices=False)[2][:7].T
        F = feat(self.wins[0]); T = cKDTree(F); dead = np.zeros(len(F), bool); k = []
        for j in range(len(F)):
            if not dead[j]: dead[T.query_ball_point(F[j], tol)] = True; k.append(j)
        self.k = np.array(k); self.sx, self.sy = np.rint(E[k]).astype(np.int64), np.rint(N[k]).astype(np.int64)
        self.nb = cKDTree(F).query(F[self.k], k=60)[1]      # neighbours in the near window supply the directions of change
        log('near tracks', len(k), 'of', len(E), flush=True)

    def solve(self, cx, cy, rng, psi=None, full=False):
        psi = self.psi if psi is None else psi; G = self.org, self.st, self.wd; v, t, x, y = near(psi, self.phi, *G, self.wins[0], self.sx, self.sy, cx, cy, REG, KEEP); g = v > -90; t, x, y, v = t[g], x[g], y[g], v[g]; v1 = float(v.max())
        E, N = self.E[self.k[t]] + x[:, None], self.N[self.k[t]] + y[:, None]; nb = self.nb[t]; sc = lambda E, N, u: score(psi, self.phi, self.org, self.st, self.wd, self.ht, u, E.astype('f4'), N.astype('f4'), float(cx), float(cy))
        for u, plan in zip(self.wins[1:], ([(60, 1., 400), (60, .5, 150), (60, .25, 80)], [(150, .7, 300), (150, .35, 100), (150, .18, 40), (200, .1, 20)])):
            for m, amp, top in plan:
                n = len(E); r = np.repeat(np.arange(n), m); a, b = nb[r, rng.integers(60, size=n * m)], nb[r, rng.integers(60, size=n * m)]; h = amp * rng.random((n * m, 1)).astype('f4'); h[::m] = 0; d = rng.normal(0, .7 * amp, (n * m, 2)).astype('f4') * (h > 0)
                E2, N2 = E[r] + h * (self.E[a] - self.E[b]) + d[:, :1], N[r] + h * (self.N[a] - self.N[b]) + d[:, 1:]; s = sc(E2, N2, u); q = np.argsort(-s)[:4 * top]; keep = []; cnt = {}
                for j in q:                       # at most 8 children of one parent, to stay broad
                    if cnt.get(r[j], 0) < 8: cnt[r[j]] = cnt.get(r[j], 0) + 1; keep.append(j)
                    if len(keep) == top: break
                E, N, nb, S_ = E2[keep], N2[keep], nb[r[keep]], s[keep]
        return (float(S_[0]), v1, E[0], N[0]) if full else (float(S_[0]), v1)

    def inject(self, tr, cx, cy, mag):
        psi = self.psi.copy(); E, N = tr
        for i in range(len(self.ok)):
            x, y = E[i] + cx - self.org[i, 0], N[i] + cy - self.org[i, 1]; X, Y = int(round(x)), int(round(y))
            if 7 < X < self.wd[i] - 8 and 7 < Y < self.ht[i] - 8:
                gy, gx = np.mgrid[Y - 7:Y + 8, X - 7:X + 8]; q = self.st[i] + gy * self.wd[i] + gx; psi[q] += (10**(.4 * (25 - mag)) * self.phi[q] * np.exp(-((gx - x)**2 + (gy - y)**2) / 2.9)).astype('f4')
        return psi


def main():
    a = argparse.ArgumentParser(); a.add_argument('name'); a.add_argument('--inject', type=float, nargs='*', default=[]); a.add_argument('--known'); a.add_argument('--blind', action='store_true'); a.add_argument('--ntry', type=int, default=16); a.add_argument('--wins', type=float, nargs=6, default=[-24, 17, -33, 32, -45, 45]); a.add_argument('--nctl', type=int, default=200); a = a.parse_args(); T0 = time.time(); log = lambda *q, **k: print(*q, **k)
    h, S = pickle.load(open(D0 / 'orbit.pkl', 'rb')); out = D0 / a.name; out.mkdir(exist_ok=True)
    if a.known: S = known_cloud(S, a.known)
    lf = out / 'list.json'
    if a.known and not lf.exists(): L, bad = f.ztf_list(f.Cloud(S, 1000, -60, 60, h=2.), 45); json.dump(L, open(lf, 'w')); print('list', len(L), 'bad', bad, flush=True)
    rows = json.load(open(lf)) if a.known else json.load(open(D0 / 'archives.json'))['ztf']; rows = [r for r in rows if r['maglim'] > 19.5]; rows = sorted(sorted(rows, key=lambda r: -r['maglim'])[:75], key=lambda r: r['mjd']); D = Deep(S, rows, out / 'deep', log); D.library([a.wins[:2], a.wins[2:4], a.wins[4:]], log=log)
    rng = np.random.default_rng(4); J = INN // (2 * REG); G = [(2 * REG * i, 2 * REG * j) for i in range(-J, J + 1) for j in range(-J, J + 1) if (i, j) != (0, 0)]; G = [G[k] for k in rng.permutation(len(G))[:a.nctl]]; ct = []; cf_ = out / 'deep_controls.json'
    for k, g in enumerate(G):
        ct.append(D.solve(*g, np.random.default_rng(k)))
        if k % 20 == 19: print('  control', k + 1, 'all', np.percentile([c[0] for c in ct], [50, 90, 99, 100]).round(2), 'near', np.percentile([c[1] for c in ct], [50, 99]).round(2), round(time.time() - T0), 's', flush=True); json.dump([G[:k + 1], ct], open(cf_, 'w'))
    c0 = np.array([c[0] for c in ct]); pv = lambda v: float((1 + (c0 >= v).sum()) / (1 + len(c0))); res = dict(images=len(D.ok), depth5=D.depth, near_tracks=len(D.k), controls=len(c0), control_percentiles_50_90_99_100=np.percentile(c0, [50, 90, 99, 100]).round(2).tolist(), dropped=D.why)
    if a.inject:
        E, N, e, m = D.tracks(400, 7, 0.); res['injected'] = {}
        for mag in a.inject:
            r_ = []
            for k in range(a.ntry): t = rng.integers(len(E)); g = G[rng.integers(len(G))]; r_.append(D.solve(*g, rng, D.inject((E[t], N[t]), *g, mag))[0])
            res['injected'][mag] = dict(median_sn=round(float(np.median(r_)), 1), found=round(float(np.mean([pv(v) < .01 for v in r_])), 2)); print('  injected', mag, res['injected'][mag], round(time.time() - T0), 's', flush=True)
    if not a.blind:
        s, v1, E, N = D.solve(0, 0, np.random.default_rng(10**6), full=True); res.update(sn=round(s, 2), p=round(pv(s), 4), near_sn=round(v1, 2), x=E.tolist(), y=N.tolist(), images_used=[(r['image'], r['t'], r['ra'], r['dec']) for r in D.ok])
        if a.known: tr = true_xy(S, D.ok); res['miss_arcsec'] = round(float((D.w * np.hypot(tr[:, 0] - E, tr[:, 1] - N)).sum()), 2); al = np.arange(len(D.ok)); res['sn_true_track'] = round(float(score(D.psi, D.phi, D.org, D.st, D.wd, D.ht, al, tr[:, :1].T.astype('f4'), tr[:, 1:].T.astype('f4'), 0., 0.)[0]), 2)
    res['seconds'] = round(time.time() - T0); (out / f"deep{'_blind' if a.blind else ''}.json").write_text(json.dumps(res, indent=1)); print(json.dumps({k: v for k, v in res.items() if k not in ('x', 'y', 'images_used')}), flush=True)


if __name__ == '__main__': main()
