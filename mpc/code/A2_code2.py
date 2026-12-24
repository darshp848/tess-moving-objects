#!/usr/bin/env python3
"""A2, second (blind) code. Input: mpc/inputs/A2_exposures.csv (rounded places) and images in DL.
Empirical star shape (cubic-resampled, median-stacked Gaia stars), fit with free x, y, flux, sky;
polynomial tie to Gaia DR3 at the epoch (proper motion, parallax); errors from planted copies.
Usage: A2_code2.py [name filter]"""
import os, sys, json, csv, glob, io, time, subprocess, warnings
os.environ.setdefault('OMP_NUM_THREADS', '1')
import numpy as np
from astropy.io import fits
from astropy.wcs import WCS
from astropy.time import Time
from scipy.ndimage import map_coordinates, spline_filter, maximum_filter
from scipy.optimize import least_squares
from scipy.signal import fftconvolve
import sep
warnings.filterwarnings('ignore')
W = '/tmp/w/A2_c2/'; DL = W + 'dl/'; REPO = '/home/user/tess-moving-objects/mpc/'
DECAM = {'c4d_180902_061924': '767967-N1', 'c4d_181013_032906': '783054-N19', 'c4d_181015_015027': '783549-S30',
         'c4d_231025_031208': '1250190-S30', 'c4d_241109_023556': '1339336-N20'}
SDSS_ROWPERIOD = 53.907456 / 2048
FLOOR = dict(g=.040, r=.020, i=.020, z=.020)
as2 = 206264.806

def exposures():
    out = []
    for r in csv.DictReader(open(REPO + 'inputs/A2_exposures.csv')):
        n = r['image']; ra, de = float(r['ra_approx']), float(r['dec_approx'])
        if n.startswith('SDSS'):
            t = n.split(); run, cc, fi = t[2], t[4], t[6]
            for b in 'griz':
                out.append(dict(name=f'SDSS run {run} camcol {cc} field {fi} band {b}', kind='sdss', band=b, ra=ra, de=de,
                                f=f'frame-{b}-{int(run):06d}-{cc}-{int(fi):04d}.fits.bz2'))
        elif 'wrp' in n:
            out.append(dict(name=n, kind='ps1', band=n.split('.')[3], ra=ra, de=de, f=f'rings.v3.skycell.{n}.fits'))
        else:
            k, b = n.split(); out.append(dict(name=n, kind='decam', band=b, ra=ra, de=de, f=f'decam-{DECAM[k]}_image.fits.fz'))
    return out

def load(e):
    p = DL + e['f']
    if not os.path.exists(p): raise IOError('image could not be downloaded')
    if e['kind'] == 'decam':
        h = fits.open(p); H = h[0].header; im = h[1].data.astype(float); hw = h[1].header
        def last(q):
            z = fits.open(p.replace('_image', q)); return [x.data for x in z if x.data is not None][-1]
        if os.path.exists(p.replace('_image', '_dq')): bad = (last('_dq') != 0) | (last('_iv') <= 0)
        else: bad = ~np.isfinite(im); e['nomask'] = '; NO MASK FILE for this chip: masked pixels not checked'
        t0 = Time(H['MJD-OBS'], format='mjd', scale='utc'); tm = Time(H['MJD-OBS'] + H['EXPTIME'] / 2 / 86400, format='mjd', scale='utc')
        e['tnote'] = f"MJD-OBS (UTC, start) {t0.isot} + {H['EXPTIME']}/2 s"
        e['tfun'] = lambda y: tm
        w = WCS(hw); sat = 0.8 * hw.get('SATURATE', H.get('SATURATE', 4e4))
    elif e['kind'] == 'ps1':
        h = fits.open(p); hw = h[1].header; im = h[1].data.astype(float)
        m = fits.open(p.replace('.fits', '.mask.fits'))[1].data.astype(int)
        e['maskkeys'] = {}; bad = ~np.isfinite(im) | ((m & 0x213F) != 0)
        e['maskarr'] = m
        t0 = Time(hw['MJD-OBS'], format='mjd', scale='tai')
        tm = Time(hw['MJD-OBS'] + hw['EXPTIME'] / 2 / 86400, format='mjd', scale='tai').utc
        e['tnote'] = f"MJD-OBS (TAI, start; file name = same instant in UTC within 1 s) {hw['MJD-OBS']} + {hw['EXPTIME']}/2 s, then TAI-UTC"
        e['tfun'] = lambda y: tm
        w = WCS(naxis=2); w.wcs.ctype = ['RA---TAN', 'DEC--TAN']; w.wcs.crval = [hw['CRVAL1'], hw['CRVAL2']]
        w.wcs.crpix = [hw['CRPIX1'], hw['CRPIX2']]
        w.wcs.cd = [[hw['PC001001'] * hw['CDELT1'], 0], [0, hw['PC002002'] * hw['CDELT2']]]; sat = np.nanmax(im) * 0.5
    else:
        h = fits.open(p); im = h[0].data.astype(float); hw = h[0].header; bad = ~np.isfinite(im); mjd = float(h[3].data['MJD'][0])
        e['tfun'] = lambda y: Time(mjd + (y * SDSS_ROWPERIOD - 53.907456 / 2) / 86400, format='mjd', scale='tai').utc
        e['tnote'] = f'asTrans MJD (TAI, row 0 of this band read) {mjd:.8f} + row*0.026322 s - 53.907/2 s, then TAI-UTC'
        w = WCS(hw); sat = 1e9
    im = np.where(bad, np.nan, im)
    return im, bad, w, sat

