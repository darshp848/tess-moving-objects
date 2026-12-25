"""Orbit from a TESS track and the places of a Mt Lemmon sum, and the G96 images of other dates that hold its place. python predict.py C47 FROM_DAY TO_DAY OUT.json [MAXERR]  (days from mid-sector). No pixel is opened. Extra places: $S/g96/<no>_obs.json (list of [mjd, ra, dec, error])."""
import sys, os, json, numpy as np, glist, cloud, orbfit; from concurrent.futures import ThreadPoolExecutor; from astropy.time import Time
no, a, b, out = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]), sys.argv[4]; mx = float(sys.argv[5]) if len(sys.argv) > 5 else 60; S = os.environ['S']; f = f'{S}/g96/{no}_obs.json'
O = [(*q, 'g96') for q in (json.load(open(f)) if os.path.exists(f) else [[t, r, d, .7] for t, r, d in json.load(open(f'{S}/g96/res/{no}_45.json'))['track']])]
X_ = f"{S}/work/{no.lower()}/obs.json"; O += [(*q[:4], np.array(q[4])) for q in json.load(open(X_)) if not isinstance(q[4], str)] if os.path.exists(X_) and os.path.exists(f) else []
C = glist.make(no, n=4000); F = orbfit.fit(C, O); D = orbfit.draws(F, 1500); print(no, 'chi2 %.1f chance %.2f' % (F['chi'], F['prob']), F['el'], 'residuals', F['res']); X, V = C.m.state(D); E = cloud.orbit.elements(X, V); print({k: (round(float(np.median(E[k])), 2), round(float(E[k].std()), 2)) for k in ('a', 'e', 'i', 'q', 'r')})
G = np.arange(C.mjd0 + a, C.mjd0 + b, 6.); W = orbfit.where(F, list(G + 3), ['g96'] * len(G), n=200)
def q(i):
    if W[i][2] > 1500: return []
    try: return glist.ask(W[i][0], W[i][1], G[i], G[i] + 6, 25 + W[i][2] / 60)
    except RuntimeError as e: print('failed', i, e); return []
with ThreadPoolExecutor(2) as ex: L = {v['product_id']: v for r in ex.map(q, range(len(G))) for v in r}
K = []
for v in L.values():
    n = v['product_id'].split(':')[-1]; t = glist.fix((v['mjd_start'] + v['mjd_stop']) / 2, n); K.append((t, n, v))
K.sort(key=lambda q: q[0]); P = orbfit.where(F, [k[0] for k in K], ['g96'] * len(K), n=1500); R = []; N = {}
for (t, n, v), p in zip(K, P):
    fr = float((glist.inside(v['fov'], p[4], p[5]) > 20).mean())
    if fr > .5 and p[2] < mx: R.append(dict(name=n, t=t, listed=(v['mjd_start'] + v['mjd_stop']) / 2, exp=v['exposure'], frac=round(fr, 2), ra=round(p[0], 6), dec=round(p[1], 6), err=[round(p[2], 1), round(p[3], 1)], cut=v['cutout_url'].split('?')[0])); N.setdefault((int(t - .2), n.split('_')[0][-3:]), []).append(R[-1])
for k, v in N.items(): print('| %s | %.4f | %d x %.0f s | %.5f, %.5f | %.1f x %.1f | %.2f |' % (Time(v[0]['t'], format='mjd').iso[:10], v[0]['t'], len(v), v[0]['exp'], v[0]['ra'], v[0]['dec'], *v[0]['err'], v[0]['frac']), k[1])
np.savez(out.replace('.json', '.npz'), p=D); json.dump(R, open(out, 'w'))
