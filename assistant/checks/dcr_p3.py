"""Could the atmosphere's color shift (Bernstein et al. 2017, Eq. 21, Table 3) bias signal 3's orbit? Shift all DECam positions as if the object were 1 mag redder, or bluer, than the reference stars, and fit again."""
import json, math
import numpy as np
G = {}; exec(open('own_p3_old.py', encoding='utf-8').read(), G); O = json.load(open('p3_positions.json')); F = {o['image']: o for o in json.load(open('peak3_final.json'))['observations']}
K = dict(g=.0450, r=.0084, i=.0032, z=.0014, Y=.0011); LAT, LON = math.radians(-30.169), -70.8063; ra0, de0 = np.array(G['ra'], float), np.array(G['de'], float); E, N = np.zeros(len(O)), np.zeros(len(O)); big = []
for k, o in enumerate(O):
    if o['site'] != 'W84': continue
    f = F[o['image']]; T = (o['jd_mid'] - 2451545) ; lst = (280.46061837 + 360.98564736629 * T + LON) % 360; ha = math.radians(lst - o['ra']); d = math.radians(o['dec'])
    cz = math.sin(LAT) * math.sin(d) + math.cos(LAT) * math.cos(d) * math.cos(ha); tz = math.tan(math.acos(cz)); q = math.atan2(math.sin(ha), math.tan(LAT) * math.cos(d) - math.sin(d) * math.cos(ha)); s = K[f['filter']] * tz      # q: parallactic angle, zenith direction = (sin q east, cos q north)
    E[k], N[k] = s * math.sin(q), s * math.cos(q); big.append((round(1000 * s), f['filter'], o['image'], round(1 / cz, 2), f['airmass'], round(1000 * min(o['sig']))))
print('shift per magnitude of color difference (mas), band, image, my airmass, header airmass, measuring error (mas)'); [print('  ', b) for b in sorted(big, reverse=True)]
g, r_, i = [np.mean([f['mag'] for f in F.values() if f['filter'] == b]) for b in 'gri']; print(f'object g-i about {g - i:.2f}, g-r {g - r_:.2f}, r-i {r_ - i:.2f}')
for c in (0, 1, -1):
    G['ra'], G['de'] = ra0 + c * E / 3600 / np.cos(np.radians(de0)), de0 + c * N / 3600; s, C, r, x = G['fit'](range(G['n']), G['s2']); st = s; X, V = st[:3], st[3:]; mu = G['K2'] * 1.0013418; R = np.linalg.norm(X); a = 1 / (2 / R - V @ V / mu); h = np.cross(X, V); e = np.linalg.norm(np.cross(V, h) / mu - X / R)
    print(f'color difference {c:+d} mag: chi2 {x:.2f} for {2 * G["n"] - 6}, a {a:.3f} au, e {e:.4f}')
