"""Own cleaning, stacking and track fitting for the S11 review (not search/)."""
import json, numpy as np, warnings
from scipy.ndimage import median_filter, gaussian_filter
from scipy.optimize import minimize
from astropy.wcs import WCS
from astropy.io import fits
warnings.filterwarnings('ignore')
D = '/home/user/s11data/'
SIG = 0.85

def load_raw(tag, xlo, xhi, binh=1.0, inject=None, keep_stray=True):
    """returns dict: t (bin mid BTJD), cube (nb, ny, nx) raw binned, y0, xlo, wcs. inject: function(frame_t0, frame_t1, sub, y0, xlo) adds in place."""
    meta = json.load(open(D + tag + '_meta.json'))
    mm = np.load(D + tag + '_band.npy', mmap_mode='r')
    fr = meta['frames']
    t = np.array([f['t'] for f in fr]); q = np.array([f['q'] for f in fr])
    ok = (q & ~(2048 | 4096)) == 0 if keep_stray else q == 0
    r_stray = (q & (2048 | 4096)) != 0
    k = np.floor((t - t[0]) / (binh / 24.)).astype(int)
    tb, cube, nf, sl = [], [], [], []
    for kk in np.unique(k[ok]):
        idx = np.where(ok & (k == kk))[0]
        acc = np.zeros((mm.shape[1], xhi - xlo), 'f8')
        for i in idx:
            sub = np.array(mm[i, :, xlo:xhi], 'f4')
            if inject is not None: inject(fr[i]['tstart'], fr[i]['tstop'], sub, meta['y0'], xlo)
            acc += sub
        cube.append((acc / len(idx)).astype('f4')); tb.append(t[idx].mean()); nf.append(len(idx)); sl.append(bool(r_stray[idx].any()))
    hdr = fits.Header.fromstring(meta['hdr'], sep='\n')
    return dict(t=np.array(tb), cube=np.array(cube), y0=meta['y0'], xlo=xlo, wcs=WCS(hdr), stray=np.array(sl), nf=np.array(nf), nq=int((~ok).sum()), nframes=len(fr), hdr=hdr)

def sky_sub(cube, cell=32):
    nb, ny, nx = cube.shape
    nc = nx // cell
    med = np.nanmedian(cube[:, :, :nc * cell].reshape(nb, ny, nc, cell), axis=(1, 3))  # nb, nc
    xc = (np.arange(nc) + 0.5) * cell
    out = np.empty_like(cube)
    xs = np.arange(nx)
    for b in range(nb):
        out[b] = cube[b] - np.interp(xs, xc, med[b])[None, :]
    return out

def sky_sub2(cube, cell=32):
    """2-D cell medians (cell x cell), bilinear."""
    nb, ny, nx = cube.shape
    ncy, ncx = ny // cell, nx // cell
    med = np.nanmedian(cube[:, :ncy * cell, :ncx * cell].reshape(nb, ncy, cell, ncx, cell), axis=(2, 4))
    yc = np.clip((np.arange(ny) + .5) / cell - .5, 0, ncy - 1); xc = np.clip((np.arange(nx) + .5) / cell - .5, 0, ncx - 1)
    yi = np.minimum(yc.astype(int), ncy - 2); xi = np.minimum(xc.astype(int), ncx - 2); fy = (yc - yi)[:, None]; fx = (xc - xi)[None, :]
    out = np.empty_like(cube)
    for b in range(nb):
        m = med[b]
        out[b] = cube[b] - (m[yi][:, xi] * (1 - fy) * (1 - fx) + m[yi + 1][:, xi] * fy * (1 - fx) + m[yi][:, xi + 1] * (1 - fy) * fx + m[yi + 1][:, xi + 1] * fy * fx)
    return out

