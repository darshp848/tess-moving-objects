"""Is the S17 1-3 slow peak 2026 WM7 = GCT0044?  Orbit fitted to the published positions (arXiv 2611.14330 ancillary file, 10 DECam positions 2014-2018,
and the 8 MPC positions of 2026 WM7 from station 587), n-body, seen from Earth's centre. Then its place on the TESS date. No images are used."""
import sys, json, math, numpy as np, nb
from astropy.time import Time
from scipy.optimize import least_squares
obs = []
for l in open(sys.argv[1]):
    if l.startswith('GCT0044'):
        p = [x.strip() for x in l.split('|')]; obs.append((Time(p[3].replace('Z', ''), scale='utc').tdb.mjd, float(p[4]), float(p[5]), 'GCT'))
for l in open(sys.argv[2]):
    if 'K26W07M' in l:
        y, m, d = int(l[15:19]), int(l[20:22]), float(l[23:32]); t = Time(f'{y}-{m:02d}-{int(d):02d}', scale='utc').mjd + d % 1
        ra = (int(l[32:34]) + int(l[35:37]) / 60 + float(l[38:44]) / 3600) * 15; de = (int(l[45:47]) + int(l[48:50]) / 60 + float(l[51:56]) / 3600) * (1 if l[44] == '+' else -1)
        obs.append((Time(t, format='mjd', scale='utc').tdb.mjd, ra, de, 'MPC'))
obs.sort(); t = np.array([o[0] for o in obs]); ra = np.array([o[1] for o in obs]); de = np.array([o[2] for o in obs]); ob = nb.earth(t); src = np.array([o[3] for o in obs])
t0 = 58408.0
def res(y, use):
    f = nb.integrate(y[:3], y[3:], t0, t); a, d, _ = nb.observe(f, t, ob); return np.r_[((a - ra + 180) % 360 - 180) * np.cos(np.radians(de)), d - de][np.r_[use, use]] * 3600
# start: published elements, mean anomaly scanned
best = None
for M in np.arange(0, 360, 2.):
    X, V = nb.from_elements(30.034, .0647, 20.349, 254.375, 220.034, M); s, w = nb.bodyv(10, t0); y = np.r_[X + s, V + w]
    u = (y[:3] - ob[np.argmin(abs(t - t0))]); u /= np.linalg.norm(u); k = np.argmin(abs(t - t0)); v = np.array([math.cos(math.radians(de[k])) * math.cos(math.radians(ra[k])), math.cos(math.radians(de[k])) * math.sin(math.radians(ra[k])), math.sin(math.radians(de[k]))])
    c = u @ v
    if best is None or c > best[0]: best = (c, M, y)
print('start M', best[1], 'angle to the 2018 place, deg', math.degrees(math.acos(min(1, best[0]))))
out = {}
for name, use in (('GCT0044 positions only (2014-2018)', src == 'GCT'), ('GCT0044 and 2026 WM7 together', src != '')):
    r = least_squares(res, best[2], args=(use,), x_scale=np.r_[np.full(3, 1e-3), np.full(3, 1e-6)], xtol=1e-14, ftol=1e-14); rr = res(r.x, src != '').reshape(2, -1)
    s, w = nb.bodyv(10, t0); el = nb.elements(r.x[:3] - s, r.x[3:] - w)
    print(name, ': rms of fitted positions %.2f"' % np.sqrt(np.mean(res(r.x, use) ** 2)), 'elements', {k: round(v, 3) for k, v in el.items()})
    for o, a, b in zip(obs, rr[0], rr[1]): print('   %s %.3f  dRA %8.2f" dDec %8.2f"' % (o[3], o[0], a, b))
    f = nb.integrate(r.x[:3], r.x[3:], t0, np.r_[t, 58776.7]); tt = np.array([58776.69335]); a, d, D = nb.observe(f, tt, nb.earth(tt))
    out[name] = dict(ra=float(a[0]), dec=float(d[0]), delta=float(D[0]), elements=el, rms=float(np.sqrt(np.mean(res(r.x, use) ** 2))), worst_wm7=float(np.abs(rr[:, src == 'MPC']).max()))
    pr, pd = 12.064984, 21.485825; sep = math.degrees(math.acos(math.sin(math.radians(d[0])) * math.sin(math.radians(pd)) + math.cos(math.radians(d[0])) * math.cos(math.radians(pd)) * math.cos(math.radians(a[0] - pr))))
    out[name]['sep_deg_from_peak'] = sep; print('   place on MJD 58776.693 (2019-10-20): RA %.4f Dec %.4f, %.2f au from Earth; the S17 peak is at 12.0650 +21.4858: %.2f deg away' % (a[0], d[0], D[0], sep))
json.dump(out, open(sys.argv[3], 'w'), indent=1)
