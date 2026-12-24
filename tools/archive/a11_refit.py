"""A11: orbit from the Mt Lemmon nights up to the end of 2022 and three places read off the old ZTF orbit (2019-11-15, 2020-11-01, 2021-11-01, 0.25 arcsec each, standing for the ZTF images). Used to predict 2023 to 2026. python a11_refit.py"""
import json, numpy as np, eph, fit; from astropy.time import Time; R = '../../results/archive/'; o = json.load(open(R + 'a11_orbit.json')); s = np.array(o['state']); T = json.load(open(R + 'a11_css.json'))['nights']; F = eph.integrate(s, o['epoch'], 2458000, 2461420)
at = lambda j: [float(np.ravel(v)[0]) for v in eph.sky(F, np.array([j]), 'G96')[:2]]; obs = []
for d in T:
    if d['state'] == 'ok' and d.get('in_sum') and not d['wrong_time'] and d['sn'] >= 3.5 and d['night'] < '2023':
        a, b = at(d['jd_mid']); e = float(np.hypot(d['pos_err'], .2)); obs.append(dict(jd=d['jd_mid'], ra=a + d['dE'] / 3600 / np.cos(np.radians(b)), dec=b + d['dN'] / 3600, se=e, sn=e, site='G96', tag=d['night']))
n = len(obs)
for t in ('2019-11-15', '2020-11-01', '2021-11-01'): j = Time(t).jd; a, b = at(j); obs.append(dict(jd=j, ra=a, dec=b, se=.25, sn=.25, site='G96', tag='ZTF ' + t))
S0, C, c2, r = fit.fit(s, o['epoch'], obs, prior=(s, np.diag(1 / np.array([.02] * 3 + [2e-5] * 3) ** 2))); E = [eph.elements(x, o['epoch']) for x in fit.draw(S0, C, 400)]; e = eph.elements(S0, o['epoch']); print('nights', n, 'chi2 %.1f for %d numbers' % (c2, 2 * len(obs)), {k: (round(float(e[k]), 4), round(float(np.std([x[k] for x in E])), 4)) for k in e})
for q, v in zip(obs, r): print(q['tag'], np.round(v, 2), round(q['se'], 2))
json.dump(dict(name='A11', state=S0.tolist(), epoch=o['epoch'], cov=C.tolist(), chi2=c2, nights=[q['tag'] for q in obs], source='Mt Lemmon nights to the end of 2022 and three places of the ZTF orbit of survey-e'), open(R + 'a11_orbit_to2022.json', 'w'), indent=0)
G = eph.integrate(fit.draw(S0, C, 300), o['epoch'], 2458000, 2461420)
for t in ('2022-12-01', '2023-11-01', '2025-01-23', '2026-01-15'):
    j = np.array([Time(t).jd]); a, b = [np.ravel(v) for v in eph.sky(G, j, 'G96')[:2]]; a0, b0 = at(j[0]); print(t, 'new minus old E %.2f N %.2f, error E %.2f N %.2f' % ((a[0] - a0) * 3600 * np.cos(np.radians(b0)), (b[0] - b0) * 3600, a.std() * 3600 * np.cos(np.radians(b0)), b.std() * 3600))
