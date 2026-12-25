#!/usr/bin/env python3
"""A14, code 1: positions in single CFHT MegaCam and Bok 90Prime frames.
Input: CADC cutouts, Legacy viewer CCD images (image, dq, iv), Gaia DR3 and PS1 DR2 csv files in W.
Star shape: elliptical Moffat fitted to the stars of the chip, times a smooth residual map from the same stars.
usage: A14_code1.py <frame-id> ...   -> W/out/<id>.json, W/out/<id>.npz"""
import sys, os, json, warnings
import numpy as np
import sep
from astropy.io import fits
from astropy.wcs import WCS
from astropy.time import Time
from scipy.optimize import least_squares
from scipy.spatial import cKDTree
from scipy.ndimage import map_coordinates, gaussian_filter
warnings.filterwarnings('ignore')
W = '/tmp/w/A14_c1/'
AS = 206264.80624709636
C13 = list(range(1147808, 1147818)); C14 = list(range(1148015, 1148025))
CX = [1149811, 1149812, 1149815, 1149816, 1158821, 1158822, 1158823]
BOK = {'ksb_181212_094433': '90prime-84640022-CCD3', 'ksb_181213_075822': '90prime-84650074-CCD3',
       'ksb_181214_061717': '90prime-84660056-CCD3'}
PLACE = {}; EXT = {}
for i in C13: PLACE[str(i)] = (28.9812, 16.7436, '2009-12-13T06:36')
for i in C14: PLACE[str(i)] = (28.9576, 16.7378, '2009-12-14T05:28')
PLACE['ksb_181212_094433'] = (94.7059, 48.0272, None)
PLACE['ksb_181213_075822'] = (94.6399, 48.0380, None)
PLACE['ksb_181214_061717'] = (94.5733, 48.0484, None)
MX, MY = [-125.5495687834018, 1.0153769311026797, -0.004956135222782649], [-84.17513601394695, -0.008608557836517677, 1.0110245488190672]
RATE = (-85., -21.)     # arcsec/day E, N of the CFHT nights (input list)


def tan(ra, dec, r0, d0):
    ra, dec, r0, d0 = map(np.radians, (ra, dec, r0, d0))
    c = np.sin(d0)*np.sin(dec)+np.cos(d0)*np.cos(dec)*np.cos(ra-r0)
    return (np.cos(dec)*np.sin(ra-r0)/c*AS,
            (np.cos(d0)*np.sin(dec)-np.sin(d0)*np.cos(dec)*np.cos(ra-r0))/c*AS)


def untan(x, y, r0, d0):
    x, y = np.asarray(x)/AS, np.asarray(y)/AS
    r0, d0 = np.radians(r0), np.radians(d0)
    den = np.cos(d0)-y*np.sin(d0)
    return np.degrees(r0+np.arctan2(x, den)) % 360, np.degrees(np.arctan2(np.sin(d0)+y*np.cos(d0), np.hypot(x, den)))


def load(fid):
    """-> dict: data (e-), var, mask, header info, wcs"""
    f = {}
    if fid in BOK:
        b = W+'bok/'+BOK[fid]
        hd = fits.open(b+'_image-data.fits'); h0, h1 = hd[0].header, hd[1].header
        d = hd[1].data.astype(float); dq = fits.getdata(b+'_dq-data.fits', 1); iv = fits.getdata(b+'_iv-data.fits', 1).astype(float)
        f.update(gain=1.5*float(h0['EXPTIME']), chip='CCD3', stn='V00', band=h0['FILTER'], start=h0['DATE-OBS'], exp=float(h0['EXPTIME']),
                 program=h0['PROPID'], expnum=h0.get('FILENAME'), scale=0.4535,
                 url='https://www.legacysurvey.org/viewer/image-data/ls-dr9-north/%s/' % BOK[fid], order=(1, 2, 3))
        mask = (dq != 0) | (iv <= 0) | ~np.isfinite(d)
        f['hardmask'] = mask
        f['x0'], f['y0'], f['nx'], f['ny'] = 0, 0, d.shape[1], d.shape[0]
    else:
        ext = EXT.get(fid, 'ccd35')      # EXT: other chips, only for the asteroid test
        hd = fits.open(W+'cfht/%s.fits' % fid); h0, h1 = hd[0].header, hd[ext].header
        d = hd[ext].data.astype(float)
        f.update(gain=float(h1['GAIN']), chip=ext, stn='T14', band=h0['FILTER'], start=h0['DATE-OBS']+'T'+h0['UTC-OBS'].strip().zfill(11),
                 exp=float(h0['EXPTIME']), program=h0['RUNID'].strip(), expnum=str(h0['EXPNUM']), scale=0.187,
                 url='https://ws.cadc-ccda.hia-iha.nrc-cnrc.gc.ca/caom2ops/sync?ID=cadc:CFHT/%sp.fits.fz&CIRCLE=28.97 16.74 0.09' % fid, order=(1, 2))
        mask = ~np.isfinite(d) | (d <= 1) | (d > 0.9*h1.get('SATURATE', 65535))
        f['hardmask'] = mask
    f['mjd_hdr'] = h0.get('MJD-OBS', h1.get('MJD-OBS'))
    f['shutter'] = [h0.get('SHUTOPEN'), h0.get('SHUTCLOS'), h0.get('EXPMEAS'), h0.get('DARKTIME')]
    f['wcs'] = WCS(h1)
    good = ~mask
    # columns/rows that are fully masked are not part of the light-sensitive chip
    cols = np.where(good.mean(0) > 0.5)[0]; rows = np.where(good.mean(1) > 0.5)[0]
    f['lim'] = (cols[0], cols[-1], rows[0], rows[-1])
    dd = np.where(mask, 0, d).astype(np.float32).copy(order='C')
    bw = 64 if fid in BOK else 128
    bk = sep.Background(dd, mask=mask, bw=bw, bh=bw, fw=3, fh=3)
    sub = (d-bk.back())
    sub[mask] = 0
    f['data'] = sub.astype(np.float64); f['mask'] = mask; f['rms'] = bk.rms().astype(float)
    f['var'] = f['rms']**2+np.clip(gaussian_filter(sub, 0.7), 0, None)/f['gain']
    f['mid'] = Time(f['start'], scale='utc')+f['exp']/2/86400.
    return f


def gaia(field, epoch):
    g = np.genfromtxt(W+'cat/gaia_%s.csv' % field, delimiter=',', names=True)
    dt = epoch-2016.0
    t = Time(epoch, format='decimalyear')
    from astropy.coordinates import get_body_barycentric
    e = get_body_barycentric('earth', t).xyz.to_value('au')
    pm = np.nan_to_num(g['pmra']), np.nan_to_num(g['pmdec']); plx = np.nan_to_num(g['parallax'])
    plx = np.where(plx > 0, plx, 0)
    a, d = np.radians(g['ra']), np.radians(g['dec'])
    pa = plx*(e[0]*np.sin(a)-e[1]*np.cos(a))
    pd = plx*(e[0]*np.cos(a)*np.sin(d)+e[1]*np.sin(a)*np.sin(d)-e[2]*np.cos(d))
    ra = g['ra']+(pm[0]*dt+pa)/3.6e6/np.cos(d); dec = g['dec']+(pm[1]*dt+pd)/3.6e6
    s = np.hypot(np.hypot(g['ra_error'], g['dec_error'])/1.4, np.hypot(np.nan_to_num(g['pmra_error']), np.nan_to_num(g['pmdec_error']))/1.4*abs(dt))/1000
    ok = np.isfinite(g['pmra']) & (g['ruwe'] < 1.6)
    return dict(ra=ra, dec=dec, s=s, g=g['phot_g_mean_mag'], ok=ok, all_ra=ra, all_dec=dec, col=g['bp_rp'])


