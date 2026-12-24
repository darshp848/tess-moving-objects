"""Position, brightness and errors of a source on one DECam CCD (or any image with a sky solution), tied to Gaia DR3.
Star shape (PSF) from bright stars of the same CCD -> fitted to the target and to the Gaia stars; header distortion plus robust linear correction to Gaia (stars moved to the date with proper motion and parallax ignored);
errors from copies of the target added at blank places of the same CCD. Magnitude against Pan-STARRS1 DR2 mean PSF magnitudes."""
import sys, json, os, io, time, numpy as np, requests, ls1, hunt
from astropy.wcs import WCS
from scipy.ndimage import map_coordinates, gaussian_filter, uniform_filter, median_filter, shift as nshift
from scipy.spatial import cKDTree
def gaia(ra, de, r=.2):
    f = f'{ls1.SP}/gaia_{ra:.3f}_{de:+.3f}_{r}.npy'
    if os.path.exists(f): return np.load(f)
    q = f"SELECT ra,dec,pmra,pmdec,phot_g_mean_mag,bp_rp,ruwe FROM gaiadr3.gaia_source WHERE 1=CONTAINS(POINT(ra,dec),CIRCLE({ra:.4f},{de:.4f},{r})) AND phot_g_mean_mag<21 AND pmra IS NOT NULL"
    for k in range(6):
        try:
            t = requests.get('https://gea.esac.esa.int/tap-server/tap/sync', params=dict(REQUEST='doQuery', LANG='ADQL', FORMAT='csv', QUERY=q), timeout=(15, 40)).text
            if t.startswith('ra'): a = np.genfromtxt(io.StringIO(t), delimiter=',', skip_header=1); np.save(f, a); return a
        except requests.RequestException: pass
        time.sleep(2)
    raise IOError('no Gaia answer')
H = 14; yy, xx = np.mgrid[-H:H + 1, -H:H + 1].astype(float)
def cut(a, x, y): i, j = int(round(x)), int(round(y)); return a[j - H:j + H + 1, i - H:i + H + 1], x - i, y - j
def cen(s, dx, dy, s2):
    for _ in range(40):
        w = np.exp(-((xx - dx) ** 2 + (yy - dy) ** 2) / 2 / s2); t = (w * s).sum()
        if t <= 0: return None
        ex, ey = (w * s * (xx - dx)).sum() / t * 2, (w * s * (yy - dy)).sum() / t * 2; dx += ex; dy += ey
        if abs(ex) + abs(ey) < 1e-4: break
    return dx, dy
def psf_at(P, dx, dy): return map_coordinates(P, [(yy - dy + H) * 1., (xx - dx + H) * 1.], order=3, mode='constant')
def psffit(s, iv, P, dx, dy, n=8):
    """Flux, position and constant background by weighted least squares; returns flux, dx, dy, covariance."""
    m = iv > 0
    for _ in range(n):
        M = psf_at(P, dx, dy); gx = (psf_at(P, dx + .1, dy) - psf_at(P, dx - .1, dy)) / .2; gy = (psf_at(P, dx, dy + .1) - psf_at(P, dx, dy - .1)) / .2
        if _ == 0: A0 = np.stack([M[m], np.ones(m.sum())], 1); f = np.linalg.lstsq(A0 * np.sqrt(iv[m])[:, None], s[m] * np.sqrt(iv[m]), rcond=None)[0][0]
        A = np.stack([M[m], f * gx[m], f * gy[m], np.ones(m.sum())], 1); W = iv[m]; N = A.T @ (A * W[:, None]); q = np.linalg.solve(N, A.T @ (W * s[m])); f = q[0]; sx, sy = np.clip(q[1:3], -.5, .5); dx += sx; dy += sy
        if abs(sx) + abs(sy) < 1e-4: break
    return f, dx, dy, np.linalg.inv(N)
