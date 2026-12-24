"""The missed Pan-STARRS night 2009-07-07 of the S17 object. python ps1extra.py"""
import json, pickle, numpy as np, night, ls1, ps1nights_lib as L; from astropy.time import Time
S = ls1.SP + '/'; L.setup('s17', '../../results/archive/s17_orbit8.json'); I = L.load(S + 'x17', 55019); print(len(I), 'images usable'); o, st, k = night.run('55019', I, .25); o['images'] = [i['name'] for i in k]; pickle.dump((st['Z'], st['den'], st['ax'], o), open(S + 'st_s17_55019.pkl', 'wb'))
rng = np.random.default_rng(3); C = np.mean([im['C'] for im in k], 0); c, s = night.noise(st); g = st['den'] > .5 * st['den'][st['n'], st['n']]; m = n = 0; mx = 0
for _ in range(20000):
    e, q = rng.uniform(-58, 58, 2); i, j = int(round(e / st['g'])) + st['n'], int(round(q / st['g'])) + st['n']
    if np.hypot(e, q) < 6 or not g[j, i]: continue
    z = night.peak(st, C, e, q, c, s); n += 1
    if z: mx = max(mx, z['sn']); w = night.width(st, z['E'], z['N'], o['fwhm'] / st['g'] / 2.355)[0] if z['sn'] >= 5 else 0; m += z['sn'] >= 5 and abs(w - 1) < .4
    if n == 400: break
print('shifted places that pass', m, 'of', n, 'highest', round(mx, 1)); o['control400'] = [int(m), n, float(mx)]
if 'dE' in o: a, d, _, dm = night.place(o['jd_mid'], 'F51'); r, q = (float(v) for v in night.tan(a, d, o['dE'], o['dN'])); o.update(ra=r, dec=q); print(Time(o['jd_mid'], format='jd').iso, '%.6f %+.6f' % (r, q), 'mag %.2f' % (21.55 + dm - 2.5 * np.log10(o['rel_flux'])))
json.dump(o, open('../../results/archive/s17_ps1_55019.json', 'w'), indent=0, default=float)