class PSF:
    def __init__(s, p, res=None, half=None, os=2): s.p, s.res, s.half, s.os = p, res, half, os
    def core(s, dx, dy):
        a, b, th, beta = s.p
        c, k = np.cos(th), np.sin(th)
        u, v = (dx*c+dy*k)/a, (-dx*k+dy*c)/b
        return (beta-1)/(np.pi*a*b)*(1+u*u+v*v)**(-beta)
    def __call__(s, dx, dy, w=1.0):
        dx, dy = dx/w, dy/w
        m = s.core(dx, dy)
        if s.res is not None:
            m = m+map_coordinates(s.res, [dy*s.os+s.half, dx*s.os+s.half], order=1, cval=0)
        return m/w**2
    def fwhm(s): return 2*np.sqrt(abs(s.p[0]*s.p[1]))*np.sqrt(2**(1/s.p[3])-1)


def stamp(f, x, y, r):
    x0, y0 = int(round(x)), int(round(y)); ny, nx = f['data'].shape
    a, b, c, d = max(0, x0-r), min(nx, x0+r+1), max(0, y0-r), min(ny, y0+r+1)
    yy, xx = np.mgrid[c:d, a:b]
    return xx, yy, f['data'][c:d, a:b], f['var'][c:d, a:b], f['mask'][c:d, a:b]


def linfit(m, D, V, bg=True):
    w = 1/V
    if bg:
        A = np.array([[np.sum(w*m*m), np.sum(w*m)], [np.sum(w*m), np.sum(w)]]); B = np.array([np.sum(w*m*D), np.sum(w*D)])
        s = np.linalg.solve(A, B); return s[0], s[1]
    return np.sum(w*m*D)/np.sum(w*m*m), 0.


def fitstar(f, psf, x, y, rad, width=False, flat=True, data=None):
    """PSF fit: x, y, flux, sky (and width). flat: weights of the sky only (faint objects)."""
    xx, yy, D, V, M = stamp(f, x, y, int(rad)+2)
    if data is not None: D = data
    if flat: V = np.full(D.shape, np.median(V))
    ok = ~M & (np.hypot(xx-x, yy-y) < rad)
    xx, yy, D, V = xx[ok].astype(float), yy[ok].astype(float), D[ok], V[ok]
    if ok.sum() < 12: return None
    def fun(p):
        m = psf(xx-p[0], yy-p[1], p[2] if width else 1.)
        fl, bg = linfit(m, D, V)
        return (D-fl*m-bg)/np.sqrt(V)
    lo, hi = [x-rad/2, y-rad/2], [x+rad/2, y+rad/2]
    p0 = [x, y]
    if width: p0, lo, hi = p0+[1.0], lo+[0.2], hi+[4.]
    try: r = least_squares(fun, p0, bounds=(lo, hi), x_scale=[.1]*len(p0), diff_step=1e-3 if False else None)
    except Exception: return None
    m = psf(xx-r.x[0], yy-r.x[1], r.x[2] if width else 1.); fl, bg = linfit(m, D, V)
    return dict(x=r.x[0], y=r.x[1], w=r.x[2] if width else 1., flux=fl, bg=bg, chi2=2*r.cost/max(1, ok.sum()-4))


def forced(f, psf, x, y, rad):
    xx, yy, D, V, M = stamp(f, x, y, int(rad)+2)
    ok = ~M & (np.hypot(xx-x, yy-y) < rad)
    if ok.sum() < 0.8*np.pi*rad**2: return np.nan
    return linfit(psf(xx[ok]-x, yy[ok]-y), D[ok], np.ones(ok.sum()))[0]


def build_psf(f, xs, ys):
    fw0 = f['fw0']; r = int(4*fw0)
    S = []
    for x, y in zip(xs, ys):
        xx, yy, D, V, M = stamp(f, x, y, r)
        if M[np.hypot(xx-x, yy-y) < 2*fw0].any() or D.shape != (2*r+1, 2*r+1): continue
        S.append([xx-0., yy-0., D, V, M, x, y])
    P = [fw0/2/np.sqrt(2**(1/3.)-1)]*2+[0.3, 3.0]
    for it in range(3):
        def fun(q):
            ps = PSF(q[:4]); o = []
            for i, s in enumerate(S):
                m = ps(s[0]-s[5]-q[4+2*i], s[1]-s[6]-q[5+2*i]); ok = ~s[4]
                fl, bg = linfit(m[ok], s[2][ok], s[3][ok]+(0.02*s[2].max())**2)
                o.append(np.arctan(((s[2]-fl*m-bg)/np.sqrt(s[3]+(0.02*s[2].max())**2))[::1, ::1][ok]/5)*5)
            return np.concatenate(o)
        from scipy.sparse import lil_matrix
        npx = [int((~s[4]).sum()) for s in S]; J = lil_matrix((sum(npx), 4+2*len(S)), dtype=int); k = 0
        J[:, :4] = 1
        for i, n in enumerate(npx): J[k:k+n, 4+2*i:6+2*i] = 1; k += n
        q = least_squares(fun, P+[0.]*(2*len(S)), jac_sparsity=J, x_scale=[1, 1, .3, 1]+[.1]*(2*len(S)), max_nfev=25).x
        P = list(q[:4]); chi = []
        ps = PSF(P)
        for i, s in enumerate(S):
            s[5] += q[4+2*i]; s[6] += q[5+2*i]
            m = ps(s[0]-s[5], s[1]-s[6]); ok = ~s[4]; fl, bg = linfit(m[ok], s[2][ok], s[3][ok])
            chi.append(np.sqrt(np.mean((((s[2]-fl*m-bg))[ok])**2))/fl)
        chi = np.array(chi); keep = chi < 2.5*np.median(chi)
        if keep.all() or keep.sum() < 6: break
        S = [s for s, k in zip(S, keep) if k]
    # smooth residual map on a 2x grid
    os_ = 2; half = int(2.5*fw0*os_); acc = np.zeros((2*half+1,)*2); wt = np.zeros_like(acc)
    R = []
    for s in S:
        m = ps(s[0]-s[5], s[1]-s[6]); ok = ~s[4]; fl, bg = linfit(m[ok], s[2][ok], s[3][ok])
        gx, gy = np.meshgrid((np.arange(2*half+1)-half)/os_, (np.arange(2*half+1)-half)/os_)
        z = np.where(ok, (s[2]-fl*m-bg)/fl, 0)
        R.append((map_coordinates(z, [gy+s[6]-s[1][0, 0], gx+s[5]-s[0][0, 0]], order=1, cval=0), fl))
    res = np.median([a for a, b in R], 0) if len(R) >= 5 else np.zeros_like(acc)
    res = gaussian_filter(res, 0.8)
    rr = np.hypot(*(np.mgrid[:2*half+1, :2*half+1]-half))/half
    res *= np.clip((1-rr)/0.3, 0, 1)
    psf = PSF(P, res, half, os_)
    return psf, len(S)


