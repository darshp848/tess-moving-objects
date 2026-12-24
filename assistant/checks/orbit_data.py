"""Where each object was on the nights it shows up, from my own orbits. Output orbit_data.json: orbit curve and night positions, ecliptic J2000, au, from the Sun."""
import json, math, time
import numpy as np
OUT = {}; EPS = math.radians(23.4392911); ROT = np.array([[1, 0, 0], [0, math.cos(EPS), math.sin(EPS)], [0, -math.sin(EPS), math.cos(EPS)]]); MUS = .01720209895**2 * 1.0013418
def elements(x, v, mu=MUS):
    r = np.linalg.norm(x); h = np.cross(x, v); ev = np.cross(v, h) / mu - x / r; e = np.linalg.norm(ev); a = 1 / (2 / r - v @ v / mu); q = (h @ h) / mu / (1 + e)
    return dict(a=float(a), e=float(e), i=math.degrees(math.acos(h[2] / np.linalg.norm(h))), q=float(q), node=math.degrees(math.atan2(h[0], -h[1])) % 360), ev / e, np.cross(h / np.linalg.norm(h), ev / e), h @ h / mu
def curve(x, v, rmax=70):
    el, P, Q, p = elements(x, v); nu = np.linspace(-math.pi, math.pi, 1441); d = 1 + el['e'] * np.cos(nu); ok = d > p / rmax if el['e'] >= .98 else d > 0; r = p / d[ok]; return el, (np.outer(r * np.cos(nu[ok]), P) + np.outer(r * np.sin(nu[ok]), Q)).tolist()
def cal(jd): t = time.gmtime((jd - 2440587.5) * 86400); return f'{t.tm_year}-{t.tm_mon:02d}-{t.tm_mday:02d}'
def save(name, G, st, times):
    lo, hi = G['lo'], G['hi']; tr = G['path'](st, lo, hi); sun = lambda t: np.array([np.interp(t, G['g0'] + G['hh'] * np.arange(G['TB'][10].shape[0]), G['TB'][10][:, k]) for k in (1, 2, 3)]); sv = (sun(G['t0'] + 5) - sun(G['t0'] - 5)) / 10
    el, c = curve(ROT @ (st[:3]), ROT @ (st[3:])); N = [dict(date=cal(t), jd=float(t), by=b, xyz=(ROT @ (G['pos'](tr, t) - sun(t))).tolist()) for t, b in sorted(times)]
    OUT[name] = dict(el=el, curve=c, nights=N); print(name, {k: round(v, 3) for k, v in el.items()}, len(N), 'nights', N[0]['date'], N[-1]['date'], 'distance now', round(float(np.linalg.norm(N[-1]['xyz'])), 2))
def one_per_night(T):
    d = {}
    for t, b in sorted(T): d.setdefault(round(t - .2), (t, b))
    return list(d.values())
s = open('own_p3_old.py', encoding='utf-8').read(); G = {}; exec(s, G); Os = json.load(open('p3_positions.json'))
save('signal 3', G, G['s2'], one_per_night([(o['jd_mid'], {'W84': 'DECam', 'F51': 'Pan-STARRS', '645': 'SDSS'}[o['site']]) for o in Os]))
s = open('no_s30.py', encoding='utf-8').read(); s = s[:s.index('for name, out in')]; G = {}; exec(s, G); st = G['fit'](range(G['n']), G['st0'])[0]
T = [(o['jd_mid'], 'SDSS' if o['image'].startswith('sdss') else 'DECam') for o in json.load(open('s17_positions.json'))] + [(o['mjd'] + 2400000.5, 'Pan-STARRS') for o in json.load(open('s17_ps1.json')) if o.get('hit')]
save('Sector 17 object', G, st, one_per_night(T))
# Sector 11: my own rough orbit from the two TESS signals only (place and daily motion in each sector), Sun only
H = G['horizons']; t1, t2 = 2457000 + 1610.31, 2457000 + 2319.939; E = {}
for t in (t1, t2): b = H('399', '500@10', TLIST="'" + ','.join(f'{q:.5f}' for q in (t - 5, t, t + 5)) + "'"); E[t] = b[np.argsort(b[:, 0])][:, 1:4]
def go(x, v, t0, t):
    n = max(1, int(abs(t - t0) / 5)); h = (t - t0) / n; f = lambda y: np.r_[y[3:], -MUS * y[:3] / np.linalg.norm(y[:3])**3]; y = np.r_[x, v]
    for _ in range(n): k1 = f(y); k2 = f(y + h / 2 * k1); k3 = f(y + h / 2 * k2); k4 = f(y + h * k3); y = y + h / 6 * (k1 + 2 * k2 + 2 * k3 + k4)
    return y
