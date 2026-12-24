"""Own orbit of the Sector 17 object from the measured DECam positions ONLY (no TESS, no ZTF; the cloud orbit is just the starting guess).
Sun plus Jupiter to Neptune from JPL Horizons, RK4, light time, observer at Cerro Tololo. Then: leave one out; predict 2024 from 2018 and 2023;
compare with the orbit that came from the ZTF stacks of 2019 alone; place in the 06:00 image of 2 September 2018."""
import json, math, sys, time, urllib.parse, urllib.request
import numpy as np
sys.stdout.reconfigure(encoding='utf-8', line_buffering=True); T0 = time.time(); c = 173.144632674; K2 = .01720209895**2
get = lambda u: json.loads(urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'python-urllib'}), timeout=50).read())
def horizons(body, center, **w):
    q = {'format': 'json', 'COMMAND': f"'{body}'", 'CENTER': f"'{center}'", 'EPHEM_TYPE': "'VECTORS'", 'REF_PLANE': "'FRAME'", 'OUT_UNITS': "'AU-D'", 'VEC_TABLE': "'2'", 'CSV_FORMAT': "'YES'", 'OBJ_DATA': "'NO'", 'TIME_TYPE': "'TDB'", **w}
    r = get('https://ssd.jpl.nasa.gov/api/horizons.api?' + urllib.parse.urlencode(q))['result']; return np.array([[float(v) for v in l.split(',')[:1] + l.split(',')[2:8]] for l in r.split('$$SOE')[1].split('$$EOE')[0].strip().split('\n')])
H = 5.0; G = {10: 1.00000597682, 5: 1 / 1047.3486, 6: 1 / 3497.898, 7: 1 / 22902.98, 8: 1 / 19412.24}                     # Sun with the inner planets
TB = {b: horizons(b, '500@0', START_TIME="'JD2456400.5'", STOP_TIME="'JD2460800.5'", STEP_SIZE="'1760'") for b in G}      # one row per 2.5 days
g0 = TB[10][0, 0]; hh = TB[10][1, 0] - g0; assert abs(hh - 2.5) < 1e-6, hh
P = np.array([TB[b][:, 1:4] for b in G]); M = np.array([K2 * m for m in G.values()])
def acc(x, k): d = P[:, k] - x; return (M[:, None] * d / (np.sum(d * d, 1)**1.5)[:, None]).sum(0)
EP = 1 + 2 * round((2458405.5 - g0) / 5); t0 = g0 + EP * hh - hh                                                           # epoch in October 2018, on the grid
EP = round((t0 - g0) / hh)
def path(st, lo, hi):                                                          # positions and velocities every 5 days from the epoch, both ways
    out = {EP: np.array(st)}
    for sg, end in ((1, hi), (-1, lo)):
        s, k = np.array(st, float), EP; h = sg * H
        while (k - end) * sg < 0:
            f = lambda y, j: np.r_[y[3:], acc(y[:3], j)]; k1 = f(s, k); k2 = f(s + h / 2 * k1, k + sg); k3 = f(s + h / 2 * k2, k + sg); k4 = f(s + h * k3, k + 2 * sg); s = s + h / 6 * (k1 + 2 * k2 + 2 * k3 + k4); k += 2 * sg; out[k] = s
    return out
def pos(tr, t):
    k = EP + 2 * math.floor((t - t0) / H); a, b = tr[k], tr[k + 2]; x = (t - (g0 + k * hh)) / H
    return (2 * x**3 - 3 * x * x + 1) * a[:3] + (x**3 - 2 * x * x + x) * H * a[3:] + (3 * x * x - 2 * x**3) * b[:3] + (x**3 - x * x) * H * b[3:]
O = json.load(open('s17_positions.json')); n = len(O); jd = np.array([o['jd_mid'] for o in O]) + 69.184 / 86400
extra = {'2018-09-02 06:00:57': 2458363.750660 + 69.184 / 86400}; ztf = np.array([2458716.9, 2458776.8, 2458836.7]); allt = np.r_[jd, list(extra.values()), ztf]
E = horizons('0', 'W84@399', TLIST="'" + ','.join(f'{j:.7f}' for j in allt) + "'"); E = np.array([-E[np.argmin(abs(E[:, 0] - j)), 1:4] for j in allt])
lo, hi = EP - 2 * 25, EP + 2 * 450
def place(tr, k):
    lt = .13
    for _ in range(4): X = pos(tr, allt[k] - lt) - E[k]; lt = np.linalg.norm(X) / c
    return np.array([math.degrees(math.atan2(X[1], X[0])) % 360, math.degrees(math.asin(X[2] / np.linalg.norm(X)))])
