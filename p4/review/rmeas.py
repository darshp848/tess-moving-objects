"""Reviewer's own measurement: sep detection, windowed centroids, local polynomial tie to Gaia DR3 at the image date.
Usage: python rmeas.py SCRATCH REPO OUT.json"""
import sys, json, glob, numpy as np, sep, warnings
from astropy.io import fits
from astropy.wcs import WCS
from astropy.time import Time
warnings.simplefilter('ignore')
S, REPO, OUT = sys.argv[1:4]
def gaia(ra, de, yr):
    best = None
    for f in glob.glob(S + '/gaia/*.npy'):
        a, d = map(float, f.split('/')[-1].split('_')[:2]); r = np.hypot((a - ra) * np.cos(np.radians(de)), d - de)
        if best is None or r < best[0]: best = (r, f)
    g = np.load(best[1]); dt = yr - 2016.0
    return g[:, 0] + g[:, 2] * dt / 3.6e6 / np.cos(np.radians(g[:, 1])), g[:, 1] + g[:, 3] * dt / 3.6e6, g[:, 4], best[0]
def tp(ra, de, r0, d0):
    a, d, a0, dd = map(np.radians, (ra, de, r0, d0)); c = np.sin(dd) * np.sin(d) + np.cos(dd) * np.cos(d) * np.cos(a - a0)
    return np.degrees(np.cos(d) * np.sin(a - a0) / c) * 3600, np.degrees((np.cos(dd) * np.sin(d) - np.sin(dd) * np.cos(d) * np.cos(a - a0)) / c) * 3600
def itp(xi, eta, r0, d0):
    x, y, a0, dd = np.radians(xi / 3600), np.radians(eta / 3600), np.radians(r0), np.radians(d0)
    return r0 + np.degrees(np.arctan2(x, np.cos(dd) - y * np.sin(dd))), np.degrees(np.arctan2(np.sin(dd) + y * np.cos(dd), np.hypot(x, np.cos(dd) - y * np.sin(dd))))
