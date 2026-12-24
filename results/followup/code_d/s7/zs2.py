"""As zs.py, with a track set that really covers the orbit cloud (zs.py used 8,000 random orbits: too few for +-32 days).
Tracks: 120,000 orbits (chain states plus small steps), each tied to its place at mid-sector, one kept per
neighbourhood of TOL arcsec (weighted rms, constant offset removed). Search: within REG arcsec of the middle of the cloud at mid-sector. Injections use fresh orbits and real offsets.
  python zs2.py NAME d0 d1 [--inject ..] [--known DES] [--blind]"""
import sys, json, pickle, argparse, time
import numpy as np
from zs import D0, f, known, orbit, Z, known_cloud, prep, true_xy
from search.clib import L as clib_; clib_.omp_set_num_threads(1)
REG = 14


def orbits(S, n, seed, jitter=.15):
    """Cloud with n orbits: chain states moved by a fraction of the difference of two others, kept bound."""
    r = np.random.default_rng(seed); ch = S['chain']; p = ch[r.integers(len(ch), size=n)] + jitter * (ch[r.integers(len(ch), size=n)] - ch[r.integers(len(ch), size=n)]) * r.random((n, 1)); M = orbit.Model.__new__(orbit.Model); M.__dict__.update(S['frame']); X, V = M.state(p); p = p[(V * V).sum(1) < 2 * orbit.GM / np.linalg.norm(X, axis=1)]
    S2 = dict(S, chain=p, chain_z=np.zeros(len(p))); return f.Cloud(S2, len(p), -46, 46, seed=1, h=2.)


def shapes(C, rows, t0, ra0, de0):
    """Offsets of every orbit in every image frame, and its place at mid-sector (arcsec from the centre)."""
    E, N = zip(*[f.offsets(C.at(r['t'], 'ztf'), r['ra'], r['dec']) for r in rows]); return np.array(E), np.array(N), *f.offsets(C.at(t0, 'ztf'), ra0, de0)


