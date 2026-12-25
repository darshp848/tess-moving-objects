"""Daily geocentric path 2000 to 2026 of each object with 1-sigma ellipse, distances and brightness offset."""
import sys, numpy as np, pred; from astropy.time import Time
for o in sys.argv[1:]:
    s, f = pred.fit(o); print(o, 'chi2 %.1f of %d' % (f[1], 2*s.n-6), {k: round(float(v), 4) for k, v in s.el(f[0]).items()})
    t = Time(np.arange(Time('2000-01-10').jd, Time('2026-12-24').jd, 1.), format='jd', scale='utc').isot; ra, de, V = pred.at(s, f, list(t), ['500']*len(t)); w = np.sqrt(np.linalg.eigvalsh(V)); D, r = pred.dist(s, f, list(t)); D0, r0 = pred.dist(s, f, list(s.utc)); dm = 5*np.log10(D*r/np.median(D0*r0))
    with open(pred.R / f'work/{o}_path.csv', 'w') as g:
        g.write('utc,ra,dec,err_long,err_short,delta,r,dmag\n'); [g.write(f'{a[:10]},{b:.5f},{c:.5f},{x[1]:.2f},{x[0]:.2f},{p:.3f},{q:.3f},{m:.2f}\n') for a, b, c, x, p, q, m in zip(t, ra, de, w, D, r, dm)]
    for y in range(2000, 2027, 2): i = [k for k, a in enumerate(t) if a[:10] == f'{y}-02-01'][0]; print('  ', y, 'ra %.3f dec %.3f err %.2f %.2f r %.1f dmag %.2f' % (ra[i], de[i], w[i, 1], w[i, 0], r[i], dm[i]))
