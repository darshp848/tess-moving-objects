"""One warp cutout -> map of the best point-source flux at every pixel (matched filter), fixed stars taken out with the stack, its noise, and the flux that A14 should have."""
import os, sys, json, numpy as np, warnings; warnings.filterwarnings('ignore'); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sep; from astropy.io import fits; from astropy.wcs import WCS; from scipy.signal import fftconvolve; from scipy.optimize import least_squares; from scipy.ndimage import shift as SH, convolve, binary_dilation, gaussian_filter, maximum_filter, spline_filter, map_coordinates
HR = 10.00; SLOPE = 0.08; COL = dict(g=+.55, r=0., i=-.23, z=-.35, y=-.43)       # RULES.md
def mag(band, r, delta, alpha): return HR + 5 * np.log10(r * delta) + SLOPE * alpha + COL[band]
def load(f):
    z = np.load(f)
    if 'empty' in z: return None
    h = json.loads(str(z['hd'])); d = z['d'].astype(float)
    if 'BSOFTEN' in h: d = h['BOFFSET'] + h['BSOFTEN'] * 2 * np.sinh(d * np.log(10) / 2.5)
    return d, WCS(fits.Header.fromstring(str(z['wcs']))), h
def flat(d):
    bad = ~np.isfinite(d); dd = np.where(bad, 0, d).astype(np.float32).copy(order='C'); lim = np.nanpercentile(d, 99); m = bad | (np.where(bad, 0, d) > lim)
    b = sep.Background(dd, mask=m, bw=80, bh=80); s = np.where(bad, 0, dd - b.back()).astype(float); return s, bad, float(b.globalrms)
def spikes(s, bad, rms):
    """cosmic rays and hot pixels: over 5 rms, and the mean of the good pixels beside it is under 0.35 of it (a star of 0.8 arcsec has 0.76). Grown by one pixel. No source of S/N under about 12 reaches 5 rms in one pixel."""
    k = np.array([[0, 1, 0], [1, 0, 1], [0, 1, 0]], float); g = (~bad).astype(float); n = convolve(g, k, mode='constant'); m = convolve(s * g, k, mode='constant') / np.maximum(n, 1); c = ~bad & (s > 5 * rms) & ((m < .35 * s) | (n == 0)); return binary_dilation(c, np.ones((3, 3)))
yy, xx = np.mgrid[-15:16, -15:16].astype(float)
def moffat(p, x=xx, y=yy):
    a, b, q, be = p; u = 1 + a * x * x + b * y * y + 2 * q * x * y; m = np.where(u > 0, np.abs(u), 1e9)**(-be); return m
def stars(s, bad, rms, n=60):
    ob = sep.extract(s.astype(np.float32).copy(order='C'), 6, err=rms, mask=bad, minarea=5); ok = (ob['flag'] < 8) & (ob['peak'] > 15 * rms) & (ob['a'] / ob['b'] < 1.5); ob = ob[ok]
    if len(ob) == 0: return ob
    top = np.nanpercentile(s, 100); ob = ob[(ob['peak'] < .6 * top)]; ob = ob[np.argsort(-ob['peak'])]; r2 = np.sqrt(ob['a'] * ob['b']); m = np.median(r2[:n]); return ob[(r2 < 1.35 * m) & (r2 > .7 * m)][:n]
def psf(s, bad, ob):
    """median star shape. Single masked pixels near a star are filled from their neighbours before the shift and left out of the median; none may lie within 2 pixels of the centre"""
    L = []
    for o in ob:
        a, c = int(round(o['x'])), int(round(o['y']))
        if not (17 < a < s.shape[1] - 18 and 17 < c < s.shape[0] - 18): continue
        q, m = s[c-17:c+18, a-17:a+18].copy(), bad[c-17:c+18, a-17:a+18]
        if m[14:21, 14:21].any() or m[8:27, 8:27].mean() > .15 or m.mean() > .4: continue
        if m.any(): g = gaussian_filter((~m).astype(float), 1.5); q[m] = (gaussian_filter(np.where(m, 0, q), 1.5) / np.maximum(g, .02))[m]
        d = (c - o['y'], a - o['x']); t = SH(q, d, order=3)[2:-2, 2:-2]; w = t[9:22, 9:22].sum()
        if w > 0: L.append(np.where(m[2:-2, 2:-2], np.nan, t / w))
    if len(L) < 4: return None
    E = np.nan_to_num(np.nanmedian(L, 0)); g = lambda p: ((p[4] * moffat(p[:4]) + p[5] - E) * (np.hypot(xx, yy) < 12)).ravel(); z = least_squares(g, [.12, .12, 0, 2.5, E[15, 15], 0], bounds=([.005, .005, -1, 1.5, 0, -1], [2, 2, 1, 8, 9, 1])).x
    P = moffat(z[:4]); nrm = P.sum(); E = (E - z[5]) / (z[4] * nrm); E[np.hypot(xx, yy) > 11] = 0; b = 1 / np.sqrt((z[0] + z[1]) / 2); return P / nrm, E, 2 * b * np.sqrt(2**(1 / z[3]) - 1) * .25, len(L)
