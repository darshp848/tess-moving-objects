"""Own orbit fit to the final DECam positions of signal 3 (nothing from the lead's fit is used except a starting guess). Kepler orbit
about the barycentre, observer from JPL Horizons, light time. Then: fit without 2024 and predict it; fit each night left out; the 2025
place with its error. usage: own_fit.py peak3_final.json"""
import json, math, sys
import numpy as np
sys.stdout.reconfigure(encoding='utf-8'); S = r'.'
src = open(S + r'\exact_place.py', encoding='utf-8').read(); exec(src[:src.index("T = [(o['utc_mid']")])          # kepler, u, imports, start state
O = [o for o in json.load(open(S + '\\' + sys.argv[1]))['observations'] if o['obscode'] == 'W84']; n = len(O)
tm = [o['utc_mid'] for o in O] + ['2025-06-01T03:22:38.09']; jd = np.array([u(t) + 69.184 / 86400 for t in tm])
q = {'format': 'json', 'COMMAND': "'0'", 'CENTER': "'W84@399'", 'EPHEM_TYPE': "'VECTORS'", 'REF_PLANE': "'FRAME'", 'OUT_UNITS': "'AU-D'", 'VEC_TABLE': "'1'", 'CSV_FORMAT': "'YES'", 'TLIST': "'" + ','.join(f'{j:.7f}' for j in jd) + "'", 'TIME_TYPE': "'TDB'", 'OBJ_DATA': "'NO'"}
r = json.loads(urllib.request.urlopen('https://ssd.jpl.nasa.gov/api/horizons.api?' + urllib.parse.urlencode(q), timeout=30).read())['result']
L = [l.split(',') for l in r.split('$$SOE')[1].split('$$EOE')[0].strip().split('\n')]; P = {float(l[0]): -np.array([float(v) for v in l[2:5]]) for l in L}; E = [P[min(P, key=lambda k: abs(k - j))] for j in jd]
def place(st, k):
    lt = .24
    for _ in range(4): X = kepler(st[:3], st[3:], jd[k] - lt - t0) - E[k]; lt = np.linalg.norm(X) / c
    return math.degrees(math.atan2(X[1], X[0])) % 360, math.degrees(math.asin(X[2] / np.linalg.norm(X)))
ra = np.array([o['ra_deg'] for o in O]); de = np.array([o['dec_deg'] for o in O]); sr = np.array([o.get('sigma_ra_cosdec_arcsec', o.get('sigma_arcsec')) for o in O]); sd = np.array([o.get('sigma_dec_arcsec', o.get('sigma_arcsec')) for o in O])
sc = np.array([1e-3] * 3 + [1e-6] * 3)
def res(st, use): return np.array([v for k in use for p in [place(st, k)] for v in ((ra[k] - p[0]) * math.cos(math.radians(de[k])) * 3600 / sr[k], (de[k] - p[1]) * 3600 / sd[k])])
def fit(use):
    st = s * np.array([1.0003, 1.0003, 1.0003, 1.0002, 1.0002, 1.0002]) if len(use) == n else s.copy()
    for _ in range(12):
        b = res(st, use); A = np.array([(res(st + np.eye(6)[i] * sc[i] * .01, use) - b) / .01 for i in range(6)]).T; d = np.linalg.lstsq(A, -b, rcond=1e-14)[0]; st = st + d * sc
        if np.max(np.abs(d)) < 1e-7: break
    return st, np.linalg.inv(A.T @ A), res(st, use)
def pred(st, C, k):
    p = place(st, k); G = np.array([[(place(st + np.eye(6)[i] * sc[i] * .01, k)[0] - p[0]) * math.cos(math.radians(p[1])) * 3600 / .01, (place(st + np.eye(6)[i] * sc[i] * .01, k)[1] - p[1]) * 3600 / .01] for i in range(6)]).T; return p, np.sqrt(np.diag(G @ C @ G.T))
st, C, b = fit(range(n)); x = b[::2] * sr; y = b[1::2] * sd
print(f'{n} positions, chi2 {b @ b:.1f} for {2 * n - 6} free; rms RA {np.sqrt(np.mean(x**2)):.3f} Dec {np.sqrt(np.mean(y**2)):.3f} total per axis {np.sqrt(np.mean(np.r_[x, y]**2)):.3f}; largest {np.max(np.hypot(x, y)):.3f} arcsec')
for k in range(n): print('  ', O[k]['utc_mid'][:19], O[k]['filter'], f'{x[k]:+.3f} {y[k]:+.3f} arcsec  sigma {sr[k]:.3f} {sd[k]:.3f}')
X, V = st[:3], st[3:]; h = np.cross(X, V); rr = np.linalg.norm(X); a = 1 / (2 / rr - V @ V / mu); e = np.linalg.norm(np.cross(V, h) / mu - X / rr); o = math.radians(23.4392911); hz = -h[1] * math.sin(o) + h[2] * math.cos(o)
print(f'barycentric a {a:.3f} e {e:.4f} i {math.degrees(math.acos(hz / np.linalg.norm(h))):.3f} r {rr:.2f} au')
for d in sorted({t[:10] for t in tm[:n]}):
    out = [k for k in range(n) if tm[k][:10] == d]; s1, C1, _ = fit([k for k in range(n) if k not in out]); p, er = pred(s1, C1, out[0]); print(f'  without {d}: predicts it {(ra[out[0]] - p[0]) * math.cos(math.radians(de[out[0]])) * 3600:+.2f} {(de[out[0]] - p[1]) * 3600:+.2f} arcsec off, prediction error {er[0]:.2f} {er[1]:.2f}')
p, er = pred(st, C, n); print(f'2025-06-01: {p[0]:.6f} {p[1]:+.6f} error {er[0]:.2f} {er[1]:.2f} arcsec; earlier prediction 204.161369 +20.273472')