def poly(x, y, o):
    return np.array([x**i*y**(k-i) for k in range(o+1) for i in range(k, -1, -1)]).T


def tie(px, py, X, Y, w, orders, x, y):
    """returns plate models; order by leave-one-out scatter"""
    cx, cy, sc = np.mean(px), np.mean(py), 1000.
    def fit(o, keep):
        A = poly((px-cx)/sc, (py-cy)/sc, o); a = A[keep]; ww = w[keep]
        N = np.linalg.inv(a.T@(a*ww[:, None])); H = a@N@(a*ww[:, None]).T
        cX, cY = N@(a.T@(ww*X[keep])), N@(a.T@(ww*Y[keep])); lev = 1-np.diag(H)
        lx, ly = (X[keep]-a@cX)/lev, (Y[keep]-a@cY)/lev
        return np.sqrt((np.sum(ww*lx**2)+np.sum(ww*ly**2))/np.sum(ww)/2), cX, cY, N, A
    # outliers are found with the highest order the star number allows (at least twice as many stars as terms), started from a robust fit;
    # then all orders are compared on the same stars by the leave-one-out scatter
    orders = [o for o in orders if len(px) >= (o+1)*(o+2)]
    top = max(orders); A = poly((px-cx)/sc, (py-cy)/sc, top); sw = np.sqrt(w)
    rob = [least_squares(lambda c: (A@c-V)*sw, np.linalg.lstsq(A*sw[:, None], V*sw, rcond=None)[0], loss='soft_l1', f_scale=0.5).x for V in (X, Y)]
    keep = np.ones(len(px), bool); rX, rY = X-A@rob[0], Y-A@rob[1]
    for it in range(8):
        z = np.hypot(rX, rY)*sw; new = z < 4*max(np.median(z)/1.177, 0.5)
        if it and (new == keep).all(): break
        keep = new; _, cX, cY, N, A = fit(top, keep); rX, rY = X-A@cX, Y-A@cY
    tab = {o: fit(o, keep) for o in orders}
    o = min(tab, key=lambda k: tab[k][0]); loo, cX, cY, N, A = tab[o]; rX, rY = X-A@cX, Y-A@cY
    v = poly(np.array([(x-cx)/sc]), np.array([(y-cy)/sc]), o)[0]
    # scale of the errors from the residuals themselves
    dof = keep.sum()-A.shape[1]
    s2x, s2y = np.sum(w[keep]*rX[keep]**2)/dof, np.sum(w[keep]*rY[keep]**2)/dof
    q = v@N@v
    return dict(order=o, loo={k: float(tab[k][0]) for k in tab}, X=float(v@cX), Y=float(v@cY), sx=float(np.sqrt(q*s2x)), sy=float(np.sqrt(q*s2y)),
                rmsx=float(np.std(rX[keep], ddof=0)), rmsy=float(np.std(rY[keep])), n=int(keep.sum()), n_all=len(px), keep=keep, cX=cX, cY=cY, cen=(cx, cy, sc),
                rX=rX, rY=rY)


def apply(t, x, y):
    cx, cy, sc = t['cen']; A = poly((np.atleast_1d(x)-cx)/sc, (np.atleast_1d(y)-cy)/sc, t['order'])
    return A@t['cX'], A@t['cY']


def invert(t, X, Y, x, y):
    X, Y = np.atleast_1d(X).astype(float), np.atleast_1d(Y).astype(float)
    x = np.full(X.shape, float(x)) if np.ndim(x) == 0 else np.array(x, float); y = np.full(X.shape, float(y)) if np.ndim(y) == 0 else np.array(y, float)
    for _ in range(12):
        a, b = apply(t, x, y); e = 1.
        a1, b1 = apply(t, x+e, y); a2, b2 = apply(t, x, y+e)
        J11, J21, J12, J22 = a1-a, b1-b, a2-a, b2-b; det = J11*J22-J12*J21
        dx, dy = X-a, Y-b
        x = x+(J22*dx-J12*dy)/det; y = y+(-J21*dx+J11*dy)/det
    return x, y


def prepare(fid):
    f = load(fid); bok = fid in BOK
    G = gaia('b' if bok else 'a', f['mid'].decimalyear)
    r0, d0 = (94.64, 48.038) if bok else (28.9694, 16.7407)
    f['r0'], f['d0'] = r0, d0
    dd = f['data'].astype(np.float32).copy(order='C')
    ob = sep.extract(dd, 3.0, err=f['rms'].astype(np.float32).copy(order='C'), mask=f['mask'], minarea=5, deblend_cont=0.005)
    hl, _ = sep.flux_radius(dd, ob['x'], ob['y'], np.full(len(ob), 12/f['scale']/2.5*0.5), 0.5, mask=f['mask'], normflux=ob['flux'])
    ny, nx = dd.shape
    gx, gy = f['wcs'].all_world2pix(G['ra'], G['dec'], 0)
    if f['chip'] == 'ccd35':   # first guess of the affine part of the header's error, from the stars of 1148019 (same chip); refined per frame below
        gx, gy = MX[0]+MX[1]*gx+MX[2]*gy, MY[0]+MY[1]*gx+MY[2]*gy
    near = (gx > -200) & (gx < nx+200) & (gy > -200) & (gy < ny+200)
    sel = near & (G['g'] < 20.9)
    # shift by voting (the header sky map may be off by tens of arcsec)
    br = np.argsort(-ob['flux'])[:150]
    R = 45/f['scale'] if not bok else 12
    dX = (ob['x'][br][:, None]-gx[sel][None]).ravel(); dY = (ob['y'][br][:, None]-gy[sel][None]).ravel()
    k = (abs(dX) < R) & (abs(dY) < R); T = cKDTree(np.c_[dX[k], dY[k]])
    n = np.array([len(a) for a in T.query_ball_point(T.data, 5)]); c = T.data[n.argmax()]
    c = np.median(T.data[T.query_ball_point(c, 5)], 0)
    f['shift'] = c*f['scale']; f['votes'] = int(n.max())
    tr = cKDTree(np.c_[ob['x'], ob['y']])
    X, Y = tan(G['ra'], G['dec'], r0, d0)
    # refine with an affine map
    px, py = gx+c[0], gy+c[1]
    for it in range(3):
        dist, j = tr.query(np.c_[px, py]); m = near & (dist < (6 if it == 0 else 3)) & (G['g'] < 20.9)
        A = np.c_[np.ones(m.sum()), gx[m], gy[m]]
        cx = np.linalg.lstsq(A, ob['x'][j[m]], rcond=None)[0]; cy = np.linalg.lstsq(A, ob['y'][j[m]], rcond=None)[0]
        B = np.c_[np.ones(len(gx)), gx, gy]; px, py = B@cx, B@cy
    dist, j = tr.query(np.c_[px, py])
    l = f['lim']
    m = near & (dist < 3) & G['ok'] & (px > l[0]+12) & (px < l[1]-12) & (py > l[2]+12) & (py < l[3]-12)
    idx = np.where(m)[0]; j = j[idx]
    peak = np.array([f['data'][max(0, int(y)-2):int(y)+3, max(0, int(x)-2):int(x)+3].max() for x, y in zip(ob['x'][j], ob['y'][j])])
    f['fw0'] = 2*np.median(hl[j][(ob['flag'][j] == 0)])
    # isolation: nothing brighter than 10% within 3.5 fwhm
    iso = np.array([not any(ob['flux'][q] > 0.1*ob['flux'][a] for q in tr.query_ball_point([ob['x'][a], ob['y'][a]], 3.5*f['fw0']) if q != a) for a in j])
    sat = 25000 if bok else 45000
    sn = ob['peak'][j]/f['rms'][ob['y'][j].astype(int), ob['x'][j].astype(int)]
    ps = np.where(iso & (peak < sat) & (sn > 40) & (hl[j] < 1.25*f['fw0']/2) & (hl[j] > 0.75*f['fw0']/2))[0]
    if len(ps) < 8: ps = np.where(iso & (peak < sat) & (sn > 12) & (hl[j] < 1.3*f['fw0']/2) & (hl[j] > 0.7*f['fw0']/2))[0]
    ps = ps[np.argsort(-peak[ps])][:35]
    f['psf'], f['npsf'] = build_psf(f, ob['x'][j[ps]], ob['y'][j[ps]])
    fw = f['fwhm'] = f['psf'].fwhm()
    # centroids of all tie stars
    rows = []
    for a, i, pk, s_, is_ in zip(j, idx, peak, sn, iso):
        if pk > sat or s_ < 6 or not is_: continue
        q = fitstar(f, f['psf'], ob['x'][a], ob['y'][a], 1.5*fw, flat=False)
        if q is None or q['flux'] <= 0: continue
        e = fw/2.35/(s_*1.5)*f['scale']
        rows.append((q['x'], q['y'], X[i], Y[i], 1/(e**2+G['s'][i]**2+0.01**2), q['flux'], G['ra'][i], G['dec'][i], G['g'][i], s_))
    f['st'] = np.array(rows); f['ob'] = ob; f['tr'] = tr; f['orders'] = f['order']
    return f


