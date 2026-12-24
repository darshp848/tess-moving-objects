"""Outside reviewer: does the brightness follow the distance? My magnitudes (zero point from DR10 PSF stars on the same chip) minus 5 log10(r delta), per band.
All exposures with S/N >= 5 at the place and a zero point (the 14 claimed + the extra ones). mags.py x DE440s.bsp"""
import sys, json, numpy as np
import own_orbit as oo; oo.EP = 2458339.5
xA = np.array(json.load(open('orb_a24.json'))['A']['state']); R = [r for r in json.load(open('cut.json')) + json.load(open('extra.json')) if r.get('status') == 'ok' and r.get('mag') and 5 <= r.get('sn', 0) < 100]
R.sort(key=lambda r: r['mjd_mid']); ob = [oo.earth_site(r['mjd_mid'], (-70.8065, -30.1697, 2207.)) for r in R]; S = oo.sky(xA, [(float(a), b) for a, b in ob]); P = oo.orbit(xA, min(float(a) for a, b in ob) - 2, max(float(a) for a, b in ob) + 2)
for b in 'griz':
    H = []
    for r, s, o in zip(R, S, ob):
        if r['filt'] != b: continue
        rh = np.linalg.norm(P(float(o[0])) - oo.K[0, 10].compute(float(o[0])) / oo.AU); h = r['mag'] - 5 * np.log10(rh * s[2]); H.append(h); print('%s %s mag %.2f +- %.2f  r %.2f delta %.2f  reduced %.2f' % (r['image'], b, r['mag'], 1.086 / r['sn'], rh, s[2], h))
    if H: print('  band %s: n %d, reduced magnitude median %.2f, scatter (sd) %.2f, range %.2f to %.2f; raw magnitude range %.2f' % (b, len(H), np.median(H), np.std(H), min(H), max(H), max(r['mag'] for r in R if r['filt'] == b) - min(r['mag'] for r in R if r['filt'] == b)))
