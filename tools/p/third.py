"""Where should a linked pair be in every other sector? python tools/p/third.py FIELD1 MODE1 X1 Y1 FIELD2 MODE2 X2 Y2 [all]
Orbits are drawn from the joint fit (its covariance; unbound orbits up to 1.05 times the escape energy are kept). One row per CCD."""
import sys, numpy as np, lite, ahead, link_all as A, desk
from lite import link, ephem, known


def track(f, m, x, y):
    J = lite.collect()[f, m]['json']; L = lite.Lite(J, m); h = min((h for h in J['peaks']['fwd']), key=lambda h: np.hypot(h['x'] - x, h['y'] - y)); t = L.track(h); t.update(h=h, delta=h['delta'], key=(f, m), V=A.vest(J, h)[0], known=None); return t


def cloud(ts, n=400, seed=2):
    q = link.fit(ts); D = link.Data(sorted(ts, key=lambda t: t['line']['start'])); p = np.array(q['par']); p, c, cov = link.lm(D, p); cov = (cov + cov.T) / 2; s = np.sqrt(np.diag(cov)); w, v = np.linalg.eigh(cov / np.outer(s, s)); w = np.maximum(w, 0); z = np.random.default_rng(seed).normal(size=(n, 6)) * np.sqrt(w) @ v.T * s; return q, D, np.vstack([p, p + z])


def rows(D, P, skip=()):
    S = [int(s) for s in known.mids() if s < 200]; ahead.headers(S, (1, 2, 3, 4), (1,)); T = {s: (ahead.H[s, 1, 1]['t0'] + ahead.H[s, 1, 1]['t1']) / 2 + 2457000 for s in S if ahead.H.get((s, 1, 1))}; ss = [s for s in sorted(T) if T[s] + 11 < ephem._te[-1, 0] and s not in skip]; ahead.headers(ss); ts = np.array([T[s] + d for s in ss for d in (-.25, .25, -10., 10.)]); o = ephem.tess(ts); U = np.array([link.model(p, D.F, D.o0, D.t0, ts, o, link.PT[0], link.PP, link.MASS) for p in P]); out = []
    for i, s in enumerate(ss):
        a, b, a2, b2 = [U[:, 4 * i + j] for j in range(4)]; m = a + b; m /= np.linalg.norm(m, axis=1)[:, None]
        for c in (1, 2, 3, 4):
            for k in (1, 2, 3, 4):
                z = ahead.cen(s, c, k)
                if z is None or (m @ z[1]).max() < np.cos(np.radians(9.5)): continue
                x, y = known.sky2pix(z[0], *known.unit2sky(m.T)); on = (x > -100) & (x < 2147) & (y > -100) & (y < 2147); ins = (x > 0) & (x < 2047) & (y > 0) & (y < 2047)
                if ins.mean() < .1: continue
                xa, ya = known.sky2pix(z[0], *known.unit2sky(a2.T)); xb, yb = known.sky2pix(z[0], *known.unit2sky(b2.T)); v = np.hypot(xb - xa, yb - ya) / 20; out.append(dict(sector=s, cam=c, ccd=k, share=ins.mean(), x=np.median(x[on]), y=np.median(y[on]), xr=np.percentile(x[on], [2.5, 97.5]), yr=np.percentile(y[on], [2.5, 97.5]), v=np.median(v[on])))
    return out


if __name__ == '__main__':
    a = sys.argv; t = [track(a[i], a[i + 1], float(a[i + 2]), float(a[i + 3])) for i in (1, 5)]; q, D, P = cloud(t); print({k: round(q[k], 3) for k in ('chi2', 'prob', 'r', 'sigma_r', 'a', 'e', 'i', 'q')}); CL = ahead.claims(); g, T, d = A.grade(*t, q); print('T', T, 'passes', g)
    for r in rows(D, P): st = CL.get((r['sector'], r['cam'], r['ccd'])); print(f"S{r['sector']} {r['cam']}-{r['ccd']}: {r['share']:.0%} x {r['x']:.0f} ({r['xr'][0]:.0f} to {r['xr'][1]:.0f}) y {r['y']:.0f} ({r['yr'][0]:.0f} to {r['yr'][1]:.0f}) {r['v']:.1f} px/day", 'searched or claimed: ' + ' '.join(st) if st else '')
