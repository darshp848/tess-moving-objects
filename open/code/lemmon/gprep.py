"""Star-subtracted Mt Lemmon cutouts for one object: python gprep.py C16  -> $S/g96/cut/<no>/<image>.npz and list.json, in the layout that open/code/ztf/zsum.py reads. Resumable by night.
Per night: up to 4 images and 12 to 14 images of the same field from 7 other nights more than 60 days away. Those are laid on each image, averaged with clipping, and fitted to it with a free 7 x 7 pixel kernel that may change across the box (light that is always there goes, a mover stays).
Pixels of bright stars are masked. Star shape: Moffat fit after css.py of session archive-hunt. Magnitudes: Gaia G."""
import sys, os, io, json, time, hashlib, warnings, numpy as np, requests, glist, threading; from astropy.io import fits; from astropy.wcs import WCS; from scipy.ndimage import map_coordinates, median_filter, binary_dilation; from scipy.optimize import least_squares; from scipy.spatial import cKDTree; from concurrent.futures import ThreadPoolExecutor
warnings.filterwarnings('ignore'); P = os.environ['S'] + '/g96/'; MARG = int(os.environ.get('MARG', 195)); NCON = int(os.environ.get('NCON', 3)); NREF = 14; KH = 3; PH = 7; _l = threading.local()
def get(url, ra, de, size):
    f = P + 'raw/' + hashlib.md5(f'{url}{ra:.4f}{de:.4f}{size:.2f}'.encode()).hexdigest()[:16] + '.fits'
    if os.path.exists(f): return f
    if not hasattr(_l, 's'): _l.s = requests.Session()
    for k in range(5):
        try:
            z = _l.s.get(url, params=dict(ra=f'{ra:.5f}', dec=f'{de:.5f}', size=f'{size:.2f}arcmin', format='fits'), timeout=90)
            if z.ok and z.content[:6] == b'SIMPLE': open(f + '.p', 'wb').write(z.content); os.replace(f + '.p', f); return f
            if z.status_code == 503: time.sleep(20)
        except requests.RequestException: pass
        time.sleep(2 + 3 * k)
    return None
def gaia(ra, de, r):
    f = P + f'raw/gaia_{ra:.2f}_{de:+.2f}_{r:.0f}.npy'
    if os.path.exists(f): return np.load(f)
    for k in range(4):
        try:
            z = requests.get(f'https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=I/355/gaiadr3&-c={ra:.5f}{de:+.5f}&-c.rm={r:.1f}&-out=RA_ICRS,DE_ICRS,pmRA,pmDE,Gmag&-out.max=90000&Gmag=%3C20.5', timeout=90); a = np.array([[float(x) if x.strip() else 0. for x in l.split('\t')] for l in z.text.splitlines() if l[:1].isdigit() and l.count('\t') == 4])
            if len(a) > 10: np.save(f, a); return a
        except (requests.RequestException, ValueError): pass
        time.sleep(5)
    raise RuntimeError('no Gaia')
SUB = (np.arange(3) - 1) / 3.
def psf(dx, dy, p):
    fw, be, e1, e2 = p; a = fw / 2 / np.sqrt(2 ** (1 / be) - 1); s = 0.
    for u in SUB:
        for v in SUB: x, y = dx + u, dy + v; s = s + (1 + (x * x * (1 + e1) + y * y * (1 - e1) + 2 * e2 * x * y) / a ** 2) ** -be
    return s
