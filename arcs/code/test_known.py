"""Two known distant objects: Horizons places at the dates, stations and errors of A13 and A19, with noise; prediction for 2002 to 2026 against Horizons."""
import urllib.request, urllib.parse, numpy as np, pred, sys, time; from astropy.time import Time
def hz(name, utc, stn):
    o = []
    for u, c in zip(utc, stn):
        p = dict(format='text', COMMAND=f"'{name}'", OBJ_DATA='NO', MAKE_EPHEM='YES', EPHEM_TYPE='OBSERVER', CENTER=f"'{c}'", TLIST=f"'{Time(u.rstrip('Z')).jd:.9f}'", QUANTITIES="'1'", ANG_FORMAT='DEG', EXTRA_PREC='YES', CSV_FORMAT='YES')
        t = urllib.request.urlopen('https://ssd.jpl.nasa.gov/api/horizons.api?' + urllib.parse.urlencode(p), timeout=60).read().decode(); l = t[t.index('$$SOE') + 5:t.index('$$EOE')].strip().split(','); o.append((float(l[3]), float(l[4]))); time.sleep(.1)
    return np.array(o)
for o, name in (('A13', 'DES=2002 MS4;'), ('A19', 'DES=2008 KV42;')):
    L = pred.old(o); P = hz(name, [q[0] for q in L], [q[1] for q in L]); g = np.random.default_rng(5); M = [(q[0], q[1], a + g.normal()*q[4]/3600/np.cos(np.radians(d)), d + g.normal()*q[5]/3600, q[4], q[5]) for q, (a, d) in zip(L, P)]
    s = pred.obj(M); f = s.fit(); print(name, 'at dates of', o, 'chi2 %.1f of %d' % (f[1], 2*s.n-6), {k: round(float(v), 4) for k, v in s.el(f[0]).items()}); U = [f'{y}-03-01T00:00:00' for y in (2002, 2005, 2008, 2011, 2014, 2017, 2021, 2024, 2026)]; H = hz(name, U, ['500']*len(U)); ra, de, V = pred.at(s, f, U, ['500']*len(U))
    for u, a, d, h, v in zip(U, ra, de, H, V): m = np.array([(h[0]-a)*np.cos(np.radians(d)), h[1]-d])*3600; print('  ', u[:10], 'miss E %.2f N %.2f arcsec' % tuple(m), 'error %.2f %.2f' % tuple(np.sqrt(np.linalg.eigvalsh(v))[::-1]), 'sigma %.2f' % np.sqrt(m @ np.linalg.solve(v + .02**2*np.eye(2), m)))