def clean(r, win_days=1.0, pct=97, clip=5.0, smooth=4.0):
    """Version 2 (see RULES.md amendment). Adds res, num, den, sp, st, wpix, mask."""
    from scipy.ndimage import binary_dilation
    t = r['t']; c = sky_sub2(r['cube'])
    r['sky'] = c
    dt = np.median(np.diff(t))
    w = int(round(2 * win_days / dt)) | 1
    gaps = np.where(np.diff(t) > 0.5)[0]
    edges = [0] + list(gaps + 1) + [len(t)]
    res = np.empty_like(c)
    for a, b in zip(edges[:-1], edges[1:]):
        res[a:b] = c[a:b] - median_filter(c[a:b], size=(min(w, (b - a) | 1), 1, 1), mode='reflect')
    def scales(res, good=None):
        sp = 1.4826 * np.median(np.abs(res), axis=0) + 1e-6
        st = 1.4826 * np.median(np.abs(res / sp), axis=(1, 2))
        return sp, st
    sp, st = scales(res)
    st3 = st[:, None, None]
    bad = np.abs(res) > clip * sp[None] * st3
    k = np.ones((1, 3, 3), bool)
    bad = binary_dilation(bad, structure=k)
    # masked gaussian smoothing of the residual, removed per bin (fast-changing smooth light)
    for b in range(len(t)):
        g = (~bad[b]).astype('f4')
        sm = gaussian_filter(res[b] * g, smooth, mode='nearest') / np.maximum(gaussian_filter(g, smooth, mode='nearest'), 0.05)
        res[b] -= sm
    sp, st = scales(res); st3 = st[:, None, None]
    bad = binary_dilation(np.abs(res) > clip * sp[None] * st3, structure=k)
    wpix = (sp <= np.percentile(sp, pct)).astype('f4')
    num = np.empty_like(res); den = np.empty_like(res)
    g2norm = 1.0 / (4 * np.pi * SIG ** 2)
    for b in range(len(t)):
        iv = wpix * (~bad[b]) / (sp * st[b]) ** 2
        num[b] = gaussian_filter(res[b] * iv, SIG, mode='constant')
        den[b] = gaussian_filter(iv, SIG / np.sqrt(2), mode='constant') * g2norm
    r.update(res=res, num=num, den=den, sp=sp, st=st, wpix=wpix, bad=bad)
    return r

def par_term(r, x, y, dist, geo):
    """pixel displacement (dx, dy)(t) for P=1 at raw pixel (x,y), distance dist au. geo: array t,x,y,z (au, geocentric ICRF)."""
    w = r['wcs']
    ra, de = w.all_pix2world([[x, y]], 0)[0]
    a, d = np.radians(ra), np.radians(de)
    e = np.array([-np.sin(a), np.cos(a), 0.]); n = np.array([-np.sin(d) * np.cos(a), -np.sin(d) * np.sin(a), np.cos(d)])
    g = np.array([np.interp(r['t'], geo[:, 0], geo[:, i]) for i in (1, 2, 3)]).T
    dE = -(g @ e) / dist; dN = -(g @ n) / dist  # radians
    h = 0.01
    p0 = w.all_world2pix([[ra, de], [ra + h / np.cos(d), de], [ra, de + h]], 0)
    J = np.array([(p0[1] - p0[0]) / np.radians(h), (p0[2] - p0[0]) / np.radians(h)]).T  # d(x,y)/d(E,N) px per rad
    dp = (J @ np.vstack([dE, dN])).T
    return dp, (ra, de), J

def track(r, p, tref, par=None, P=0.0):
    """p = x0,y0,vx,vy,ax,ay in raw pixel coords (0-based)."""
    dt = r['t'] - tref
    x = p[0] + p[2] * dt + 0.5 * p[4] * dt ** 2
    y = p[1] + p[3] * dt + 0.5 * p[5] * dt ** 2
    if par is not None and P != 0: x = x + P * par[:, 0]; y = y + P * par[:, 1]
    return x, y

def interp(a, x, y, r):
    """bilinear sample of a[b] at raw pixel (x[b], y[b]); returns values and inside mask."""
    xx = x - r['xlo']; yy = y - r['y0']
    nb, ny, nx = a.shape
    ins = (xx >= 3) & (xx < nx - 4) & (yy >= 3) & (yy < ny - 4)
    xi = np.clip(np.floor(xx).astype(int), 0, nx - 2); yi = np.clip(np.floor(yy).astype(int), 0, ny - 2)
    fx = xx - xi; fy = yy - yi; b = np.arange(nb)
    v = a[b, yi, xi] * (1 - fx) * (1 - fy) + a[b, yi, xi + 1] * fx * (1 - fy) + a[b, yi + 1, xi] * (1 - fx) * fy + a[b, yi + 1, xi + 1] * fx * fy
    return v, ins

