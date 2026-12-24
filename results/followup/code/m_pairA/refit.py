"""refit.py OUT.npz [without KEY,...]: orbit through the three TESS tracks (6 arcsec, 0.75 arcsec/day) and the ground places in ground.json. Linearised around the best orbit (Gauss-Newton with own n-body), draws from the covariance."""
import sys, json, numpy as np; sys.path[:0] = ['/home/user/pairA_data/linker/tools/c']
import orb, link, ephem
from scipy.stats import chi2 as X2
D = '/home/user/pairA_data/'; J = json.load(open(D + 'tracks.json')); G = json.load(open(D + 'ground.json')); wo = sys.argv[2].split(',') if len(sys.argv) > 2 else []
notess = 'TESS' in wo; G = [g for g in G if g['key'] not in wo and g['key'][:10] not in wo]; SP, SR = 6., .75
TT, OT, FR, W, Y = [], [], [], [], []
for t in J['tracks']:
    L = t['line']; tt = np.linspace(L['start'], L['stop'], 9); TT.append(tt); OT.append(ephem.tess(tt)); FR.append(link.frame_at(L['ra'], L['dec'])); y = (tt - tt.mean())[:, None] * np.array([[L['rate_ra'], L['rate_dec']]]); A = np.linalg.pinv(np.stack([np.ones(9), tt - tt.mean()], 1)); W.append(np.stack([A[0] / SP, A[1] / SR])); Y.append(y)
gt, gO = orb.ctio(np.array([g['jd'] for g in G])) if G else (np.zeros(0), np.zeros((0, 3)))
allt = np.concatenate(TT + [gt]); allO = np.vstack(OT + [gO])
def res(S):
    """S (n,6) -> residuals (n, m), in sigma"""
    r, d, _ = orb.seen(S[:, :3], S[:, 3:], allt, allO); out = []
    for k in range(3):
        s = slice(9 * k, 9 * k + 9); out.append(np.array([(W[k] @ (link.plane(link.unit(r[i, s], d[i, s]), FR[k]) * link.AS - Y[k])).ravel() for i in range(len(S))]) * (1e-3 if notess else 1))
    for j, g in enumerate(G): c = np.cos(np.radians(g['dec'])); out.append(np.c_[(r[:, 27 + j] - g['ra']) * c * 3600 / g['sig'], (d[:, 27 + j] - g['dec']) * 3600 / g['sig']])
    return np.hstack(out)
Z = np.load(D + 'cloud.npz'); b = np.argmin(Z['chi2']); s = np.r_[Z['X'][b], Z['V'][b]]; C0 = np.cov(np.c_[Z['X'], Z['V']].T); sd = np.sqrt(np.diag(C0)); Lc = np.linalg.cholesky(C0 / np.outer(sd, sd) + 1e-12 * np.eye(6)) * sd[:, None]
f = res(s[None])[0]
for it in range(12):
    h = .05; P = np.vstack([s + h * Lc[:, k] for k in range(6)] + [s - h * Lc[:, k] for k in range(6)]); R = res(P); Jm = (R[:6] - R[6:]).T / 2 / h; u, *_ = np.linalg.lstsq(Jm, -f, rcond=None); st = 1.
    while st > 1e-3:
        n = s + Lc @ u * st; fn = res(n[None])[0]
        if fn @ fn <= f @ f + 1e-9: break
        st /= 2
    dd = f @ f - fn @ fn; s, f = n, fn
    if dd < 1e-6: break
cov = Lc @ np.linalg.inv(Jm.T @ Jm) @ Lc.T; cov = (cov + cov.T) / 2; w, U = np.linalg.eigh(cov / np.outer(sd, sd)); z = np.random.default_rng(5).normal(size=(1500, 6)) * np.sqrt(np.maximum(w, 0)) @ U.T * sd; S = np.vstack([s, s + z])
el = orb.elements(S[:, :3], S[:, 3:]); ndf = (0 if notess else 12) + 2 * len(G) - 6; c2 = f @ f; print('TESS' if not notess else 'no TESS', '+', len(G), 'ground places; chi2 %.2f dof %d prob %.4f' % (c2, ndf, X2.sf(c2, max(ndf, 1))), {k: '%.4f +- %.4f' % (v[0], v[1:].std()) for k, v in el.items() if k not in ('vr', 'ratio')})
if len(sys.argv) > 3 or '-v' in sys.argv: pass
print('  TESS residuals in sigma', np.round(f[:12] * (1e3 if notess else 1), 2).tolist()); print('  ground residuals E,N arcsec', [(g['key'][4:17], *np.round(f[12 + 2 * j:14 + 2 * j] * g['sig'], 2).tolist()) for j, g in enumerate(G)])
np.savez(sys.argv[1], X=S[:, :3], V=S[:, 3:], chi2=np.r_[c2, np.full(len(z), c2 + 1)], S=s, cov=cov)
