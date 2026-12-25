"""A34: orbit with the chain of September 2018 -> S/q/ours34.json, and its places on every image of the list."""
import os, json, numpy as np, ours, core, path; from astropy.time import Time
S = os.environ['S']; c = json.load(open(S + '/q/link34_true.json'))['chains'][0]; J = json.load(open('../positions.json')); P = [p for p in J['A34']['positions'] if p.get('session') != 'three-1']; M = {}
for n, s in zip(c['images'], c['src']): m = float(np.load(f'{S}/q/s34/{n}.npz')['mjd']); P.append(dict(image=n, stn='W84', utc_mid=Time(m, format='mjd').isot + 'Z', ra_deg=s[0], dec_deg=s[1], rms_ra=max(s[6], .06), rms_dec=max(s[6], .06)))
g = ours.ground(P); fr = core.Frame(ours.ground(P[:6]))
for tag, D in (('G', g), ('T', g + ours.tess('A34'))):
    p0 = np.array(json.load(open(S + '/ours0.json'))['A34']['p']); a = ours.solve(D, p0, fr); o = ours.pack('A34', D, *a, len(P)); print(tag, 'chi2 %.2f of %d chance %.3f' % (o['chi2'], o['dof'], o['chance']), {k: round(v, 4) for k, v in o['el'].items()}, 'worst %.2f' % o['max_sigma'], o['res'])
    if tag == 'G': json.dump(dict(A34=o), open(S + '/q/ours34.json', 'w')); O = o
H, _ = path.H0('A34', O, J); T = {}
for f in sorted(os.listdir(S + '/q/s34')):
    z = np.load(f'{S}/q/s34/{f}'); T.setdefault((f.split('-')[1], float(z['mjd']), str(z['band'])), []).append(f)
import link34b as L; CH = {c.name: c for c in L.load()}
for (e, m, b), fs in sorted(T.items(), key=lambda x: x[0][1]):
    q = path.geom(O, [m + 2400000.5], 'W84')[0]; hit = []
    for f in fs:
        c = CH[f[:-4]]; x, y = L.topix(c, np.array([q['ra']]), np.array([q['dec']]))[0]
        if 0 < x < c.shape[1] and 0 < y < c.shape[0]: v = float(c.M[int(round(y)) - 0 if y < c.shape[0] - 1 else int(y), min(int(round(x)), c.shape[1] - 1)]); z = np.hypot((c.R[:, 0] - q['ra']) * np.cos(np.radians(q['dec'])), c.R[:, 1] - q['dec']) * 3600; k = z.argmin(); hit.append((c.name, round(float(x)), round(float(y)), 'peak in 1": %.1f' % v, 'lim5 %.2f' % c.lim, 'nearest source %.2f" S/N %.1f mag %.2f w %.2f r %.2f' % (z[k], *c.R[k, 2:6])))
    print(Time(m, format='mjd').isot[:16], e, b, 'expect %.2f' % (H + q['dm'] + path.COL[b]), 'place %.5f %.5f sig %.2f' % (q['ra'], q['dec'], q['long']), hit)
for d, b in (('2020-10-23T05:12:46', 'i'), ('2021-02-16T02:05:37', 'r'), ('2021-02-24T01:50:57', 'i')): q = path.geom(O, [Time(d).jd], 'W84')[0]; print(d, 'place %.6f %.6f sig %.2f x %.2f' % (q['ra'], q['dec'], q['long'], q['short']))
