"""Gaia DR3 stars of a field, tie of a chip to them (linear), and measuring of one source. Used for all cameras (first program)."""
import os, io, csv, time, requests, numpy as np
S = os.environ['S']; os.makedirs(S + '/gaia', exist_ok=True); UA = {'User-Agent': 'astro-research-client/1.0'}
def gaia(ra, de, r=.2):
    """ra dec pmra pmdec G at 2016.0; ESA archive, else VizieR."""
    f = f'{S}/gaia/{ra:.2f}_{de:.2f}_{r}.npy'
    if os.path.exists(f): return np.load(f)
    near = [(np.hypot((float(q[0]) - ra) * np.cos(np.radians(de)), float(q[1]) - de), g) for g in os.listdir(S + '/gaia') for q in [g[:-4].split('_')]]        # p4-1: Gaia refuses many requests; a table whose center is within 0.1 deg serves
    if near and min(near)[0] < .1: return np.load(S + '/gaia/' + min(near)[1])
    q = f"SELECT ra,dec,pmra,pmdec,phot_g_mean_mag FROM gaiadr3.gaia_source WHERE 1=CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',{ra:.5f},{de:.5f},{r})) AND phot_g_mean_mag BETWEEN 15 AND 20.8 AND pmra IS NOT NULL"; q2 = f"SELECT RA_ICRS,DE_ICRS,pmRA,pmDE,Gmag FROM \"I/355/gaiadr3\" WHERE 1=CONTAINS(POINT('ICRS',RA_ICRS,DE_ICRS),CIRCLE('ICRS',{ra:.5f},{de:.5f},{r})) AND Gmag BETWEEN 15 AND 20.8 AND pmRA IS NOT NULL"; e = ''
    for k in range(4):                                      # one server at a time, with pauses; ESA first
        u, s = (('https://gea.esac.esa.int/tap-server/tap/sync', q), ('https://tapvizier.cds.unistra.fr/TAPVizieR/tap/sync', q2))[k == 2]
        try:
            r = requests.post(u, data=dict(REQUEST='doQuery', LANG='ADQL', FORMAT='csv', QUERY=s), headers=UA, timeout=60); t = r.text; r.raise_for_status(); G = np.array([[float(v) for v in r] for r in list(csv.reader(io.StringIO(t)))[1:]])
            if len(G) > 3: np.save(f, G); return G
            e += ' few rows'
        except Exception as x: e += f' {k}: ' + repr(x)[:80]; time.sleep(3 + 4 * k)
    raise RuntimeError('gaia ' + e)
def base(x, y, nx, ny, deg):
    x, y = (np.atleast_1d(x) - nx / 2) / 1000, (np.atleast_1d(y) - ny / 2) / 1000; h = [np.ones(len(x)), x, y]
    if deg > 1: h += [x * x, x * y, y * y]
    if deg > 2: h += [x**3, x * x * y, x * y * y, y**3]
    return np.stack(h, 1)