def gaia(ra, de, rad):
    fn = W + f'gaia_{ra:.3f}_{de:.3f}_{rad:.2f}.csv'
    if not os.path.exists(fn):
        q = (f"select source_id,ra,dec,pmra,pmdec,parallax,phot_g_mean_mag,bp_rp,ruwe,ra_error,dec_error from gaiadr3.gaia_source "
             f"where 1=contains(point(ra,dec),circle({ra},{de},{rad})) and pmra is not null and phot_g_mean_mag<20.9")
        subprocess.run(['curl', '-s', '-m', '90', '-A', 'generic-client', 'https://gea.esac.esa.int/tap-server/tap/sync', '--data-urlencode',
                        'REQUEST=doQuery', '--data-urlencode', 'LANG=ADQL', '--data-urlencode', 'FORMAT=csv', '--data-urlencode', 'QUERY=' + q, '-o', fn], check=True)
    if not open(fn).readline().startswith('source_id'): os.remove(fn); raise IOError('Gaia archive gave an error, run again')
    d = np.genfromtxt(fn, delimiter=',', names=True)
    return d

_eph = None
def gaia_at(g, t):
    global _eph
    if _eph is None:
        from jplephem.spk import SPK; _eph = SPK.open('/tmp/w/eph/de440s.bsp')
    jd = t.tdb.jd; E = (_eph[0, 3].compute(jd) + _eph[3, 399].compute(jd)) / 1.495978707e8
    dt = t.jyear - 2016.0; a, d = np.radians(g['ra']), np.radians(g['dec']); px = np.nan_to_num(g['parallax'])
    dra = g['pmra'] * dt + px * (E[0] * np.sin(a) - E[1] * np.cos(a))
    dde = g['pmdec'] * dt + px * (E[0] * np.cos(a) * np.sin(d) + E[1] * np.sin(a) * np.sin(d) - E[2] * np.cos(d))
    return g['ra'] + dra / 3.6e6 / np.cos(d), g['dec'] + dde / 3.6e6

def tan(ra, de, r0, d0):
    a, d, a0, d0 = map(np.radians, (ra, de, r0, d0)); c = np.sin(d0) * np.sin(d) + np.cos(d0) * np.cos(d) * np.cos(a - a0)
    return np.cos(d) * np.sin(a - a0) / c * as2, (np.cos(d0) * np.sin(d) - np.sin(d0) * np.cos(d) * np.cos(a - a0)) / c * as2
def untan(x, y, r0, d0):
    x, y = x / as2, y / as2; d0r = np.radians(d0); r = np.hypot(x, y) or 1e-20; c = np.arctan(r)
    return r0 + np.degrees(np.arctan2(x * np.sin(c), r * np.cos(d0r) * np.cos(c) - y * np.sin(d0r) * np.sin(c))), \
        np.degrees(np.arcsin(np.cos(c) * np.sin(d0r) + y * np.sin(c) * np.cos(d0r) / r))