def blanks(f, x, y, n=250, rmin=4, rmax=None, seed=1):
    """places with no detected source within 2.5 fwhm, near (x, y)"""
    rng = np.random.default_rng(seed); fw = f['fwhm']; rmax = rmax or 75/f['scale']; l = f['lim']; out = []
    R = np.sqrt(f['ob']['npix']/np.pi)
    for _ in range(40000):
        r = np.sqrt(rng.uniform((rmin*fw)**2, rmax**2)); t = rng.uniform(0, 2*np.pi); a, b = x+r*np.cos(t), y+r*np.sin(t)
        if not (l[0]+2.5*fw < a < l[1]-2.5*fw and l[2]+2.5*fw < b < l[3]-2.5*fw): continue
        q = f['tr'].query_ball_point([a, b], 12*fw)
        if any(np.hypot(f['ob']['x'][k]-a, f['ob']['y'][k]-b) < 2*fw+R[k] for k in q): continue
        if f['mask'][int(b-1.5*fw):int(b+1.5*fw)+1, int(a-1.5*fw):int(a+1.5*fw)+1].any(): continue
        out.append((a, b))
        if len(out) >= n: break
    return np.array(out)


def scatter(v):
    v = v[np.isfinite(v)]; m = np.median(v); s = 1.4826*np.median(abs(v-m)); k = abs(v-m) < 4*s
    return max(np.std(v[k]), s), int(len(v)), m


def zeropoint(f, t):
    p = np.genfromtxt(W+'cat/ps1_%s.csv' % ('b' if f['stn'] == 'V00' else 'a'), delimiter=',', names=True)
    b = 'z' if f['band'].startswith('z') else 'r'
    m, e = p[b+'MeanPSFMag'], p[b+'MeanPSFMagErr']; gr = p['gMeanPSFMag']-p['rMeanPSFMag']
    ok = (m > 14) & (m < 21) & (e > 0) & (e < 0.05) & (p['gMeanPSFMag'] > 0) & (p['rMeanPSFMag'] > 0) & (gr > 0.4) & (gr < 1.2) & \
         (p[b+'MeanPSFMag']-p[b+'MeanKronMag'] < 0.05) & (p[b+'MeanKronMag'] > 0)
    S = f['st']; X, Y = tan(p['raMean'][ok], p['decMean'][ok], f['r0'], f['d0'])
    if ok.sum() == 0: return None
    d, j = cKDTree(np.c_[X, Y]).query(S[:, 2:4]); k = (d < 0.7) & (S[:, 9] > 15)
    z = m[ok][j[k]]+2.5*np.log10(S[k, 5])
    if len(z) < 3: return dict(n=int(len(z)), zp=None, sd=None)
    for _ in range(4):
        md = np.median(z); s = 1.4826*np.median(abs(z-md)); z = z[abs(z-md) < max(3*s, 0.03)]
    return dict(n=int(len(z)), zp=float(np.median(z)), sd=float(np.std(z, ddof=1)))


def expected(fid, f):
    ra, dec, ref = PLACE[fid]
    if ref:
        dt = f['mid'].mjd-Time(ref).mjd
        ra += RATE[0]*dt/3600/np.cos(np.radians(dec)); dec += RATE[1]*dt/3600
    return ra, dec