def measure(a, bad, w, fwhm, ra, de, jd, filt, inj=120, seed=1, gain_noise=True, verbose=1, search=3.):
    a = a.copy(); bg = np.nanmedian(np.where(bad, np.nan, a)); sd = 1.4826 * np.nanmedian(abs(np.where(bad, np.nan, a) - bg)); sg = fwhm / 2.355; ny, nx = a.shape; yr = (jd - 2457389.) / 365.25; c = np.asarray(w.all_pix2world(nx / 2, ny / 2, 0)); G = gaia(float(c[0]), float(c[1])); G = G[(G[:, 6] < 1.4)]
    gr = G[:, 0] + G[:, 2] * yr / 3.6e6 / np.cos(np.radians(G[:, 1])); gd = G[:, 1] + G[:, 3] * yr / 3.6e6; X, Y = w.all_world2pix(gr, gd, 0); ok = (X > 30) & (X < nx - 30) & (Y > 30) & (Y < ny - 30); tree = cKDTree(np.c_[X, Y]); st = []
    for i in np.where(ok)[0]:
        if len(tree.query_ball_point([X[i], Y[i]], 22)) > 1: continue
        s, dx, dy = cut(a, X[i], Y[i]); b, _, _ = cut(bad, X[i], Y[i])
        if b[H - 5:H + 6, H - 5:H + 6].any(): continue
        s = s - np.median(np.r_[s[0], s[-1], s[:, 0], s[:, -1]]); q = cen(s, dx, dy, sg ** 2)
        if q is None or np.hypot(q[0] - dx, q[1] - dy) > 4: continue
        fl = (np.exp(-((xx - q[0]) ** 2 + (yy - q[1]) ** 2) / 2 / sg ** 2) * s).sum() * 2; st.append((i, fl, s, q, fl / (sd * np.sqrt(4 * np.pi) * sg), b))
    psfs = [z for z in st if 60 < z[4] and z[2].max() < 25000] ; psfs = sorted(psfs, key=lambda z: -z[4])[:25]; P = np.exp(-(xx ** 2 + yy ** 2) / 2 / sg ** 2); P /= P.sum()
    for _ in range(3):
        L = [map_coordinates(z[2], [yy + z[3][1] + H, xx + z[3][0] + H], order=3, mode='nearest') / z[1] for z in psfs]
        if len(L) >= 4: P = np.median(L, 0)
        P = P * (np.hypot(xx, yy) < H - 1); P = np.clip(P, 0, None); c0 = cen(P, 0., 0., sg ** 2); P = np.clip(psf_at(P, -c0[0], -c0[1]), 0, None); P /= P.sum()
    R = []
    for z in st:
        if z[4] < 25 or z[2].max() > 25000: continue
        iv = np.where(z[5], 0, 1 / (sd ** 2 + np.clip(z[2], 0, None) / 4. + (z[2] * .02) ** 2)); 
        try: f, dx, dy, C = psffit(z[2], iv, P, *z[3])
        except np.linalg.LinAlgError: continue
        i = z[0]; R.append((X[i], Y[i], int(round(X[i])) + dx, int(round(Y[i])) + dy, f, gr[i], gd[i], z[4], i))
    R = np.array(R); D = R[:, 2:4] - R[:, :2]; k = np.ones(len(R), bool); u, v = (R[:, 0] - nx / 2) / nx, (R[:, 1] - ny / 2) / ny
    B = lambda u, v: np.stack([np.ones_like(u), u, v], -1)
    for _ in range(8): q = np.linalg.lstsq(B(u[k], v[k]), D[k], rcond=None)[0]; QF = q; e = D - B(u, v) @ q; s_ = 1.4826 * np.median(abs(e[k]), 0) + 1e-3; k = (abs(e) < 3 * s_).all(1)
    N = np.linalg.inv(B(u[k], v[k]).T @ B(u[k], v[k])); rms = np.sqrt((e[k] ** 2).sum(0) / (k.sum() - 3)); corr = lambda x, y: B(np.array((x - nx / 2) / nx), np.array((y - ny / 2) / ny)) @ QF
    def sky(x, y): d = corr(x, y); return [float(t) for t in w.all_pix2world(x - d[0], y - d[1], 0)]
    # zero point
    T = hunt.ps1(float(c[0]), float(c[1])); tm = T[:, {'g': 2, 'r': 3, 'i': 4, 'z': 5}[filt]]; tt = cKDTree(np.c_[(T[:, 0]) * np.cos(np.radians(c[1])), T[:, 1]]); dd, j = tt.query(np.c_[R[:, 5] * np.cos(np.radians(c[1])), R[:, 6]]); m = (dd < 1 / 3600) & (tm[np.clip(j, 0, len(tm) - 1)] > 15); zpv = tm[j[m]] + 2.5 * np.log10(R[m, 4]); zp = np.median(zpv); zs = 1.4826 * np.median(abs(zpv - zp))
    # target
    x, y = map(float, w.all_world2pix(ra, de, 0)); d = corr(x, y); x += d[0]; y += d[1]
    def one(img, x, y):
        s, dx, dy = cut(img, x, y); b, _, _ = cut(bad, x, y); r = np.hypot(xx - dx, yy - dy); s = s - np.median(s[(r > 2.5 * fwhm) & ~b]) if ((r > 2.5 * fwhm) & ~b).sum() > 30 else s - bg; q = cen(np.where(b, 0, s), dx, dy, sg ** 2); iv = np.where(b | (r > 2.2 * fwhm), 0, 1 / sd ** 2); f, ex, ey, C = psffit(s, iv, P, *(q if q and np.hypot(q[0] - dx, q[1] - dy) < search else (dx, dy))); return f, int(round(x)) + ex, int(round(y)) + ey, C, s, q
    f, tx, ty, C, s, q0 = one(a, x, y); rng = np.random.default_rng(seed); res = []; sn0 = gaussian_filter(np.where(bad, 0, a - bg), sg); nz = 1.4826 * np.median(abs(sn0 - np.median(sn0))); tr = 0
    while len(res) < inj and tr < 5000:
        tr += 1; px, py = tx + rng.uniform(-500, 500), ty + rng.uniform(-500, 500)
        if not (30 < px < nx - 31 and 30 < py < ny - 31): continue
        i, j_ = int(round(px)), int(round(py))
        if bad[j_ - 8:j_ + 9, i - 8:i + 9].any() or abs(sn0[j_ - 10:j_ + 11, i - 10:i + 11]).max() > 4 * nz: continue
        img = a[j_ - 40:j_ + 41, i - 40:i + 41].copy()
        if img.shape != (81, 81): continue
        b2 = bad; img[40 - H:41 + H, 40 - H:41 + H] += f * psf_at(P, px - i, py - j_); S, dx, dy = cut(img, 40 + px - i, 40 + py - j_); r = np.hypot(xx - dx, yy - dy); S = S - np.median(S[r > 2.5 * fwhm]); q = cen(S, dx, dy, sg ** 2)
        if q is None: continue
        try: g, ex, ey, _ = psffit(S, np.where(r > 2.2 * fwhm, 0, 1 / sd ** 2), P, *q)
        except np.linalg.LinAlgError: continue
        res.append((g, ex - (px - i), ey - (py - j_)))
    res = np.array(res); cs = 1.4826 * np.median(abs(res - np.median(res, 0)), 0); J = np.array(w.all_pix2world([tx, tx + 1, tx], [ty, ty, ty + 1], 0)); cd = np.cos(np.radians(de)); M = np.array([[(J[0, 1] - J[0, 0]) * cd, (J[0, 2] - J[0, 0]) * cd], [J[1, 1] - J[1, 0], J[1, 2] - J[1, 0]]]) * 3600
    b_ = B(np.array((tx - nx / 2) / nx), np.array((ty - ny / 2) / ny)); tie = np.sqrt(np.diag(M @ np.diag(rms ** 2 * (b_ @ N @ b_)) @ M.T)); ce = np.sqrt(np.diag(M @ np.diag(cs[1:] ** 2) @ M.T)); r_, d_ = sky(tx, ty); chi = float((((s - np.median(s[np.hypot(xx, yy) > 2.5 * fwhm]) - f * psf_at(P, tx - int(round(x)), ty - int(round(y)))) / sd) ** 2)[np.hypot(xx, yy) < 1.5 * fwhm].mean())
    out = dict(ra=r_, dec=d_, x=tx, y=ty, snr=float(f / cs[0]), mag=float(zp - 2.5 * np.log10(f)) if f > 0 else np.nan, mag_err=float(np.hypot(1.0857 * cs[0] / f, zs / max(m.sum(), 1) ** .5 + .02)), cen_err=ce.tolist(), tie_err=tie.tolist(), sig=np.sqrt(ce ** 2 + tie ** 2 + .01 ** 2).tolist(), n_gaia=int(k.sum()), rms_gaia=(rms * np.abs(M).sum(1)).tolist(), n_ps1=int(m.sum()), zp=float(zp), zp_scatter=float(zs), psf_chi2=chi, n_psf=len(psfs), inj_flux_ratio=float(np.median(res[:, 0]) / f), filt=filt, sky_sd=float(sd))
    if verbose: print({k: (np.round(v, 4).tolist() if not isinstance(v, (str, int)) else v) for k, v in out.items()}, flush=True)
    return out
def decam(key, ra, de, jd, filt, layer='ls-dr10', **k):
    a, h = ls1.ccd(key, layer); q = ls1.ccd(key, layer, 'dq-data')[0]; return measure(np.where(np.isfinite(a), a, 0), ~np.isfinite(a) | (a == 0) | (q > 0), WCS(h), float(h['FWHM']), ra, de, jd, filt, **k)
if __name__ == '__main__':
    for z in sys.argv[1:]: k, r, d, j, f = z.split(','); print(k); o = decam(k, float(r), float(d), float(j), f); json.dump(o, open(f'{ls1.SP}/m_{k}.json', 'w'))
