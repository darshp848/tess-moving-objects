"""Next step of a stepwise reading: refit the orbit from the nights before CUT (S/N 3.5 or more, no star near) and three places read off the start orbit, then new predicted places for the images from CUT on. Keeps the start orbit as NAME_orbit_start.json. python css_step.py NAME CUT STEPNAME"""
import json, sys, glob, os, numpy as np, eph, fit; from astropy.time import Time
R = '../../results/archive/'; nm, cut, step = sys.argv[1:4]; Z = dict(a11=('2019-11-15', '2020-11-01', '2021-11-01'), a5=('2019-01-20', '2020-01-15', '2021-02-01'))[nm]; SITE = dict(catalina_lemmon='G96', catalina_bokneosurvey='V00'); fo = R + f'{nm}_orbit.json'; f0 = R + f'{nm}_orbit_start.json'
if not os.path.exists(f0): json.dump(json.load(open(fo)), open(f0, 'w'), indent=0)
o = json.load(open(fo)); z0 = json.load(open(f0)); I = lambda q: eph.integrate(np.array(q['state']), q['epoch'], 2452600, 2461420); F, F0 = I(o), I(z0); at = lambda F, j, s='G96': [float(np.ravel(v)[0]) for v in eph.sky(F, np.array([j]), s)[:2]]
for f in glob.glob(R + f'css_{nm}_*of*.json'):     # fix the measured places before the orbit changes
    D = json.load(open(f))
    for d in D:
        if d['state'] == 'ok' and 'place_radec' not in d: d['place_radec'] = at(F, d['jd_mid'], SITE[d['key'][1]])
    json.dump(D, open(f, 'w'), indent=0)
P = {tuple(d['key']): d['place_radec'] for f in glob.glob(R + f'css_{nm}_*of*.json') for d in json.load(open(f)) if d['state'] == 'ok'}; obs = []
for d in json.load(open(R + f'{nm}_css.json'))['nights']:
    if d['state'] == 'ok' and d.get('in_sum') and not d['wrong_time'] and d['sn'] >= 3.5 and d['night'] < cut and f"{d['night']}:{d['n']}" != os.environ.get('SKIP', ''): a, b = P[tuple(d['key'])]; e = float(np.hypot(d['pos_err'], .2)); obs.append(dict(jd=d['jd_mid'], ra=a + d['dE'] / 3600 / np.cos(np.radians(b)), dec=b + d['dN'] / 3600, se=e, sn=e, site=SITE[d['key'][1]], tag=d['night']))
n = len(obs)
for t in Z: j = Time(t).jd; a, b = at(F0, j); obs.append(dict(jd=j, ra=a, dec=b, se=.25, sn=.25, site='G96', tag='ZTF ' + t))
s = np.array(z0['state']); S0, C, c2, r = fit.fit(s, o['epoch'], obs, prior=(s, np.diag(1 / np.array([.02] * 3 + [2e-5] * 3) ** 2))); e = eph.elements(S0, o['epoch']); E = [eph.elements(x, o['epoch']) for x in fit.draw(S0, C, 300)]
print(nm, step, 'nights in the fit', n, 'chi2 %.1f for %d numbers' % (c2, 2 * len(obs)), {k: '%.4f +- %.4f' % (e[k], np.std([x[k] for x in E])) for k in ('a', 'e', 'i', 'q', 'r')}); [print('  ', q['tag'], np.round(v, 2), round(q['se'], 2)) for q, v in zip(obs, r) if np.hypot(*v) > 2.5 * q['se']]
new = dict(name=z0['name'], step=step, state=S0.tolist(), epoch=o['epoch'], cov=C.tolist(), chi2=c2, nights=[q['tag'] for q in obs], source=f"{n} Mt Lemmon nights before {cut} and three places of the start orbit ({z0['source'][:80]})"); json.dump(new, open(fo, 'w'), indent=0); json.dump(new, open(R + f'{nm}_orbit_{step}.json', 'w'), indent=0)
D = json.load(open(R + f'{nm}_catch.json')); F1 = I(new); m = 0
for v in D['images']:
    if Time(v['jd_mid'] // 1 + .2 if 0 else int(v['jd_mid'] - .2) + .7, format='jd').iso[:10] >= cut: v['ra'], v['dec'] = at(F1, v['jd_mid'], SITE[v['source']]); m += 1
json.dump(D, open(R + f'{nm}_catch.json', 'w'), indent=0); G = eph.integrate(fit.draw(S0, C, 300), o['epoch'], 2458000, 2461420)
for t in [q for q in ('2021-11-15', '2022-11-15', '2023-11-15', '2025-01-23', '2026-01-15') if q >= cut]: j = np.array([Time(t).jd]); a, b = [np.ravel(v) for v in eph.sky(G, j, 'G96')[:2]]; a0, b0 = at(F0, j[0]); c = np.cos(np.radians(b0)) * 3600; print('  ', t, 'moved from the start orbit E %.2f N %.2f, error E %.2f N %.2f' % ((a[0] - a0) * c, (b[0] - b0) * 3600, a.std() * c, b.std() * 3600))
print('images with new places', m)
