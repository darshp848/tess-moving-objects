"""CFHT MegaPrime precovery test. Own astrometry against Gaia DR3 (proper motions to the epoch), then look at the predicted place."""
import json, numpy as np, orb, fit, net, io, csv, sys, os
from astropy.io import fits
from scipy.ndimage import gaussian_filter, maximum_filter, map_coordinates
EXP = ['1118978', '1118979', '1119092', '1119093', '1119094', '1119102', '1119103', '1119104', '1038243', '1038244', '1038246', '1038247', '1038341', '1038342', '1038343']
F = json.load(open(os.environ.get('ORB', 'final_orbit.json'))); F = F.get('all', F); st = np.array(F['state']); t0 = F['epoch_jd_tdb']
fit.T1, fit.T2 = 2454700., 2461500.; f = orb.integrate(st, t0, fit.T1, fit.T2)
def gaia(ra, de, rad=0.06):
    fn = f'dl_cfht/gaia_{ra:.3f}_{de:.3f}.csv'
    if not os.path.exists(fn):
        q = f"SELECT ra,dec,pmra,pmdec,phot_g_mean_mag FROM gaiadr3.gaia_source WHERE 1=CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',{ra},{de},{rad}))"
        code, b = net.get('https://gea.esac.esa.int/tap-server/tap/sync', dict(REQUEST='doQuery', LANG='ADQL', FORMAT='csv', QUERY=q), timeout=120); open(fn, 'wb').write(b)
    L = list(csv.DictReader(open(fn))); return np.array([[float(x['ra']), float(x['dec']), float(x['pmra'] or 0), float(x['pmdec'] or 0), float(x['phot_g_mean_mag'] or 99)] for x in L])
def stars(d, thr=8.):
    med = np.median(d); sig = 1.4826 * np.median(np.abs(d - med)); s = gaussian_filter(d - med, 1.5); ns = 1.4826 * np.median(np.abs(s - np.median(s)))
    pk = (s == maximum_filter(s, 9)) & (s > thr * ns); ys, xs = np.where(pk); out = []
    for y, x in zip(ys, xs):
        if y < 6 or x < 6 or y > d.shape[0] - 7 or x > d.shape[1] - 7: continue
        c = d[y - 4:y + 5, x - 4:x + 5] - med
        if c.max() > 40000: continue
        yy, xx = np.mgrid[-4:5, -4:5]; w = np.clip(c, 0, None); out.append((x + (w * xx).sum() / w.sum(), y + (w * yy).sum() / w.sum(), c.sum()))
    return np.array(out), med, sig
def tan(ra, de, ra0, de0):
    a = np.radians(ra - ra0); d = np.radians(de); d0 = np.radians(de0); cc = np.sin(d0) * np.sin(d) + np.cos(d0) * np.cos(d) * np.cos(a)
    return np.degrees(np.cos(d) * np.sin(a) / cc) * 3600, np.degrees((np.cos(d0) * np.sin(d) - np.sin(d0) * np.cos(d) * np.cos(a)) / cc) * 3600
def solve(o, log=print):
    """returns dict with the extension holding the predicted place, pixel of the place, own plate solution"""
    h = fits.open(f'dl_cfht/{o}p.fits'); p = h[0].header; best = None
    for ext in [x for x in h if x.data is not None]:
        hd = ext.header; d = ext.data.astype('f8'); mjd = hd.get('MJD-OBS', p.get('MJD-OBS')); expt = hd.get('EXPTIME', p.get('EXPTIME')); jd = mjd + 2400000.5 + expt / 2 / 86400
        ra, de, rho = orb.radec(f, [jd], '568'); ra, de = ra[0], de[0]
        # header WCS (plain TAN, CD diagonal) as a start
        def sky2pix0(a, dd):
            x, y = tan(a, dd, hd['CRVAL1'], hd['CRVAL2']); return hd['CRPIX1'] - 1 + (x / 3600) / hd['CD1_1'], hd['CRPIX2'] - 1 + (y / 3600) / hd['CD2_2']
        px, py = sky2pix0(ra, de)
        if not (-200 < px < d.shape[1] + 200 and -200 < py < d.shape[0] + 200): continue
        S, med, sig = stars(d); g = gaia(round(ra, 3), round(de, 3)); yr = (jd - 2457389.0) / 365.25
        ga = g[:, 0] + g[:, 2] * yr / 3.6e6 / np.cos(np.radians(g[:, 1])); gd = g[:, 1] + g[:, 3] * yr / 3.6e6; gx, gy = sky2pix0(ga, gd)
        # find the offset by voting, then fit a linear map from tangent plane (arcsec, about the predicted place) to pixels
        dx = (S[:, 0][:, None] - gx[None, :]).ravel(); dy = (S[:, 1][:, None] - gy[None, :]).ravel(); W = float(os.environ.get('VOTE', 60)); m = (np.abs(dx) < W) & (np.abs(dy) < W)
        H, xe, ye = np.histogram2d(dx[m], dy[m], bins=int(W / 1.5), range=[[-W, W], [-W, W]]); i, j = np.unravel_index(np.argmax(H), H.shape); ox, oy = xe[i] + 1.5, ye[j] + 1.5; log('   vote', ox, oy, H.max(), np.sort(H.ravel())[-2])
        tx, ty = tan(ga, gd, ra, de); A = None
        for it, tol in enumerate([4., 2., 1.2, 1.0]):
            if A is None: qx, qy = gx + ox, gy + oy
            else: qx, qy = A[0] @ np.array([tx, ty, np.ones(len(tx))]), A[1] @ np.array([tx, ty, np.ones(len(tx))])
            dist = np.hypot(S[:, 0][:, None] - qx[None, :], S[:, 1][:, None] - qy[None, :]); k = dist.argmin(0); ok = dist[k, np.arange(len(qx))] < tol
            M = np.array([tx[ok], ty[ok], np.ones(ok.sum())]).T; A = [np.linalg.lstsq(M, S[k[ok], 0], rcond=None)[0], np.linalg.lstsq(M, S[k[ok], 1], rcond=None)[0]]
        rx = S[k[ok], 0] - M @ A[0]; ry = S[k[ok], 1] - M @ A[1]; rms = np.sqrt((rx**2 + ry**2).mean()) * 0.187
        x0, y0 = A[0][2], A[1][2]; inside = 15 < x0 < d.shape[1] - 15 and 15 < y0 < d.shape[0] - 15
        log(f"{o} {ext.name} {hd.get('FILTER', p.get('FILTER'))} jd {jd:.5f} stars {len(S)} gaia {len(g)} matched {int(ok.sum())} rms {rms:.3f} arcsec  place pix {x0:.1f},{y0:.1f} of {d.shape[1]}x{d.shape[0]} inside {inside}")
        if inside: best = dict(o=o, ext=ext.name, d=d, A=A, jd=jd, ra=ra, de=de, x0=x0, y0=y0, med=med, sig=sig, rms=rms, nmatch=int(ok.sum()), filt=hd.get('FILTER', p.get('FILTER')), zp=hd.get('PHOT_C', p.get('PHOT_C')), expt=expt, airmass=hd.get('AIRMASS', p.get('AIRMASS')), k=hd.get('PHOT_K', p.get('PHOT_K')), hd=hd, stars=S)
    return best
def sample(b, e, n):
    """image value at tangent offsets (arcsec east, north) from the predicted place"""
    x = b['A'][0][0] * e + b['A'][0][1] * n + b['A'][0][2]; y = b['A'][1][0] * e + b['A'][1][1] * n + b['A'][1][2]
    return map_coordinates(b['d'] - b['med'], [y, x], order=1, cval=np.nan)
