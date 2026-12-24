"""Write obs5.json: the three 2019 nights, 2022-06-29 g (H3) and the two 2022-10-09 z exposures; N-body fit; print residuals."""
import p3_env, json, numpy as np
import p3_nbody_e as nb
W = p3_env.W; P = json.load(open(W + 'pred_years.json')); H = json.load(open(W + 'hyp.json'))[2]; T = json.load(open(W + 'hyptest.json'))[2]['im']
obs = json.load(open(W + 'obs3.json')) + [[P['c4d_220629_093412']['mjd'], H['ra'], H['dec'], 0.2, '220629_g']]
for t in ('c4d_221009_024630', 'c4d_221009_024828'): f = T[t]['fit']; obs.append([P[t]['mjd'], f[0], f[1], 0.2, t[4:17] + '_z'])
json.dump(obs, open(W + 'obs5.json', 'w'), indent=0); f = nb.nfit('p3', obs); X = nb.orbit.elements(*f['g'].state(nb.draws(f)))
print('chi2 %.2f for %d ground numbers + TESS' % (f['chi'], 2 * len(obs))); [print('  %-5s %.4f +- %.4f' % (a, v, np.std(X[a]))) for a, v in f['el'].items()]; [print('  ', o[4], '%.5f' % o[0], '%.6f %.6f' % (o[1], o[2]), r.round(3).tolist()) for o, r in zip(obs, f['res'])]
