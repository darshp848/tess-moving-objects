"""The wide screen for listed orbits (closes a gap: objects seen after the last date of the file of unnumbered objects, April 2026, that are not listed as distant). wide_orb.py ORBITS.json KEY POSITIONS.json OUT.json COPIES
Every distant orbit, every orbit with an arc in days or grade 6 to 9 and every comet: its place at its first, middle and last observing date from its own orbit (good there) against the curve of the wide screen.
Kept: at each date after 1965 within 3 sigma + 60 arcsec + 0.2 deg of the curve, and at the last date a motion within 20 percent or 3 arcsec an hour. Comets without dates in the file are taken at their perihelion time."""
import sys, json, numpy as np, core, screen_pos as sp, screen_orb as so, wide
from mine import data
key = sys.argv[2]; o = json.load(open(sys.argv[1]))[key]; C = wide.curves(o, data(key, json.load(open(sys.argv[3])))[0]); U, ac = C[4:6]; rng = np.random.default_rng(13); L = so.mpc(); V = np.array([l[1:10] for l in L], float); q, e, i, om, w, tp, ep, a, b = V.T
def places(T): ok = np.isfinite(T); OB = np.full((len(L), 3, 3), np.nan); OB[ok] = core.earth(T[ok]); return so.places(q, e, *map(np.radians, (i, om, w)), tp, ep, T, OB, so.Q, core.P, core.MASS, core.TG)[0]
T = np.stack([a, (a + b) / 2, b], 1); T[(T < 2438761.5) | (T > sp.DAYS[-1] - 4)] = np.nan; X = places(T); Y = places(np.stack([np.full(len(L), np.nan)] * 2 + [T[:, 2] + 1], 1))[:, 2]; g = np.isfinite(X[:, :, 0]); z = np.where(g, (T - sp.T0) / 2, 0); k = z.astype(int); f = z - k; lim = np.radians(.2 + (60 + 3 * np.maximum(ac[k], ac[np.minimum(k + 1, len(ac) - 1)])) / 3600)
def test(U):
    keep = np.ones(len(L), bool) & g[:, 2]; at = np.zeros((len(L), 3)); ds = np.full((len(L), 3), np.nan)
    for m in range(3):
        j = np.flatnonzero(g[:, m] & keep); P = U[:, k[j, m]] * (1 - f[j, m])[None, :, None] + U[:, np.minimum(k[j, m] + 1, U.shape[1] - 1)] * f[j, m][None, :, None]; D = P - X[j, m]; s = P[1:] - P[:-1]; t = np.clip(-(D[:-1] * s).sum(2) / np.maximum((s * s).sum(2), 1e-30), 0, 1); d = np.linalg.norm(D[:-1] + t[:, :, None] * s, axis=2); n = d.argmin(0); r = np.arange(len(j)); at[j, m] = n + t[n, r]; ds[j, m] = d[n, r]; keep[j[d[n, r] > lim[j, m]]] = False
    j = np.flatnonzero(keep); out = []
    for y in j:
        x = min(int(at[y, 2]), wide.NS - 2); c = lambda dd: U[x, min(k[y, 2] + dd, U.shape[1] - 1)]; vo = (c(1) - c(0)) / 48 * core.AS; vt = (Y[y] - X[y, 2]) / 24 * core.AS; dv = float(np.linalg.norm(vo - vt)); v = float(np.linalg.norm(vo))
        if not dv > max(3, .2 * v): out.append(dict(name=L[y][0], arc=L[y][12], cls=L[y][11], last=float(T[y, 2]), last_year=round(2000 + (float(T[y, 2]) - 2451545) / 365.25, 2), sep_deg=[None if not np.isfinite(v_) else round(float(np.degrees(v_)), 3) for v_ in ds[y]], sigma_along=round(float(wide.SG[0] + at[y, 2] * (wide.SG[1] - wide.SG[0])), 2), motion_differs=round(dv, 2), motion=round(v, 2), q=round(float(q[y]), 2), e=round(float(e[y]), 3), i=round(float(i[y]), 1)))
    return out
R = test(U); per = []; c0 = U[wide.NS // 2]
for _ in range(int(sys.argv[5])): r_, h = np.radians(rng.uniform(.2, 3)), rng.uniform(0, 2 * np.pi); M = U + sp.moved(c0, r_ * np.cos(h), r_ * np.sin(h)) - c0; per.append(len(test(M / np.linalg.norm(M, axis=2)[:, :, None])))
json.dump({key: dict(objects=len(L), tested=int(g[:, 2].sum()), kept=R, kept_per_copy=float(np.mean(per)) if per else None, copies=len(per))}, open(sys.argv[4], 'w'), indent=0); print(key, 'objects', len(L), 'tested', int(g[:, 2].sum()), 'kept', len(R), 'per copy', np.mean(per) if per else None); [print('  ', json.dumps(r)) for r in R]
