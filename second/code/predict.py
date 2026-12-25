"""Orbit from all evidence (reported single positions + ZTF/Mt Lemmon/TESS orbit as prior) and predicted places with error ellipse.
predict.py IN_DIR -> second/predicted.json"""
import sys, json, numpy as np; from orbit import *
I = sys.argv[1] + '/'; R = 'assistant/report/mpc-final/'
def psv(f):
    o = []
    for l in open(f):
        q = l.rstrip('\n').split('|')
        if len(q) > 10 and q[1].startswith('TMO'): o.append(dict(name=q[2], stn=q[4], utc=q[5], ra=float(q[6]), dec=float(q[7]), s=[float(q[8]), float(q[9])], band=q[13] if len(q) > 13 else '', mag=q[11]))
    return o
IMG = json.load(open('second/images.json')); out = {}
if __name__ == '__main__':
  for ob, pf in (('A11', 'a11.json'), ('A14', 'a14_orbit_css.json')):
    P = psv(R + f'TMO{ob}.psv'); q = json.load(open(I + pf)); x0 = np.array(q['state']); ep = q['epoch']; C0 = np.array(q['cov'])
    jd, O = observer([p['utc'] for p in P], [p['stn'] for p in P]); ra, de = (np.array([p[k] for p in P]) for k in ('ra', 'dec')); s = np.array([p['s'] for p in P])
    n = np.sqrt(np.diag(C0)); w, V = np.linalg.eigh(C0 / np.outer(n, n)); L = (V / np.sqrt(np.maximum(w, 1e-13))).T / n     # prior residual = L (x - x0)
    x = x0.copy()
    for it in range(4):
        T = sky(np.vstack([x] + [x + SC * (np.arange(6) == j) for j in range(6)]), ep, jd, O); r = diff(ra, de, T[0, :, 0], T[0, :, 1]); J = np.array([diff(T[j, :, 0], T[j, :, 1], T[0, :, 0], T[0, :, 1]) / SC[j - 1] for j in range(1, 7)])
        A = np.vstack([(J / s).reshape(6, -1).T, L]); b = np.r_[(r / s).ravel(), -L @ (x - x0)]; m = np.sqrt((A * A).sum(0)); x = x + np.linalg.lstsq(A / m, b, rcond=None)[0] / m
    C = np.linalg.pinv((A / m).T @ (A / m), rcond=1e-15) / np.outer(m, m); T = sky(x, ep, jd, O)[0]; r = diff(ra, de, T[:, 0], T[:, 1]); d = x - x0
    print(ob, 'reported positions chi2 %.1f of %d, prior chi2 %.1f' % (((r / s)**2).sum(), 2 * len(P), ((L @ d)**2).sum()), {k: tuple(np.round(v, 5)) for k, v in elerr(x, C, ep, 100).items()})
    G = [g for g in IMG if g['object'] == ob and g.get('utc_mid')]; j, o = observer([g['utc_mid'] for g in G], [g['stn'] for g in G]); Y, U = predict(x, C, ep, j, o); Y1 = sky(x, ep, j + 1 / 24, o)[0]; pr = {}
    for g, y, u, y1 in zip(G, Y, U, Y1):
        w, V = np.linalg.eigh(u); pr[g['id']] = dict(ra=y[0], dec=y[1], delta=y[2], ell=[float(w[1]**.5), float(w[0]**.5), float(np.degrees(np.arctan2(V[0, 1], V[1, 1])) % 180)], sE=float(u[0, 0]**.5), sN=float(u[1, 1]**.5)); print(g['id'], g['utc_mid'], '%.6f %.6f' % tuple(y[:2]), 'ellipse %.3f x %.3f pa %.0f' % tuple(pr[g['id']]['ell']))
    out[ob] = dict(state=x.tolist(), cov=C.tolist(), epoch=ep, places=pr)
  json.dump(out, open('second/predicted.json', 'w'), indent=1)
