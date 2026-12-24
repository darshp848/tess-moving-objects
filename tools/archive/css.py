"""One-night stacks of Mt Lemmon (G96) and Bok (V00) images from the PDS Small Bodies Node (cutouts, no account).
Every flux is a fit of the star shape at a fixed place of the sky. The light that is always there is measured the same way in images of other nights and subtracted."""
import os, io, sys, json, time, hashlib, warnings, numpy as np, requests, meas; from astropy.io import fits; from astropy.wcs import WCS; from astropy.time import Time; from scipy.optimize import least_squares; from scipy.ndimage import median_filter; from concurrent.futures import ThreadPoolExecutor
warnings.filterwarnings('ignore'); DIR = '/tmp/claude-0/s/710951617327/scratchpad/css/'; os.makedirs(DIR, exist_ok=True); H = 6; oy, ox = np.mgrid[-H:H + 1, -H:H + 1]; SUB = (np.arange(3) - 1) / 3.
import threading; _loc = threading.local()
def sess():
    if not hasattr(_loc, 's'): _loc.s = requests.Session()
    return _loc.s
import fcntl, contextlib
@contextlib.contextmanager
def slot(n=int(os.environ.get("CSS_SLOTS", 3))):     # never more than n requests at once from all processes together
    fs = [open(f'{DIR}slot{i}', 'w') for i in range(n)]; got = None
    while got is None:
        for f in fs:
            try: fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB); got = f; break
            except OSError: pass
        else: time.sleep(.05)
    try: yield
    finally: [f.close() for f in fs]
def fetch(url, ra, de, size=10.):
    f = DIR + hashlib.md5(f'{url}{ra:.4f}{de:.4f}{size}'.encode()).hexdigest()[:16] + '.fits'
    if os.path.exists(f): return f
    for k in range(5):
        try:
            with slot(): z = sess().get(url, params=dict(ra=f'{ra:.5f}', dec=f'{de:.5f}', size=f'{size:.2f}arcmin', format='fits'), timeout=90)
            if z.ok and z.content[:6] == b'SIMPLE': open(f + '.p', 'wb').write(z.content); os.replace(f + '.p', f); return f
        except requests.RequestException: pass
        time.sleep(2 + 3 * k)
    return None
def moffat(dx, dy, p):
    fw, be, e1, e2 = p; a = fw / 2 / np.sqrt(2 ** (1 / be) - 1); r2 = (dx * dx * (1 + e1) + dy * dy * (1 - e1) + 2 * e2 * dx * dy) / a ** 2; return (1 + r2) ** -be
def psf(dx, dy, p):
    s = 0.
    for u in SUB:
        for v in SUB: s = s + moffat(dx + u, dy + v, p)
    return s / 9 * (p[1] - 1) / (np.pi * (p[0] / 2 / np.sqrt(2 ** (1 / p[1]) - 1)) ** 2) * np.sqrt(max(1 - p[2] ** 2 - p[3] ** 2, .1))
