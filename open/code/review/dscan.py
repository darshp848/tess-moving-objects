"""Reviewer test 3b: which distances do the ground places ALONE allow? Fit with the distance at the TESS mid-time held fixed, no TESS term, no prior.
dscan.py NO OBS.json   prints chi2 of the ground places per distance (au from TESS at mid-sector), and where that orbit puts the object for TESS."""
import sys, json, numpy as np, cloud, orbfit
from search import orbit, known
no, obsf = sys.argv[1:3]; obs = [tuple(o[:5]) for o in json.load(open(obsf))]; C = cloud.Cloud(no, n=2000, span=80); g = C.m; O = known.tess(C.o['sector']); ts = g.t0 + g.dt; tr = C.o['track']
U = [np.ravel(known.sky2unit(o[1], o[2])) for o in obs]; jd = [cloud.tdb(o[0]) for o in obs]; sites = [cloud.site_xyz(o[4], o[0]) for o in obs]; lo, hi = min(jd + [2457000 + ts[0]]) - 5, max(jd + [2457000 + ts[-1]]) + 5
def model(P):
    S = orbit.pack(C.fr, P, np.zeros(len(P))); return orbit.Orbits(S['bary'], S['jd'], lo, hi, h=1.)
def res(P):
    Q = model(P); R = []
    for j, u, o, x in zip(jd, U, obs, sites):
        d = Q.seen(j, x)[0]; e = np.cross([0, 0, 1.], u); e /= np.linalg.norm(e); q = np.cross(u, e); R.append((e @ d) / (u @ d) / (o[3] / orbfit.AS)); R.append((q @ d) / (u @ d) / (o[3] / orbfit.AS))
    return np.array(R).T
f0 = orbfit.fit(C, obs); p0 = f0['p']; ST = orbfit.ST; free = [0, 1, 2, 3, 5]; B = np.c_[np.ones(9), g.dt]; A = np.linalg.pinv(B); out = []
for d in ([float(x) for x in sys.argv[3:]] or [1.2, 1.6, 2.0, 2.5, 3.0, 3.5, 4.0, 4.5, 5.0, 6.0, 8.0, 12., 20., 40.]):
    best = None
    for start in (p0,):
        p = start.copy(); p[4] = np.log(d); lam = 1e-3; q = None
        for _ in range(60):
            Pm = np.r_[p[None], p[None] + np.diag(ST)[free], p[None] - np.diag(ST)[free]]; r = res(Pm); q = r[0] @ r[0]; J = ((r[1:6] - r[6:]) / 2 / ST[free][:, None]).T; AA = J.T @ J; dp = np.zeros(6); dp[free] = -np.linalg.solve(AA + lam * np.diag(np.diag(AA)), J.T @ r[0]); ok = False
            for _ in range(8):
                r2 = res((p + dp)[None])[0]
                if not np.isnan(r2).any() and r2 @ r2 <= q: ok = True; break
                dp /= 4
            if not ok: break
            p = p + dp; lam = max(lam / 5, 1e-7)
            if q - r2 @ r2 < 1e-4: break
        q = float((res(p[None])[0]**2).sum())
        if best is None or q < best[0]: best = (q, p)
    q, p = best; X, V = g.state(p[None]); bound = float((V[0] @ V[0]) / (2 * cloud.GM / np.linalg.norm(X[0]))); el = {a: round(float(v[0]), 2) for a, v in orbit.elements(X, V).items()}; Q = model(p[None]); dx = []
    for a, ra0, de0 in zip(ts, tr['ra'], tr['dec']):
        ra, de = known.unit2sky(Q.seen(a + 2457000, O(a))[0]); dx.append([((ra[0] - ra0 + 180) % 360 - 180) * np.cos(np.radians(de0)) * 3600, (de[0] - de0) * 3600])
    k = A @ np.array(dx); print('%s dist %5.1f au  chi2 ground %9.1f (%d numbers)  v2/vesc2 %.2f  a %s e %s i %s  minus TESS: place %.0f %.0f arcsec, speed %.1f %.1f arcsec/day' % (no, d, q, 2 * len(obs), bound, el['a'], el['e'], el['i'], k[0, 0], k[0, 1], k[1, 0], k[1, 1]), flush=True)
