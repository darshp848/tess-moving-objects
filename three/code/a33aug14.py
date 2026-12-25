"""A33, 1 August 2014, DECam r (chips N19 and neighbours of the Legacy Surveys): place from the orbit that includes the source of 20 February 2017. Prints the place only with 'place'; with 'look' the sum along the line."""
import os, sys, json, numpy as np, warnings; warnings.filterwarnings('ignore')
import imgs, tie, ours, path; from astropy.time import Time; import three_test as tt
S = os.environ['S']; o = json.load(open(S + '/q/a33joint.json')); L = [q for q in json.load(open(S + '/q/ccd11.json')) if q['obj'] == 'A33' and int(q['mjd']) == 56870]; J = json.load(open('../positions.json')); H, _ = path.H0('A33', o, J)
E = sorted({(q['expnum'], q['mjd'], q['exptime'], q['zpt'], q['ccd']) for q in L}); Q = path.geom(o, [e[1] + e[2] / 172800 + 2400000.5 for e in E], 'W84')
for e, q in zip(E, Q): print(e, 'place %.6f %.6f 1 sigma %.2f x %.2f pa %.0f expected r %.2f' % (q['ra'], q['dec'], q['long'], q['short'], q['pa'], H + q['dm']))
if sys.argv[-1] == 'look':
    from concurrent.futures import ThreadPoolExecutor
    B = json.load(open(S + '/q/ccd11.json')); al, ac = np.meshgrid(np.arange(-5.4, 5.41, .2), np.arange(-1.6, 1.61, .2), indexing='ij'); pa = np.radians(Q[0]['pa']); dE, dN = al * np.sin(pa) + ac * np.cos(pa), al * np.cos(pa) - ac * np.sin(pa); cd = np.cos(np.radians(20.5256)); IM = []
    for e, q in zip(E, Q): C = imgs.Chip(f'decam-{e[0]}-{e[4]}', e[3] - .13); tie.prepare(C, None, 60); q = path.geom(o, [C.mjd + 2400000.5], 'W84')[0]; IM.append((C, q)); x, y = C.pix(q['ra'], q['dec'])[0]; print(C.name, 'fwhm %.2f lim5 %.2f gaia %d' % (C.fwhm, C.zp - 2.5 * np.log10(5 * C.sd / C.flux1 / C.exp), C.nt), C.s.round(3), 'pixel', round(x), round(y), 'of', C.a.shape, 'S/N at the place', C.at(q['ra'], q['dec'], .3), flush=True)
    R = []
    P, n = imgs.refs_for(37.881, 20.5256, 56870.4, 'r', 4)
    for p in P:
        try: D = imgs.Chip(p[0]); R.append(D); print('other night', p, D.at(37.88105, 20.52561, 1.))
        except Exception as x: print(p[0], repr(x)[:50])
    from scipy.ndimage import map_coordinates
    F = np.array([10**(-.4 * (H + q['dm'] - C.zp)) * C.exp / (C.sd / C.flux1) for C, q in IM]); print('expected S/N each', F.round(1), 'sum %.1f' % np.sqrt((F**2).sum()))
    def grid(u, v, sub=None):
        M = []
        for (C, q) in IM: X = C.pix(q['ra'] + (u + dE.ravel()) / 3600 / cd, q['dec'] + (v + dN.ravel()) / 3600); M.append(map_coordinates(np.nan_to_num(C.sn, nan=-50), [X[:, 1], X[:, 0]], order=1, cval=-50).reshape(dE.shape))
        M = np.array(M); ok = (M > -10).all(0); fixed = np.zeros(dE.shape, bool); seen = np.zeros(dE.shape, bool)
        for D in R:
            X = D.pix(Q[0]['ra'] + (u + dE.ravel()) / 3600 / cd, Q[0]['dec'] + (v + dN.ravel()) / 3600); s = map_coordinates(np.nan_to_num(D.mx, nan=0), [X[:, 1], X[:, 0]], order=0, cval=-1).reshape(dE.shape); fixed |= s >= 3.5; seen |= s > -1
        Z = np.where(ok & ~fixed & seen, (M * F[:, None, None]).sum(0) / np.sqrt((F**2).sum()), -9); return Z, M
    from scipy.ndimage import maximum_filter
    for D in R: D.mx = maximum_filter(np.nan_to_num(D.sn, nan=0), 7)
    Z, M = grid(0, 0); i = np.unravel_index(Z.argmax(), Z.shape); print('best sum %.2f at along %.1f across %.1f; each' % (Z[i], al[i], ac[i]), M[:, i[0], i[1]].round(2), 'brightness/expected %.2f' % (Z[i] / np.sqrt((F**2).sum())), 'usable share %.2f' % (Z > -9).mean()); j = np.unravel_index(np.argmin(np.hypot(al, ac)), al.shape); print('at the predicted place', Z[j], M[:, j[0], j[1]].round(2)); rng = np.random.default_rng(4); d = []
    while len(d) < 300:
        r, f = rng.uniform(12, 200), rng.uniform(0, 6.283); z, _ = grid(r * np.cos(f), r * np.sin(f))
        if (z > -9).mean() > .3: d.append(z.max())
    d = np.sort(d)[::-1]; print('moved regions: highest', d[:5].round(2), 'median %.2f' % np.median(d), 'as high as the true one', (d >= Z[i]).sum(), 'of', len(d))