def mf(s, bad, P):
    g = (~bad).astype(float); k = P[::-1, ::-1]; d = fftconvolve(g, k * k, 'same'); F = fftconvolve(s, k, 'same') / np.maximum(d, 1e-9); F[(d < .7 * (P * P).sum()) | bad] = np.nan; return F
class Image:
    """fields: F (flux, stars out), sd (noise map), wcs, scale (counts of a star of magnitude 25 in this warp), fwhm"""
    def __init__(o, fw, fs):
        o.err = None; a, b = load(fw), load(fs)
        if a is None or b is None: o.err = 'edge of the cell'; return
        d, o.wcs, o.h = a; e, w2, h2 = b
        x0, y0 = o.wcs.all_pix2world(0, 0, 0); X, Y = w2.all_world2pix(x0, y0, 0); i0, j0 = int(round(float(X))), int(round(float(Y))); o.grid = [float(X) - i0, float(Y) - j0]      # same pixel grid, other corner
        E = np.full(d.shape, np.nan); a0, b0 = max(0, -i0), max(0, -j0); a1, b1 = min(d.shape[1], e.shape[1] - i0), min(d.shape[0], e.shape[0] - j0); E[b0:b1, a0:a1] = e[b0+j0:b1+j0, a0+i0:a1+i0]; e = E
        o.raw = d; o.exp = float(o.h['EXPTIME']); o.exps = float(h2['EXPTIME']); se, be, re_ = flat(e); st = stars(se, be, re_)
        if len(st) < 5: o.err = 'fewer than 5 stars'; return
        q = psf(se, be, st)
        if q is None: o.err = 'no stack star shape'; return
        o.se, o.be, o.st, o.Fss = se, be, st, mf(se, be, q[0]); s, bad, rms = flat(d); bad = bad | spikes(s, bad, rms); s[bad] = 0; q = psf(s, bad, st)          # the stars of the stack, at their places in the warp
        if q is None: o.err = 'fewer than 4 unmasked stars'; return
        o.P, o.E, o.fwhm, o.npsf = q; o.Fs = mf(se, be, o.P); Fw = mf(s, bad, o.P); iy, ix = np.round(st['y']).astype(int), np.round(st['x']).astype(int); a_, b_, c_ = Fw[iy, ix], o.Fs[iy, ix], o.Fss[iy, ix]; k = np.isfinite(a_ + b_ + c_) & (a_ > 0)
        if k.sum() < 5: o.err = 'fewer than 5 common stars'; return
        o.k = float(np.median(a_[k] / b_[k])); o.ratio = float(np.median(a_[k] / c_[k])); o.scale = o.exps * o.ratio; o.nstar = int(k.sum()); o.trans = o.ratio * o.exps / o.exp
        z = np.where(bad, 0, s).astype(np.float32).copy(order='C'); X, Y, fl = sep.winpos(z, st['x'][k], st['y'][k], np.full(k.sum(), o.fwhm / .25 / 2.355), mask=bad); o.shift = [float(np.median(X - st['x'][k]) * .25), float(np.median(Y - st['y'][k]) * .25)]
        o.finish(d)
    def finish(o, d):
        s, bad, rms = flat(d); bad = bad | spikes(s, bad, rms); s[bad] = 0; F = mf(s, bad, o.P) - o.k * o.Fs; n = 6; H, W = F.shape; g = np.zeros((n, n)); allsd = 1.4826 * np.nanmedian(abs(F - np.nanmedian(F))); med = np.zeros((n, n))
        if not hasattr(o, 'mask'):
            big = o.k * np.nan_to_num(o.Fs) > 4 * allsd; o.mask = big | ~np.isfinite(o.Fs)
        F = np.where(o.mask, np.nan, F)
        for i in range(n):
            for j in range(n):
                v = F[i*H//n:(i+1)*H//n, j*W//n:(j+1)*W//n]; v = v[np.isfinite(v)]
                if len(v) < 1500: g[i, j] = np.nan; continue
                med[i, j] = np.median(v); g[i, j] = 1.4826 * np.median(abs(v - med[i, j]))
        g = np.where(np.isfinite(g), g, np.nanmedian(g)); c = lambda m: map_coordinates(m, np.mgrid[:H, :W] * n / np.array([H, W])[:, None, None] - .5 + .5 / H, order=1, mode='nearest'); o.sd = c(g); o.F = F - c(med); o.nan = ~np.isfinite(o.F); o.coef = spline_filter(np.where(o.nan, 0, o.F), order=3).astype(np.float32); return o
    def at(o, x, y):
        """flux, noise at pixel places; nan where the nearest pixel is masked or outside"""
        i, j = np.round(y).astype(int), np.round(x).astype(int); H, W = o.F.shape; ok = (i >= 0) & (j >= 0) & (i < H) & (j < W); ok &= ~o.nan[i.clip(0, H-1), j.clip(0, W-1)]; v = map_coordinates(o.coef, [y, x], order=3, prefilter=False, mode='nearest'); v = np.where(ok, v, np.nan); return v, o.sd[i.clip(0, H-1), j.clip(0, W-1)]
