"""Own N-body fit of p2: TESS track (12 arcsec per point) + ground positions. p2_fit.py obs.json [notess] [mjd ...]
obs.json: list of [mjd_utc_mid, ra, dec, sigma_arcsec, name]. Start values: states of worker E's cloud for the TESS track (start only)."""
import sys, json, pickle, numpy as np, p2_orb as O
from scipy.integrate import solve_ivp
T0 = 2458668.5
def tess_obs(x=994.7, name='s0013_1_3_slow', sector=13):
    h = min(json.load(open('/home/user/tess-moving-objects/results/part-c/' + name + '_known.json'))['fwd'], key=lambda h: abs(h['x'] - x)); t = h['track']
    return [dict(site='tess', sector=sector, btjd=b, ra=a, dec=d, sig=12., name='TESS') for b, a, d in zip(t['btjd'], t['ra'], t['dec'])]
def starts(pkl='/root/work/fu13/p2.pkl', n=60, seed=0):
    S, im = pickle.load(open(pkl, 'rb')); k = np.random.default_rng(seed).choice(len(S['bary']), n, replace=False); out = []
    for j in k:
        y = np.asarray(S['bary'][j], float); t = float(S['jd'][j]); out.append(solve_ivp(O.rhs, (t, T0), y, method='DOP853', rtol=1e-10, atol=1e-12).y[:, -1] if abs(t - T0) > 1e-6 else y)
    return out
def run(ground, tess=True, pkl='/root/work/fu13/p2.pkl', x=994.7, name='s0013_1_3_slow', sector=13, y0=None, log=print):
    obs = [dict(site='ctio', mjd=g[0], ra=g[1], dec=g[2], sig=g[3], name=g[4]) for g in ground] + (tess_obs(x, name, sector) if tess else []); F = O.Fit(obs, T0)
    if y0 is None:
        st = starts(pkl); c = [((F.resid(y) / F.sig[:, None])**2).sum() for y in st]; best = None
        for j in np.argsort(c)[:4]:
            y, ch, C = F.fit(st[j])
            if best is None or ch < best[1]: best = (y, ch, C)
        y, ch, C = best
    else: y, ch, C = F.fit(y0)
    y, ch, C = F.fit(y); return F, y, ch, C
if __name__ == '__main__':
    g = json.load(open(sys.argv[1])); F, y, ch, C = run(g, 'notess' not in sys.argv); r = F.resid(y); el = O.elements(y, T0); ng = len(g)
    print('chi2 %.2f for %d numbers, 6 fitted; bound: %s' % (ch, 2 * len(F.obs), el['a'] > 0)); print('elements (heliocentric, ecliptic)', {k: round(v, 4) for k, v in el.items()}); print('state', y.tolist())
    for o, q in zip(F.obs[:ng], r[:ng]): print('   %-22s residual E %.3f N %.3f arcsec' % (o['name'], *q))
    if len(r) > ng: print('   TESS residuals rms %.1f arcsec, mean E %.1f N %.1f' % (np.sqrt((r[ng:]**2).mean()), *r[ng:].mean(0)))
    Y = np.random.default_rng(1).multivariate_normal(y, C, 300); E = [O.elements(q, T0) for q in Y]; print('spread 16-84%:', {k: [round(float(v), 3) for v in np.percentile([e[k] for e in E], [16, 84])] for k in el})
    m = [float(a) for a in sys.argv[2:] if a != 'notess']
    for mj, (ra, de, V) in zip(m, O.predict(F, y, C, m)):
        w = np.sqrt(np.linalg.eigvalsh(V)); print('  MJD %.5f RA %.6f Dec %.6f sd E %.2f N %.2f corr %.2f axes %.2f x %.2f arcsec' % (mj, ra, de, np.sqrt(V[0, 0]), np.sqrt(V[1, 1]), V[0, 1] / np.sqrt(V[0, 0] * V[1, 1]), w[1], w[0]))
    json.dump(dict(state=y.tolist(), t0=T0, cov=C.tolist(), chi2=ch, el=el), open(sys.argv[1].replace('.json', '_fit.json'), 'w'))
