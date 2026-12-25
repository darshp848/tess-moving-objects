"""C28: orbits that fit all ZTF light of 150 days (5 arcsec filter, flux free), by repeated importance sampling with exact places. python c28_fit.py [decam] -> open/pred/C28_orbit*.json"""
import os, sys, json, copy, glob, math, numpy as np, zsum, cloud
from search import orbit
SIG = os.environ.get('SIG', 'C28'); zsum.STARS = SIG != 'C28'; zsum.WIDE = 5. if SIG == 'C28' else 0.; S = os.environ['S'] + '/ztf/'; DEC = 'decam' in sys.argv; C = cloud.Cloud(SIG, n=3000)
A, B, M, T, F = [], [], [], [], []
for d in os.environ.get('DIRS', SIG + ',' + SIG + 'w').split(','):
    for f in sorted(glob.glob(f'{S}cut/{d}/ztf*.npz')):
        z = np.load(f); r = dict(f=os.path.basename(f).split('_')[3]); m = zsum.maps(f, r, None, C.o['V'] - .2)
        if isinstance(m, str): continue
        A.append(m[0]); B.append(m[1]); M.append((float(z['ra']), float(z['de']))); T.append(float(z['t'])); F.append((d, r['f'], os.path.basename(f)[:-4]))
T = np.array(T); a, off = zsum.lay(A); b, _ = zsum.lay(B); AB = np.stack([a, b], -1).astype('f4'); HINT = (59237.14644 + 45 / 86400, 145.68074, -14.49821)
def make(p): c = copy.copy(C); c.p = p; c.S = orbit.pack(c.fr, p, np.zeros(len(p))); c.S['Rsun'] = C.S['Rsun']; c.el = c.S['el']; c.span = 0; c.reach(max(90, np.abs(T - C.mjd0).max() + 5)); return c
def off_(c, t, m, site): ra, de = c.places(t, site); return ((ra - m[0] + 180) % 360 - 180) * np.cos(np.radians(m[1])) * 3600, (de - m[1]) * 3600
def like(c, g=slice(None)):
    XY = np.array([off_(c, t, m, 'ztf') for t, m in zip(T, M)]); o = np.nan_to_num(zsum.fast(AB, off[g], np.ascontiguousarray(XY[g, 0].T.astype('f4')), np.ascontiguousarray(XY[g, 1].T.astype('f4')))); s = np.maximum(o[:, 0], 0) / np.sqrt(np.maximum(o[:, 1], 1e-9)); L = s * s / 2
    if DEC: e = off_(c, HINT[0], HINT[1:], 'decam'); L = L - (e[0]**2 + e[1]**2) / 2 / .3**2
    return L, s, o, XY
# start: orbits next to the earlier fit
f0 = S + SIG.lower() + '_orbits.npz'
if os.environ.get('FROM'): p0 = np.load(S + os.environ['FROM'])['p']          # start from the orbits of the shorter arc
else:
    import c28_pred as pr
    P = np.concatenate([c.p for c in pr.s.cs])[pr.near]; k, *_ = np.linalg.lstsq(pr.D, P - P.mean(0), rcond=None); print('orbit numbers from track numbers, rest / scatter', ((pr.D @ k - P + P.mean(0)).std(0) / P.std(0)).round(4)); p0 = pr.P @ k + P.mean(0)
c = make(p0); L, s, o, XY = like(c); print('earlier orbits on all images: S/N', np.percentile(s, [5, 50, 95, 100]).round(2)); w = np.exp((L - L.max()) * .4); w /= w.sum(); mu = w @ p0; cv = ((p0 - mu) * w[:, None]).T @ (p0 - mu) * 1.3; rg = np.random.default_rng(0)
for it in range(8):
    n = 4000; tail = rg.chisquare(5, n) / 5; p = mu + rg.multivariate_normal(np.zeros(6), cv, n) / np.sqrt(tail)[:, None]; c = make(p); L, s, o, XY = like(c); r = np.linalg.norm(c.S['helio'][:, :3], axis=1); bound = (c.S['helio'][:, 3:]**2).sum(1) < 2 * orbit.GM / r; ci = np.linalg.inv(cv); d2 = np.einsum('ij,jk,ik->i', p - mu, ci, p - mu); lq = -(5 + 6) / 2 * np.log1p(d2 / 5); heat = min(1., .4 + .15 * it); w = np.where(bound, L - L[bound].max(), -1e9) * heat - lq; w = np.exp(w - w.max()); w /= w.sum(); mu = w @ p; q = p - mu; cv = (q * w[:, None]).T @ q * 1.15 + np.diag(np.full(6, 1e-22)); print(it, 'best S/N %.2f' % s[bound].max(), 'effective number %.0f' % (1 / (w**2).sum()), flush=True)
k = rg.choice(n, 3000, p=w); c = make(p[k]); L, s, o, XY = like(c); e = c.el; pc = lambda v: [round(float(x), 4) for x in np.percentile(v, [2.5, 16, 50, 84, 97.5])]; J = int(L.argmax())
out = dict(signal=SIG, images=len(T), days=[round(float(T.min() - C.mjd0), 1), round(float(T.max() - C.mjd0), 1)], decam_used=DEC, sn_best=round(float(s.max()), 2), r_mag=round(25 - 2.5 * math.log10(float(o[J, 0] / o[J, 1])), 2), percentiles='2.5 16 50 84 97.5', elements={a: pc(e[a]) for a in e}, delta=pc(c.S['delta']), by_part={lab: round(float(like(c, g)[1].max()), 1) for lab, g in (('before sector', T < C.mjd0 - 14), ('sector +-14 d', np.abs(T - C.mjd0) <= 14), ('after', T > C.mjd0 + 14), ('g', np.array([f[1] == 'zg' for f in F])), ('r', np.array([f[1] == 'zr' for f in F])), ('i', np.array([f[1] == 'zi' for f in F])))}, best_bary=c.S['bary'][J].tolist(), best_jd=float(c.S['jd'][J])); NG = []
for n in np.unique(T.astype(int)):
    g = T.astype(int) == n; x = zsum.fast(AB, off[g], XY[g, 0][:, [J]].T.astype('f4').copy(), XY[g, 1][:, [J]].T.astype('f4').copy())[0]; NG.append([int(n), int(g.sum()), round(float(x[0] / math.sqrt(max(x[1], 1e-9))), 1), round(25 - 2.5 * math.log10(max(float(x[0] / max(x[1], 1e-9)), 1e-3)), 2)])
out['nights_sn_rmag'] = NG; print(json.dumps(out))
np.savez(S + '%s_orbits%s.npz' % (SIG.lower(), '_decam' if DEC else ''), p=c.p, bary=c.S['bary'], jd=c.S['jd']); pl = []; c.reach(2400)
for mjd in list(range(58100, 61400, 60)):
    ra, de = c.places(float(mjd), None); r0, d0 = np.median(ra), np.median(de); v = np.c_[(ra - r0) * np.cos(np.radians(d0)), de - d0] * 3600; w_, u = np.linalg.eigh(np.cov(v.T)); pl.append(dict(mjd=mjd, ra=round(float(r0), 5), dec=round(float(d0), 5), sigma=[round(float(np.sqrt(w_[1])), 1), round(float(np.sqrt(max(w_[0], 0))), 1)], pa=round(float(np.degrees(np.arctan2(u[0, 1], u[1, 1])) % 180), 1)))
out['places_geocentric_every_60_days'] = pl; json.dump(out, open(os.environ['R'] + '/pred/%s_orbit%s.json' % (SIG, '_with_decam' if DEC else ''), 'w'), indent=1); [print(q) for q in pl[::3]]
