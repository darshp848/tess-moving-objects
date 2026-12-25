"""A34, tests 3a and 3b of three/pred/A34.md."""
import os, sys, json, numpy as np, warnings; warnings.filterwarnings('ignore')
import imgs, tie, ours, path; from scipy.ndimage import maximum_filter, map_coordinates, gaussian_filter
S = os.environ['S']; O = json.load(open(S + '/ours3.json')); J = json.load(open('../positions.json')); H, _ = path.H0('A34', O['A34'], J); B = {(q['expnum'], q['ccd']): q for q in json.load(open(S + '/q/ccd11b.json'))}
def chip(e, c): z = B[(e, c)]; C = imgs.Chip(f'decam-{e}-{c}', z['zpt'] - .13); tie.prepare(C, None, 60); q = path.geom(O['A34'], [C.mjd + 2400000.5], 'W84')[0]; C.exp_sn = 5 * 10**(-.4 * (H + q['dm'] + path.COL[C.b if hasattr(C, 'b') else z['band']] - (C.zp - 2.5 * np.log10(5 * C.sd / C.flux1 / C.exp)))); print(C.name, z['band'], 'fwhm %.2f lim5 %.2f gaia %d' % (C.fwhm, C.zp - 2.5 * np.log10(5 * C.sd / C.flux1 / C.exp), C.nt), 'place %.6f %.6f sig %.2f' % (q['ra'], q['dec'], q['long']), 'expected S/N %.1f' % C.exp_sn, flush=True); return C, q
def refs(ra, de, mjd, b, n=4):
    R = []; P, _ = imgs.refs_for(ra, de, mjd, b, n)
    for p in P:
        try: D = imgs.Chip(p[0]); D.mx = maximum_filter(np.nan_to_num(D.sn, nan=0), 7); R.append(D)
        except Exception as x: print(p[0], repr(x)[:40])
    print('other nights', [r.name for r in R]); return R
def fixed(R, ra, de):
    f = np.zeros(len(ra), bool); s = np.zeros(len(ra), bool)
    for D in R: X = D.pix(ra, de); v = map_coordinates(D.mx, [np.nan_to_num(X[:, 1], nan=-9), np.nan_to_num(X[:, 0], nan=-9)], order=0, cval=-1); f |= v >= 3.5; s |= v > -1
    return f, s
if sys.argv[1] == 'a':
    C, q = chip(767360, 'N17'); R = refs(q['ra'], q['dec'], C.mjd, 'z'); r = .5 / C.px; yy, xx = np.mgrid[-3:4, -3:4]; M = maximum_filter(np.nan_to_num(C.sn, nan=-9), footprint=np.hypot(xx, yy) <= r); x, y = C.pix(q['ra'], q['dec'])[0]; v = M[int(round(y)), int(round(x))]; print('pixel', x.round(1), y.round(1), 'S/N within 0.5": %.2f' % v, 'at the place %.2f' % C.sn[int(round(y)), int(round(x))], 'fixed there', fixed(R, [q['ra']], [q['dec']]), [D.at(q['ra'], q['dec'], 1.) for D in R])
    rng = np.random.default_rng(1); X = rng.uniform(20, C.a.shape[1] - 20, 9000); Y = rng.uniform(20, C.a.shape[0] - 20, 9000); sk = np.array([C.sky(a, b) for a, b in zip(X, Y)]); f, s = fixed(R, sk[:, 0], sk[:, 1]); k = s & ~f & np.isfinite(C.sn[Y.astype(int), X.astype(int)]); w = M[np.rint(Y).astype(int), np.rint(X).astype(int)][k][:2000]; print('comparison places', len(w), 'as high: %d (%.4f)' % ((w >= v).sum(), (w >= v).mean()), 'median %.2f 99%% %.2f' % (np.median(w), np.percentile(w, 99)))
else:
    I = [chip(670282, 'S4'), chip(670276, 'S4')]; q0 = I[0][1]; R = refs(q0['ra'], q0['dec'], I[0][0].mjd, 'r', 4); cd = np.cos(np.radians(q0['dec'])); al, ac = np.meshgrid(np.arange(-19.4, 19.41, .2), np.arange(-1, 1.01, .2), indexing='ij'); pa = np.radians(q0['pa']); dE = (al * np.sin(pa) + ac * np.cos(pa)).ravel(); dN = (al * np.cos(pa) - ac * np.sin(pa)).ravel(); W = np.array([C.exp_sn for C, _ in I]); print('expected sum %.1f' % np.hypot(*W))
    def grid(u, v, add=None):
        M = []
        for n, (C, q) in enumerate(I): X = C.pix(q['ra'] + (u + dE) / 3600 / cd, q['dec'] + (v + dN) / 3600); Z = map_coordinates(C.S0, [np.nan_to_num(X[:, 1], nan=-9), np.nan_to_num(X[:, 0], nan=-9)], order=1, cval=-50); M.append(Z + (0 if add is None else W[n] * np.exp(-(((al.ravel() - add[0])**2 + (ac.ravel() - add[1])**2) / 4 / (C.sig * C.px)**2))))
        M = np.array(M); f, s = fixed(R, q0['ra'] + (u + dE) / 3600 / cd, q0['dec'] + (v + dN) / 3600); return np.where((M > -10).all(0) & ~f & s, (M * W[:, None]).sum(0) / np.hypot(*W), -9), M, (~f & s).mean()
    for C, _ in I: C.S0 = np.nan_to_num(C.sn, nan=-50)
    Z, M, sh = grid(0, 0); o = np.argsort(-Z); i = o[0]; print('free share %.2f' % sh, 'highest sum %.2f at along %.1f across %.1f, r %.1f g %.1f' % (Z[i], al.ravel()[i], ac.ravel()[i], *M[:, i])); far = [j for j in o if abs(al.ravel()[j] - al.ravel()[i]) > 2][0]; print('next peak %.2f at %.1f' % (Z[far], al.ravel()[far]))
    rng = np.random.default_rng(2); d = []; pl = []
    while len(d) < 400:
        u, v = rng.uniform(-150, 150), rng.uniform(-100, 100)
        if abs(v) < 4: continue
        z, _, s = grid(u, v)
        if s > .3: d.append(z.max())
        if s > .3 and len(pl) < 200: a_ = (np.clip(rng.normal(0, 3.2), -19, 19), 0.); z2, _, _ = grid(u, v, a_); j = z2.argmax(); pl.append((z2[j], abs(al.ravel()[j] - a_[0])))
    d = np.sort(d)[::-1]; pl = np.array(pl); print('moved regions as high: %d of %d' % ((d >= Z[i]).sum(), len(d)), 'highest', d[:6].round(2), 'median %.2f' % np.median(d), '| planted: sum >= 5 and within 1": %.2f' % ((pl[:, 0] >= 5) & (pl[:, 1] < 1)).mean()); b = ac.ravel()[i], al.ravel()[i]; json.dump(dict(sum=float(Z[i]), along=float(b[1]), across=float(b[0]), M=M[:, i].tolist()), open(S + '/q/test3b.json', 'w'))
