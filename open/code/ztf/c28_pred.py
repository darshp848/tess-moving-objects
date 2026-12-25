"""C28 after the halves test: all orbits that the ZTF light within 32 days allows (5 arcsec filter), and their places at other dates. Writes open/pred/C28_places.json."""
import os, json, numpy as np, zsum
SIG = os.environ.get("SIG", "C28"); zsum.STARS = SIG != "C28"; zsum.WIDE = 5. if SIG == "C28" else 0.; s = zsum.Run(SIG, 32, pool=5); F = s.search(7000 if SIG == "C28" else 40000, only=[(0, 0)]); b = F[0, 0]; print('best S/N', round(b[0], 2)); A, off = zsum.lay(s.A); B, _ = zsum.lay(s.B); g = np.ones(len(s.L), bool); R = max(s.R0, 6.)
fr = np.r_[1, 1, s.sd[2:] > .05]          # numbers that do not vary in the cloud stay fixed
def lp(th): v = np.maximum(np.nan_to_num(s.ev(A, B, off, g, th)), 0); d = s.tree.query(th[:, 2:])[0]; return np.where((np.hypot(th[:, 0], th[:, 1]) < R + 1) & (d < 3) & np.isfinite(th).all(1), v * v / 2, -1e9)
rg = np.random.default_rng(1); W = 400; x = np.repeat(b[1][None] * fr, W, 0) + fr * rg.normal(size=(W, 7)) * np.r_[1, 1, np.maximum(s.sd[2:], .01) * .05]; l = lp(x); x[l < -1e8] = b[1] * fr; l = lp(x); keep = []
for it in range(1500):          # differential evolution chains
    i, j = rg.integers(0, W, (2, W)); y = x + (.75 if it % 10 else 1.) * (x[i] - x[j]) + fr * rg.normal(size=x.shape) * .05 * np.r_[1, 1, np.maximum(s.sd[2:], .01) * .1]; m = lp(y); u = np.log(rg.uniform(size=W)) < m - l; u &= (m > -1e8); x[u] = y[u]; l[u] = m[u]
    if it >= 700 and it % 50 == 0: keep.append(x.copy())
X = np.concatenate(keep); print('samples', len(X), 'S/N of samples', np.sqrt(2 * np.percentile(np.concatenate([lp(k) for k in keep[-3:]]), [5, 50, 95])).round(2), 'spread', X.std(0).round(2))
n = s.nreal; TH = np.c_[s.P0, s.pc[:n]]; ok = s.keep & (np.abs(TH[:, :2]) < 60).all(1); C = X.mean(0); d = (((TH - C) / np.r_[8, 8, np.maximum(s.sd[2:], 1e9 * (s.sd[2:] < .05))])**2).sum(1); near = np.flatnonzero(ok)[np.argsort(d[ok])[:1500]]
def des(t): u = (t - C)[:, :6]; return np.c_[np.ones(len(u)), u, *[u[:, i:i + 1] * u[:, i:] for i in range(2, 6)]]
D = des(TH[near]); P = des(X); out = []
def place(m, site):
    q = [c.places(m, site) for c in s.cs]; ra = np.concatenate([v[0] for v in q])[near]; de = np.concatenate([v[1] for v in q])[near]; r0, d0 = np.median(ra), np.median(de); co = np.cos(np.radians(d0)); Y = np.c_[(ra - r0) * co, de - d0] * 3600; k, *_ = np.linalg.lstsq(D, Y, rcond=None); e = (D @ k - Y).std(0); Z = P @ k; c = np.cov(Z.T); w, v = np.linalg.eigh(c); mz = Z.mean(0); return dict(mjd=round(float(m), 5), ra=round(float(r0 + mz[0] / 3600 / co), 6), dec=round(float(d0 + mz[1] / 3600), 6), sigma=[round(float(np.sqrt(w[1])), 2), round(float(np.sqrt(w[0])), 2)], pa=round(float(np.degrees(np.arctan2(v[0, 1], v[1, 1])) % 180), 1), fit_error=e.round(2).tolist()), Z, (r0, d0, co)
o = None
if SIG == 'C28':
    o, Z, (r0, d0, co) = place(59237.14644 + 45 / 86400, 'decam'); h = np.array([(145.68074 - r0) * co, -14.49821 - d0]) * 3600; dz = Z - Z.mean(0); k = h - Z.mean(0); chi = float(k @ np.linalg.inv(np.cov(dz.T) + np.eye(2) * .5) @ k); o['hint_minus_place_arcsec'] = k.round(1).tolist(); o['chi2'] = round(chi, 1); print('DECam 23 January', o)
if __name__ == '__main__':
    P_ = [place(s.C.mjd0 + d, 'ztf')[0] | dict(day=d) for d in range(-75 if SIG == 'C28' else -60, 76 if SIG == 'C28' else 61, 5)]; [print(p) for p in P_]
    np.savez(os.environ['S'] + '/ztf/%s_post.npz' % SIG.lower(), X=X); json.dump(dict(signal=SIG, from_images='ZTF within 32 days, filter widened by %.0f arcsec' % zsum.WIDE, best_sn=round(b[0], 2), decam_hint=o, places=P_), open(os.environ['R'] + '/pred/%s_places.json' % SIG, 'w'), indent=1)