ra = np.array([o['ra'] for o in O]); de = np.array([o['dec'] for o in O]); sg = np.array([o['sig'] for o in O])
diff = lambda p, q: np.array([(p[0] - q[0]) * math.cos(math.radians(q[1])) * 3600, (p[1] - q[1]) * 3600])
def model(st, use): tr = path(st, lo, hi); return np.array([place(tr, k) for k in use])
sc = np.array([1e-3] * 3 + [1e-6] * 3); prior = np.array([1e9] * 6)
def fit(use, st, damp=0):
    use = list(use)
    for _ in range(9):
        m = model(st, use); b = np.concatenate([diff((ra[k], de[k]), m[i]) / sg[k] for i, k in enumerate(use)]); A = np.zeros((2 * len(use), 6))
        for j in range(6): d = np.zeros(6); d[j] = sc[j]; mj = model(st + d, use); A[:, j] = np.concatenate([diff(mj[i], m[i]) / sg[k] for i, k in enumerate(use)])
        x = np.linalg.lstsq(A, b, rcond=1e-12)[0]; st = st + x * sc
        if np.max(abs(x)) < 1e-5: break
    m = model(st, use); r = [diff((ra[k], de[k]), m[i]) for i, k in enumerate(use)]; return st, np.linalg.pinv(A.T @ A, rcond=1e-15), np.array(r), float(sum(np.sum((q / sg[k])**2) for q, k in zip(r, use)))
def pred(st, C, k):
    p = model(st, [k])[0]; J = np.array([diff(model(st + np.eye(6)[j] * sc[j], [k])[0], p) for j in range(6)]).T; return p, np.sqrt(np.diag(J @ C @ J.T))
def moved(f):                                                                  # a cloud state at another epoch, brought to ours
    S = json.load(open(f)); s, t = np.array(S['state']), S['epoch']; st = s.copy(); k = 0
    import functools
    x, tt = s.copy(), t; ip = lambda q: np.array([np.interp(q, g0 + hh * np.arange(P.shape[1]), P[i, :, j]) for i in range(5) for j in range(3)]).reshape(5, 3)
    a = lambda y, q: np.r_[y[3:], ((ip(q) - y[:3]) * (M / np.sum((ip(q) - y[:3])**2, 1)**1.5)[:, None]).sum(0)]; N = 200; h = (t0 - t) / N
    for _ in range(N): k1 = a(x, tt); k2 = a(x + h / 2 * k1, tt + h / 2); k3 = a(x + h / 2 * k2, tt + h / 2); k4 = a(x + h * k3, tt + h); x = x + h / 6 * (k1 + 2 * k2 + 2 * k3 + k4); tt += h
    return x
start = moved('s17_orbit4.json'); st, C, r, chi = fit(range(n), start + sc * np.array([3, -2, 2, 5, -5, 5]))
print(f'DECam only: {n} positions, chi2 {chi:.1f} for {2 * n - 6} free; largest residual {np.max(np.hypot(*r.T)):.3f} arcsec; {time.time() - T0:.0f} s')
for o, q, s in zip(O, r, sg): print('   ', o['image'], f"{q[0]:+.3f} {q[1]:+.3f}  sigma {s[0]:.3f} {s[1]:.3f}")
X, V = st[:3], st[3:]; mu = K2 * 1.0013418; R = np.linalg.norm(X); a = 1 / (2 / R - V @ V / mu); h = np.cross(X, V); e = np.linalg.norm(np.cross(V, h) / mu - X / R); ob = math.radians(23.4392911); inc = math.degrees(math.acos((-h[1] * math.sin(ob) + h[2] * math.cos(ob)) / np.linalg.norm(h)))
print(f'barycentric a {a:.3f} e {e:.4f} i {inc:.3f} q {a * (1 - e):.2f} r {R:.2f} au')
for k in range(n):
    u = [j for j in range(n) if j != k]; s1, C1, r1, c1 = fit(u, st); p, er = pred(s1, C1, k); d = diff((ra[k], de[k]), p); print(f"   without {O[k]['image'][4:10]}: chi2 {c1:.1f} for {2 * len(u) - 6}; that image is {d[0]:+.2f} {d[1]:+.2f} arcsec off, prediction error {er[0]:.2f} {er[1]:.2f}")
p, er = pred(st, C, n); print(f'2018-09-02 06:00:57 place {p[0]:.6f} {p[1]:+.6f} error {er[0]:.3f} {er[1]:.3f} arcsec')
tz = path(moved('s17_orbit0.json'), lo, hi)
for k, d in zip(range(n + 1, n + 4), ('2019-08-21', '2019-10-20', '2019-12-19')): p, er = pred(st, C, k); q = diff(place(tz, k), p); print(f'{d}: orbit from the ZTF stacks alone minus DECam-only orbit {q[0]:+.2f} {q[1]:+.2f} arcsec (DECam-only error {er[0]:.2f} {er[1]:.2f})')
print('seconds', round(time.time() - T0))
