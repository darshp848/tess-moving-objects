"""Rule 8 for CFHT 2005: the asteroid is a trail in 615 s. Star shape of the chip drawn along the motion given by Horizons, free center and flux; error from planted trails. usage: asttrail.py image body ..."""
import sys, os, json, numpy as np; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.dirname(HERE)]
import asteroid as A, m1, prep; from astropy.io import fits; from astropy.time import Time; from astropy.wcs import WCS; from scipy.optimize import least_squares; W = os.environ['W']; fn = W+'out/ast_2005.json'; R = json.load(open(fn)) if os.path.exists(fn) else []
img = sys.argv[1]; h = fits.getheader(W+f'img/{img}.fits'); T = float(h['EXPTIME']); mid = (Time(h['DATE-OBS'].strip()+'T'+h['UTC-OBS'].strip().zfill(11))+T/172800).isot
for n in sys.argv[2:]:
    ra, de, dra, dde, mag, s1, s2 = A.hor(n, 'T14', mid); k = f'ast_{img}_{n}'; p = W+f'img/{k}.fits'; print(n, mid, '%.6f %.6f' % (ra, de), 'rate', dra, dde, 'V', mag, 'JPL 3 sigma', s1, s2, flush=True)
    if not os.path.exists(p):
        b = prep.get(f"https://ws.cadc-ccda.hia-iha.nrc-cnrc.gc.ca/caom2ops/sync?ID=cadc:CFHT/{img}.fits.fz&CIRCLE={ra:.5f}%20{de:.5f}%200.05")
        if isinstance(b, str): print('  ', b); continue
        open(p, 'wb').write(b)
    best = (-1e9, None)
    for x in fits.open(p)[1:]:
        if x.data is None: continue
        a, c = map(float, WCS(x.header).all_world2pix(ra, de, 0)); best = max(best, (min(a, x.data.shape[1]-a, c, x.data.shape[0]-c), x.name))
    print('   px from the edge', best)
    if best[0] < 60: continue
    m1.VIEW[k] = dict(id=k, field=k, cfht=True, chip=best[1], stn='T14', band='i', sat=30000, scale=.186, ra=ra, dec=de); prep.cats(k, ra, de, .12)
    f = m1.prepare(k); S = f['st']; t = m1.tie(S[:, 0], S[:, 1], S[:, 2], S[:, 3], S[:, 4], f['orders'], 0, 0); x0, y0 = [v[0] for v in m1.invert(t, 0., 0., *np.median(S[:, :2], 0))]; v = np.array([dra, dde])/3600; q = np.linspace(-.5, .5, 41)*T; px, py = m1.invert(t, v[0]*q, v[1]*q, x0, y0); px, py = px-x0, py-y0; L = np.hypot(px[-1]-px[0], py[-1]-py[0]); r = int(L/2+3*f['fwhm']); g = f['psf']
    def fit(x, y, D=None, rng=6):
        xx, yy, d, V, M = m1.stamp(f, x, y, r); d = d if D is None else D; dist = np.min([np.hypot(xx-x-a, yy-y-b) for a, b in zip(px[::4], py[::4])], 0); ok = ~M & (dist < 2*f['fwhm'])
        mod = lambda p: np.mean([g(xx[ok]-p[0]-a, yy[ok]-p[1]-b) for a, b in zip(px, py)], 0)
        def lin(p): C = np.c_[mod(p), np.ones(ok.sum())]; s = np.linalg.lstsq(C, d[ok], rcond=None)[0]; return s, (d[ok]-C@s)/np.median(f['rms'])
        z = min((least_squares(lambda p: lin(p)[1], [x+a*px[-1]*.4, y+a*py[-1]*.4], bounds=([x-rng-9, y-rng-9], [x+rng+9, y+rng+9])) for a in (0, -1, 1)), key=lambda c: c.cost); return z.x[0], z.x[1], lin(z.x)[0][0], np.std(lin(z.x)[1])
    x, y, fl, chi = fit(x0, y0); a, b = m1.apply(t, x, y); rng = np.random.default_rng(2); E = []; F0 = []
    for u, w in m1.blanks(f, x, y, 40, rmax=700):
        if not (r+2 < u < f['data'].shape[1]-r-3 and r+2 < w < f['data'].shape[0]-r-3): continue
        xx, yy, d, V, M = m1.stamp(f, u, w, r); mo = fl*np.mean([g(xx-u-a_, yy-w-b_) for a_, b_ in zip(px, py)], 0); z = fit(u, w, d+rng.poisson(np.clip(mo, 0, None)*f['gain'])/f['gain']); E.append((z[0]-u, z[1]-w)); F0.append(z[2])
    E = np.array(E)*.186; s = np.hypot(*v); u = v/s; d = np.array([a[0], b[0]]); rot = np.array([[-(1), 0], [0, 1]]); e = float(np.hypot(np.mean([m1.scatter(E[:, i])[0] for i in (0, 1)]), .02))
    o = dict(image=img, body=n, V=mag, trail_arcsec=round(float(s*T), 2), flux_sn=round(float(fl/np.std(F0)), 1), chi=round(float(chi), 2), miss_E_N=[round(float(z), 3) for z in d], along=round(float(d@u), 3), across=round(float(d@[-u[1], u[0]]), 3), err=round(e, 3), jpl_3sigma=[s1, s2], n_gaia=t['n'], n_planted=len(E), time_error_s=round(float(d@u/s), 1), time_err_s=round(float(np.hypot(e, np.hypot(s1, s2)/3/1.4)/s), 1)); R = [q for q in R if (q['image'], q['body']) != (img, n)]+[o]; print(o, flush=True)
json.dump(R, open(fn, 'w'), indent=1)