oy, ox = np.mgrid[-PH:PH + 1, -PH:PH + 1]
class Img:
    def __init__(s, f, G):
        h = fits.open(f)[0]; s.h = h.header; s.a = h.data.astype(float); s.w = WCS(h.header); s.t = float(s.h['MJD']); ny, nx = s.a.shape; s.bad = (s.a > 50000) | (s.a <= 0); s.bad = binary_dilation(s.bad, iterations=1); s.bg = np.kron(median_filter(s.a[::4, ::4], 13, mode='nearest'), np.ones((4, 4)))[:ny, :nx]; e = median_filter(s.a[::4, ::4], 5, mode='nearest'); e = np.kron(binary_dilation(e < .8 * np.median(e), iterations=3), np.ones((4, 4)))[:ny, :nx] > 0; s.bad |= e; d = s.a - s.bg; s.sd = 1.4826 * np.median(abs(d - np.median(d))); s.d = d - np.median(d[abs(d) < 3 * s.sd]); s.gain = float(s.h.get('GAIN', 3.1)); yr = (s.t - 57388.5) / 365.25; s.g = G[:, 4]
        s.X, s.Y = s.w.all_world2pix(G[:, 0] + G[:, 2] * yr / 3.6e6 / np.cos(np.radians(G[:, 1])), G[:, 1] + G[:, 3] * yr / 3.6e6, 0); s.fw = float(s.h.get('FWHM_MED', 2.) or 2.)
    def stars(s, lo, hi, n, sep=8, dm=3.):
        ny, nx = s.a.shape; T = cKDTree(np.c_[s.X, s.Y]); H = PH + 3; k = [i for i in np.argsort(s.g) if lo < s.g[i] < hi and H < s.X[i] < nx - H - 1 and H < s.Y[i] < ny - H - 1]; o = []
        for i in k:
            if all(j == i or s.g[j] > s.g[i] + dm for j in T.query_ball_point([s.X[i], s.Y[i]], sep)) and not s.bad[int(s.Y[i]) - 3:int(s.Y[i]) + 5, int(s.X[i]) - 3:int(s.X[i]) + 5].any(): o.append(i)
            if len(o) >= n: break
        return o
    def fit(s, ns=40, nf=10):
        """Star shape, zero point (magnitude G of one count), offset of the sky tie in pixels."""
        for sep, dm in ((8, 3.), (6, 2.), (4.5, 1.5)):
            k = s.stars(14.8, 18.8, ns, sep, dm)
            if len(k) >= 15: break
        L = []
        for i in k: u, v = int(round(s.X[i])), int(round(s.Y[i])); L.append((i, s.d[v - PH:v + PH + 1, u - PH:u + PH + 1], s.X[i] - u, s.Y[i] - v))
        c = np.hypot(ox, oy) < 5.5; p = np.r_[s.fw, 3., 0, 0, 0, 0]
        def res(t, full=False):
            r, o = [], []
            for i, q, x, y in L:
                Q = psf(ox - x - t[4], oy - y - t[5], t[:4]); Q = Q / Q.sum(); sg = np.sqrt(s.sd ** 2 + np.clip(q, 0, None) / s.gain + (.03 * np.clip(q, 0, None)) ** 2); A = np.stack([(Q / sg)[c], (1 / sg)[c]], 1); b = np.linalg.lstsq(A, (q / sg)[c], rcond=None)[0]; z = (q / sg)[c] - A @ b; r.append(z); o.append((i, b[0], np.sqrt((z ** 2).mean())))
            return o if full else np.concatenate(r)
        for _ in range(2):
            if len(L) < 6: return False
            z = least_squares(res, p, bounds=([.8, 1.3, -.6, -.6, -3, -3], [9, 12, .6, .6, 3, 3]), loss='soft_l1', max_nfev=nf); p = z.x; o = res(p, True); m = np.array([v[2] for v in o]); k = m < max(1.8, 2 * np.median(m)); L = [a for a, b in zip(L, k) if b]
        o = [v for v, b in zip(o, k) if b]; m = np.array([s.g[i] + 2.5 * np.log10(max(f, 1e-9)) for i, f, _ in o]); s.zp = float(np.median(m)); s.zpsd = float(1.4826 * np.median(abs(m - s.zp))); s.p = p; s.dx, s.dy = p[4:]; Q = psf(ox, oy, p[:4]); s.Q = Q / Q.sum(); s.m5 = s.zp - 2.5 * np.log10(5 * s.sd / np.sqrt((s.Q ** 2).sum())); return True