OS, HS = 2, 14   # PSF grid: half pixels, half size 14 px
G = np.arange(-HS * OS, HS * OS + 1) / OS
class PSF:
    def __init__(s, grid): s.g = grid / (grid.sum() / OS**2); s.c = spline_filter(s.g, 3)
    def __call__(s, dx, dy, w=1.):
        return map_coordinates(s.c, [(dy / w + HS) * OS, (dx / w + HS) * OS], order=3, prefilter=False, cval=0.) / w**2

def cut(im, x, y, h):
    ix, iy = int(round(x)), int(round(y))
    if ix < h or iy < h or ix >= im.shape[1] - h or iy >= im.shape[0] - h: return None
    yy, xx = np.mgrid[iy - h:iy + h + 1, ix - h:ix + h + 1]
    return im[iy - h:iy + h + 1, ix - h:ix + h + 1], xx, yy

def fit(im, psf, x, y, rfit, w=1., freew=False, maxmove=4., gain_var=None):
    """least squares: flux, sky linear; x, y (and width) non-linear. Unit weights."""
    h = int(np.ceil(rfit)) + 2; c = cut(im, x, y, h)
    if c is None: return None
    d, xx, yy = c; x0, y0 = x, y
    par = [x, y] + ([w] if freew else [])
    def model(p):
        ww = p[2] if freew else w
        P = psf(xx - p[0], yy - p[1], ww); k = ok
        A = np.c_[P[k], np.ones(k.sum())]; s, *_ = np.linalg.lstsq(A, d[k], rcond=None); return s, d[k] - A @ s
    for it in range(2):
        ok = np.isfinite(d) & (np.hypot(xx - par[0], yy - par[1]) <= rfit)
        if ok.sum() < 0.7 * np.pi * rfit**2: return None
        lo = [x0 - maxmove, y0 - maxmove] + ([.3] if freew else []); hi = [x0 + maxmove, y0 + maxmove] + ([3.] if freew else [])
        r = least_squares(lambda p: model(p)[1], par, bounds=(lo, hi), diff_step=1e-4 if not freew else None, x_scale=[.3, .3] + ([.2] if freew else []))
        par = list(r.x)
    s, res = model(par)
    return par[0], par[1], s[0], s[1], res.std(), (par[2] if freew else w)

def flux_at(im, psf, x, y, rfit):
    c = cut(im, x, y, int(np.ceil(rfit)) + 1)
    if c is None: return np.nan
    d, xx, yy = c; ok = np.isfinite(d) & (np.hypot(xx - x, yy - y) <= rfit)
    if ok.sum() < .9 * np.pi * rfit**2: return np.nan
    A = np.c_[psf(xx - x, yy - y)[ok], np.ones(ok.sum())]
    return np.linalg.lstsq(A, d[ok], rcond=None)[0][0]

def poly(x, y, o):
    return np.stack([x**i * y**j for i in range(o + 1) for j in range(o + 1 - i)], 1)