def measure(fid):
    f = prepare(fid); psf, fw, S, sc = f['psf'], f['fwhm'], f['st'], f['scale']
    ra, dec = expected(fid, f); X0, Y0 = tan(ra, dec, f['r0'], f['d0'])
    # rough tie to find the place, then the tie error is evaluated at the measured place
    t = tie(S[:, 0], S[:, 1], S[:, 2], S[:, 3], S[:, 4], f['orders'], 0, 0)
    x0, y0 = [v[0] for v in invert(t, X0, Y0, *np.median(S[:, :2], 0))]
    f['t'] = t; rad = max(1.5*fw, 4)
    # peak of the forced-flux map within 1.5 arcsec, then the free fit
    g = np.arange(-1.5, 1.51, sc*0.7)/sc
    c = [(forced(f, psf, x0+a, y0+b, rad), x0+a, y0+b) for a in g for b in g if np.hypot(a, b)*sc <= 1.5]
    c = [q for q in c if np.isfinite(q[0])]
    out = dict(n_stars_before_clip=t['n_all'], image=fid, stn=f['stn'], start=Time(f['start']).isot, exptime=f['exp'], mid=f['mid'].isot, mjd_mid=f['mid'].utc.mjd, mjd_hdr=f['mjd_hdr'], shutter=f['shutter'],
               program=f['program'], expnum=f['expnum'], chip=f['chip'], band=f['band'], url=f['url'], fwhm=fw*sc, npsf=f['npsf'], wcs_shift=list(f['shift']),
               votes=f['votes'], xy_expected=[x0, y0], lim=[int(v) for v in f['lim']], n_gaia=t['n'], order=t['order'], loo=t['loo'], rmsx=t['rmsx'], rmsy=t['rmsy'])
    if not c: out['error'] = 'place is off the good pixels'; return f, out
    b = max(c); q = fitstar(f, psf, b[1], b[2], rad)
    if q is None: out['error'] = 'fit failed'; return f, out
    x, y = q['x'], q['y']
    t = tie(S[:, 0], S[:, 1], S[:, 2], S[:, 3], S[:, 4], f['orders'], x, y); f['t'] = t
    A, D = untan(t['X'], t['Y'], f['r0'], f['d0'])
    bl = blanks(f, x, y); fb = np.array([forced(f, psf, a, b, rad) for a, b in bl]); sd, nb, md = scatter(fb)
    sn = q['flux']/sd
    qw = fitstar(f, psf, x, y, rad, width=True)
    # width of the chip's own stars
    sw = [fitstar(f, psf, s[0], s[1], rad, width=True) for s in S[np.argsort(-S[:, 5])][:40]]; sw = np.array([s['w'] for s in sw if s and s['w'] < 1.6])
    # planted copies of the same flux, at sub-pixel places, with the photon noise of the copy
    rng = np.random.default_rng(7); dx, wid, dfl = [], [], []; keepD = f['data'].copy()
    for a, bb in bl[:200]:
        a, bb = a+rng.uniform(-.5, .5), bb+rng.uniform(-.5, .5)
        xx, yy, DD, V, M = stamp(f, a, bb, int(rad)+4); m = q['flux']*psf(xx-a, yy-bb)
        i0, k0 = yy[0, 0], xx[0, 0]; sl = np.s_[i0:i0+DD.shape[0], k0:k0+DD.shape[1]]; old = f['data'][sl].copy()
        f['data'][sl] = old+rng.poisson(np.clip(m*f['gain'], 0, None))/f['gain']
        r = fitstar(f, psf, a+rng.uniform(-.7, .7), bb+rng.uniform(-.7, .7), rad); rw = fitstar(f, psf, a, bb, rad, width=True)
        f['data'][sl] = old
        if r: dx.append((r['x']-a, r['y']-bb)); dfl.append(r['flux']/q['flux'])
        if rw: wid.append(rw['w'])
    dx = np.array(dx); wid = np.array(wid)
    J = np.array([[apply(t, x+1, y)[k][0]-apply(t, x, y)[k][0], apply(t, x, y+1)[k][0]-apply(t, x, y)[k][0]] for k in (0, 1)])
    e = dx@J.T; cen = [scatter(e[:, 0])[0], scatter(e[:, 1])[0]]
    floor = 0.040 if f['band'].startswith('g') else 0.020
    # residuals: cosmic ray, masked pixels, second source
    xx, yy, DD, V, M = stamp(f, x, y, int(4*fw)); model = q['flux']*psf(xx-x, yy-y)+q['bg']; res = DD-model; rr = np.hypot(xx-x, yy-y)
    sig = np.sqrt(np.median(f['rms'][yy[0, 0]:yy[-1, 0]+1, xx[0, 0]:xx[0, -1]+1])**2+np.clip(model, 0, None)/f['gain'])
    in1 = rr < fw; crmax = float((res/sig)[in1 & ~M].max()); nmask = int(M[in1].sum())
    f2 = f['data'].copy(); f['data'][yy[0, 0]:yy[-1, 0]+1, xx[0, 0]:xx[0, -1]+1] -= q['flux']*psf(xx-x, yy-y); f['data'][f['mask']] = 0
    gg = np.arange(-1.5*fw, 1.5*fw+.1, 1.0)
    sec = [(forced(f, psf, x+a, y+b, rad)/q['flux'], np.hypot(a, b)*sc) for a in gg for b in gg if 0.6*fw < np.hypot(a, b) <= 1.5*fw]
    f['data'] = f2; smax = np.nanmax([s[0] for s in sec])
    l = f['lim']; edge = float(min(x-l[0], l[1]-x, y-l[2], l[3]-y))
    zp = zeropoint(f, t); mag = merr = None
    if zp and zp['zp'] is not None:
        inst = zp['zp']-2.5*np.log10(q['flux'])
        zp['mag_raw'] = float(inst)
        if zp['n'] >= 8: mag, merr = float(inst), float(np.hypot(1.0857/sn, max(zp['sd'], 0.0)/np.sqrt(zp['n'])))
    out.update(x=x, y=y, ra=float(A), dec=float(D), off_e=t['X']-float(X0), off_n=t['Y']-float(Y0), flux=q['flux'], sky_sd=sd, n_blank=nb, sn=sn, chi2=q['chi2'],
               width=qw['w'] if qw else None, star_w=[float(np.median(sw)), float(np.std(sw))], plant_w=[float(v) for v in np.percentile(wid, [2.5, 50, 97.5])], n_plant=len(dx),
               plant_bias=[float(v) for v in np.median(e, 0)], cen=cen, tie=[t['sx'], t['sy']], floor=floor, rms=[float(np.sqrt(cen[k]**2+[t['sx'], t['sy']][k]**2+floor**2)) for k in (0, 1)],
               n_gaia=t['n'], order=t['order'], loo=t['loo'], rmsx=t['rmsx'], rmsy=t['rmsy'], cr_max=crmax, nmask=nmask, second=float(smax), second_err=float(sd/q['flux']),
               edge_px=edge, mag=mag, mag_err=merr, zp=zp)
    return f, out


def empty(f, ra, dec, r=1.0):
    """highest forced S/N within r arcsec of a sky place in frame f"""
    t = f['t']; sc = f['scale']; X, Y = tan(ra, dec, f['r0'], f['d0']); x, y = [v[0] for v in invert(t, X, Y, *np.median(f['st'][:, :2], 0))]
    l = f['lim']; edge = min(x-l[0], l[1]-x, y-l[2], l[3]-y); rad = max(1.5*f['fwhm'], 4)
    if edge < 1: return dict(on_chip=False, edge=float(edge))
    bl = blanks(f, x, y, 150); sd, nb, md = scatter(np.array([forced(f, f['psf'], a, b, rad) for a, b in bl]))
    g = np.arange(-r, r+1e-6, sc*0.7)/sc
    v = [(forced(f, f['psf'], x+a, y+b, rad)/sd, np.hypot(a, b)*sc, a, b) for a in g for b in g if np.hypot(a, b)*sc <= r]; v = [q for q in v if np.isfinite(q[0])]
    if not v: return dict(on_chip=False, edge=float(edge))
    m = max(v); wdt = fitstar(f, f['psf'], x+m[2], y+m[3], rad, width=True)
    return dict(on_chip=True, edge=float(edge), sn_max=float(m[0]), at=float(m[1]), sn0=float(forced(f, f['psf'], x, y, rad)/sd), sd=float(sd), n_blank=nb,
                width=None if wdt is None else float(wdt['w']))


if __name__ == '__main__':
    import pickle
    os.makedirs(W+'out', exist_ok=True)
    for fid in sys.argv[1:]:
        try:
            if fid in PLACE: f, o = measure(fid)
            else:
                f = prepare(fid); S = f['st']; f['t'] = t = tie(S[:, 0], S[:, 1], S[:, 2], S[:, 3], S[:, 4], f['orders'], *np.median(S[:, :2], 0))
                o = dict(image=fid, band=f['band'], fwhm=f['fwhm']*f['scale'], n_gaia=t['n'], order=t['order'], rmsx=t['rmsx'], rmsy=t['rmsy'], start=f['start'], exptime=f['exp'], zp=zeropoint(f, t))
            f['zp'] = o.get('zp')
            json.dump(o, open(W+'out/%s.json' % fid, 'w'), indent=1, default=float)
            f.pop('wcs'); pickle.dump(f, open(W+'out/%s.pkl' % fid, 'wb'))
            print(fid, {k: (round(v, 3) if isinstance(v, float) else v) for k, v in o.items() if k in ('fwhm', 'n_gaia', 'order', 'rmsx', 'rmsy', 'off_e', 'off_n', 'sn', 'width', 'cr_max', 'edge_px', 'second', 'mag', 'error', 'nmask', 'votes')}, flush=True)
        except Exception as ex:
            import traceback; traceback.print_exc(); print(fid, 'ERROR', ex, flush=True)


