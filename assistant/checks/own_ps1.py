"""Own check of the Pan-STARRS single exposures of the Sector 17 object. Orbit: my own fit of the 7 DECam and SDSS positions (no Pan-STARRS).
1. Hits: offset from my place. 2. Misses: every exposure deep enough to show it (expected S/N >= 5) without a hit. For those, all detections of that
exposure around the place are asked from MAST: is the place inside a hole of the detector (gap, dead cell), beside a bright star, or truly empty?"""
import sys
src = open('own_nbody.py', encoding='utf-8').read().replace("JD2456400.5", "JD2455000.5").replace("'1760'", "'2320'"); src = src[:src.index("start = moved(")]
a, b = src.index("ztf = np.array"), src.index("lo, hi = ")
src = src[:a] + """J1 = json.load(open('s17_ps1.json')); PT = np.array([o['mjd'] for o in J1]) + 2400000.5 + 69.184 / 86400; allt = np.r_[jd, PT]; SITE = [o['site'] for o in O] + ['F51'] * len(J1); E = np.zeros((len(allt), 3))
for s0 in sorted(set(SITE)):
    I = [i for i, q in enumerate(SITE) if q == s0]
    for u in range(0, len(I), 45):
        W = I[u:u + 45]; tl = sorted({round(float(allt[i]), 6) for i in W}); tb = horizons('0', s0 + '@399', TLIST="'" + ','.join(f'{t:.6f}' for t in tl) + "'")
        for i in W: E[i] = -tb[np.argmin(abs(tb[:, 0] - allt[i])), 1:4]
""" + src[b:].replace("lo, hi = EP - 2 * 25", "lo, hi = EP - 2 * 670")
exec(src)
st, C, r7, c7 = fit(range(n), moved('s17_orbit4.json')); print(f'own orbit from {n} positions, chi2 {c7:.1f} for {2 * n - 6}; {time.time() - T0:.0f} s'); tr = path(st, lo, hi)
mag = {'g': 22.9, 'r': 21.9, 'i': 21.6, 'z': 21.3, 'y': 21.2}; hits, miss = [], []
for i, o in enumerate(J1):
    p = place(tr, n + i); o['own'] = p; dep = o.get('depth'); o['exp'] = 5 * 10**(.4 * (dep - mag[o['filt']])) if dep else None
    if o.get('hit'): d = diff((o['ra'], o['dec']), p); s = math.hypot(o['raErr'], .05); hits.append((*d, s)); print(f"  hit {o['mjd']:.4f} {o['filt']} S/N {o['sn']:.1f} (expected {o['exp']:.1f}) mag {o['mag']:.2f}: {d[0]:+.2f} {d[1]:+.2f} arcsec, error {s:.2f}")
    elif o['exp'] and o['exp'] >= 5: miss.append(o)
Hh = np.array(hits); print(f'{len(hits)} hits: mean {Hh[:, 0].mean():+.3f} {Hh[:, 1].mean():+.3f}, rms {np.sqrt((Hh[:, 0]**2).mean()):.2f} {np.sqrt((Hh[:, 1]**2).mean()):.2f} arcsec; chi2 {np.sum((Hh[:, :2] / Hh[:, 2:])**2):.0f} for {2 * len(hits)}')
print('exposures without any detection near the place (n = 0), by filter:', {f: sum(o['filt'] == f and not o.get('n') for o in J1) for f in 'grizy'}); print(len(miss), 'exposures deep enough without a hit')
seen = set()
for o in miss:
    key = round(o['mjd'], 4)
    if key in seen: continue
    seen.add(key); p = o['own']; q = {'ra': f'{p[0]:.6f}', 'dec': f'{p[1]:.6f}', 'radius': '0.05', 'obsTime.gt': f"{o['mjd'] - 2e-4:.6f}", 'obsTime.lt': f"{o['mjd'] + 2e-4:.6f}", 'columns': '[ra,dec,psfFlux,psfFluxErr,psfQfPerfect]', 'pagesize': '3000', 'format': 'json'}
    try: R0 = get('https://catalogs.mast.stsci.edu/api/v0.1/panstarrs/dr2/detections.json?' + urllib.parse.urlencode(q)); rows = R0['data']
    except Exception as e: print(f"  {o['mjd']:.4f} {o['filt']}: MAST did not answer, {type(e).__name__}"); continue
    if not rows: print(f"  {o['mjd']:.4f} {o['filt']}: no detections at all"); continue
    rows = [list(x.values()) if isinstance(x, dict) else x for x in rows]; XY = np.array([diff((x[0], x[1]), p) for x in rows]); rr = np.hypot(*XY.T); near = [int(((rr > a) & (rr < b)).sum()) for a, b in ((0, 20), (20, 40), (40, 80), (80, 180))]
    br = [round(float(rr[j]), 1) for j in range(len(rows)) if rows[j][2] and rows[j][2] > 1e-3 and rr[j] < 40]
    print(f"  {o['mjd']:.4f} {o['filt']} expected S/N {o['exp']:.1f}: detections within 0-20, 20-40, 40-80, 80-180 arcsec: {near}, even cover would give {[round(len(rows) * (b * b - a * a) / 180**2, 1) for a, b in ((0, 20), (20, 40), (40, 80), (80, 180))]}; nearest {rr.min():.1f}; bright stars within 40 at {br}")
print('seconds', round(time.time() - T0))