D = {t1: (211.2696, -30.0874, 13.35 * 21.0, 285.9), t2: (197.3142, -30.5116, 258.4, 288.2)}                                                              # RA, Dec, arcsec per day, direction
def sky(y0, t):
    p = []
    for k, d in enumerate((-5, 0, 5)):
        y = go(y0[:3], y0[3:], t1, t + d); u = y[:3] - E[t][k]; u = go(y0[:3], y0[3:], t1, t + d - np.linalg.norm(u) * .0057755)[:3] - E[t][k]; p.append((math.degrees(math.atan2(u[1], u[0])) % 360, math.degrees(math.asin(u[2] / np.linalg.norm(u)))))
    c = math.cos(math.radians(p[1][1])); return p[1][0], p[1][1], (p[2][0] - p[0][0]) * c * 360, (p[2][1] - p[0][1]) * 360
def res(y0):
    o = []
    for t, (a, d, m, pa) in D.items(): s = sky(y0, t); o += [(s[0] - a) * math.cos(math.radians(d)) * 3600 / 30, (s[1] - d) * 3600 / 30, (s[2] - m * math.sin(math.radians(pa))) / 4, (s[3] - m * math.cos(math.radians(pa))) / 4]
    L = elements(y0[:3], y0[3:])[0]; o += [(L['e'] - 1.004) / .004, (L['q'] - 16.71) / .06]                                                 # tie to the careful fits (cloud: 1.004, 16.70; Astra: 1.004, 16.71)
    return np.array(o)
u = lambda a, d: np.array([math.cos(math.radians(d)) * math.cos(math.radians(a)), math.cos(math.radians(d)) * math.sin(math.radians(a)), math.sin(math.radians(d))]); best = None
for r1 in (12, 15, 17, 20, 25):
    for r2 in (12, 15, 17, 20, 25):
        x1, x2 = E[t1][1] + r1 * u(*D[t1][:2]), E[t2][1] + r2 * u(*D[t2][:2]); xm = (x1 + x2) / 2; y = np.r_[x1, (x2 - x1) / (t2 - t1) + MUS * xm / np.linalg.norm(xm)**3 * (t2 - t1) / 2]; sc = np.array([1e-3] * 3 + [1e-7] * 3); lam = 1e-3; f = res(y); c = f @ f
        for _ in range(40):
            J = np.array([(res(y + sc * np.eye(6)[k]) - f) for k in range(6)]).T; A = J.T @ J; dx = np.linalg.solve(A + lam * np.diag(np.diag(A)), -J.T @ f); fn = res(y + sc * dx)
            if fn @ fn < c: y, f, dc, c, lam = y + sc * dx, fn, c - fn @ fn, fn @ fn, lam / 5
            else: lam *= 6; dc = 1
            if dc < 1e-6 or lam > 1e8: break
        if best is None or c < best[0]: best = (c, y)
c, y = best; el, cv = curve(ROT @ y[:3], ROT @ y[3:]); print('Sector 11, my rough fit: misfit %.2f for 4 spare numbers' % c, {k: round(v, 3) for k, v in el.items()}, '| the lead says i 151.4 q 16.7 e 1.004 node 70.3')
OUT['Sector 11 signal'] = dict(el=el, curve=cv, nights=[dict(date=cal(t), jd=t, by=b, xyz=(ROT @ go(y[:3], y[3:], t1, t)[:3]).tolist()) for t, b in ((2458261.6, 'DECam'), (t1, 'TESS'), (t2, 'TESS'))])
json.dump(OUT, open('orbit_data.json', 'w'))