def tie(C, G=None, snr=100, deg=1):
    """Fits (Gaia - WCS) in arcsec as a plane over the chip. Sets C.B, C.k (stars used), C.s (scatter per axis), and returns them."""
    ny, nx = C.a.shape; a0, d0 = C.sky0(nx / 2, ny / 2); G = gaia(round(a0, 2), round(d0, 2)) if G is None else G; dt = 2000 + (C.mjd - 51544.5) / 365.25 - 2016.; gd = G[:, 1] + G[:, 3] * dt / 3.6e6; gr = G[:, 0] + G[:, 2] * dt / 3.6e6 / np.cos(np.radians(gd)); C.G_ = np.c_[gr, gd, G[:, 4]]; xy = C.pix0(gr, gd); shift = np.zeros(2); R = []; from scipy.ndimage import maximum_filter
    for rad in (12, 3):                                     # first a wide search for the common shift, then the fit
        R = []
        for (x, y), r, d in zip(xy + shift, gr, gd):
            if not (20 < x < nx - 20 and 20 < y < ny - 20): continue
            i, j = int(x), int(y); b = np.nan_to_num(C.sn[j - rad:j + rad + 1, i - rad:i + rad + 1], nan=-9)
            if b.shape != (2 * rad + 1, 2 * rad + 1): continue
            q = np.unravel_index(b.argmax(), b.shape); f = C.fit(i + q[1] - rad, j + q[0] - rad)
            if f and b.max() > snr * .4 and abs(f['sig'] / C.sig - 1) < .3 and f['flux'] / C.rms > snr: R.append([f['x'] - x, f['y'] - y, f['x'], f['y'], r, d, f['flux']])
        R = np.array(R)
        if len(R) < 5: raise RuntimeError('few stars %d' % len(R))
        if rad == 12:                                       # densest place of the shifts
            n = [(np.hypot(*(R[:, :2] - p).T) < 2).sum() for p in R[:, :2]]; p = R[int(np.argmax(n)), :2]; shift = np.median(R[np.hypot(*(R[:, :2] - p).T) < 2, :2], 0)
    sk = np.array([C.sky0(x, y) for x, y in R[:, 2:4]]); D = np.c_[((R[:, 4] - sk[:, 0] + 180) % 360 - 180) * np.cos(np.radians(d0)), R[:, 5] - sk[:, 1]] * 3600; H = base(R[:, 2], R[:, 3], nx, ny, deg); C.deg = deg; k = np.hypot(*(D - np.median(D, 0)).T) < 1.5
    for _ in range(8): B = np.linalg.lstsq(H[k], D[k], rcond=None)[0]; r = D - H @ B; s = 1.4826 * np.median(abs(r[k]), 0) + 5e-3; k = (abs(r) < 3 * s).all(1)
    C.B, C.nt, C.s, C.Hi, C.d0 = B, int(k.sum()), s, np.linalg.inv(H[k].T @ H[k]), d0; return C.nt, s, B[0]
def patch(C):
    """After tie(): C.sky and C.pix work in Gaia's frame."""
    ny, nx = C.a.shape; h = lambda x, y: base(x, y, nx, ny, C.deg)[0] @ C.B / 3600
    def sky(x, y): a, d = C.sky0(x, y); c = h(x, y); return a + c[0] / np.cos(np.radians(C.d0)), d + c[1]
    def pix(ra, de):
        ra, de = np.atleast_1d(ra).astype(float), np.atleast_1d(de).astype(float); p = C.pix0(ra, de)
        for _ in range(3): c = base(p[:, 0], p[:, 1], nx, ny, C.deg) @ C.B / 3600; p = C.pix0(ra - c[:, 0] / np.cos(np.radians(C.d0)), de - c[:, 1])
        return p
    C.sky, C.pix = sky, pix; return C
def prealign(d, bad, w, mjd, G, px, reach=90):
    """Common shift of the header's sky map against Gaia, from all pair offsets up to reach arcsec; returns a map with moved CRPIX."""
    import sep; b = sep.Background(d.astype('f4').copy(order='C'), mask=bad, bw=128, bh=128); a = d.astype('f4') - b.back(); a[bad] = 0; o = sep.extract(a.copy(order='C'), 12., err=b.globalrms, mask=bad, minarea=6); o = o[np.argsort(-o['flux'])][:250]; dt = 2000 + (mjd - 51544.5) / 365.25 - 2016.; ny, nx = d.shape
    xy = w.all_world2pix(np.c_[G[:, 0] + G[:, 2] * dt / 3.6e6 / np.cos(np.radians(G[:, 1])), G[:, 1] + G[:, 3] * dt / 3.6e6], 0); k = (xy[:, 0] > -200) & (xy[:, 0] < nx + 200) & (xy[:, 1] > -200) & (xy[:, 1] < ny + 200) & (G[:, 4] < 20); xy = xy[k][np.argsort(G[k, 4])][:300]
    D = (np.c_[o['x'], o['y']][:, None] - xy[None]).reshape(-1, 2); r = reach / px; D = D[(abs(D) < r).all(1)]; bn = np.arange(-r, r + 3, 3.); H = np.histogram2d(D[:, 0], D[:, 1], [bn, bn])[0]; from scipy.ndimage import uniform_filter; Q = uniform_filter(H, 2) * 4; q = np.unravel_index(Q.argmax(), Q.shape); c = np.array([bn[q[0]], bn[q[1]]]); near = np.hypot(*(D - c).T) < 5; s = np.median(D[near], 0); n = int((np.hypot(*(D - s).T) < 2.5).sum()); w = w.deepcopy(); w.wcs.crpix = w.wcs.crpix + s; return w, s, n, float(np.median(Q[Q > 0]))
