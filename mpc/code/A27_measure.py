"""A27, first code: measure one moving object in single images (DECam chips, CFHT MegaCam chips).
usage: measure.py images [part n]  |  measure.py others [part n]
Star shape: elliptical Moffat, the median over isolated Gaia stars of the chip near the place. Fit: fixed shape, free place, flux, sky."""
import json, sys, os, glob, warnings, numpy as np, csv
from astropy.io import fits; from astropy.wcs import WCS; from astropy.time import Time
from scipy.ndimage import gaussian_filter, maximum_filter; from scipy.optimize import least_squares
warnings.filterwarnings('ignore')
R = './'; HERE = R + 'first/A27/'; HALF = 10; COL, COLE = 0.98, 0.12   # Gaia bp-rp of the object from its g-r, and its error
P0 = [(p['image'], p['chip'], p['ra'], p['dec']) for p in json.load(open(R + 'r/s0003_1_1_2023_1984_orbit.json'))['positions']] + [(f'cfht_{o}', f'cfht_{o}', r, d) for o, r, d in ((2165634, 16.0707866, -13.8957083), (2165635, 16.0707728, -13.8957182), (2165636, 16.0707591, -13.8957282))]
night = lambda n: n[4:10] if n[:3] == 'c4d' else '170825'
AS = 206264.806

def moff(p, xx, yy, beta):
    """p = flux, x, y, sky, sxx, sxy, syy (inverse-shape by covariance-like matrix, px^2)"""
    dx = xx - p[1]; dy = yy - p[2]; det = p[4] * p[6] - p[5]**2
    q = (p[6] * dx * dx - 2 * p[5] * dx * dy + p[4] * dy * dy) / det
    return p[0] * (beta - 1) / (np.pi * np.sqrt(det)) * (1 + q)**(-beta) + p[3]