def stack(r, x, y, sel=None):
    n, ins = interp(r['num'], x, y, r); d, _ = interp(r['den'], x, y, r)
    if sel is not None: ins = ins & sel
    S = n[ins].sum(); Dn = d[ins].sum()
    return S, Dn

def raw_sn(r, x, y, sel=None):
    S, Dn = stack(r, x, y, sel)
    return S / np.sqrt(Dn) if Dn > 0 else 0.0

def calib(r, x, y, n=2000, seed=1, excl=15):
    """spread of raw S/N over random parallel tracks."""
    rng = np.random.default_rng(seed)
    ny, nx = r['num'].shape[1:]
    out = []
    xr = (r['xlo'] + 5 - x.min(), r['xlo'] + nx - 5 - x.max()); yr = (r['y0'] + 5 - y.min(), r['y0'] + ny - 5 - y.max())
    while len(out) < n:
        dx = rng.uniform(*xr) if xr[1] > xr[0] else rng.uniform(-200, 200); dy = rng.uniform(*yr) if yr[1] > yr[0] else rng.uniform(-40, 40)
        if abs(dx) < excl and abs(dy) < excl: continue
        out.append(raw_sn(r, x + dx, y + dy))
    out = np.array(out)
    return 1.4826 * np.median(np.abs(out - np.median(out))), np.median(out), out

def fit(r, p0, tref, par=None, P=0.0, quad=True):
    sc = np.array([1, 1, 0.05, 0.05, 0.01, 0.01]) if quad else np.array([1, 1, 0.05, 0.05])
    p0 = np.array(p0, float)
    def f(u):
        p = p0.copy(); p[:len(sc)] = p0[:len(sc)] + u * sc
        return -raw_sn(r, *track(r, p, tref, par, P))
    best = None
    u0 = np.zeros(len(sc))
    for it in range(3):
        o = minimize(f, u0, method='Nelder-Mead', options=dict(xatol=0.02, fatol=0.005, maxiter=3000, initial_simplex=np.vstack([u0, u0 + np.eye(len(sc)) * (1.0 if it == 0 else 0.3)])))
        u0 = o.x
    p = p0.copy(); p[:len(sc)] = p0[:len(sc)] + o.x * sc
    return p, -o.fun

def shift_add(r, x, y, half=10, arr='res', sel=None):
    """weighted shift-and-add image (inverse-variance weights per bin), nearest-pixel + bilinear resample onto a 0.5 px grid."""
    a = r[arr]; nb = a.shape[0]
    os_ = 2; n = 2 * half * os_ + 1
    gy, gx = np.mgrid[0:n, 0:n]; ox = (gx - half * os_) / os_; oy = (gy - half * os_) / os_
    img = np.zeros((n, n)); wt = np.zeros((n, n))
    b = np.arange(nb)
    for i in b:
        if sel is not None and not sel[i]: continue
        xx = x[i] - r['xlo'] + ox; yy = y[i] - r['y0'] + oy
        if xx.min() < 1 or yy.min() < 1 or xx.max() > a.shape[2] - 2 or yy.max() > a.shape[1] - 2: continue
        xi = np.floor(xx).astype(int); yi = np.floor(yy).astype(int); fx = xx - xi; fy = yy - yi
        def samp(A): return A[yi, xi] * (1 - fx) * (1 - fy) + A[yi, xi + 1] * fx * (1 - fy) + A[yi + 1, xi] * (1 - fx) * fy + A[yi + 1, xi + 1] * fx * fy
        w = samp(r['wpix'] / r['sp'] ** 2) / r['st'][i] ** 2
        img += samp(a[i]) * w; wt += w
    return img / np.maximum(wt, 1e-12)
