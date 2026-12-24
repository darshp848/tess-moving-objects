"""Is the strong Sector 2 signal a catalogued comet or far-out body? Every JPL small body that can reach 6 au from the Sun,
comets with parabolic and hyperbolic orbits included, moved to the date by two-body motion. Tested on four objects that the
cloud run found in the same field. Two JPL queries, a few seconds of work."""
import json, math, sys, time, urllib.parse, urllib.request
from concurrent.futures import ThreadPoolExecutor
import numpy as np
sys.stdout.reconfigure(encoding='utf-8'); T0 = time.time(); K = .01720209895
F = 'full_name,e,q,tp,om,w,i,epoch,H,M1,condition_code,class'


def query(**k):
    u = 'https://ssd-api.jpl.nasa.gov/sbdb_query.api?' + urllib.parse.urlencode({'fields': F, 'full-prec': 'true', **k})
    return json.loads(urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'python-urllib'}), timeout=50).read())['data']


def stumpff(z):
    s = np.sqrt(np.abs(z)) + 1e-30; p, n = z > 1e-6, z < -1e-6; s2 = np.where(n, np.minimum(s, 300), s)
    C = np.where(p, (1 - np.cos(s)) / s**2, np.where(n, (np.cosh(s2) - 1) / s**2, .5 - z / 24)); S = np.where(p, (s - np.sin(s)) / s**3, np.where(n, (np.sinh(s2) - s2) / s**3, 1 / 6 - z / 120)); return C, S


def place(D, jd):
    """RA, Dec from the Earth's centre, distances, for perihelion elements; universal variable, so any e."""
    e, q, tp, om, w, inc = np.array([[float(x) for x in z[1:7]] for z in D]).T; om, w, inc = np.radians([om, w, inc]); al = (1 - e) / q; dt = jd - .037 - tp
    per = np.where(al > 1e-9, 2 * np.pi / (K * np.maximum(al, 1e-9)**1.5), np.inf); el = al > 1e-9; dt = np.where(el, np.remainder(dt + per / 2, np.where(el, per, 1)) - per / 2, dt); m = K * dt
    lo = np.where(el, -np.pi / np.sqrt(np.maximum(al, 1e-9)), -400.); hi = -lo                                 # bisection: the time grows steadily with x
    for _ in range(80):
        x = (lo + hi) / 2; f = q * x + e * x**3 * stumpff(al * x * x)[1] - m; lo = np.where(f < 0, x, lo); hi = np.where(f < 0, hi, x)
    C, S = stumpff(al * x * x); X = q - x * x * C; r = q + e * x * x * C; Y = np.sqrt(q * (1 + e)) * (x - al * x**3 * S)
    cw, sw, co, so, ci, si = np.cos(w), np.sin(w), np.cos(om), np.sin(om), np.cos(inc), np.sin(inc)
    P = np.array([X * (co * cw - so * sw * ci) - Y * (co * sw + so * cw * ci), X * (so * cw + co * sw * ci) - Y * (so * sw - co * cw * ci), X * sw * si + Y * cw * si])
    n = jd - 2451545.0; g = math.radians(357.529 + .98560028 * n); L = math.radians(280.459 + .98564736 * n + 1.915 * math.sin(g) + .020 * math.sin(2 * g)); R = 1.00014 - .01671 * math.cos(g) - .00014 * math.cos(2 * g); L -= math.radians(n / 36525 * 1.396971)
    V = P + np.array([R * math.cos(L), R * math.sin(L), 0.])[:, None]; o = math.radians(23.4392911); V = np.array([V[0], V[1] * math.cos(o) - V[2] * math.sin(o), V[1] * math.sin(o) + V[2] * math.cos(o)]); d = np.linalg.norm(V, axis=0)
    return np.degrees(np.arctan2(V[1], V[0])) % 360, np.degrees(np.arcsin(V[2] / d)), np.linalg.norm(P, axis=0), d


with ThreadPoolExecutor(2) as ex:
    a = ex.submit(query, **{'sb-kind': 'c'}); b = ex.submit(query, **{'sb-kind': 'a', 'sb-cdata': json.dumps({'AND': ['ad|GT|6']})}); A, B = a.result(), b.result()
D = [z for z in A + B if None not in z[1:7]]; nc = sum(None not in z[1:7] for z in A); print(len(A), 'comets,', nc, 'usable;', len(B), 'asteroid-type orbits reaching 6 au;', round(time.time() - T0), 's')
jd = 2458367.8186; ra0, de0 = 353.2637, -17.7512; ra, de, r, d = place(D, jd); r2, d2, _, _ = place(D, jd + 1)
mv = np.hypot((r2 - ra + 180) % 360 - 180, 0) * np.cos(np.radians(de)) * 3600; pa = np.degrees(np.arctan2(((r2 - ra + 180) % 360 - 180) * np.cos(np.radians(de)), d2 - de)) % 360; sp = np.hypot(mv, (d2 - de) * 3600)
s = np.degrees(np.arccos(np.clip(np.sin(np.radians(de)) * math.sin(math.radians(de0)) + np.cos(np.radians(de)) * math.cos(math.radians(de0)) * np.cos(np.radians(ra - ra0)), -1, 1)))
row = lambda i: f'  {D[i][0].strip():34s} {s[i]:6.2f} deg  sun {r[i]:5.1f} earth {d[i]:5.1f} au  {sp[i]:4.0f}"/day toward {pa[i]:3.0f}  e {float(D[i][1]):.3f} q {float(D[i][2]):.2f}  H {D[i][8]} M1 {D[i][9]} U {D[i][10]}'
print('signal: 344"/day toward 246, about 7.4 au from the Sun')
for t in ('2018 RR2', 'P/2012 B1', '2018 PR175', '2020 RR5', '2019 TG3'): [print(' test', row(i)) for i in range(len(D)) if t in D[i][0]]
print('comets nearest on the sky:'); [print(row(i)) for i in np.argsort(np.where(np.arange(len(D)) < nc, s, 999))[:8]]
print('all kinds, 5 to 11 au from the Sun:'); [print(row(i)) for i in np.argsort(np.where((r > 5) & (r < 11), s, 999))[:8]]
print('seconds', round(time.time() - T0))