def width(C, G):
    """Star width (pixels) from Gaia stars; needed where the chip has few bright stars."""
    dt = 2000 + (C.mjd - 51544.5) / 365.25 - 2016.; xy = C.pix(G[:, 0] + G[:, 2] * dt / 3.6e6 / np.cos(np.radians(G[:, 1])), G[:, 1] + G[:, 3] * dt / 3.6e6); ny, nx = C.a.shape; v = []
    for x, y in xy:
        if not (25 < x < nx - 25 and 25 < y < ny - 25): continue
        i, j = int(x), int(y); b = np.nan_to_num(C.sn[j - 12:j + 13, i - 12:i + 13], nan=-9); q = np.unravel_index(b.argmax(), b.shape); f = C.fit(i + q[1] - 12, j + q[0] - 12)
        if f and b.max() > 40 and f['ratio'] < 1.25 and f['chi'] > 0: v.append(f['sig'])
    v = np.array(v); return float(np.median(v[abs(v / np.median(v) - 1) < .25])) if len(v) >= 3 else None
def prepare(C, G=None, snr=100, deg=1): C.sky0, C.pix0 = C.sky, C.pix; tie(C, G, snr, deg); return patch(C)
def binned(d, bad, w, n=2):
    """n x n sums, with the map of the sky made to fit."""
    ny, nx = (np.array(d.shape) // n) * n; s = lambda a: a[:ny, :nx].reshape(ny // n, n, nx // n, n).sum((1, 3)); return s(np.where(bad, 0, d).astype(float)).astype(np.float32), s(bad.astype(int)) > 0, w.slice((slice(None, None, n), slice(None, None, n)))
def make(name, d, bad, w, exp, mjd, zp, px, gain, n=1, snr=100, G=None, deg=1):
    """Chip with measured star width, tied to Gaia. Gain stays in electrons per unit of the data."""
    if n > 1: d, bad, w = binned(d, bad, w, n); px *= n
    import imgs; C = imgs.Arr(name, d, bad, w, exp, mjd, zp, px, gain); G = gaia(*[round(float(v), 2) for v in C.sky(d.shape[1] / 2, d.shape[0] / 2)]) if G is None else G; w, pre, npre, _ = prealign(d, bad, w, mjd, G, px); C.w = w; q = width(C, G)
    if q: C = imgs.Arr(name, d, bad, w, exp, mjd, zp, px, gain, q)
    C.pre, C.npre = pre, npre
    return prepare(C, G, snr, deg)
def measure(C, x, y, band, floor=None):
    """Gaussian of the chip's star width at a place: sky place, S/N, magnitude, width, error per axis (rule of arcs/RULES.md)."""
    f = C.fit(x, y); ny, nx = C.a.shape
    if not f: return None
    a, d = C.sky(f['x'], f['y']); i, j = int(round(f['x'])), int(round(f['y'])); b = C.sn[max(j - 1, 0):j + 2, max(i - 1, 0):i + 2]
    if not np.isfinite(b).any(): return None
    sn = float(np.nanmax(b)); h = base(f['x'], f['y'], nx, ny, C.deg)[0]; t = C.s * np.sqrt(h @ C.Hi @ h); ce = 1.15 * C.sig * C.px / max(sn, 1); er = np.sqrt(ce**2 + t**2 + (floor or (.04 if band in 'ug' else .02))**2)
    return dict(ra=float(a), dec=float(d), sn=round(sn, 1), mag=round(float(C.zp - 2.5 * np.log10(max(sn, .1) * C.sd / C.flux1 / C.exp)), 2), width=round(f['sig'] / C.sig, 2), ratio=round(f['ratio'], 2), rms=[round(float(v), 3) for v in er], x=round(f['x'], 1), y=round(f['y'], 1), n_gaia=C.nt)