class Chip:
    def __init__(s, path, name):
        s.name = name; f = fits.open(path); s.h = f[-1].header; s.ph = f[0].header; s.a = np.array(f[-1].data, 'f8'); s.w = WCS(s.h); s.cfht = name[:4] == 'cfht'
        g = lambda k: s.ph.get(k, s.h.get(k)); s.exp = float(g('EXPTIME')); s.filt = str(g('FILTER')); s.band = 'gri' if s.cfht else s.filt[0]; s.air = float(g('AIRMASS'))
        if s.cfht:
            a, b = Time(g('SHUTOPEN')), Time(g('SHUTCLOS')); s.mid = a + (b - a) / 2; s.gain = 1.66; s.dq = np.zeros(s.a.shape, int); s.dq[:, :32] = 2; s.dq[:, 2080:] = 2; s.dq[4612:] = 2; s.dq[(s.a == 0)] = 1; s.dq[s.a > 60000] = 3; s.sat = 45000; s.prog = g('RUNID'); s.expnum = g('EXPNUM')
        else:
            t = Time(g('DATE-OBS'), scale='utc'); s.mid = t + s.exp / 2 / 86400; s.gain = 4.; s.sat = 0.7 * (s.h.get('SATURATE') or 40000); s.prog = g('PROPID'); s.expnum = g('EXPNUM')
            q = path.replace('.image.', '.dq.'); s.dq = np.array(fits.getdata(q), int) if os.path.exists(q) else (s.a == 0).astype(int)
        s.ny, s.nx = s.a.shape; s.bad = ~np.isfinite(s.a) | (s.a == 0) | np.isin(s.dq, (1, 2, 3, 4, 5, 8)); s.a[~np.isfinite(s.a)] = 0
        s.epoch = s.mid.jyear; s.scale = np.sqrt(abs(np.linalg.det(s.w.pixel_scale_matrix))) * 3600
        s.sky = np.median(s.a[~s.bad][::37]); s.sd = 1.4826 * np.median(abs(s.a[~s.bad][::37] - s.sky))
    def px(s, ra, de):
        x, y = s.w.all_world2pix(np.atleast_1d(ra), np.atleast_1d(de), 0, quiet=True); return x, y
    def box(s, x, y, h=HALF):
        i, j = int(round(x)), int(round(y))
        if i < h or j < h or i > s.nx - h - 1 or j > s.ny - h - 1: return None
        yy, xx = np.mgrid[j - h:j + h + 1, i - h:i + h + 1]; return s.a[j - h:j + h + 1, i - h:i + h + 1], xx, yy, ~s.bad[j - h:j + h + 1, i - h:i + h + 1]
    def fitfree(s, x, y, beta=None, d=None, h=HALF, d0=None):
        b = s.box(x, y, h)
        if b is None: return None
        z, xx, yy, ok = b; z = d if d is not None else z
        if ok.mean() < .9: return None
        sk = np.median(np.r_[z[0], z[-1], z[:, 0], z[:, -1]]); fl = max((z - sk)[ok].sum(), 10.); q0 = list(s.shape) if getattr(s, 'shape', None) is not None and beta else [9., 0., 9.]
        if d0 is not None: fl, x, y, sk = d0
        def f(p):
            if p[4] <= .3 or p[6] <= .3 or p[4] * p[6] - p[5]**2 <= .05: return np.full(ok.sum(), 1e6)
            return (moff(p, xx, yy, beta or p[7]) - z)[ok]
        try: r = least_squares(f, [fl, x, y, sk, *q0] + ([] if beta else [3.]), x_scale=[max(fl, 1) * .1, .3, .3, s.sd, 2, 2, 2] + ([] if beta else [1.]), bounds=([-np.inf] * 7 + ([] if beta else [1.3]), [np.inf] * 7 + ([] if beta else [12.])))
        except Exception: return None
        return r.x if r.success and abs(r.x[1] - x) < h and abs(r.x[2] - y) < h else None
    def fitfix(s, x, y, h=HALF, d=None, it=12):
        """fixed shape; Gauss-Newton. returns flux, x, y, sky, residual box"""
        b = s.box(x, y, h)
        if b is None: return None
        z, xx, yy, ok = b; z = d if d is not None else z; cx, cy = x, y
        for _ in range(it):
            q = lambda u, v: moff([1, u, v, 0, *s.shape], xx, yy, s.beta)
            m = q(cx, cy); mx = (q(cx + .02, cy) - q(cx - .02, cy)) / .04; my = (q(cx, cy + .02) - q(cx, cy - .02)) / .04
            F, S = np.linalg.lstsq(np.c_[m[ok], np.ones(ok.sum())], z[ok], rcond=None)[0]
            if F == 0: return None
            c = np.linalg.lstsq(np.c_[m[ok], np.ones(ok.sum()), F * mx[ok], F * my[ok]], z[ok], rcond=None)[0]; ex, ey = np.clip(c[2:], -.7, .7); cx += ex; cy += ey
            if np.hypot(cx - x, cy - y) > 6: return None
            if np.hypot(ex, ey) < 1e-3: break
        m = moff([1, cx, cy, 0, *s.shape], xx, yy, s.beta); F, S = np.linalg.lstsq(np.c_[m[ok], np.ones(ok.sum())], z[ok], rcond=None)[0]; return F, cx, cy, S, np.where(ok, z - F * m - S, 0), F * m
    def flux(s, x, y, h=HALF):
        b = s.box(x, y, h)
        if b is None: return None
        z, xx, yy, ok = b; m = moff([1, x, y, 0, *s.shape], xx, yy, s.beta)
        if ok.mean() < .9: return None
        return np.linalg.lstsq(np.c_[m[ok], np.ones(ok.sum())], z[ok], rcond=None)[0][0]
    def gaia(s, fn):
        g = [r for r in csv.DictReader(open(fn))]; F = lambda r, k: float(r[k]) if r[k] not in ('', 'null') else np.nan
        G = np.array([[F(r, k) for k in ('ra', 'dec', 'pmra', 'pmdec', 'phot_g_mean_mag', 'bp_rp', 'ruwe', 'ra_error', 'dec_error')] for r in g]); G = G[np.isfinite(G[:, 2])]; dt = s.epoch - 2016.0
        G[:, 0] += G[:, 2] * dt / 3.6e6 / np.cos(np.radians(G[:, 1])); G[:, 1] += G[:, 3] * dt / 3.6e6; return G
    def stars(s, fn, tx, ty):
        G = s.gaia(fn); x, y = s.px(G[:, 0], G[:, 1]); k = (x > 25) & (x < s.nx - 25) & (y > 25) & (y < s.ny - 25); G = G[k]; x = x[k]; y = y[k]; s.G = G
        # WCS offset first: brightest pixel near
        off = []
        for i in np.argsort(G[:, 4])[:80]:
            b = s.box(x[i], y[i], 14)
            if b is None or G[i, 4] < 15.5: continue
            z = gaussian_filter(np.where(b[3], b[0], s.sky), 1.5); j = np.argmax(z); off.append((b[1].flat[j] - x[i], b[2].flat[j] - y[i]))
        ox, oy = np.median(off, 0); s.off0 = (float(ox), float(oy)); T = []
        for i in range(len(G)):
            if np.min(np.hypot(np.delete(x, i) - x[i], np.delete(y, i) - y[i])) < 22: continue
            b = s.box(x[i] + ox, y[i] + oy, HALF)
            if b is None or not b[3].all() or b[0].max() > s.sat or G[i, 4] > 20.3: continue
            z = gaussian_filter(b[0], 1.); j = np.argmax(np.where(np.hypot(b[1] - x[i] - ox, b[2] - y[i] - oy) < 6, z, -1e9)); T.append((i, b[1].flat[j], b[2].flat[j], x[i], y[i], b[0].max() - s.sky))
        # shape from stars of good S/N near the place
        d = np.array([np.hypot(t[3] - tx, t[4] - ty) for t in T]); pk = np.array([t[5] for t in T]); near = 1300
        while ((d < near) & (pk > 25 * s.sd)).sum() < 20 and near < 5000: near += 300
        c = [j for j in range(len(T)) if d[j] < near and pk[j] > 25 * s.sd][:70]; pp = [s.fitfree(T[j][1], T[j][2]) for j in c]; pp = np.array([q for q in pp if q is not None]); s.beta = float(np.clip(np.median(pp[:, 7]), 1.6, 8))
        pp = [s.fitfree(T[j][1], T[j][2], s.beta) for j in c]; pp = np.array([q for q in pp if q is not None]); s.shape = np.median(pp[:, 4:7], 0); s.nshape = len(pp); s.shape_r = near
        s.wid = lambda p: (p[4] * p[6] - p[5]**2)**.25; s.w0 = s.wid([0, 0, 0, 0, *s.shape]); s.wsc = float(np.std([s.wid(q) / s.w0 for q in pp if abs(s.wid(q) / s.w0 - 1) < .3]))
        s.ax = lambda p: float(np.sqrt(np.divide(*np.linalg.eigvalsh([[p[4], p[5]], [p[5], p[6]]])[::-1]))); s.ax0 = s.ax([0, 0, 0, 0, *s.shape]); s.fwhm = 2 * s.w0 * np.sqrt(2**(1 / s.beta) - 1) * s.scale
        out = []
        for t in T:
            r = s.fitfix(t[1], t[2])
            if r is None or r[0] <= 0: continue
            sn = r[0] / (s.sd * np.sqrt(4 * np.pi) * s.w0 * .8 + 1e-9); 
            if sn < 15: continue
            out.append((t[0], r[1], r[2], r[0], sn))
        s.T = np.array(out)
    def tie(s, tx, ty, x, y, rad=1500, order=1, color=None):
        """sky place of pixel (x,y); D = Gaia minus header WCS, polynomial in pixels about the object"""
        G = s.G[s.T[:, 0].astype(int)]; X = s.T[:, 1] - x; Y = s.T[:, 2] - y; ra0, de0 = [float(v[0]) for v in s.w.all_pix2world([x], [y], 0)]; c0 = np.cos(np.radians(de0))
        r, d = s.w.all_pix2world(s.T[:, 1], s.T[:, 2], 0); D = np.c_[(G[:, 0] - r) * np.cos(np.radians(G[:, 1])) * 3600, (G[:, 1] - d) * 3600]
        k = (np.hypot(X, Y) < rad) & (G[:, 6] < 1.4)
        U = X / 1000; V = Y / 1000; A = np.c_[np.ones(len(U)), U, V]
        if order >= 2: A = np.c_[A, U * U, U * V, V * V]
        if order >= 3: A = np.c_[A, U**3, U * U * V, U * V * V, V**3]
        if color is not None: q = np.nan_to_num(G[:, 5] - color, nan=9.); k &= abs(q) < 3; A = np.c_[A, q]
        e = np.hypot(np.hypot(.012, 1.1 * s.w0 * .7 * s.scale / s.T[:, 4]), .7e-3 * np.hypot(G[:, 7], G[:, 8])); m0 = np.median(D[k], 0); k &= np.hypot(*(D - m0).T) < 1.0
        for _ in range(8):
            W = 1 / e[k]; C = np.linalg.lstsq(A[k] * W[:, None], D[k] * W[:, None], rcond=None)[0]; Q = D - A @ C; z = np.hypot(*Q.T); lim = max(4 * 1.18 * np.median(z[k]) / 1.18, .06); kn = k & (z < lim)
            if kn.sum() == k.sum(): break
            k = kn
        rms = np.sqrt((Q[k]**2).mean(0)); N = np.linalg.inv((A[k] * W[:, None]).T @ (A[k] * W[:, None])); chi = np.sqrt(np.maximum(((Q[k] * W[:, None])**2).sum(0) / max(k.sum() - A.shape[1], 1), 1)); pe = np.sqrt(N[0, 0]) * chi
        return dict(ra=ra0 + C[0, 0] / 3600 / c0, dec=de0 + C[0, 1] / 3600, n=int(k.sum()), rms=[float(v) for v in rms], perr=[float(v) for v in pe], d0=C[0].tolist(), slope=C[-1].tolist() if color is not None else None, slope_err=(np.sqrt(N[-1, -1]) * chi).tolist() if color is not None else None, bprp=float(np.nanmedian(G[k, 5])), res=Q[k])
    def blanks(s, x, y, n=400, rad=600, seed=1):
        """random places without a source or bad pixel, sub-pixel"""
        x0, x1, y0, y1 = max(0, int(x) - rad), min(s.nx, int(x) + rad), max(0, int(y) - rad), min(s.ny, int(y) + rad); c = np.where(s.bad, s.sky, s.a)[y0:y1, x0:x1]; bg = np.median(c); G = gaussian_filter(c - bg, s.w0 * .75); sg = 1.4826 * np.median(abs(G - np.median(G)))
        src = maximum_filter((G > 4 * sg) | s.bad[y0:y1, x0:x1], 17); rng = np.random.default_rng(seed); o = []
        for _ in range(60 * n):
            u = rng.uniform(x0 + 15, x1 - 15); v = rng.uniform(y0 + 15, y1 - 15)
            if not src[int(round(v)) - y0, int(round(u)) - x0] and np.hypot(u - x, v - y) > 30: o.append((u, v))
            if len(o) == n: break
        return o
    def noise(s, B):
        f = np.array([q for q in (s.flux(u, v) for u, v in B) if q is not None]); m = np.median(f); s.nf = float(1.4826 * np.median(abs(f - m))); s.nf_std = float(np.std(f[abs(f - m) < 5 * s.nf])); s.nblank = len(f); s.fbias = float(m); s.nf = max(s.nf, s.nf_std); return s.nf
    def zp(s, ps):
        if s.cfht: return None
        t = np.genfromtxt(ps, delimiter=',', names=True); b = s.band; c = t['gMeanPSFMag'] - t['rMeanPSFMag']; m = t[b + 'MeanPSFMag']; e = t[b + 'MeanPSFMagErr']; K = t[b + 'MeanKronMag']
        k = (t['gMeanPSFMag'] > 0) & (t['rMeanPSFMag'] > 0) & (c > .3) & (c < 1.2) & (m > 16) & (m < 21) & (e < .05) & (e >= 0) & (abs(m - K) < .1) & (t['nDetections'] > 5); t = t[k]; m = m[k]; x, y = s.px(t['raMean'], t['decMean']); z = []; cc = []
        for i in range(len(t)):
            u, v = x[i] + s.off0[0], y[i] + s.off0[1]; bx = s.box(u, v)
            if bx is None or not bx[3].all() or bx[0].max() > s.sat: continue
            r = s.fitfix(u, v)
            if r is None or r[0] < 20 * s.nf or np.hypot(r[1] - u, r[2] - v) > 3: continue
            z.append(m[i] + 2.5 * np.log10(r[0])); cc.append(t['gMeanPSFMag'][i] - t['rMeanPSFMag'][i])
        z = np.array(z)
        if len(z) < 5: return None
        md = np.median(z); q = 1.4826 * np.median(abs(z - md)); k = abs(z - md) < max(4 * q, .05); cs = np.polyfit(np.array(cc)[k], z[k], 1)[0] if k.sum() > 8 else np.nan; return float(np.median(z[k])), float(1.4826 * np.median(abs(z[k] - np.median(z[k])))), int(k.sum()), float(cs)

