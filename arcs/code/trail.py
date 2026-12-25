"""CFHT frames taken while the telescope followed another body: stars and object are trails of the same length. Star shape = Gaussian spread along a line, one shape per chip, from its own Gaia stars.
Position = middle of the trail = place at mid-exposure. Same steps as m1.py: tie to Gaia, forced map, free fit, blank places, planted copies. usage: trail.py ID [ID ...]; with EMPTY=ra,dec: S/N at that sky place only"""
import sys, os, json, numpy as np, warnings; warnings.filterwarnings('ignore'); import sep; from astropy.io import fits; from astropy.wcs import WCS; from astropy.time import Time; from scipy.special import erf; from scipy.optimize import least_squares; from scipy.signal import fftconvolve; from scipy.spatial import cKDTree
import m1; from m1 import tan, untan, tie, apply, invert, gaia, W, scatter
V = json.load(open(W + 'view.json')); PH = lambda z: .5 * (1 + erf(z / np.sqrt(2)))
def shape(p, x, y): s, L, t = p; c, k = np.cos(t), np.sin(t); u, v = x * c + y * k, -x * k + y * c; return np.exp(-v * v / 2 / s**2) / np.sqrt(2 * np.pi) / s * (PH((u + L / 2) / s) - PH((u - L / 2) / s)) / L
def run(k):
    v = V[k]; h = fits.open(W + f'img/{k}.fits'); hd = [a for a in h if a.name == v['chip'] and a.data is not None][0]; d = hd.data.astype(float); mask = (d <= 1) | (d > 50000); o = np.where(mask, 0, d).astype('f4').copy(order='C'); b = sep.Background(o, mask=mask, bw=128, bh=128); D = d - b.back(); D[mask] = 0; rms = b.globalrms; g = gaia(v['field'], Time(v['mid']).decimalyear); w = WCS(hd.header); gx, gy = w.all_world2pix(g['ra'], g['dec'], 0); ny, nx = d.shape; q = (gx > -60) & (gx < nx + 60) & (gy > -60) & (gy < ny + 60) & np.isfinite(g['ra']) & (g['g'] < 20.5)
    if 'P0' in os.environ: p = [float(a) for a in os.environ['P0'].split(',')]
    else: p = [2.2, 30., np.radians(17)]
    # the header map of these frames is off by some 200 pixels and a little turned: match trail-filtered detections and Gaia with a shift, then an affine map, step by step
    K = shape(p, *np.meshgrid(np.arange(-18, 19), np.arange(-18, 19))).astype('f4'); ob = sep.extract(D.astype('f4').copy(order='C'), 1.5, err=rms, mask=mask, minarea=20, filter_kernel=K / K.max()); lo = ob[(ob['a'] > 4) & (ob['a'] < 30)]; br = q & (g['g'] < 20.5); T0 = np.c_[lo['x'], lo['y']]; G0 = np.c_[gx, gy][br]; best = (0,)
    for a in range(-260, 261, 6):
        for c in range(-260, 261, 6): dd, j = cKDTree(T0).query(G0 + [a, c]); n = (dd < 14).sum(); best = max(best, (n, -np.median(dd[dd < 14]) if n else 0, a, c))
    A = np.array([[best[2], best[3]], [1, 0], [0, 1]], float); one = lambda z: np.c_[np.ones(len(z)), z]
    for tol in (18, 14, 10, 7, 5, 4, 3, 3): dd, j = cKDTree(T0).query(one(G0) @ A); m = dd < tol; A = np.linalg.lstsq(one(G0[m]), T0[j[m]], rcond=None)[0]
    dd, j = cKDTree(T0).query(one(G0) @ A); print(k, 'first vote', best, 'matched within 2 px', (dd < 2).sum(), 'of', len(G0), 'affine', A.round(4).tolist(), 'by chance', round(len(T0) * np.pi * 4 / nx / ny * len(G0), 2)); gx, gy = (one(np.c_[gx, gy]) @ A).T; sx = sy = 0.
    def fit(x, y, p, free=False, img=None, r=26):
        im = D if img is None else img; i, j = int(round(x)), int(round(y))
        if i < r or j < r or i >= nx - r or j >= ny - r: return None
        Y, X = np.mgrid[j - r:j + r + 1, i - r:i + r + 1]; c, sn = np.cos(p[2]), np.sin(p[2]); U, W_ = (X - x) * c + (Y - y) * sn, -(X - x) * sn + (Y - y) * c; ok = (abs(U) < p[1] / 2 + 3.5 * p[0]) & (abs(W_) < 4 * p[0]) & ~mask[j - r:j + r + 1, i - r:i + r + 1]; n = ((abs(U) < p[1] / 2 + 3.5 * p[0]) & (abs(W_) < 4 * p[0])).sum()
        if ok.sum() < .7 * n: return None
        X, Y, z = X[ok], Y[ok], im[j - r:j + r + 1, i - r:i + r + 1][ok]
        def lin(q): A = np.stack([shape(q[2:] if free else p, X - q[0], Y - q[1]), np.ones(len(X))], 1); s = np.linalg.lstsq(A, z, rcond=None)[0]; return s, z - A @ s
        z0 = least_squares(lambda q: lin(q)[1] / rms, [x, y] + (list(p) if free else []), x_scale=[1, 1] + ([.3, 2, .1] if free else []), max_nfev=40); s, res = lin(z0.x); return dict(x=z0.x[0], y=z0.x[1], p=z0.x[2:] if free else p, f=s[0], res=res, chi=np.std(res) / rms)
    def forced(x, y, r=26, img=None):
        im = D if img is None else img; i, j = int(round(x)), int(round(y))
        if i < r or j < r or i >= nx - r or j >= ny - r: return np.nan
        Y, X = np.mgrid[j - r:j + r + 1, i - r:i + r + 1]; c, sn = np.cos(p[2]), np.sin(p[2]); U, W_ = (X - x) * c + (Y - y) * sn, -(X - x) * sn + (Y - y) * c; reg = (abs(U) < p[1] / 2 + 3.5 * p[0]) & (abs(W_) < 4 * p[0]); ok = reg & ~mask[j - r:j + r + 1, i - r:i + r + 1]
        if ok.sum() < .7 * reg.sum(): return np.nan
        A = np.stack([shape(p, X[ok] - x, Y[ok] - y), np.ones(ok.sum())], 1); return np.linalg.lstsq(A, im[j - r:j + r + 1, i - r:i + r + 1][ok], rcond=None)[0][0]
    alls = cKDTree(np.c_[gx, gy]); iso = np.array([len(alls.query_ball_point([a, c], 40)) == 1 for a, c in zip(gx, gy)])
    for it in range(2):
        R = [fit(gx[i] + sx, gy[i] + sy, p, True) for i in np.where(q & iso & (g['g'] > 15.5) & (g['g'] < 18.8))[0]]; R = [r for r in R if r and r['f'] > 0 and .5 < r['p'][0] < 8 and 5 < r['p'][1] < 60]; P = np.array([r['p'] for r in R]); p = list(np.median(P, 0))
    X, Y = tan(g['ra'], g['dec'], v['ra'], v['dec']); rows = []
    for i in np.where(q & iso & g['ok'] & (g['g'] > 15) & (g['g'] < 20.2))[0]:
        r = fit(gx[i] + sx, gy[i] + sy, p)
        if r and r['f'] > 0 and np.hypot(r['x'] - gx[i] - sx, r['y'] - gy[i] - sy) < 8: e = .186 * np.hypot(.05, 6 * rms * np.sqrt(p[1] * p[0]) / r['f']); rows.append((r['x'], r['y'], X[i], Y[i], 1 / (e**2 + g['s'][i]**2), r['f'], g['g'][i]))
    S = np.array(rows); X0, Y0 = tan(v['ra'], v['dec'], v['ra'], v['dec']); t = tie(S[:, 0], S[:, 1], S[:, 2], S[:, 3], S[:, 4], (1, 2), 0, 0)
    if 'EMPTY' in os.environ: era, ede = map(float, os.environ['EMPTY'].split(',')); X0, Y0 = tan(era, ede, v['ra'], v['dec'])
    x0, y0 = [a[0] for a in invert(t, X0, Y0, *np.median(S[:, :2], 0))]
    rng = np.random.default_rng(1); tr = cKDTree(np.c_[ob['x'], ob['y']]); B = []
    while len(B) < 250:
        a, c = x0 + rng.uniform(-600, 600), y0 + rng.uniform(-600, 600)
        if 30 < a < nx - 30 and 30 < c < ny - 30 and tr.query([a, c])[0] > 32: B.append((a, c, forced(a, c)))
    B = np.array([z for z in B if np.isfinite(z[2])]); sd, nb, md = scatter(B[:, 2]); gg = np.arange(-1.5, 1.51, .15) / .186; C = [(forced(x0 + a, y0 + c), a, c) for a in gg for c in gg if np.hypot(a, c) * .186 <= (1. if 'EMPTY' in os.environ else 1.5)]; C = [z for z in C if np.isfinite(z[0])]
    zs = None; ps = np.genfromtxt(W + f'cat/ps1_{v["field"]}.csv', delimiter=',', names=True); gr = ps['gMeanPSFMag'] - ps['rMeanPSFMag']; ok = (gr > .4) & (gr < 1.2) & (ps['rMeanPSFMag'] > 14) & (ps['rMeanPSFMag'] - ps['rMeanKronMag'] < .06); a, c = tan(ps['raMean'][ok], ps['decMean'][ok], v['ra'], v['dec']); dd, j = cKDTree(np.c_[a, c]).query(S[:, 2:4]); z = (ps['rMeanPSFMag'][ok][j] + 2.5 * np.log10(S[:, 5]))[dd < .7]; zp = float(np.median(z)); zs = float(1.48 * np.median(abs(z - zp)))
    out = dict(image=k, mid=v['mid'], stn='T14', exptime=float(h[0].header['EXPTIME']), program=h[0].header.get('RUNID', '').strip(), expnum=k[:-1], chip=v['chip'], band=v['band'], trail=dict(sigma_px=round(p[0], 2), length_px=round(p[1], 1), angle_deg=round(np.degrees(p[2]), 1), n=len(R)), shift_px=[sx, sy], n_gaia=t['n'], order=t['order'], rmsx=t['rmsx'], rmsy=t['rmsy'], sky_sd=sd, n_blank=nb, zp=[zp, zs, len(z)], lim5=round(zp - 2.5 * np.log10(5 * sd), 2), xy_expected=[x0, y0])
    if 'EMPTY' in os.environ: m = max(C); print(k, 'S/N at place within 1 arcsec %.1f' % (m[0] / sd), 'lim5', out['lim5']); return
    m = max(C); r = fit(x0 + m[1], y0 + m[2], p); t = tie(S[:, 0], S[:, 1], S[:, 2], S[:, 3], S[:, 4], (1, 2), r['x'], r['y']); ra, de = untan(t['X'], t['Y'], v['ra'], v['dec']); q1 = []; wd = []
    for a, c, _ in B[:150]:
        i, j = int(a), int(c); s = np.s_[j - 26:j + 27, i - 26:i + 27]; yy, xx = np.mgrid[s]; im = D.copy() if False else D; old = im[s].copy(); im[s] += r['f'] * shape(p, xx - a, yy - c); z = fit(a + rng.uniform(-1, 1), c + rng.uniform(-1, 1), p); zf = fit(a, c, p, True); im[s] = old
        if z: q1.append((z['x'] - a, z['y'] - c))
        if zf: wd.append(zf['p'][:2])
    q1 = np.array(q1); e = q1 @ np.array([[apply(t, r['x'] + 1, r['y'])[n][0] - apply(t, r['x'], r['y'])[n][0], apply(t, r['x'], r['y'] + 1)[n][0] - apply(t, r['x'], r['y'])[n][0]] for n in (0, 1)]).T; cen = [scatter(e[:, 0])[0], scatter(e[:, 1])[0]]; zf = fit(r['x'], r['y'], p, True); wd = np.array(wd)
    i, j = int(round(r['x'])), int(round(r['y'])); near = mask[j - 4:j + 5, i - 4:i + 5].sum()
    out.update(x=r['x'], y=r['y'], ra=float(ra), dec=float(de), off_e=float(t['X']), off_n=float(t['Y']), sn=r['f'] / sd, flux=r['f'], mag=zp - 2.5 * np.log10(r['f']), mag_err=1.0857 * sd / r['f'], cen=cen, tie=[t['sx'], t['sy']], floor=.02, rms=[float(np.sqrt(cen[n]**2 + [t['sx'], t['sy']][n]**2 + .02**2)) for n in (0, 1)], width=float(zf['p'][0] / p[0]) if zf else None, length_ratio=float(zf['p'][1] / p[1]) if zf else None, angle_free=float(np.degrees(zf['p'][2])) if zf else None, plant_width_95=np.percentile(wd[:, 0] / p[0], [2.5, 97.5]).tolist(), plant_length_95=np.percentile(wd[:, 1] / p[1], [2.5, 97.5]).tolist(), nmask=int(near), masked_in_trail=int(mask[j - 5:j + 6, i - 18:i + 19].sum()), second=0., edge_px=float(min(r['x'], r['y'], nx - r['x'], ny - r['y'])), n_plant=len(q1)); json.dump(out, open(W + f'out/{k}.json', 'w'), indent=1, default=float); print({a: (round(b, 3) if isinstance(b, float) else b) for a, b in out.items() if a not in ('program', 'expnum', 'exptime', 'stn')}, flush=True)
if __name__ == '__main__': [run(k) for k in sys.argv[1:]]