class Img:
    def __init__(s, f, jd):
        h = fits.open(f)[0]; s.a = h.data.astype(float); s.h = h.header; s.w = WCS(h.header); s.jd = jd; ny, nx = s.a.shape; s.bad = (s.a > 55000) | (s.a <= 0); s.ok = False
        if min(nx, ny) < 80: s.why = 'small'; return
        s.bg = median_filter(s.a[::3, ::3], 15, mode='nearest').repeat(3, 0).repeat(3, 1)[:ny, :nx]; d = s.a - s.bg; s.sd = 1.4826 * np.median(abs(d - np.median(d))); s.d = d - np.median(d[abs(d) < 3 * s.sd]); s.gain = float(s.h.get('GAIN', 2.6)); c = np.ravel(s.w.all_pix2world(nx / 2, ny / 2, 0)); s.G = G = GA(*c)
        yr = (jd - 2457389.) / 365.25; gr, gd = G[:, 0] + G[:, 2] * yr / 3.6e6 / np.cos(np.radians(G[:, 1])), G[:, 1] + G[:, 3] * yr / 3.6e6; s.gr, s.gd = gr, gd; X, Y = s.w.all_world2pix(gr, gd, 0); s.dx = s.dy = 0.
        from scipy.spatial import cKDTree
        T = cKDTree(np.c_[X, Y]); g = G[:, 4]; k = [i for i in np.where((X > H + 3) & (X < nx - H - 4) & (Y > H + 3) & (Y < ny - H - 4) & (g > 14.8) & (g < 19.2) & (G[:, 6] < 1.4))[0] if all(j == i or g[j] > g[i] + 3.5 for j in T.query_ball_point([X[i], Y[i]], 9))]
        k = sorted(k, key=lambda i: g[i])[:70]
        if len(k) < 6: s.why = f'{len(k)} stars'; return
        s.p = np.array([float(s.h.get('FWHM_MED', 2.) or 2.), 3., 0., 0.]); st = []
        for i in k:
            u, v = int(round(X[i])), int(round(Y[i])); q = s.d[v - H:v + H + 1, u - H:u + H + 1]; b = s.bad[v - H:v + H + 1, u - H:u + H + 1]
            if not b.any(): st.append((i, q, X[i] - u, Y[i] - v))
        def res(t, L, out=False):
            r = []; o = []
            for i, q, x, y in L:
                P = psf(ox - x - t[4], oy - y - t[5], t[:4]); sg = np.sqrt(s.sd ** 2 + np.clip(q, 0, None) / s.gain + (.03 * np.clip(q, 0, None)) ** 2); A = np.stack([(P / sg).ravel(), (1 / sg).ravel()], 1); c = np.linalg.lstsq(A, (q / sg).ravel(), rcond=None)[0]; z = (q - c[0] * P - c[1]) / sg; r.append(z.ravel()); o.append((i, c[0], np.sqrt((z ** 2).mean())))
            return o if out else np.concatenate(r)
        for it in range(3):
            if len(st) < 6: s.why = 'few stars'; return
            z = least_squares(res, np.r_[s.p, s.dx, s.dy], args=(st,), bounds=([.8, 1.3, -.6, -.6, -4, -4], [8, 12, .6, .6, 4, 4]), loss='soft_l1', max_nfev=25); s.p, (s.dx, s.dy) = z.x[:4], z.x[4:]; o = res(z.x, st, True); c = np.array([v[2] for v in o]); lim = max(1.6, 2.2 * np.median(c)); st = [t for t, v in zip(st, c) if v < lim]
        o = res(np.r_[s.p, s.dx, s.dy], st, True); m = np.array([[g[i] + 2.5 * np.log10(max(f, 1e-9)), G[i, 5]] for i, f, _ in o]); s.zp = float(np.median(m[:, 0])); s.nst = len(o); s.zpsd = float(1.4826 * np.median(abs(m[:, 0] - s.zp))); D = []
        for i, q, x, y in st:   # places of single stars: scatter of the tie
            g_ = least_squares(lambda t: res(np.r_[s.p, t], [(i, q, x, y)]), [s.dx, s.dy], max_nfev=8).x; D.append(g_)
        D = np.array(D); s.tie = 1.4826 * np.median(abs(D - np.median(D, 0)), 0) / np.sqrt(len(D)); s.scale = float(np.sqrt(abs(np.linalg.det(s.w.pixel_scale_matrix))) * 3600); s.ok = True; s.why = ''; s.m5 = s.zp - 2.5 * np.log10(5 * s.sd / np.sqrt((psf(ox, oy, s.p) ** 2).sum()))
    def table(s, wide, fx, fy, n=20):
        if not hasattr(s, 'T'): s.T = {}
        if wide not in s.T: p = s.p.copy(); p[0] *= wide; g = np.arange(-(H + 1) * n, (H + 1) * n + 1) / n; s.T[wide] = psf(g[None, :], g[:, None], p)
        T = s.T[wide]; k = (H + 1) * n; r = np.arange(-H, H + 1) * n; ix, iy = k + r[None, :] - np.round(fx * n).astype(int)[:, None], k + r[None, :] - np.round(fy * n).astype(int)[:, None]; return T[iy[:, :, None], ix[:, None, :]]
    def flux(s, ra, de, wide=1.):
        """Star-shape flux (in units of a source of G 22) and its error at places (arrays)."""
        ra, de = np.ravel(ra), np.ravel(de); X, Y = s.w.all_world2pix(ra, de, 0); X, Y = X + s.dx, Y + s.dy; u, v = np.round(X).astype(int), np.round(Y).astype(int); ny, nx = s.a.shape; ok = (u > H) & (u < nx - H - 1) & (v > H) & (v < ny - H - 1); u, v = np.where(ok, u, H), np.where(ok, v, H); X, Y = np.where(ok, X, u), np.where(ok, Y, v); I = (v[:, None, None] + oy, u[:, None, None] + ox); q = s.d[I]; b = s.bad[I]; p = s.p.copy(); p[0] *= wide
        P = psf(ox[None] - (X - u)[:, None, None], oy[None] - (Y - v)[:, None, None], p) if len(X) < 60 else s.table(wide, X - u, Y - v); W = ~b / s.sd ** 2; n = (P * P * W).sum((1, 2)); f = (P * q * W).sum((1, 2)) / np.maximum(n, 1e-30); full = (P * ~b).sum((1, 2)) / P.sum((1, 2)); k = 10 ** (.4 * (22 - s.zp)) if False else 10 ** (-.4 * (s.zp - 22)); f, e = f * k, k / np.sqrt(np.maximum(n, 1e-30)); return np.where(ok & (full > .8), f, np.nan), np.where(ok & (full > .8), e, np.nan)