def main():
    a = argparse.ArgumentParser(); a.add_argument('name'); a.add_argument('d0', type=float); a.add_argument('d1', type=float); a.add_argument('--inject', type=float, nargs='*', default=[]); a.add_argument('--known'); a.add_argument('--blind', action='store_true'); a.add_argument('--inn', type=int, default=252); a.add_argument('--n', type=int, default=120000); a.add_argument('--ntry', type=int, default=25); a.add_argument('--tag', default=''); a.add_argument('--tol', type=float, default=1.); a = a.parse_args(); T0 = time.time()
    h, S = pickle.load(open(D0 / 'orbit.pkl', 'rb')); out = D0 / a.name; out.mkdir(exist_ok=True)
    if a.known: S = known_cloud(S, a.known)
    lf = out / 'list.json'
    if a.known and not lf.exists(): L, bad = f.ztf_list(f.Cloud(S, 1000, -60, 60, h=2.), 45); json.dump(L, open(lf, 'w')); print('list', len(L), 'bad', bad, flush=True)
    rows = json.load(open(lf)) if a.known else json.load(open(D0 / 'archives.json'))['ztf']; rows = [r for r in rows if a.d0 <= r['day'] <= a.d1]; rows = sorted(sorted(rows, key=lambda r: -r['maglim'])[:90], key=lambda r: r["mjd"])
    C = f.Cloud(S, 8000, -60, 60, seed=3, h=2.); INN = a.inn; psi, phi, ok, why, pad = prep(C, rows, INN, 330, out / 'cut', log=lambda *q, **k: None); n = len(ok); t0 = C.T0 - 2400000.5; ra0, de0, _, _ = C.middle(t0, 'ztf'); print('images', n, 'pad', pad, round(time.time() - T0), 's', flush=True)
    from scipy.spatial import cKDTree
    w = np.array([np.median(b) for b in phi]); w /= w.sum(); sw = np.sqrt(np.r_[w, w]); KE, KN, V, tree = [], [], None, None
    def feat(E, N): return np.r_[E - w @ E, N - (w @ N)].T * sw          # weighted, constant offset removed: the search covers that
    for k in range(a.n // 20000):
        E, N, e0, n0 = shapes(orbits(S, 20000, 100 + k), ok, t0, ra0, de0); E, N = E - e0, N - n0; F = feat(E, N)
        if V is None: V = np.linalg.svd(F[::5] - F.mean(0), full_matrices=False)[2][:7].T
        F = F @ V; g = np.ones(len(F), bool) if tree is None else ~np.isfinite(tree.query(F, distance_upper_bound=a.tol)[0]); idx = np.where(g)[0]; T = cKDTree(F[idx]); dead = np.zeros(len(idx), bool)
        for j, nb in enumerate(T.query_ball_point(F[idx], a.tol)):
            if not dead[j]: dead[nb] = True; dead[j] = False; KE.append(E[:, idx[j]].astype('f4')); KN.append(N[:, idx[j]].astype('f4'))
        tree = cKDTree(feat(np.array(KE).T, np.array(KN).T) @ V); print('  orbits', (k + 1) * 20000, 'tracks', len(KE), flush=True)
    TE, TN = [np.array(v) for v in (KE, KN)]; sx, sy = np.ascontiguousarray(np.rint(TE).astype(np.int64)), np.ascontiguousarray(np.rint(TN).astype(np.int64)); g = (np.abs(sx).max(1) < pad) & (np.abs(sy).max(1) < pad); sx, sy, TE, TN = sx[g], sy[g], TE[g], TN[g]
    FE, FN, f0, g0 = shapes(orbits(S, 400, 7, 0.), ok, t0, ra0, de0)
    q = lambda E, N: (np.c_[E, N] * np.sqrt(np.r_[w, w])); d, i = cKDTree(q(TE, TN)).query(q((FE - f0).T, (FN - g0).T), k=20); DE, DN = TE[i] - (FE - f0).T[:, None], TN[i] - (FN - g0).T[:, None]; DE, DN = DE - (DE * w).sum(-1, keepdims=True), DN - (DN * w).sum(-1, keepdims=True); eff = (w * np.exp(-(DE**2 + DN**2) / 2.9)).sum(-1).max(1); print('tracks', len(sx), 'share of S/N kept for fresh orbits, 5/50 %:', np.percentile(eff, [5, 50]).round(2), round(time.time() - T0), 's', flush=True)
    sn, bt = Z.stack(psi, phi, sx, sy, pad); c = sn.shape[0] // 2; k = np.arange(-REG, REG + 1); yy, xx = np.meshgrid(k, k, indexing='ij'); dk = xx**2 + yy**2 <= REG**2; best = {}; J = INN // (2 * REG)
    for j in range(-J + 1, J):
        for i in range(-J + 1, J): y, x = c + 2 * REG * j, c + 2 * REG * i; q = np.where(dk, sn[y - REG:y + REG + 1, x - REG:x + REG + 1], -99); m = np.unravel_index(q.argmax(), q.shape); best[i, j] = float(q[m]), y - REG + m[0], x - REG + m[1]
    on = best.pop((0, 0)); off = np.array([b[0] for b in best.values()]); pv = lambda v: float((1 + (off >= v).sum()) / (1 + len(off)))
    res = dict(window=[a.d0, a.d1], listed=len(rows), used=n, filters={k: sum(r['filt'] == k for r in ok) for k in ('zg', 'zr', 'zi')}, pad=pad, tracks=len(sx), kept_sn=np.percentile(eff, [5, 50]).round(2).tolist(), cloud_at_mid=[round(float(np.percentile(np.hypot(f0, g0), 95)), 1)], controls=len(off), off_median=round(float(np.median(off)), 2), off_top=np.sort(off)[-3:].round(2).tolist(), depth5=round(float(25 - 2.5 * np.log10(5 / np.sqrt(np.median(phi.sum(0))))), 2), dropped=[(x, y[:30]) for x, y in why])
    if not a.blind:
        T = bt[on[1], on[2]]; q = np.arange(n); y, x = on[1] + pad + sy[T], on[2] + pad + sx[T]; u, v = psi[q, y, x], phi[q, y, x]
        res.update(sn=round(on[0], 2), p=round(pv(on[0]), 4), offset=[int(on[2] - c), int(on[1] - c)], r_mag=round(float(25 - 2.5 * np.log10(max(u.sum() / v.sum(), 1e-9))), 2), per_image=[(r['image'][4:18], r['filt'], round(r['day'], 2), round(float(p / np.sqrt(max(z, 1e-9))), 1), round(float(z / v.sum()), 3)) for r, p, z in zip(ok, u, v)])
        res['track_xy'] = [x.tolist(), y.tolist()]
        if a.known:
            tr = true_xy(S, ok); H = psi.shape[1] // 2; res['miss_arcsec'] = round(float((w * np.hypot(tr[:, 0] + H - x, tr[:, 1] + H - y)).sum()), 1); X, Y = np.rint(tr[:, 0]).astype(int) + H, np.rint(tr[:, 1]).astype(int) + H; uu, vv = psi[q, Y, X], phi[q, Y, X]; res['sn_true_track'] = round(float(uu.sum() / np.sqrt(vv.sum())), 2); res['r_true_track'] = round(float(25 - 2.5 * np.log10(max(uu.sum() / vv.sum(), 1e-9))), 2)
    print(json.dumps(res), flush=True)
    if a.inject:
        rng = np.random.default_rng(9); H = psi.shape[1] // 2; W = REG + 3 + pad; gy, gx = np.mgrid[-W:W + 1, -W:W + 1].astype('f4'); inj = {}
        for mag in a.inject:
            r_ = []
            while len(r_) < a.ntry:
                y, x = rng.integers(-(INN - REG - 5), INN - REG - 4, 2)
                if np.hypot(y, x) < 35: continue
                t = rng.integers(len(f0)); A = psi[:, H + y - W:H + y + W + 1, H + x - W:H + x + W + 1].copy(); B = phi[:, H + y - W:H + y + W + 1, H + x - W:H + x + W + 1].copy(); dx, dy = rng.uniform(-.5, .5, 2)
                for i in range(n):
                    px, py = FE[i, t] + dx, FN[i, t] + dy; X, Y = int(round(px)) + W, int(round(py)) + W; X0, Y0 = max(X - 7, 0), max(Y - 7, 0); s = np.s_[Y0:Y + 8, X0:X + 8]; A[i][s] += 10**(.4 * (25 - mag)) * B[i][s] * np.exp(-((gy[s] - py)**2 + (gx[s] - px)**2) / 2.9)
                s = Z.stack(A, B, sx, sy, pad)[0]; m = s.shape[0] // 2; r_.append(np.where(dk, s[m - REG:m + REG + 1, m - REG:m + REG + 1], -99).max())
            inj[mag] = dict(median_sn=round(float(np.median(r_)), 1), found=round(float(np.mean([pv(v) < .01 for v in r_])), 2)); print('  injected', mag, inj[mag], round(time.time() - T0), 's', flush=True)
        res['injected'] = inj
    res['seconds'] = round(time.time() - T0); (out / f"r2_{a.d0:g}_{a.d1:g}{'_blind' if a.blind else ''}{a.tag}.json").write_text(json.dumps(res, indent=1))


if __name__ == '__main__': main()
