"""Orbit code against JPL Horizons: (136472) Makemake and Bienor, astrometric places from W84 and TESS over 10 years. A state from Horizons is not used: the orbit is fitted to the places."""
import json, urllib.parse, urllib.request, numpy as np, core
def hz(cmd, center, ts):
    q = dict(format='json', COMMAND=f"'{cmd}'", OBJ_DATA="'NO'", MAKE_EPHEM="'YES'", EPHEM_TYPE="'OBSERVER'", CENTER=f"'{center}'", TLIST="'" + ' '.join(f'{t:.6f}' for t in ts) + "'", QUANTITIES="'1'", CSV_FORMAT="'YES'", ANG_FORMAT="'DEG'", EXTRA_PREC="'YES'", TIME_TYPE="'UT'")
    r = json.load(urllib.request.urlopen('https://ssd.jpl.nasa.gov/api/horizons.api?' + urllib.parse.urlencode(q), timeout=60))['result']; return np.array([[float(x) for x in l.split(',')[3:5]] for l in r.split('$$SOE')[1].split('$$EOE')[0].strip().splitlines()])
for cmd in ('136472;', '54598;'):
    tg = np.linspace(2456800.7, 2460500.7, 26); tt = np.linspace(2458780.1, 2458800.1, 9); a, b = hz(cmd, 'W84', tg), hz(cmd, '500@-95', tt)
    S = core.Set(core.utc2tdb(tg), core.ground(tg, 'W84'), core.unit(*a.T), np.full(26, .05)); T = core.Set(core.utc2tdb(tt), core.tess(core.utc2tdb(tt)), core.unit(*b.T), np.full(9, .05)); fr = core.Frame(S)
    p, c, ok = core.fit(S, core.ranging(S, fr), fr); print(cmd, 'ground only: converged', ok, 'largest residual %.4f"' % np.hypot(*core.off(p, S, fr).T).max(), '| TESS places not in the fit: largest %.4f"' % np.hypot(*core.off(p, T, fr).T).max(), {k: round(float(v), 4) for k, v in core.elements(core.tostate(p, fr.F, fr.o0), fr.t0).items()})