def poly(x, y, o): return np.stack([x ** i * y ** (k - i) for k in range(o + 1) for i in range(k + 1)], 1)
def measure(name, ra0, de0, order, rad_px, search=2.5):
    if name.startswith('decam'):
        h = fits.open(f'{S}/img/{name}.image.fits'); im = h[1].data.astype(float); w = WCS(h[1].header); p = h[0].header
        dq = fits.open(f'{S}/img/{name}.dq.fits')[1].data; mjd = p['MJD-OBS'] + p['EXPTIME'] / 2 / 86400; exp = p['EXPTIME']; band = p['FILTER'][0]; tnote = 'MJD-OBS(UTC)+exp/2'
    elif name.startswith('cfht'):
        h = fits.open(f'{S}/old/{name}.fits'); im = h[0].data.astype(float); w = WCS(h[0].header); p = h[0].header; dq = None
        mjd = p['MJD-OBS'] + p['EXPTIME'] / 2 / 86400; exp = p['EXPTIME']; band = p['FILTER']; tnote = 'MJD-OBS(UTC)+exp/2'
    else:
        h = fits.open(f'{S}/old/{name}.fits'); im = h[0].data.astype(float); w = WCS(h[0].header); p = h[0].header; dq = None; exp = float(p['EXPTIME']); band = p['FILTER']; mjd = None
    yr0 = Time(mjd if mjd else p['TAI'] / 86400, format='mjd').jyear
    x0, y0 = w.all_world2pix(ra0, de0, 0)
    im = np.ascontiguousarray(im); bad = ~np.isfinite(im); im[bad] = 0
    mask = bad | (dq > 0 if dq is not None else False)
    bk = sep.Background(im, mask=mask, bw=64, bh=64); d = im - bk.back(); rms = bk.rms()
    ob = sep.extract(d, 4, err=rms, mask=mask, minarea=5, deblend_cont=0.005)
    # star width from bright unblended sources
    hl, _ = sep.flux_radius(d, ob['x'], ob['y'], 6 * ob['a'], 0.5, normflux=ob['flux'], subpix=5)
    sn = ob['flux'] / np.maximum(1e-9, np.sqrt(ob['npix']) * np.median(rms))
    stars = (sn > 50) & (ob['flag'] == 0) & (hl > 1.1) & (ob['npix'] > 25); fw = 2 * np.median(hl[stars]); sig = fw / 2.355
    xw, yw, fl = sep.winpos(d, ob['x'], ob['y'], sig)
    gr, gd, gm, gdist = gaia(ra0, de0, yr0); gx, gy = w.all_world2pix(gr, gd, 0)
    near = (np.hypot(xw - x0, yw - y0) < rad_px) & (ob['flag'] == 0) & (sn > 15) & (ob['peak'] < 0.5 * np.nanmax(ob['peak'][stars])) & (ob['a'] / ob['b'] < 1.4) & (hl < 0.75 * fw)
    I = np.where(near)[0]; off = []
    for it in range(3):                                       # match, allowing a header offset
        dx = xw[I, None] - gx[None]; dy = yw[I, None] - gy[None]
        if it == 0: k = np.hypot(dx, dy) < 12; ox, oy = np.median(dx[k]), np.median(dy[k]); continue
        r = np.hypot(dx - ox, dy - oy); j = r.argmin(1); k = r[np.arange(len(I)), j] < (4 if it == 1 else 2.5); ox, oy = np.median(dx[np.arange(len(I)), j][k]), np.median(dy[np.arange(len(I)), j][k])
    I = I[k]; J = j[k]; xi, eta = tp(gr[J], gd[J], ra0, de0); A = poly((xw[I] - x0) / 1000, (yw[I] - y0) / 1000, order); keep = np.ones(len(I), bool)
    for it in range(4):
        cx = np.linalg.lstsq(A[keep], xi[keep], rcond=None)[0]; cy = np.linalg.lstsq(A[keep], eta[keep], rcond=None)[0]
        rx, ry = xi - A @ cx, eta - A @ cy; s = 1.4826 * np.median(np.abs(np.r_[rx[keep], ry[keep]])); keep = np.hypot(rx, ry) < 3.5 * s
    n = int(keep.sum()); scat = [float(np.std(rx[keep])), float(np.std(ry[keep]))]
    cov = np.linalg.inv(A[keep].T @ A[keep]); tie = [float(sc * np.sqrt(cov[0, 0])) for sc in scat]
    scale = float(np.sqrt(abs(cx[1] * cy[2] - cx[2] * cy[1])) / 1000)
    # the source: own detection in a small box at lower threshold
    b = 60; xi0, yi0 = int(round(float(x0))), int(round(float(y0))); sub = np.ascontiguousarray(d[yi0 - b:yi0 + b, xi0 - b:xi0 + b]); sr = np.ascontiguousarray(rms[yi0 - b:yi0 + b, xi0 - b:xi0 + b]); sm = np.ascontiguousarray(mask[yi0 - b:yi0 + b, xi0 - b:xi0 + b])
    o2 = sep.extract(sub, 1.5, err=sr, minarea=4, mask=sm)
    res = []
    for q in o2:
        xx, yy, f = sep.winpos(sub, [q['x']], [q['y']], sig); xx, yy = xx[0] + xi0 - b, yy[0] + yi0 - b
        fl, fe, _ = sep.sum_circle(sub, [xx - xi0 + b], [yy - yi0 + b], 0.68 * fw, err=sr)   # near-optimal aperture
        snr = float(fl[0] / fe[0]); 
        if snr < 3: continue
        h2, _ = sep.flux_radius(sub, [q['x']], [q['y']], [3 * fw], 0.5, subpix=5)
        Ap = poly(np.array([(xx - x0) / 1000]), np.array([(yy - y0) / 1000]), order); e, nn = float((Ap @ cx)[0]), float((Ap @ cy)[0]); ra, de = itp(e, nn, ra0, de0)
        ce = fw * scale / 2.355 / snr * 1.3                     # centroid error per axis for a windowed centroid on a faint source
        nb = int(mask[int(yy) - 4:int(yy) + 5, int(xx) - 4:int(xx) + 5].sum())
        res.append(dict(ra=float(ra), dec=float(de), dE=round(e, 3), dN=round(nn, 3), dist=round(float(np.hypot(e, nn)), 3), sn=round(snr, 1), x=round(float(xx), 2), y=round(float(yy), 2), err=[round(float(np.hypot(ce, tie[0])), 3), round(float(np.hypot(ce, tie[1])), 3)], width_rel=round(float(2 * h2[0] / fw), 2), axis=round(float(q['a'] / q['b']), 2), flux=float(fl[0]), bad_px_9x9=nb, peak_over_flux=round(float(q['peak'] / max(fl[0], 1e-9)), 3)))
    res.sort(key=lambda r: r['dist'])
    # star peak/flux for a sharpness comparison (cosmic rays are sharper than stars)
    fs, _, _ = sep.sum_circle(d, xw[I[keep]], yw[I[keep]], 0.68 * fw); pk = float(np.median(ob['peak'][I[keep]] / fs))
    zp = float(np.median(gm[J[keep]] + 2.5 * np.log10(fs)))
    for r in res: r['mag_G_scale'] = round(zp - 2.5 * np.log10(r['flux']), 2); del r['flux']
    out = dict(name=name, band=band, exp=exp, mjd_mid_utc=mjd, n_gaia=n, order=order, tie_scatter=[round(v, 3) for v in scat], tie_err_at_place=[round(v, 4) for v in tie], scale=round(scale, 4), fwhm_arcsec=round(float(fw * scale), 2), star_peak_over_flux=round(pk, 3), header_offset_px=[round(float(ox), 2), round(float(oy), 2)], x0=float(x0), y0=float(y0), edge=float(min(x0, y0, im.shape[1] - x0, im.shape[0] - y0)), sources_within_10arcsec=[r for r in res if r['dist'] < 10][:6])
    if mjd is None:
        out['tai_header'] = p['TAI']; out['row0'] = float(y0)
    return out
jobs = []
A = json.load(open(REPO + '/p4/accepted.json')); F = {}
for f in ('first.json', 'first2.json', 'first3.json'): F.update(json.load(open(f'{REPO}/p4/{f}')))
for a in A: jobs.append((a['image'], F[a['image']]['ra'], F[a['image']]['dec'], 3 if 'cfht' in a['image'] else 2, 1500))
names = [j[0] for j in jobs]
if "cfht-602495" not in names: jobs.append(("cfht-602495", 329.366350, -7.578179, 3, 1500))
for n, r, d in (('sdss-2576-5-52-r', 329.227610, -7.619789), ('sdss-2576-5-52-i', 329.227595, -7.619793), ('sdss-2576-5-52-g', 329.227552, -7.619806), ('sdss-1659-2-158-r', 328.685863, -8.543134), ('sdss-1659-2-158-i', 328.685846, -8.543138), ('sdss-1659-2-158-g', 328.685798, -8.543151)): jobs.append((n, r, d, 1, 900))
R = []
for j in jobs:
    try: R.append(measure(*j))
    except Exception as e: R.append(dict(name=j[0], error=repr(e)))
    r = R[-1]; print(r['name'], r.get('n_gaia'), r.get('tie_scatter'), r.get('fwhm_arcsec'), r.get('header_offset_px')); [print('   ', s) for s in r.get('sources_within_10arcsec', [])[:3]]; sys.stdout.flush()
    json.dump(R, open(OUT, 'w'), indent=1)