def sub(m, refs, RD):
    """Image minus fitted mean of the other nights. RD: reference images (Img)."""
    ny, nx = m.a.shape; gy, gx = np.mgrid[0:ny:24, 0:nx:24]; ra, de = m.w.all_pix2world(gx.ravel(), gy.ravel(), 0); u, v = (gx.ravel() / nx - .5) * 2, (gy.ravel() / ny - .5) * 2; B = lambda u, v: np.stack([u * 0 + 1, u, v, u * u, u * v, v * v, u ** 3, u * u * v, u * v * v, v ** 3], -1); A = B(u, v); yy, xx = np.mgrid[0:ny, 0:nx]; F = B((xx / nx - .5) * 2, (yy / ny - .5) * 2).reshape(-1, 10); S = []
    for r in RD:
        x, y = r.w.all_world2pix(ra, de, 0); cx, cy = [np.linalg.lstsq(A, q, rcond=None)[0] for q in (x + r.ox, y + r.oy)]; X, Y = (F @ cx).reshape(ny, nx), (F @ cy).reshape(ny, nx); q = np.where(r.bad, 5e4, r.d) * r.sc; S.append(np.where((X > 1) & (Y > 1) & (X < r.a.shape[1] - 2) & (Y < r.a.shape[0] - 2), map_coordinates(q, [Y, X], order=3, mode='nearest'), np.nan).astype('f4'))
    S = np.array(S); W = np.array([1 / (r.sd * r.sc) ** 2 for r in RD])[:, None, None]; md = np.nanmedian(S, 0); sg = np.array([r.sd * r.sc for r in RD])[:, None, None]; ok = np.isfinite(S) & (np.abs(S - md) < 4 * sg + .15 * np.abs(md)); w = W * ok; T = np.where(ok, S, 0); T = (T * w).sum(0) / np.maximum(w.sum(0), 1e-30); gone = ok.sum(0) < 3; T[gone] = 0
    # kernel from pixels around stars and a sample of sky
    n = 2 * KH + 1; mk = np.zeros((ny, nx), bool); k = np.flatnonzero((m.g < 19.3) & (m.g > 14.6) & (m.X > 12) & (m.Y > 12) & (m.X < nx - 13) & (m.Y < ny - 13)); k = np.random.default_rng(1).permutation(k)[:260]
    for i in k: a, b = int(round(m.Y[i])), int(round(m.X[i])); mk[a - 4:a + 5, b - 4:b + 5] = True
    mk |= np.random.default_rng(2).random((ny, nx)) < 6000 / nx / ny; sat = binary_dilation((T > 25000) | m.bad | gone, iterations=4); mk &= ~sat; mk[:8] = mk[-8:] = False; mk[:, :8] = mk[:, -8:] = False; Yp, Xp = np.nonzero(mk); sh = [(i, j) for i in range(-KH, KH + 1) for j in range(-KH, KH + 1)]; lin = len(k) > 90; us, vs = (Xp / nx - .5) * 2, (Yp / ny - .5) * 2; g = [np.ones(len(Xp))] + ([us, vs] if lin else []); C = np.array([T[Yp + i, Xp + j] for i, j in sh]).T; A = np.concatenate([C * q[:, None] for q in g] + [np.stack([np.ones(len(Xp)), us, vs], 1)], 1); y = m.d[Yp, Xp]; sg = np.sqrt(m.sd ** 2 + np.clip(T[Yp, Xp], 0, None) / m.gain + (.02 * np.clip(T[Yp, Xp], 0, None)) ** 2); use = np.ones(len(y), bool)
    for _ in range(3): Aw = (A[use] / sg[use][:, None]); N = Aw.T @ Aw; c = np.linalg.solve(N + 1e-7 * np.trace(N) / len(N) * np.eye(len(N)), Aw.T @ (y[use] / sg[use])); z = (y - A @ c) / sg; use = np.abs(z - np.median(z[use])) < 4 * max(1., 1.4826 * np.median(np.abs(z[use])))
    U, V = (xx / nx - .5) * 2, (yy / ny - .5) * 2; M = c[-3] + c[-2] * U + c[-1] * V
    for q, (i, j) in enumerate(sh): R = np.roll(T, (-i, -j), (0, 1)); f = c[q] + ((c[q + n * n] * U + c[q + 2 * n * n] * V) if lin else 0); M = M + f * R
    D = m.d - M; k = (M > 12 * m.sd) & (M < 60 * m.sd) & ~sat & np.isfinite(D); f = float(np.clip(1.4826 * np.median(np.abs(D[k] / M[k])), .03, .3)) if k.sum() > 60 else .1; f = np.sqrt(max(f ** 2 - (m.sd / 25 / m.sd) ** 2, .03 ** 2)); m.left = f; hot = binary_dilation(M > 1.0 * m.sd / f, structure=np.ones((3, 3))) | sat; D = np.where(m.bad | gone, np.nan, D); return D, hot, M
