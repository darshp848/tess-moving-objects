import json, os, numpy as np, orbfit, years
from c28 import C, s8, dec
A = (58528.141291 + 45 / 86400, 132.077921, -20.520941, .4, 'decam'); B = (58880.323223 + 45 / 86400, 139.01792, -17.73535, .4, 'decam'); f0 = orbfit.fit(C, s8 + dec)
for n, o in (('TESS x2 + Jan 2021', dec), ('+ Feb 2020', dec + [B]), ('+ Feb 2019', dec + [A]), ('all', dec + [A, B]), ('TESS x2 + Feb 2020 + Feb 2019 only', [A, B])):
    f = orbfit.fit(C, s8 + o, f0['p']); X = orbfit.orbit.elements(*C.m.state(orbfit.draws(f, 500))); print(n, 'chi2 %.1f p %.3f' % (f['chi'], f['prob']), {k: '%.3f +- %.3f' % (f['el'][k], X[k].std()) for k in ('e', 'i', 'q', 'node', 'peri')}, 'last residuals', f['res'][3:])
f = orbfit.fit(C, s8 + dec + [B], f0['p']); w = orbfit.where(f, [A[0], 58538.219965 + 15 / 86400, 58536.2251 + 15 / 86400], ['decam'] * 3); print('without Feb 2019, the prediction for it: %.5f %.5f (%.1f x %.1f), source off E %.1f N %.1f' % (*w[0][:4], (A[1] - w[0][0]) * .9365 * 3600, (A[2] - w[0][1]) * 3600)); print('24 Feb 2019', w[1][:4])
Z = json.load(open(os.environ['R'] + '/pred/C28_orbit.json')); print({k: (v if len(str(v)) < 300 else str(v)[:300]) for k, v in Z.items()})
g = orbfit.fit(C, s8 + dec + [A, B], f0['p']); json.dump([list(map(float, o[:4])) + ['decam'] for o in dec + [A, B]], open(os.environ['OPEN_WORK'] + '/C28_obs3.json', 'w')); L = years.find(g, smax=500.); json.dump(L, open(os.environ['OPEN_WORK'] + '/C28_years3.json', 'w')); [print(e['mjd'], e['filt'], e['exptime'], e['depth5'], e['ra'], e['dec'], e['sig'], e['share'], e['image'][:20], [c[0] for c in e['chips']]) for e in L]