def path(chip):
    for f in (R + f'img/{chip}.image.fits', R + f'img/{chip}.fits', HERE + f'chips/{chip}.image.fits'):
        if os.path.exists(f): return f
def image(n, chip, ra, de):
    s = Chip(path(chip), chip); tx, ty = [float(v[0]) for v in s.px(ra, de)]; s.stars(HERE + f'aux/gaia_{chip}.csv', tx, ty); t0 = s.tie(tx, ty, tx, ty, order=2 if s.cfht else 1)
    c = np.cos(np.radians(de)); x, y = [float(v[0]) for v in s.px(ra - t0['d0'][0] / 3600 / c, de - t0['d0'][1] / 3600)]
    b = s.box(x, y, 8); z = gaussian_filter(np.where(b[3], b[0], s.sky), 1.5); j = np.argmax(np.where(np.hypot(b[1] - x, b[2] - y) * s.scale < 1.2, z, -1e9)); r = s.fitfix(b[1].flat[j], b[2].flat[j]); F, X, Y, S, res, mod = r
    B = s.blanks(X, Y); nf = s.noise(B); rad = 1500 if not s.cfht else 1500
    lin = s.tie(tx, ty, X, Y, rad); qd = s.tie(tx, ty, X, Y, rad, 2); full = s.tie(tx, ty, X, Y, 9999, 3, color=COL if s.cfht else None); use = full if s.cfht else lin
    if s.cfht: qd = s.tie(tx, ty, X, Y, 2200, 2, color=COL)
    fr = s.fitfree(X, Y, s.beta, d0=(F, X, Y, S)); J = np.array([[(s.w.all_pix2world([X + a], [Y + q], 0)[i][0] - s.w.all_pix2world([X], [Y], 0)[i][0]) * (c if i == 0 else 1) * 3600 for a, q in ((1, 0), (0, 1))] for i in (0, 1)])
    # planted copies at blank places, same flux, with their own photon noise
    rng = np.random.default_rng(7); PL = []
    for u, v in B[:250]:
        z, xx, yy, ok = s.box(u, v); m = moff([F, u, v, 0, *s.shape], xx, yy, s.beta); d = z + m + rng.normal(size=m.shape) * np.sqrt(np.maximum(m, 0) / s.gain); q = s.fitfix(round(u), round(v), d=d); g = s.fitfree(round(u), round(v), s.beta, d=d, d0=(q[0], q[1], q[2], q[3])) if q else None
        if q is None or g is None: PL.append([np.nan] * 5); continue
        PL.append([q[1] - u, q[2] - v, q[0] / F, s.wid(g) / s.w0, s.ax(g)])
    PL = np.array(PL); good = np.isfinite(PL[:, 0]); E = PL[good][:, :2] @ J.T; rob = lambda a: float(max(1.4826 * np.median(abs(a - np.median(a))), np.std(a[abs(a - np.median(a)) < 5 * 1.4826 * np.median(abs(a - np.median(a)))])))
    cen = [rob(E[:, 0]), rob(E[:, 1])]; ax = s.ax(fr) if fr is not None else None
    alt = {}
    for h in (8, 14, 18):
        q = s.fitfix(X, Y, h); alt[h] = None if q is None else (J @ [q[1] - X, q[2] - Y]).round(4).tolist()
    sg = np.sqrt(s.sd**2 + np.maximum(mod, 0) / s.gain + (.05 * mod)**2); h4 = np.hypot(*np.mgrid[-HALF:HALF + 1, -HALF:HALF + 1]) <= 4
    i, j = int(round(X)), int(round(Y)); yy, xx = np.mgrid[j - 6:j + 7, i - 6:i + 7]; dd = np.hypot(xx - X, yy - Y); q = s.dq[j - 6:j + 7, i - 6:i + 7]; codes = {f'r{k}': {int(v): int((q[dd <= k] == v).sum()) for v in np.unique(q[dd <= k]) if v} for k in (4, 6)}
    tieerr = [max(max(a['perr'][k], a['rms'][k] / np.sqrt(a['n'])) for a in ((qd, full) if s.cfht else (lin, qd))) for k in (0, 1)]
    col = s.tie(tx, ty, X, Y, 9999, 3, color=COL)
    z = s.zp(HERE + f'aux/ps_{night(n)}.csv'); mag = None
    if z: mag = z[0] - 2.5 * np.log10(F)
    o = dict(image=n, chip=chip, band=s.band, filt=s.filt, exptime=s.exp, airmass=s.air, program=s.prog, expnum=s.expnum, mjd=float(s.mid.mjd), utc_mid=s.mid.utc.isot[:23] + 'Z', ra=use['ra'], dec=use['dec'], x=X, y=Y, edge=float(min(X, Y, s.nx - 1 - X, s.ny - 1 - Y)) if not s.cfht else float(min(X - 32, 2079 - X, Y, 4611 - Y)),
        flux=F, sn=F / nf, nblank=s.nblank, fwhm=s.fwhm, beta=s.beta, star_axis=s.ax0, nshape=s.nshape, star_width_scatter=s.wsc, width=s.wid(fr) / s.w0 if fr is not None else None, axis=ax, plant_axis_frac=float((PL[good][:, 4] >= ax).mean()) if ax else None, plant_width=[float(v) for v in np.percentile(PL[good][:, 3], [2.5, 50, 97.5])],
        cen=cen, cen_bias=[float(np.median(E[:, 0])), float(np.median(E[:, 1]))], nplant=int(good.sum()), plant_flux=float(np.median(PL[good][:, 2])), dcr_shift=[a * (COL - use['bprp']) for a in col['slope']], tie_n=use['n'], tie_rms=use['rms'], tie_err=tieerr, tie_lin=[lin['ra'], lin['dec'], lin['n']], tie_quad_diff=[(qd['ra'] - lin['ra']) * c * 3600, (qd['dec'] - lin['dec']) * 3600], cfht_cubic_minus_quad=[(full['ra'] - qd['ra']) * c * 3600, (full['dec'] - qd['dec']) * 3600] if s.cfht else None, tie_cubic_diff=[(full['ra'] - use['ra']) * c * 3600, (full['dec'] - use['dec']) * 3600, full['n']], boxes=alt, resid_sigma=float((res / sg)[h4].max()), resid_min=float((res / sg)[h4].min()), dq=codes,
        color_slope=col['slope'], color_slope_err=col['slope_err'], star_bprp=use['bprp'], zp=z, mag=mag, mag_err=float(np.sqrt((1.0857 * nf / F)**2 + z[1]**2 / z[2] + .01**2)) if z else None, lim5=z[0] - 2.5 * np.log10(5 * nf) if z else None)
    st = s.box(X, Y, 40); np.save(HERE + f'out/stamp_{n}.npy', st[0].astype('f4')) if st else None
    return o