# --- helper scripts, kept here as text: empty-place test, asteroid test (roids.py), json writer (assemble.py) ---
# ===== other.py =====
#| import sys,json,pickle; sys.path.insert(0,'/home/user/tess-moving-objects/mpc/code')
#| import A14_code1 as M, __main__
#| __main__.PSF=M.PSF
#| import numpy as np
#| W=M.W; mode=sys.argv[1]
#| if mode=='bok': tgt=list(M.BOK); oth={k:k[4:10] for k in M.BOK}
#| else:
#|     b=mode
#|     z={'z':(range(1147808,1147813),range(1148020,1148025),(1149810,1149811,1149812,1149813),()),'r':(range(1147813,1147818),range(1148015,1148020),(1149815,1149816),(1158821,1158822,1158823))}[b]
#|     nn=('2009-12-13','2009-12-14','2009-12-19','2010-01-08'); oth={str(i):n for n,g in zip(nn,z) for i in g}; tgt=[str(i) for g in z[:2] for i in g]
#| T={t:json.load(open(W+f'out/{t}.json')) for t in tgt}; res={t:[] for t in tgt}
#| for o,n in oth.items():
#|     f=pickle.load(open(W+f'out/{o}.pkl','rb')); zo=f.get('zp') or {}
#|     for t in tgt:
#|         if 'ra' not in T[t] or oth[t]==n: continue
#|         e=M.empty(f,T[t]['ra'],T[t]['dec']); zt=T[t]['zp'] or {}
#|         e.update(image=o,date=n)
#|         if e['on_chip'] and zo.get('zp') and zt.get('zp'):
#|             e['sn_object_would_have']=T[t]['flux']*10**(.4*(zo['zp']-zt['zp']))/e['sd']; e['depth_ok']=bool(e['sn_object_would_have']>=5)
#|         res[t].append(e)
#| json.dump(res,open(W+f'out/other_{mode}.js','w'),indent=1,default=float)
#| for t in tgt: print(t,[(e['image'][-7:],round(e.get('sn_max',-9),1),round(e.get('sn0',-9),1),round(e.get('sn_object_would_have',-1),1), round(e['edge']),round(e.get('width') or 0,2)) for e in res[t]])
# ===== roids.py =====
#| import sys,json,os; sys.path.insert(0,'/home/user/tess-moving-objects/mpc/code')
#| import A14_code1 as M, numpy as np, pickle, __main__
#| from astropy.io import fits
#| from astropy.time import Time
#| __main__.PSF=M.PSF; W=M.W
#| hz=json.load(open(W+'cat/hz.json')); out=[]
#| def one(f,ra,dec,rE,rN,name,image,su,V,rad_as=1.5):
#|     S=f['st']; t=M.tie(S[:,0],S[:,1],S[:,2],S[:,3],S[:,4],f['orders'],*np.median(S[:,:2],0)); X,Y=M.tan(ra,dec,f['r0'],f['d0'])
#|     x,y=[v[0] for v in M.invert(t,X,Y,*np.median(S[:,:2],0))]; l=f['lim']; edge=min(x-l[0],l[1]-x,y-l[2],l[3]-y)
#|     if edge<15: print(image,name,'off chip',round(edge)); return
#|     rad=max(1.5*f['fwhm'],4); g=np.arange(-rad_as,rad_as+.01,f['scale'])/f['scale']
#|     b=max((M.forced(f,f['psf'],x+a,y+c,rad),x+a,y+c) for a in g for c in g)
#|     q=M.fitstar(f,f['psf'],b[1],b[2],rad,flat=False); qw=M.fitstar(f,f['psf'],b[1],b[2],rad,width=True)
#|     bl=M.blanks(f,x,y,150); sd=M.scatter(np.array([M.forced(f,f['psf'],a,c,rad) for a,c in bl]))[0]
#|     t=M.tie(S[:,0],S[:,1],S[:,2],S[:,3],S[:,4],f['orders'],q['x'],q['y']); dE,dN=t['X']-float(X),t['Y']-float(Y)
#|     sn=q['flux']/sd; e=np.sqrt((f['fwhm']*f['scale']/2.35/sn*1.2)**2+.02**2+t['sx']**2); r=np.hypot(rE,rN)/3600
#|     al=(dE*rE+dN*rN)/3600/r; es=np.hypot(e,0) ; dt=al/r
#|     o=dict(image=image,name=name,stn=f['stn'],chip=f['chip'],utc_mid=f['mid'].isot+'Z',V_jpl=V,dra=round(dE,4),ddec=round(dN,4),err_arcsec=round(float(e),4),jpl_3sigma_ra_dec=su,sn=round(float(sn),1),width_ratio=round(qw['w'],2),n_gaia=t['n'],
#|       rate_arcsec_h=round(r*3600,2),time_offset_s=round(float(dt),1),time_error_detectable_s=round(float(np.hypot(3*e,(max(su) if su[0] else 0))/r),1),time_error_detectable_without_jpl_error_s=round(float(3*e/r),1))
#|     if any(a['image']==image and a['name']==name for a in out): return
#|     o={k:(float(v) if isinstance(v,np.floating) else v) for k,v in o.items()}
#|     out.append(o); print(o,flush=True)
#| def f_(s):
#|     try: return float(s)
#|     except: return None
#| want=sys.argv[1]
#| for k,h in hz.items():
#|     for i,r in zip(h['ids'],h['rows']):
#|         ra,dec,rE,rN,V=map(float,r[3:8]); su=[f_(r[-3]),f_(r[-2])]
#|         if h['stn']=='V00' and want=='bok':
#|             c=W+f'out/{i}.pkl'
#|             if i not in globals().setdefault('F',{}): F.clear(); 
#|             F.setdefault(i,None)
#|             globals().setdefault('J',[]).append((i,ra,dec,rE,rN,k,su,V))
#|         if h['stn']=='T14' and want=='cfht':
#|             for tag in 'bcd':
#|                 fn=W+f'cfht/{i}@{tag}.fits'
#|                 if not os.path.exists(fn): continue
#|                 for x in fits.open(fn)[1:]:
#|                     w=M.WCS(x.header); a,b=w.all_world2pix(ra,dec,0)
#|                     if not(-120<a<x.shape[1]+120 and -120<b<x.shape[0]+120): continue
#|                     fid=f'{i}@{tag}'; M.EXT[fid]=x.name
#|                     try: f=M.prepare(fid); one(f,ra,dec,rE,rN,k.strip(';'),i,su,V)
#|                     except Exception as e: print(fid,x.name,k,'failed',repr(e)[:100])
#| if want=='bok':
#|     for i in sorted({j[0] for j in J}):
#|         f=pickle.load(open(W+f'out/{i}.pkl','rb'))
#|         for j in J:
#|             if j[0]==i: one(f,*j[1:5],j[5].strip(';').replace('DES=',''),i,j[6],j[7],4 if 'DES' in j[5] else 1.5)
#| json.dump(out,open(W+f'out/ast_{want}.js','w'),indent=1)
# ===== hz.py =====
#| import requests,json
#| from concurrent.futures import ThreadPoolExecutor
#| from astropy.time import Time
#| W='/tmp/w/A14_c1/'
#| def hz(a):
#|     name,stn,jds=a
#|     q=dict(format='json',COMMAND="'%s'"%name,OBJ_DATA='NO',MAKE_EPHEM='YES',EPHEM_TYPE='OBSERVER',CENTER="'%s@399'"%stn,TLIST="'"+"' '".join('%.8f'%j for j in jds)+"'",TLIST_TYPE='JD',TIME_TYPE='UT',QUANTITIES="'1,3,9,36'",ANG_FORMAT='DEG',CSV_FORMAT='YES',EXTRA_PREC='YES')
#|     for k in range(3):
#|         try: t=requests.get('https://ssd.jpl.nasa.gov/api/horizons.api',params=q,timeout=60).json().get('result',''); break
#|         except Exception as e: t=repr(e)
#|     if '$$SOE' not in t: return name,stn,t[:300]
#|     return name,stn,[[c.strip() for c in l.split(',')] for l in t.split('$$SOE')[1].split('$$EOE')[0].strip().split('\n')]
#| if __name__=='__main__':
#|     P={p['image'].split()[-1] if p['stn']=='T14' else p['image'].split()[0]:p for p in json.load(open('/home/user/tess-moving-objects/mpc/work/A14_code1.json'))['positions']}
#|     jd=lambda ids:[Time(P[i]['utc_mid'][:-1],scale='utc').jd for i in ids]
#|     B=[k for k in P if k.startswith('ksb')]; C=['1147813','1147817','1148015','1148019']
#|     J=[(n+';','V00',jd(B)) for n in ('148632','641167','436248','833191')]+[('DES=2009 BX207;','V00',jd(B)),('DES=2020 FX48;','V00',jd(B))]+[(n+';','T14',jd(C)) for n in ('20359','368848','275406','645079','336791')]
#|     out={}
#|     for n,s,r in ThreadPoolExecutor(3).map(hz,J):
#|         print(n,s); out[n]=dict(stn=s,ids=B if s=='V00' else C,rows=r)
#|         for x in r if isinstance(r,list) else [r]: print('   ',x)
#|     json.dump(out,open(W+'cat/hz.json','w'))
# ===== assemble.py =====
#| import json,os,sys,datetime
#| from astropy.io import fits
#| from astropy.time import Time
#| W='/tmp/w/A14_c1/'; R='/home/user/tess-moving-objects/mpc/work/A14_code1.json'
#| csv={l.split(',')[0]:(float(l.split(',')[4]),float(l.split(',')[5])) if 0 else l for l in open('/tmp/w/A14_c1/cat/cadc_a.csv').read().split('\n')[1:] if l}
#| cadc={}
#| for l in open(W+'cat/cadc_a.csv').read().split('\n')[1:]:
#|     c=l.rsplit(',',9)
#|     if len(c)>9: cadc[l.split(',')[0]]=(float(l.split(',')[-5]),float(l.split(',')[-4]),float(l.split(',')[-3]))
#| oth={}
#| for m in ('r','z','bok'):
#|     p=W+f'out/other_{m}.js'
#|     if os.path.exists(p): oth.update(json.load(open(p)))
#| bok={'ksb_181212_094433':'2018-12-12T09:44:33.341846','ksb_181213_075822':'2018-12-13T07:58:22.249146','ksb_181214_061717':'2018-12-14T06:17:17.530804'}
#| ids=[str(i) for i in list(range(1147808,1147818))+list(range(1148015,1148025))]+list(bok)
#| pos=[];exc=[];r3=lambda v:round(float(v),3)
#| for i in ids:
#|     p=W+f'out/{i}.json'
#|     if not os.path.exists(p): exc.append(dict(image=i,reason='not measured yet')); continue
#|     o=json.load(open(p)); fw=o['fwhm']; sc=.187 if o['stn']=='T14' else .4535; name=('CFHT MegaCam '+i) if o['stn']=='T14' else i+' r'
#|     if 'ra' not in o: exc.append(dict(image=name,reason=o.get('error'))); continue
#|     ot=[dict(e,date='2018-12-'+e['date'][4:]) if len(e['date'])==6 else e for e in oth.get(i,[])]; lst=[];nights={}
#|     for e in ot:
#|         if not e['on_chip'] or e['edge']<10: lst.append(dict(image=e['image'],date=e['date'],sn=None,depth_ok=False,note='place is %.0f px from the chip edge, not used'%e['edge'])); continue
#|         q=dict(image=e['image'],date=e['date'],sn=round(e['sn_max'],2),sn_at_exact_place=round(e['sn0'],2),sn_object_would_have=round(e.get('sn_object_would_have',0),1) or None,depth_ok=e.get('depth_ok',False))
#|         if e['sn_max']>=3.5: q['note']='single-pixel spike, width %.2f of the star shape: cosmic ray, frame not used'%e['width'] if e['width']<.45 else 'SOURCE? width %.2f'%e['width']
#|         lst.append(q)
#|         n=nights.setdefault(e['date'],[]); n.append((q['depth_ok'],e['sn_max'],e['width']))
#|     empty=[n for n,v in nights.items() if any(a and s<3.5 for a,s,w in v) and not any(s>=3.5 and w>=.45 for a,s,w in v)]
#|     need=max(3*fw/sc,10); lo,hi=(.7,1.4)
#|     if o['sn']<8: lo,hi=min(lo,o['plant_w'][0]),max(hi,o['plant_w'][2])
#|     s2=o['second']/o['second_err']
#|     c={'1':dict(ok=o['sn']>=5,sn=round(o['sn'],2),n_blank=o['n_blank'],offset_from_listed_place_arcsec=[r3(o['off_e']),r3(o['off_n'])]),
#|        '2':dict(ok=lo<=o['width']<=hi,width_ratio=r3(o['width']),allowed=[r3(lo),r3(hi)],planted_95=[r3(o['plant_w'][0]),r3(o['plant_w'][2])]),
#|        '3':dict(ok=len(empty)>=2,empty_nights=empty,catalogue_only=False),
#|        '4':dict(ok=not(o['second']>.1 and s2>=3.5),largest_second_source_fraction=r3(o['second']),its_sn=round(s2,2),note='highest forced flux 0.6 to 1.5 FWHM from the centre after the fit is taken out; called a source from S/N 3.5 on'),
#|        '5':dict(ok=o['edge_px']>=need and o['nmask']==0,edge_px=round(o['edge_px'],1),needed_px=round(need,1),masked_px_inside_1fwhm=o['nmask']),
#|        '6':dict(ok=o['cr_max']<=5,largest_residual_sigma=round(o['cr_max'],2))}
#|     ok=all(v['ok'] for v in c.values()); mid=Time(o['mid'],scale='utc')
#|     if o['stn']=='T14':
#|         a=cadc[i]; h=fits.getheader(W+f'cfht/{i}.fits'); wr=(Time(h['DATE'],scale='utc')-Time(o['start'],scale='utc')).sec
#|         d=((a[0]+a[1])/2-o['mjd_mid'])*86400
#|         tn='header UTC-OBS (comment: start of observation) + EXPTIME/2; CADC time bounds give the same middle within %.2f s; file written %.0f s after the start, i.e. %.0f s after start+exposure, so the start is that of this exposure; shutter blade times are 0 in the header, no correction made'%(abs(d),wr,wr-o['exptime'])
#|     else:
#|         tn='header DATE-OBS (comment: UTC shutter opened) + EXPTIME/2; the Legacy viewer lists start %s; difference %.3f s; dark time %.1f s'%(bok[i],(Time(bok[i],scale='utc')-Time(o['start'],scale='utc')).sec,float(o['shutter'][3] or 0))
#|     z=o['zp'] or {}
#|     mag=o['mag']
#|     note=[]
#|     if s2>=3 and c['4']['ok']: note.append('leftover flux beside the source at S/N %.1f, under the limit of 3.5'%s2)
#|     if o['stn']=='T14' and mag is None: note.append('only %s PS1 stars, no magnitude (raw value %.2f)'%(z.get('n'),z.get('mag_raw') or 0))
#|     if o['stn']=='V00': note.append('program field in the header reads NOTBASS')
#|     e=dict(image=name,stn=o['stn'],start_utc=o['start']+'Z',exptime_s=o['exptime'],utc_mid=mid.isot+'Z',time_note=tn,ra_deg=o['ra'],dec_deg=o['dec'],centroid_ra=o['cen'][0],centroid_dec=o['cen'][1],tie_ra=o['tie'][0],tie_dec=o['tie'][1],floor=o['floor'],rms_ra=o['rms'][0],rms_dec=o['rms'][1],sn=round(o['sn'],2),width_ratio=r3(o['width']),band={'z':'z','r':'r','b':'r'}[o['band'][0]],filter=o['band'],mag=mag and r3(mag),mag_err=o['mag_err'] and r3(o['mag_err']),n_phot=z.get('n'),program=o['program'].strip(),expnum=o['expnum'],n_gaia=o['n_gaia'],gaia_rms_ra=o['rmsx'],gaia_rms_dec=o['rmsy'],plate_order=o['order'],loo_arcsec=o['loo'],edge_px=round(o['edge_px'],1),fwhm_arcsec=r3(fw),chip=o['chip'],archive_url=o['url'],other_nights=lst,clauses=c,**{'pass':ok},note='; '.join(note))
#|     if o['n_gaia']<15: e['pass']=ok=False; note.append('n')
#|     pos.append(e)
#|     if not ok: exc.append(dict(image=name,reason='; '.join('clause %s: %s'%(k,{a:b for a,b in v.items() if a!='ok'}) for k,v in c.items() if not v['ok'])))
#| old=json.load(open(R)) if os.path.exists(R) else {}
#| ast=json.load(open(W+'out/ast.js')) if os.path.exists(W+'out/ast.js') else []
#| notes=json.load(open(W+'out/notes.js')) if os.path.exists(W+'out/notes.js') else []
#| json.dump(dict(object='A14',code='mpc/code/A14_code1.py',written_utc=datetime.datetime.now(datetime.UTC).isoformat()[:19]+'Z',positions=pos,excluded=exc,asteroids=ast,notes=notes),open(R,'w'),indent=1)
#| for e in pos: print(e['image'],e['utc_mid'],'%.7f %.7f'%(e['ra_deg'],e['dec_deg']),round(e['rms_ra'],3),round(e['rms_dec'],3),e['sn'],e['mag'],e['mag_err'],e['n_phot'],e['pass'],e['clauses']['3']['empty_nights'],e['note'][:60])
#| print(exc); print(pos[0]['time_note']); print(pos[-1]['time_note']); print([p['time_note'].split('file written')[1][:50] for p in pos if p['stn']=='T14'])
# ===== stamps.py =====
#| import sys,json,pickle; sys.path.insert(0,'/home/user/tess-moving-objects/mpc/code')
#| import A14_code1 as M, __main__, numpy as np
#| __main__.PSF=M.PSF
#| import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
#| W=M.W; ids=[str(i) for i in list(range(1147808,1147818))+list(range(1148015,1148025))]+list(M.BOK)
#| F={}
#| T={i:json.load(open(W+f'out/{i}.json')) for i in ids}
#| def get(i):
#|     f=pickle.load(open(W+f'out/{i}.pkl','rb'))
#|     return f
#| def cut(f,ra,dec,h):
#|     X,Y=M.tan(ra,dec,f['r0'],f['d0']); n=61; g=np.linspace(-h,h,n); gx,gy=np.meshgrid(-g,g)   # east left, north up
#|     s=np.median(f['st'][:,:2],0); x0,y0=[v[0] for v in M.invert(f['t'],X,Y,*s)]
#|     xx,yy=M.invert(f['t'],(X+gx).ravel(),(Y+gy).ravel(),x0,y0)
#|     d=np.where(f['mask'],np.nan,f['data'])/f['rms']
#|     from scipy.ndimage import map_coordinates
#|     return map_coordinates(d,[yy,xx],order=0,cval=np.nan).reshape(n,n)
#| fig,ax=plt.subplots(8,6,figsize=(10.5,14.4)); ax=ax.ravel(); k=0
#| emp={}
#| for i in ids:
#|     f=get(i); t=T[i]; h=5 if t['stn']=='T14' else 14
#|     im=cut(f,t['ra'],t['dec'],h); a=ax[k]; k+=1; a.imshow(im,origin='lower',cmap='gray_r',vmin=-3,vmax=10,extent=(h,-h,-h,h))
#|     a.set_title(f"{i.replace('ksb_','')} {t['band'][:1] if t['stn']=='T14' else 'r'} S/N {t['sn']:.0f}",fontsize=7.5); a.plot([1.2*h/5,2.4*h/5],[0,0],'r',lw=.8); a.plot([0,0],[1.2*h/5,2.4*h/5],'r',lw=.8)
#| E1=[('1147813','1148019'),('1147813','1149815'),('1147813','1158822'),('1147809','1148020'),('1147809','1149811'),('1148017','1147813'),('1148017','1147814'),('1148017','1149815'),('1148017','1158821'),('1148022','1147812'),('1148022','1149810'),('1148022','1149811'),('1148022','1149812')]
#| B=list(M.BOK); E1+=[(B[0],B[1]),(B[0],B[2]),(B[1],B[0]),(B[1],B[2]),(B[2],B[0]),(B[2],B[1])]
#| for i,o in E1:
#|     f=get(o); t=T[i]; h=5 if t['stn']=='T14' else 14; a=ax[k]; k+=1
#|     a.imshow(cut(f,t['ra'],t['dec'],h),origin='lower',cmap='gray_r',vmin=-3,vmax=10,extent=(h,-h,-h,h)); a.set_title(f"place of {i.replace('ksb_','')}\nin {o.replace('ksb_','')}",fontsize=7); a.plot(0,0,'o',mfc='none',mec='r',ms=14,lw=.5)
#| for a in ax: a.set_xticks([]); a.set_yticks([])
#| for a in ax[k:]: a.axis('off')
#| fig.suptitle('A14, single frames, north up, east left. CFHT boxes 10 arcsec, Bok 28 arcsec. Scale -3 to 10 sigma per pixel.\nTop 23: the source. Rest (circle): the same sky place on another night.',fontsize=9)
#| plt.tight_layout(rect=(0,0,1,.965)); plt.savefig('/home/user/tess-moving-objects/mpc/work/A14_stamps.png',dpi=95)
