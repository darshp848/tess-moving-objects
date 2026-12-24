"""Path of A14 and A11 for every day from 2003 to 2026 from all evidence (singles, sums, TESS at 10 arcsec). Geocentric; 1-sigma ellipse."""
import json, numpy as np, csv, sys
import data; from data import S
from astropy.time import Time
def build(o, tess=True, sums=True, new=True, pick=None, terr=10.):
    L = [q for q in data.singles(o) if pick is None or pick(q[0])] + (data.new(o) if new else [])
    if sums: L += data.lemmon(o) + (data.ztf14() if o == 'A14' else [])
    T = json.load(open(data.ROOT / 'link/work/tess.json'))[o] if tess else []
    for j, ra, de, ob in T: L.append((Time(j, format='jd', scale='tdb').utc.isot, '500', ra, de, terr, terr))
    s = data.obj(L)
    for j, ra, de, ob in T: k = np.argmin(abs(s.jd - j) + 9 * (s.stn != '500')); s.obs[k] = ob
    return s
def at(s, f, utc, stn):
    """place and covariance (arcsec^2, east north) at other dates"""
    p, c, cov = f; jd, ob = S.site(utc, stn); u = S.model(p, s.F, s.o0, s.k0, jd, ob, S.PT, S.PP, S.MASS); ra = np.degrees(np.arctan2(u[:, 1], u[:, 0])) % 360; de = np.degrees(np.arcsin(u[:, 2])); Fi = np.array([S.frame(a, b) for a, b in zip(ra, de)])
    J = np.stack([np.einsum('ijk,ik->ij', Fi, S.model(p + e, s.F, s.o0, s.k0, jd, ob, S.PT, S.PP, S.MASS) - S.model(p - e, s.F, s.o0, s.k0, jd, ob, S.PT, S.PP, S.MASS))[:, :2] / 2 / h * S.AS for h, e in zip(s.STEP, np.diag(s.STEP))], 2); return ra, de, np.einsum('nia,ab,njb->nij', J, cov, J), jd
if __name__ == '__main__':
    for o in ('A14', 'A11'):
        s = build(o); f = s.fit(); print(o, 'chi2', round(f[1], 1), 'numbers', 2 * s.n, s.el(f[0]))
        d = s.miss(f[0]); print([(u[:10], t, *np.round(x, 2)) for u, t, x in zip(s.utc, s.stn, d) if t == '500'])
        t = Time(np.arange(Time('2003-01-01').jd, Time('2026-12-24').jd, 1.), format='jd', scale='utc').isot; ra, de, V, jd = at(s, f, list(t), ['500'] * len(t)); w = np.sqrt(np.linalg.eigvalsh(V))
        with open(data.ROOT / f'link/work/{o}_path.csv', 'w') as g:
            g.write('utc,ra,dec,err_long,err_short\n'); [g.write(f'{a[:10]},{b:.5f},{c:.5f},{x[1]:.2f},{x[0]:.2f}\n') for a, b, c, x in zip(t, ra, de, w)]
        for y in range(2003, 2027): k = [i for i, a in enumerate(t) if a.startswith(f'{y}-12-01')][0]; print(t[k][:10], ra[k].round(4), de[k].round(4), w[k][::-1].round(2))