if __name__ == '__main__':
    part, nn = (int(sys.argv[2]), int(sys.argv[3])) if len(sys.argv) > 3 else (0, 1)
    if sys.argv[1] == 'images':
        for n, chip, ra, de in P0[part::nn]:
            o = image(n, chip, ra, de); json.dump(o, open(HERE + f'out/{n}.json', 'w'), indent=1); print(n, o['band'], 'sn%.1f w%.2f ax%.2f(%.2f) edge%.0f n%d rms%.3f/%.3f cen%.3f/%.3f tie%.3f/%.3f d(%.3f,%.3f) mag%s res%.1f dq%s' % (o['sn'], o['width'], o['axis'], o['plant_axis_frac'], o['edge'], o['tie_n'], *o['tie_rms'], *o['cen'], *o['tie_err'], (o['ra'] - ra) * np.cos(np.radians(de)) * 3600, (o['dec'] - de) * 3600, o['mag'] and round(o['mag'], 2), o['resid_sigma'], o['dq']), flush=True)
    else:
        L = json.load(open(HERE + 'aux/others.json'))
        for chip in sorted(L)[part::nn]:
            fn = HERE + f'out/oth_{chip}.json'
            if os.path.exists(fn) or not path(chip): continue
            try: s = Chip(path(chip), chip); out = []
            except Exception as e: print(chip, e); continue
            for v in L[chip]:
                x, y = [float(q[0]) for q in s.px(v['ra'], v['dec'])]
                if not (12 < x < s.nx - 13 and 12 < y < s.ny - 13): out.append(dict(v, off=True)); continue
                if not hasattr(s, 'T'): s.stars(HERE + v['gaia'], x, y)
                t = s.tie(x, y, x, y); c = np.cos(np.radians(v['dec'])); x -= 0; q = s.px(v['ra'] - t['d0'][0] / 3600 / c, v['dec'] - t['d0'][1] / 3600); x, y = float(q[0][0]), float(q[1][0]); nf = s.noise(s.blanks(x, y, 200)); z = s.zp(HERE + v['ps']); m = {}
                for rad in (0, 1., 2.):
                    g = np.arange(-rad, rad + .01, .15) / s.scale; f = [s.flux(x + a, y + b) for a in g for b in g if np.hypot(a, b) * s.scale <= rad + 1e-6]; f = [k for k in f if k is not None]; m[f'sn{rad:.0f}'] = max(f) / nf if f else None
                out.append(dict(v, **m, n_gaia=t['n'], zp=z, lim5=z[0] - 2.5 * np.log10(5 * nf) if z else None, exp=10**(-.4 * (v['mag'][s.band] - z[0])) / nf if z else None, dq=sorted({int(k) for k in s.dq[int(y) - 4:int(y) + 5, int(x) - 4:int(x) + 5].ravel()}), band=s.band))
            json.dump(out, open(fn, 'w')); print(chip, [(o['night'], o.get('sn1') and round(o['sn1'], 1), o.get('exp') and round(o['exp'], 1)) for o in out], flush=True)
