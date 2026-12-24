"""Claim 4 (a): season normal points from my ZTF stacks (offset of the stack peak from the record's path), then my own orbit fit to them, with and without the TESS track."""
import sys, json, numpy as np; sys.path.insert(0, '/root/work/rev'); import orb, ztf_stack as Zs, ztf_list as Z
from scipy.optimize import least_squares
SEAS = [('S0a', 58363, 58503), ('S0b', 58503, 58650), ('A', 58700, 59010), ('B', 59060, 59373.4), ('C', 59450, 59760), ('D', 59815, 60125), ('E', 60180, 60490), ('F', 60545, 60860)]; N = []
for tag, a, b in SEAS:
    S = Zs.select(Zs.load(a, b)); sn, fl, n, per = Zs.stack(S)
    if n < 10: print(tag, 'too few images', n); continue
    t, tx, ty = Zs.T(sn, rad=4); C = Zs.controls(sn); H = Zs.H; q = sn[H + ty - 5:H + ty + 6, H + tx - 5:H + tx + 6]; yy, xx = np.indices(q.shape)
    f = lambda p: (p[0] * np.exp(-((xx - 5 - p[1])**2 + (yy - 5 - p[2])**2) / 2 / p[3]**2) - q).ravel(); r = least_squares(f, [t, 0, 0, 1.2]); dx, dy = tx + r.x[1], ty + r.x[2]; err = max(abs(r.x[3]) / max(t, 1), 0.15)
    w = np.array([1 / p[3]**2 for p in per]); m = float((w * np.array([p[0] for p in per])).sum() / w.sum()); pra, pde, _ = Z.place(np.array([m])); c = np.cos(np.radians(pde[0])); ra = pra[0] + dx / 3600 / c; de = pde[0] + dy / 3600
    mag = 25 - 2.5 * np.log10(fl[H + ty, H + tx]) if fl[H + ty, H + tx] > 0 else np.nan
    print('%s MJD %d-%d: %d images, T(4 arcsec) %.2f, controls max %.2f, peak offset E %.2f N %.2f arcsec (width %.2f), err %.2f, r mag %.2f, mid MJD %.2f' % (tag, a, b, n, t, max(C), dx, dy, abs(r.x[3]), err, mag, m), flush=True)
    if t >= 5 and t > max(C): N.append((m, float(ra), float(de), float(err), tag))
json.dump(N, open('/root/work/rev/z2_normal.json', 'w'))
X0 = Z.X; jd0 = Z.JD0; obs = []
for m, ra, de, e, tag in N:
    p, jd = orb.site_obs(m, *Z.PAL); obs.append((jd[0], p[0], ra, de, e))
T = orb.tess_obs(orb.track('s0007_1_4_slow', 783.8))
f = orb.Fit(obs, jd0); f.solve(X0.copy()); el = orb.elements(f.X, jd0); R, dx, dy = f.res(np.atleast_2d(f.X)); print('my fit to %d normal points (ZTF only): chi2 %.2f' % (len(obs), f.chi2), {k: round(float(v), 4) for k, v in el.items()}); print('  residuals E', np.round(dx[0], 2), 'N', np.round(dy[0], 2))
S = np.random.default_rng(0).multivariate_normal(f.X, f.cov, 300); E = [orb.elements(s, jd0) for s in S]; print('  sigma', {a: round(float(np.std([e[a] for e in E])), 4) for a in ('a', 'e', 'i', 'q', 'node', 'peri', 'r')})
ft = orb.Fit(T, jd0); ft.lo, ft.hi = f.lo, f.hi; _, tx, ty = ft.res(np.atleast_2d(f.X)); print('  TESS track minus my ZTF-only orbit: E', np.round(-tx[0], 1), 'N', np.round(-ty[0], 1), 'max %.1f arcsec' % np.hypot(tx[0], ty[0]).max())
# a second start far from the record's orbit, to see that the fit does not just stay where it began
f2 = orb.Fit(obs + T, jd0); X2, c2 = f2.best(dists=(30, 40, 55)); print('  joint fit from fresh starts (30, 40, 55 au):', f2.tries, {k: round(float(v), 4) for k, v in orb.elements(f2.X, jd0).items()})
