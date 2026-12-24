"""Table of single Pan-STARRS images of the S17 object that pass. python singletab.py"""
import json, numpy as np, places, night, ps1nights_lib as L
R0 = '../../results/archive/'; R = json.load(open(R0 + 's17_ps1_single.json')); P = sorted((r for r in R if r.get('pass')), key=lambda r: r['jd_mid']); o = json.load(open(R0 + 's17_orbit8.json')); Q = places.places(o, [(r['jd_mid'], 'F51') for r in P], n=100); M = dict(g=22.87, r=21.94, i=21.55, z=21.35); L.setup('s17', R0 + 's17_orbit5.json')
print('| Image | Middle (UTC) | S/N | RA (deg) | Dec (deg) | Error (") | Magnitude | Minus orbit E, N (") |\n|---|---|---|---|---|---|---|---|')
for r, q in zip(P, Q):
    c = np.cos(np.radians(r['dec'])); e, n = (r['ra'] - q['ra']) * c * 3600, (r['dec'] - q['dec']) * 3600; dm = night.place(r['jd_mid'], 'F51')[3]; f = r['filt']; s = [1.35 * v for v in r['sig']]
    print('| %s | %s | %.1f | %.6f | %+.6f | %.2f, %.2f | %s %.2f ± %.2f | %+.2f, %+.2f |' % (r['image'], r['utc'][:21], r['sn'], r['ra'], r['dec'], *s, f, M[f] + dm - 2.5 * np.log10(r['rel_flux']), 1.0857 / r['sn'], e, n))
