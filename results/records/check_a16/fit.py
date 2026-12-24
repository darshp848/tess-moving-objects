"""A16: rule (3) and (4) of a16_check_rules.txt. python fit.py DE440s.bsp"""
import sys, json, numpy as np
sys.path.insert(0, '/home/user/tess-moving-objects')
import own_orbit as oo
from search import known
S0 = json.load(open('two_sector.json')); oo.EP = S0['epoch_jd']; CT = (-70.8065, -30.1697, 2207.); G = []; GL = []
for r in json.load(open('cut.json')):
    if r.get('status') == 'ok': jd, g = oo.earth_site(r['mjd_mid'], CT); G.append((float(jd), g, r['ra'], r['dec'], .12)); GL.append(r['image'])
T = []; TL = []
for s, c, k, t, x, y in ((9, 1, 3, 1556.026784934026, 1667.49338, 1818.36383), (36, 1, 2, 2293.4566739178695, 886.66852, 734.91204), (64, 2, 4, 3054.5811292413364, 1791.13746, 829.41547)):
    w = known.wcs_of(known.field(s, c, k)); O = known.tess(s); ra, de = [float(v) for v in w.all_pix2world(x, y, 0)]; n = known.sky2unit(ra, de).ravel(); ts = t - O(t) @ n / known.CLIGHT; T.append((ts + 2457000, np.asarray(O(ts)).ravel()[:3], ra, de, 5.)); TL.append('S%d' % s)
x, cT, f = oo.fit(np.array(S0['state']), T); print('TESS only chi2', round(f @ f, 2), {k: round(float(v), 4) for k, v in oo.elements(x).items()})
for d, l, p in zip(G, GL, oo.predict(x, cT, [(d[0], d[1]) for d in G])): dE, dN = oo.off(d[2], d[3], p[0], p[1]); print('  ', l, 'measured minus TESS-only orbit', round(dE, 1), 'E', round(dN, 1), 'N arcsec; 1 sigma', [round(float(v), 1) for v in p[2:5]])
x, c, f = oo.fit(x, T + G); oo.show('TESS + 2 DECam nights', x, c, f, T + G, TL + GL)
for i in range(len(G)):
    a, b, f1 = oo.fit(x, T + [G[1 - i]]); p = oo.predict(a, b, [(G[i][0], G[i][1])])[0]; print('left out', GL[i], [round(float(v), 2) for v in oo.off(G[i][2], G[i][3], p[0], p[1])], 'arcsec; 1 sigma', [round(float(v), 2) for v in p[2:5]])