def measure(e):
    im, bad, w, sat = load(e); ny, nx = im.shape
    X, Y = [float(v) for v in w.all_world2pix(e['ra'], e['de'], 0)]
    if not (0 < X < nx and 0 < Y < ny): raise IOError(f'listed place off the chip ({X:.0f},{Y:.0f})')
    ps = np.sqrt(abs(np.linalg.det(w.pixel_scale_matrix if e['kind'] != 'decam' else w.wcs.cd))) * 3600
    R = {'ps1': 1300, 'decam': 2300, 'sdss': 2300}[e['kind']]
    x1, x2, y1, y2 = max(0, int(X) - R), min(nx, int(X) + R), max(0, int(Y) - R), min(ny, int(Y) + R)
    x1 = x1; sub = np.ascontiguousarray(im[y1:y2, x1:x2]); m = ~np.isfinite(sub)
    b = sep.Background(np.where(m, 0, sub), mask=m, bw=64, bh=64); sub = sub - b.back(); rms = float(b.globalrms)
    nxs, nys = sub.shape[1], sub.shape[0]; X -= x1; Y -= y1
    tmid = e['tfun'](Y + y1)
    # Gaia stars
    cra, cde = [float(v) for v in w.all_pix2world((x1 + x2) / 2, (y1 + y2) / 2, 0)]
    g = gaia(round(cra, 3), round(cde, 3), round(np.hypot(x2 - x1, y2 - y1) / 2 * ps / 3600 + .01, 2))
    gr, gd = gaia_at(g, tmid); gx, gy = w.all_world2pix(gr, gd, 0); gx -= x1; gy -= y1
    ins = (gx > 20) & (gx < nxs - 20) & (gy > 20) & (gy < nys - 20); allx, ally, allG = gx[ins], gy[ins], g['phot_g_mean_mag'][ins]
    q = ins & (np.nan_to_num(g['ruwe'], nan=9) < 1.4) & (g['phot_g_mean_mag'] < 20.3) & (g['phot_g_mean_mag'] > 15)
    S = []
    segdet = sep.extract(np.where(m, 0, sub), 3., err=rms, mask=m, minarea=5)
    for i in np.where(q)[0]:
        x, y, mg = gx[i], gy[i], g['phot_g_mean_mag'][i]; c = cut(sub, x, y, 15)
        if c is None: continue
        d, xx, yy = c; core = np.hypot(xx - x, yy - y) < 7
        if not np.isfinite(d[core]).all() or np.isfinite(d).mean() < .98 or np.nanmax(d) + b.globalback > sat: continue
        dd = np.hypot(segdet['x'] - x, segdet['y'] - y); near = (dd > 4) & (dd < 14)
        if (segdet['flux'][near] > 0.02 * max(np.nansum(d[core]), 1)).any(): continue
        # moment start
        k = np.unravel_index(np.nanargmax(np.where(core, d, -1e9)), d.shape); px, py = xx[k], yy[k]
        for _ in range(8):
            wg = np.exp(-((xx - px)**2 + (yy - py)**2) / 2 / 2.5**2) * np.nan_to_num(d); s = wg.sum()
            if s <= 0: break
            px, py = px + 2 * ((wg * xx).sum() / s - px), py + 2 * ((wg * yy).sum() / s - py)
            if np.hypot(px - x, py - y) > 6: s = 0; break
        if s <= 0: continue
        fl = np.nansum(d[np.hypot(xx - px, yy - py) < 7]); sn = fl / (rms * 12.4)
        if sn > 12: S.append([i, px, py, fl, sn])
    S = np.array(S)
    if len(S) < 10: raise IOError(f'only {len(S)} usable Gaia stars')
    off = np.median(S[:, 1:3] - np.c_[gx, gy][S[:, 0].astype(int)], 0)
    # empirical star shape
    H = np.arange(-HS, HS + 1); psf = None
    use = S[np.argsort(-S[:, 4])]; use = use[use[:, 4] > max(30, np.percentile(use[:, 4], 40))][:80]
    if len(use) < 8: use = S[np.argsort(-S[:, 4])][:12]
    pos = use[:, 1:3].copy(); keep = np.ones(len(use), bool)
    for it in range(5):
        st = []
        for (x, y), kk in zip(pos, keep):
            if not kk: st.append(np.full((len(G),) * 2, np.nan)); continue
            c = cut(sub, x, y, HS + 3)
            if c is None: st.append(np.full((len(G),) * 2, np.nan)); continue
            d, xx, yy = c; d = np.nan_to_num(d); r = np.hypot(xx - x, yy - y); d = d - np.median(d[(r > 11)])
            f = d[r < 8].sum(); YY, XX = np.meshgrid(G + y - yy[0, 0], G + x - xx[0, 0], indexing='ij')
            st.append(map_coordinates(d / f, [YY, XX], order=3))
        P = np.nanmedian(st, 0); rr = np.hypot(*np.meshgrid(G, G)); P = np.where(rr > 13, 0, P); psf = PSF(P)
        pk = P.max(); fw = 2 * np.sqrt((P > pk / 2).sum() / OS**2 / np.pi); rfit = 1.3 * fw
        rs = []
        for j, (x, y) in enumerate(pos):
            r = fit(sub, psf, x, y, rfit)
            if r is None: rs.append(np.nan); continue
            pos[j] = r[:2]; rs.append(r[4] / r[2])
        rs = np.array(rs); ex = np.sqrt(np.maximum(rs**2 - (rms / use[:, 3])**2, 0)); keep = np.isfinite(rs) & (ex < 3 * np.nanmedian(ex) + 1e-9)
    fwhm = fw
    # star positions, widths
    T = []
    for i, x, y, fl, sn in S:
        r = fit(sub, psf, x, y, rfit); 
        if r is None: continue
        rw = fit(sub, psf, r[0], r[1], rfit, freew=True) if sn > 30 else None
        T.append([i, r[0], r[1], r[2], r[4], rw[5] if rw else np.nan])
    T = np.array(T); ii = T[:, 0].astype(int); wstar = np.nanmedian(T[:, 5]); wsc = 1.48 * np.nanmedian(abs(T[:, 5] - wstar))
    # planted copies helper
    rng = np.random.default_rng(20261224)
    kern = psf(*np.meshgrid(H.astype(float), H.astype(float))); kern -= kern.mean()
    sm = fftconvolve(np.nan_to_num(sub), kern[::-1, ::-1], mode='same'); smr = 1.48 * np.median(abs(sm[~m]))
    # source search near the listed place
    X, Y = X + off[0], Y + off[1]; rad = 1.5 / ps
    pkm = (sm == maximum_filter(sm, 3)) & (sm > 3 * smr); py, px = np.where(pkm); dis = np.hypot(px - X, py - Y); o = np.argsort(dis)
    near = [(px[k], py[k], dis[k] * ps, sm[py[k], px[k]] / smr) for k in o[:8] if dis[k] <= rad + 1]
    e['peaks'] = [(round(float(a[2]), 2), round(float(a[3]), 1)) for a in near]
    if not near: raise IOError(f'no peak over 3 sigma within 1.5 arcsec of the listed place (matched filter there: {sm[int(Y),int(X)]/smr:.1f} sigma)')
    near = [a for a in near if a[2] <= 1.6 and a[3] > 4] or near
    r = fit(sub, psf, near[0][0], near[0][1], rfit)
    if r is None: raise IOError('masked pixels at the source')
    ox, oy, of, osky, ores, _ = r; rw = fit(sub, psf, ox, oy, rfit, freew=True)
    blk = []; bx = []
    tries = 0; Rn = 250
    while len(blk) < 300 and tries < 6000:
        tries += 1; x, y = ox + rng.uniform(-Rn, Rn), oy + rng.uniform(-Rn, Rn); ix, iy = int(round(x)), int(round(y))
        if not (20 < ix < nxs - 20 and 20 < iy < nys - 20) or np.hypot(x - ox, y - oy) < 4 * fwhm: continue
        if m[iy - 6:iy + 7, ix - 6:ix + 7].any() or np.max(abs(sm[iy - 3:iy + 4, ix - 3:ix + 4])) > 4 * smr: continue
        if (np.hypot(segdet['x'] - x, segdet['y'] - y) < 2.5 * fwhm).any(): continue
        blk.append(flux_at(sub, psf, x, y, rfit)); bx.append((x, y))
    blk = np.array(blk); sb = 1.48 * np.nanmedian(abs(blk - np.nanmedian(blk))); sb = max(sb, np.nanstd(blk)); sn = of / sb
    # plant copies
    h = 12; pl = []
    for x, y in bx[:250]:
        ix, iy = int(round(x)), int(round(y)); s = sub[iy - 20:iy + 21, ix - 20:ix + 21].copy()
        if s.shape != (41, 41): continue
        lx, ly = x - ix + 20, y - iy + 20; yy, xx = np.mgrid[0:41, 0:41]; s += of * psf(xx - lx, yy - ly)
        u = fit(s, psf, lx + rng.uniform(-.7, .7), ly + rng.uniform(-.7, .7), rfit)
        if u is None: continue
        v = fit(s, psf, u[0], u[1], rfit, freew=True); pl.append([u[0] - lx, u[1] - ly, u[2] / of, v[5] / wstar])
    pl = np.array(pl); good = np.hypot(pl[:, 0], pl[:, 1]) < 3 * fwhm / 2
    sx, sy = [max(1.48 * np.median(abs(pl[:, k] - np.median(pl[:, k]))), np.std(pl[good][:, k])) for k in (0, 1)]
    # tie: sky tangent plane = poly(pixel)
    xi, eta = tan(gr[ii], gd[ii], e['ra'], e['de']); sc = 1000.; ux, uy = (T[:, 1] - ox) / sc, (T[:, 2] - oy) / sc
    cen = np.sqrt((sx * ps * of / T[:, 3])**2 + .012**2 + (np.nan_to_num(g['ra_error'][ii]) / 1000)**2 + (np.nan_to_num(g['pmra'][ii]) * 0)**2)
    best = None; ok = np.ones(len(T), bool)
    dist = np.hypot(T[:, 1] - ox, T[:, 2] - oy)
    def solve(o, ok):
        A = poly(ux, uy, o); wt = 1 / cen[ok]; Aw = A[ok] * wt[:, None]; C = np.linalg.pinv(Aw.T @ Aw); hat = np.einsum('ij,jk,ik->i', Aw, C, Aw)
        c1, c2 = C @ Aw.T @ (xi[ok] * wt), C @ Aw.T @ (eta[ok] * wt)
        return A, C, hat, c1, c2, xi - A @ c1, eta - A @ c2, wt
    for it in range(8):   # clip with the quadratic
        A, C, hat, c1, c2, d1, d2, wt = solve(2 if ok.sum() > 14 else 1, ok); z = np.hypot(d1, d2) / cen; s0 = np.median(z[ok]) / 1.177
        new = z < 4 * max(s0, .8)
        if (new == ok).all(): break
        ok = new
    loo = {}
    for o in (1, 2, 3, 4):
        if ok.sum() < 2.0 * (o + 1) * (o + 2) / 2 + 3: break
        A, C, hat, c1, c2, d1, d2, wt = solve(o, ok); f = 1 / np.maximum(1 - hat, .05)
        loo[o] = float(np.sqrt((((d1[ok] * f)**2 + (d2[ok] * f)**2) * wt**2).sum() / 2 / (wt**2).sum()))
    o = min(loo, key=lambda k: loo[k] * (1 + .01 * k)); A, C, hat, c1, c2, d1, d2, wt = solve(o, ok); nd = ok.sum() - A.shape[1]
    P0 = poly(np.zeros(1), np.zeros(1), o)[0]; base = P0 @ C @ P0
    tie = [float(np.sqrt(base * max(1, (d[ok]**2 * wt**2).sum() / nd))) for d in (d1, d2)]
    rmsr, rmsd = d1[ok].std(), d2[ok].std()
    J = np.array([[c[k] / sc for k in (np.array([(i, j) for i in range(o + 1) for j in range(o + 1 - i)]).tolist().index([1, 0]),
                                       np.array([(i, j) for i in range(o + 1) for j in range(o + 1 - i)]).tolist().index([0, 1]))] for c in (c1, c2)])
    cr, cd = [float(np.hypot(J[k, 0] * sx, J[k, 1] * sy)) for k in (0, 1)]
    ra, de = untan(P0 @ c1, P0 @ c2, e['ra'], e['de'])
    # residual spikes, neighbours, edge
    c, xx, yy = cut(sub, ox, oy, 24); mod = of * psf(xx - ox, yy - oy) + osky; res = c - mod; rr = np.hypot(xx - ox, yy - oy)
    spike = float(np.nanmax(res[rr < fwhm]) / rms); nb = 0.
    ys, xs = np.where((np.hypot(px - ox, py - oy) > .7 * fwhm)[None] & (np.hypot(px - ox, py - oy) < 1.5 * fwhm)[None])
    nb = max([float(sm[py[k], px[k]]) for k in xs], default=0.) / max(float(sm[int(round(oy)), int(round(ox))]), 1e-9)
    yb, xb = np.where(m[max(0, int(oy) - 60):int(oy) + 61, max(0, int(ox) - 60):int(ox) + 61]); 
    dbad = float(np.min(np.hypot(yb + max(0, int(oy) - 60) - oy, xb + max(0, int(ox) - 60) - ox))) if len(yb) else 99.
    dedge = float(min(ox + x1, oy + y1, nx - 1 - ox - x1, ny - 1 - oy - y1))
    np.savez(W + 'st_' + e['name'].replace(' ', '_') + '.npz', c=c, res=res, rms=rms)
    # brightness vs PS1 DR2 same band
    mag, magerr, nm = None, None, 0
    try:
        P = ps1cat(e['ra'], e['de']); pr, pd, pm, gr_ = P[e['band']]
        lx, ly = tan(gr[ii], gd[ii], e['ra'], e['de']); qx, qy = tan(pr, pd, e['ra'], e['de']); zz = []
        for k in range(len(T)):
            if not ok[k] or dist[k] * ps > 420: continue
            dd = np.hypot(qx - lx[k], qy - ly[k]); j = np.argmin(dd)
            if dd[j] < 1 and .4 < gr_[j] < 1.2 and pm[j] < 20.5: zz.append(pm[j] + 2.5 * np.log10(T[k, 3]))
        if len(zz) >= 8:
            zp = np.median(zz); mag = round(float(zp - 2.5 * np.log10(of)), 2); nm = len(zz); magerr = round(float(np.hypot(1.0857 / sn, 1.48 * np.median(abs(np.array(zz) - zp)) / np.sqrt(nm))), 2)
    except Exception as ex: e['magfail'] = str(ex)[:80]
    lo, hi = np.percentile(pl[:, 3], [2.5, 97.5]); wr = rw[5] / wstar
    note = f"{e['tnote']}{e.get('nomask', '')}; order {o}; FWHM {fwhm*ps:.2f} arcsec; planted width range {lo:.2f}-{hi:.2f}; nearest masked/empty pixel {dbad:.1f} px; edge {dedge:.0f} px; spike {spike:.1f} sigma; neighbour {nb:.2f}; S/N by planted copies {1/max(pl[good][:,2].std(),1e-9):.1f}; peaks (arcsec, sigma) {e['peaks']}"
    return dict(image=e['name'], utc_mid=tmid.isot, ra_deg=round(float(ra), 7), dec_deg=round(float(de), 7), centroid_ra=round(cr, 4), centroid_dec=round(cd, 4),
                tie_ra=round(tie[0], 4), tie_dec=round(tie[1], 4), floor=FLOOR[e['band']], sigma_ra=round(float(np.sqrt(cr**2 + tie[0]**2 + FLOOR[e['band']]**2)), 4),
                sigma_dec=round(float(np.sqrt(cd**2 + tie[1]**2 + FLOOR[e['band']]**2)), 4), sn=round(float(sn), 1), width_ratio=round(float(wr), 2), n_gaia=int(ok.sum()),
                gaia_rms_ra=round(float(rmsr), 4), gaia_rms_dec=round(float(rmsd), 4), loo={k: round(v, 4) for k, v in loo.items()}, mag=mag, mag_err=magerr, n_mag=nm, band=e['band'],
                x=round(ox + x1, 2), y=round(oy + y1, 2), dist_listed_arcsec=round(float(np.hypot(*tan(ra, de, e['ra'], e['de']))), 2), note=note)