_g = {}
def gaia(ra, de, r=.15):
    f = f'{DIR}../gaia_{ra:.3f}_{de:+.3f}_{r}.npy'
    if os.path.exists(f): return np.load(f)
    for k in range(3):     # same table (Gaia DR3, I/355/gaiadr3) at the Harvard copy of VizieR: 3 s instead of up to 50 s
        try:
            z = sess().get(f'https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=I/355/gaiadr3&-c={ra:.4f}{de:+.4f}&-c.rm={r*60:.1f}&-out=RA_ICRS,DE_ICRS,pmRA,pmDE,Gmag,BP-RP,RUWE&-out.max=50000&Gmag=%3C21', timeout=40); a = np.array([[float(x) if x.strip() else np.nan for x in l.split('\t')] for l in z.text.splitlines() if l[:1].isdigit() and l.count('\t') == 6])
            if len(a) > 3: a = a[np.isfinite(a[:, 2])]; np.save(f, a); return a
        except (requests.RequestException, ValueError): pass
        time.sleep(2)
    return meas.gaia(ra, de, r)
def GA(r, d):
    for (a, b), v in _g.items():
        if np.hypot((a - r) * np.cos(np.radians(d)), b - d) < .03: return v
    _g[(r, d)] = v = gaia(round(r, 2), round(d, 2)); return v
from css_dates import fix     # header dates that are one day off
def listing(ra, de, a, b, src='catalina_lemmon', rad=.5):
    for k in range(5):
        try:
            z = requests.get('https://catch-api.astro.umd.edu/fixed', params=dict(ra=f'{ra:.5f}', dec=f'{de:.5f}', sources=src, start_date=a, stop_date=b, radius=rad, intersection_type='ImageContainsArea'), timeout=90)
            if z.ok: return [dict(jd_mid=fix((v['mjd_start'] + v['mjd_stop']) / 2 + 2400000.5, v['product_id']), cutout=v['cutout_url'].split('?')[0], product=v['product_id']) for v in z.json()['data']]
        except (requests.RequestException, ValueError, KeyError): pass
        time.sleep(2 + 3 * k)
    return []
NT = int(os.environ.get('CSS_THREADS', 2)); NZ = int(os.environ.get('CSS_NZ', 1000))
_ex = ThreadPoolExecutor(NT)
def loadall(L, ra, de, n=NT):
    for ex in (_ex,): F = list(ex.map(lambda v: fetch(v['cutout'], ra, de), L))
    out = []
    for f, v in zip(F, L):
        if f is None: continue
        try: m = Img(f, v['jd_mid'])
        except Exception as e: print('   image failed', v['product'][-32:], repr(e)[:90]); continue
        m.name = v['product'].split(':')[-1]; out.append(m)
    return out
