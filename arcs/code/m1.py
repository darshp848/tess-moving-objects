"""Copy of mpc/code/A14_code1.py (branch mpc-1), made general for any chip of the Legacy Surveys viewer. Measuring code unchanged."""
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
W = os.environ.get('W', '/tmp/w/m/')
VIEW = json.load(open(W+'view.json')) if os.path.exists(W+'view.json') else {}   # fid -> dict(id, field, ra, dec, chip, stn, gain, scale, center)
AS = 206264.80624709636
BOK = {}; PLACE = {}; EXT = {}
for k, v in VIEW.items():
    if not v.get('cfht'): BOK[k] = v['id']
    if v.get('target'): PLACE[k] = (v['ra'], v['dec'], None)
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
        b = W+'img/'+BOK[fid]; v = VIEW[fid]
        hd = fits.open(b+'_image.fits'); h0, h1 = hd[0].header, hd[1].header
        d = hd[1].data.astype(float); dq = fits.getdata(b+'_dq.fits', 1); iv = fits.getdata(b+'_iv.fits', 1).astype(float)
        f.update(gain=v['gain']*float(h0['EXPTIME']) if v['persec'] else v['gain'], chip=v['chip'], stn=v['stn'], band=v['band'], start=h0['DATE-OBS'], exp=float(h0['EXPTIME']),
                 program=h0['PROPID'], expnum=h0.get('FILENAME'), scale=v['scale'],
                 url='https://www.legacysurvey.org/viewer/image-data/%s/%s/' % (v['lay'], BOK[fid]), order=(1, 2, 3))
        if iv.shape != d.shape: iv = np.ones(d.shape)          # some 2015 weight maps are 2 pixels larger than the image; the mask file alone is used then
        mask = (dq != 0) | (iv <= 0) | ~np.isfinite(d)
        f['hardmask'] = mask
        f['x0'], f['y0'], f['nx'], f['ny'] = 0, 0, d.shape[1], d.shape[0]
    else:
        v = VIEW[fid]; hd = fits.open(W+'img/%s.fits' % fid); h0 = hd[0].header; ext = v['chip']; h1 = hd[ext].header; d = hd[ext].data.astype(float)
        if isinstance(h0.get('SHUTOPEN'), str): a, b = Time(h0['SHUTOPEN'], scale='utc'), Time(h0['SHUTCLOS'], scale='utc')      # middle of the shutter times
        else: a = Time(h0['DATE-OBS'].strip()+'T'+h0['UTC-OBS'].strip().zfill(11), scale='utc'); b = a+float(h0['EXPTIME'])/86400.      # older frames: no shutter times
        f.update(gain=float(h1['GAIN']), chip=ext, stn='T14', band=v['band'], start=(a+(b-a)/2-float(h0['EXPTIME'])/2/86400.).isot, exp=float(h0['EXPTIME']), program=h0['RUNID'].strip(), expnum=str(h0['EXPNUM']), scale=0.186, order=(1, 2),
                 url='https://ws.cadc-ccda.hia-iha.nrc-cnrc.gc.ca/caom2ops/sync?ID=cadc:CFHT/%s.fits.fz' % fid)
        mask = ~np.isfinite(d) | (d <= 1) | (d > 0.9*h1.get('SATURATE', 65535)); f['hardmask'] = mask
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
    v = VIEW[fid]; f['field'] = v['field']; G = gaia(v['field'], f['mid'].decimalyear)
    r0, d0 = v['ra'], v['dec']
    f['r0'], f['d0'] = r0, d0
    dd = f['data'].astype(np.float32).copy(order='C')
    ob = sep.extract(dd, 3.0, err=f['rms'].astype(np.float32).copy(order='C'), mask=f['mask'], minarea=5, deblend_cont=0.005)
    hl, _ = sep.flux_radius(dd, ob['x'], ob['y'], np.full(len(ob), 12/f['scale']/2.5*0.5), 0.5, mask=f['mask'], normflux=ob['flux'])
    ny, nx = dd.shape
    gx, gy = f['wcs'].all_world2pix(G['ra'], G['dec'], 0)
    near = (gx > -200) & (gx < nx+200) & (gy > -200) & (gy < ny+200)
    sel = near & (G['g'] < 20.9)
    # shift by voting (the header sky map may be off by tens of arcsec)
    br = np.argsort(-ob['flux'])[:150 if bok else 500]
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
    sat = v['sat']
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
    p = np.genfromtxt(W+'cat/ps1_%s.csv' % f['field'], delimiter=',', names=True)
    b = f['band'][0]
    if b not in 'griz': return None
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