def ps1cat(ra, de):
    fn = W + f'ps1_{ra:.3f}_{de:.3f}.csv'
    if not os.path.exists(fn):
        cols = ','.join(['raMean', 'decMean', 'nDetections'] + [b + 'MeanPSFMag' for b in 'griz'])
        subprocess.run(['curl', '-s', '-m', '100', '-A', 'generic-client', '-G', 'https://catalogs.mast.stsci.edu/api/v0.1/panstarrs/dr2/mean.csv', '-d',
                        f'ra={ra}&dec={de}&radius=0.12&nDetections.gt=10&gMeanPSFMag.lt=21.5&gMeanPSFMag.gt=14&pagesize=20000&columns=[{cols}]', '-o', fn, '-g'], check=True)
    d = np.genfromtxt(fn, delimiter=',', names=True); gr = d['gMeanPSFMag'] - d['rMeanPSFMag']; out = {}
    for b in 'griz':
        k = (d[b + 'MeanPSFMag'] > 14) & (d['rMeanPSFMag'] > 14); out[b] = (d['raMean'][k], d['decMean'][k], d[b + 'MeanPSFMag'][k], gr[k])
    return out

if __name__ == '__main__':
    flt = sys.argv[1] if len(sys.argv) > 1 else ''
    cache = W + 'results.json'; R = json.load(open(cache)) if os.path.exists(cache) else {}
    for e in exposures():
        if flt not in e['name']: continue
        t = time.time()
        try: r = measure(e); R[e['name']] = r; print(json.dumps({k: v for k, v in r.items()}), f'{time.time()-t:.0f}s', flush=True)
        except IOError as ex: R[e['name']] = dict(image=e['name'], reason=str(ex)); print(e['name'], 'NOT MEASURED', ex, flush=True)
        json.dump(R, open(cache, 'w'), indent=1)
    order = [e['name'] for e in exposures()]
    json.dump(dict(object='A2', code='A2_code2.py (blind)', positions=[R[n] for n in order if n in R and 'ra_deg' in R[n]],
                   not_measured=[R[n] if n in R else dict(image=n, reason='not tried') for n in order if n not in R or 'reason' in R[n]]),
              open(REPO + 'work/A2_code2.json', 'w'), indent=1)