def off(ra, de, e, n): return ra + np.asarray(e) / 3600 / np.cos(np.radians(de)), de + np.asarray(n) / 3600
def night(L, P, where, src='catalina_lemmon', nref=14, rad=1.0, step=.25, nc=1000, seed=1, verbose=1, refs=True, save=None):
    """L: images of the night; P: list of (ra, de) predicted, one per image; where(jd array) -> object's ra, de for choosing the other nights."""
    r0, d0 = np.mean([p[0] for p in P]), np.mean([p[1] for p in P]); M = loadall(L, r0, d0); PP = {round(v['jd_mid'], 6): p for v, p in zip(L, P)}; M = [m for m in M if m.ok]
    if len(M) < 2: return dict(state='fewer than 2 good images', n=len(M))
    best = min(m.sd * 10 ** (-.4 * m.zp) for m in M); jd = np.mean([m.jd for m in M]); C = listing(r0, d0, '2019-11-20', '2026-11-01', src) if refs else []; J = np.array([c['jd_mid'] for c in C]); r, d = where(J) if len(J) else ([], []); far = [c for c, x, y in zip(C, r, d) if np.hypot((x - r0) * np.cos(np.radians(d0)), y - d0) * 3600 > 25 and abs(c['jd_mid'] - jd) > .6]
    far.sort(key=lambda c: abs(c['jd_mid'] - jd)); R = loadall(far[:nref], r0, d0); R = [m for m in R if m.ok]; med = np.median([m.m5 for m in M]); R = [m for m in R if m.m5 > med - .8]
    if len(R) < 4 and refs: return dict(state='fewer than 4 images of other nights', n=len(M), nref=len(R))
    g = np.arange(-rad, rad + 1e-9, step); GX, GY = [q.ravel() for q in np.meshgrid(g, g)]; k = np.hypot(GX, GY) <= rad + 1e-9; GX, GY = GX[k], GY[k]
    rng = np.random.default_rng(seed); a, t = rng.uniform(20, 240, 6 * nc), rng.uniform(0, 2 * np.pi, 6 * nc); CE, CN = np.r_[0, a * np.cos(t)], np.r_[0, a * np.sin(t)]; G = M[0].G; gm = G[:, 4]; rr = np.where(gm < 17, 6 + 3 * (17 - gm), np.where(gm < 20, 5., 4.)); ce, cn = off(r0, d0, CE, CN); keep = np.ones(len(CE), bool)
    for i in range(len(G)): keep &= np.hypot((ce - M[0].gr[i]) * np.cos(np.radians(d0)), cn - M[0].gd[i]) * 3600 > rr[i]
    def comb(I, off_e, off_n, pl, wide=1.):
        each = []
        for m in I: p = pl(m); q = off(p[0], p[1], off_e, off_n); each.append(m.flux(*q, wide))
        A, B = np.array([a for a, _ in each]), np.array([b for _, b in each]); W = np.where(np.isfinite(A), 1 / B ** 2, 0)
        if len(I) >= 3: W = np.where((A - np.nanmedian(A, 0)) / B > 4.5, 0, W)     # satellite trail, cosmic ray or asteroid in one image
        w = W.sum(0); s = (np.where(W > 0, A, 0) * W).sum(0); return s / np.maximum(w, 1e-30), np.where(w > 0, 1 / np.sqrt(np.maximum(w, 1e-30)), np.nan), each
    fr, er, _ = comb(R, CE, CN, lambda m: (r0, d0)) if R else (np.zeros(len(CE)), np.ones(len(CE)), 0); blank = np.abs(fr / er) < 3.5; own_static = float(fr[0] / er[0]); own_star = not keep[0]; ii = np.where(keep & blank)[0]; ii = ii[ii > 0][:nc]
    pl = lambda m: PP[round(m.jd, 6)]
    def stack(e, n, wide=1.):
        f, s, each = comb(M, e, n, pl, wide); b, t, _ = comb(R, e, n, lambda m: (r0, d0), wide) if R else (np.zeros(len(e)), np.zeros(len(e)), 0); return f - b, np.hypot(s, t), each, b, t
    f, s, *_ = stack(CE[ii], CN[ii]); cf, cs = f, s; ns = float(1.4826 * np.nanmedian(abs(f / s - np.nanmedian(f / s)))); z0 = float(np.nanmedian(f / s)); ns = max(ns, .9)
    ig = ii[:NZ]
    def search(ig): E, N = (CE[ig][:, None] + GX).ravel(), (CN[ig][:, None] + GY).ravel(); f, s, *_ = stack(E, N); return np.nanmax((f / s).reshape(len(ig), -1), 1) / ns
    zc = search(ig)
    f, s, each, b, t = stack(GX, GY); z = f / s / ns; j = int(np.nanargmax(z));
    if z[j] > 4.7 and len(ig) < len(ii): zc = np.r_[zc, search(ii[NZ:])]     # all 1000 places are searched when the night can reach 5
    from scipy.optimize import minimize
    fun = lambda v: 1e3 if np.hypot(*v) > rad else -float((lambda q: q[0][0] / q[1][0])(stack(np.array([v[0]]), np.array([v[1]])))); q = minimize(fun, [GX[j], GY[j]], method='Nelder-Mead', options=dict(xatol=.01, fatol=1e-4, initial_simplex=[[GX[j], GY[j]], [GX[j] - .12 * (1 if GX[j] > 0 else -1), GY[j]], [GX[j], GY[j] - .12 * (1 if GY[j] > 0 else -1)]])); e, n = q.x; e, n = np.array([e]), np.array([n]); f, s, each, b, t = stack(e, n); f0, s0, *_ = stack(np.array([0.]), np.array([0.])); wd = [.5, .7, .85, 1., 1.2, 1.5, 2.]; zw = [float((lambda q: q[0][0] / q[1][0])(stack(e, n, w))) for w in wd]
    if save: np.savez_compressed(save, f=np.r_[f0, cf].astype(np.float32), e=np.r_[s0, cs].astype(np.float32) * ns, z=zc.astype(np.float32))
    fw = float(np.median([m.p[0] * m.scale for m in M])); sn = float(f[0] / s[0] / ns); tie = float(np.hypot(*np.mean([m.tie * m.scale for m in M], 0)) / np.sqrt(2)); jm = float(np.average([m.jd for m in M], weights=[1 / m.flux(*off(*pl(m), e, n))[1][0] ** 2 for m in M])); return dict(state='ok', n=len(M), nref=len(R), utc=Time(jm, format='jd').iso[:21], jd_mid=jm, sn=round(sn, 2), dE=round(float(e[0]), 3), dN=round(float(n[0]), 3), G=round(float(22 - 2.5 * np.log10(max(f[0], 1e-6))), 2), G_err=round(float(1.086 / max(sn, .1)), 2), sn_exact=round(float(f0[0] / s0[0] / ns), 2), flux_exact=float(f0[0]), err_exact=float(s0[0] * ns), static_sn=round(own_static, 2), static_flux=float(b[0]), star_near=bool(own_star), noise_scale=round(ns, 2), zero=round(z0, 2), fwhm=round(fw, 2), m5_images=[round(m.m5, 2) for m in M], images=[m.name for m in M], per_image=[round(float((a[0] - b[0]) / a_[0]), 2) for a, a_ in each], best_width=wd[int(np.argmax(zw))], sn_without_best=(lambda q: round(float((sum(x / y ** 2 for x, y in q) / sum(1 / y ** 2 for x, y in q)) * np.sqrt(sum(1 / y ** 2 for x, y in q)) / ns), 2))(sorted([(float(a[0] - b[0]), float(a_[0])) for a, a_ in each], key=lambda v: v[0] / v[1])[:-1]), widths=[round(v / ns, 2) for v in zw], controls=len(zc), controls_ge5=int((zc >= 5).sum()), controls_as_high=int((zc >= sn).sum()), control_max=round(float(np.nanmax(zc)), 2), pos_err=round(float(np.hypot(np.hypot(fw, .68 * np.median([m.scale for m in M])) / 2.355 / max(sn, .1) * 1.414, tie)), 2), refs=sorted({m.name[4:12] for m in R}))