def night(no, L, C, d, lg):
    t = np.mean([v['t'] for v in L]); r, de = C.places(t, 'g96'); r0, d0 = float(np.median(r)), float(np.median(de)); c = np.cos(np.radians(d0)); x, y = ((r - r0 + 180) % 360 - 180) * c * 3600, (de - d0) * 3600; half = int(max(np.percentile(np.abs(x), 99.5), np.percentile(np.abs(y), 99.5))) + MARG; size = (2 * half + 50) / 60
    if half > 760: return [], dict(skip='cloud too large', half=half)
    fld = L[0]['name'].split('_2b_')[-1].split('_')[0] if '_2b_' in L[0]['name'] else ''; A = glist.ask(r0, d0, 58807, 61340, half / 60 * .7, 'ImageContainsArea'); gap = float(os.environ.get('REFGAP', 0)); A = [v for v in A if (abs(v['mjd_start'] - t) > gap if gap else abs(v['mjd_start'] - C.mjd0) > 60) and v['cutout_url'] and '_2b_' in v['product_id']]; N = {}
    for v in A: N.setdefault(v['product_id'].split(':')[-1].split('g96_')[-1][:8] + v['product_id'].split('_2b_')[-1].split('_')[0], []).append(v)
    ks = sorted(N, key=lambda k: (0 if k[8:] == fld else 1, abs(N[k][0]['mjd_start'] - C.mjd0))); J = [v for k in ks[:7] for v in sorted(N[k], key=lambda v: v['mjd_start'])[:4:2]][:NREF]
    if len(J) < 5: return [], dict(skip='too few other nights', nref=len(J))
    G = gaia(round(r0, 2), round(d0, 2), size * .72 + 1); u = [v['cut'] for v in L] + [v['cutout_url'].split('?')[0] for v in J]
    with ThreadPoolExecutor(NCON) as ex: F = list(ex.map(lambda q: get(q, r0, d0, size), u))
    def mk(f, *a):
        if not f: return None
        try: m = Img(f, G); return m if min(m.a.shape) > 150 and m.fit(*a) else None
        except Exception as e: lg('   image failed', repr(e)[:80]); return None
    M = [mk(f) for f in F[:len(L)]]; RD = [m for m in [mk(f, 16, 5) for f in F[len(L):]] if m and m.zpsd < .15]; out = []
    if len(RD) < 4: return [], dict(skip='too few good reference images', nref=len(RD))
    best = np.median(sorted([r.m5 for r in RD])[-6:]); RD = [r for r in RD if r.m5 > best - .9]
    for v, m in zip(L, M):
        if m is None: lg('   no star fit', v['name']); continue
        for r in RD: r.sc = 10 ** (.4 * (m.zp - r.zp)); r.ox, r.oy = r.dx, r.dy
        w0 = m.dx, m.dy; ny, nx = m.a.shape
        for r in RD: r.ox, r.oy = r.dx - w0[0], r.dy - w0[1]          # stars of both on one another
        q = sorted(RD, key=lambda r: r.p[0]); k = [r for r in q if r.p[0] <= 1.08 * m.p[0]]; use = k if len(k) >= 5 else q[:5]          # reference images at least as sharp as this one, where there are enough
        D, hot, Mo = sub(m, None, use); g = np.isfinite(D) & ~hot; sd2 = 1.4826 * np.median(np.abs(D[g] - np.median(D[g]))); n = np.arange(-half, half + 1, 20.); E, Nn = np.meshgrid(n, n); X, Y = m.w.all_world2pix((r0 + E / 3600 / np.cos(np.radians(d0 + Nn / 3600))).ravel(), (d0 + Nn / 3600).ravel(), 0); A_ = np.c_[np.ones(E.size), E.ravel(), Nn.ravel()]; cx, cy = [np.linalg.lstsq(A_, q, rcond=None)[0] for q in (X + m.dx, Y + m.dy)]; res = max(np.abs(A_ @ cx - X - m.dx).max(), np.abs(A_ @ cy - Y - m.dy).max())
        np.savez(f"{d}/{v['name']}.npz", d=D.astype('f4'), psf=m.Q, cx=cx, cy=cy, zp=m.zp, ra=r0, de=d0, half=half, res=res, star=np.packbits(hot), t=m.t, m5=m.m5); q = dict(v, t=m.t, m5=round(m.m5, 2), fwhm=round(float(m.p[0] * np.sqrt(abs(np.linalg.det(m.w.pixel_scale_matrix))) * 3600), 2), zpsd=round(m.zpsd, 3), nref=len(use), left=round(float(m.left), 3), sd=round(m.sd, 1), sd_sub=round(float(sd2), 1), masked=round(float(1 - g.mean()), 3), half=half, res=round(float(res), 2), clock=round((m.t - v['listed']) * 24, 2)); out.append(q)
        if os.environ.get('PNG'): np.save(f'{P}dbg_{no}_{len(out)}.npy', np.array([m.d, D, Mo]))
    for f in F:
        if f and os.path.exists(f) and not os.environ.get('KEEPRAW'): os.remove(f)
    return out, dict(half=half, nref=len(RD), ref_nights=len({r.t // 1 for r in RD}))
if __name__ == '__main__':
    for no in sys.argv[1:]:
        t0 = time.time(); Q = json.load(open(f'{P}lists/{no}.json')); C = glist.make(no); d = f'{P}cut/{no}'; os.makedirs(d, exist_ok=True); N = {}; lg = lambda *a: print(*a, flush=True)
        for v in Q['images']:
            if v['frac'] > .3: N.setdefault((int(v['t'] - .2), v['name'].split('_2b_')[-1].split('_')[0]), []).append(v)
        S_ = json.load(open(d + '/nights.json')) if os.path.exists(d + '/nights.json') else {}
        for k in sorted(N, key=lambda k: abs(k[0] - C.mjd0)):
            if (key := f'{k[0]}_{k[1]}') in S_: continue
            try: o, i = night(no, N[k], C, d, lg)
            except Exception as e: lg(no, k, 'FAILED', repr(e)[:150]); continue
            S_[key] = dict(i, dt=round(k[0] + .5 - C.mjd0, 1), images=o); json.dump(S_, open(d + '/nights.json', 'w')); lg(no, k, i, [(float(q['m5']), q['fwhm'], q['sd'], q['sd_sub'], q['masked'], q['left'], q['nref']) for q in o], '%.0fs' % (time.time() - t0))
        L = sorted([q for v in S_.values() for q in v.get('images', [])], key=lambda q: q['t']); json.dump(L, open(d + '/list.json', 'w')); lg(no, 'done images', len(L), 'nights', len({int(q['t'] - .2) for q in L}), '%.0fs' % (time.time() - t0))
