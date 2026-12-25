"""Rules F3 and F4: the first sector of a signal loaded again and cleaned in another way than the survey did.
  reload.py C33 C41 ...     ->  $S/tess/p2_<no>.json (+ png)
Loading: only a window around the path (HTTP Range), 1 h bins. Cleaning (no principal components): per bin and 96 px block a robust fit of
the reference star image, its two slopes and three curvatures; then each pixel is fitted with the strengths of these seven patterns, their products (pointing) and a spline in time.
Matched filter with the MAST star image. Paths are those the survey summed; best path = both ends free by up to 2 px."""
import deep46      # lists to V 24, with tracks
from box import *
from numba import njit
G = {r['no']: r for r in json.load(open(os.environ['S'] + '/gather.json'))}; TR = dict(cloud.tracks()); XK = SC / 'known_hits.json'      # known objects of the survey's own lists, as control
if XK.exists():
    for q in json.load(open(XK)): G[q['no']] = q['g']; TR[q['no']] = q['t']
log = lambda *a, flush=True: print(*a, flush=True)
MARG = 112


def hit(no): return max(G[no]['found'], key=lambda f: len(f[2]))[2]


def path_fn(no, w):
    """t -> survey path (n, 2), any times (barycentric)."""
    o = TR[no]; h = hit(no); s = o['sector']; O = known.tess(s)
    class Ob:
        def __call__(q, t): v = O(np.atleast_1d(t)) - known.sun_state(np.atleast_1d(t) + 2457000)[0]; return v[0] if np.ndim(t) == 0 else v
    g = np.linspace(o['tref'] - 13, o['tref'] + 13, 60); T = geom.Tile(w, h['tx'] + 128, h['ty'] + 128, g, Ob(), o['tref']); P = T.path(h['delta'], h['va'], h['vb']) + [h['x'], h['y']]; return CubicSpline(g, P, axis=0)


def win_bin(a):
    f, b, ks, ya, yb, xa, xb = a; ref = np.load(str(f) + '_ref.npy'); acc = 0; ts, nz = [], []
    for k in ks:
        t, A, _ = frame(k, 20160, ya, yb, (xa, xb))
        if A is None: continue
        D = A - ref; D -= expand(smooth(D)); acc = acc + D; ts.append(t); nz.append(float(1.4826 * np.median(abs(D[::3, ::3]))))
    if not ts: return b, None
    C = np.lib.format.open_memmap(str(f) + '.npy', mode='r+'); C[b] = acc / len(ts); return b, dict(bin=b, btjd=float(np.mean(ts)), n=len(ts), noise=float(np.median(nz)))
def win_chunk(L):
    with ThreadPoolExecutor(2) as p: return list(p.map(win_bin, L))


def load_win(no, procs=1):
    o = TR[no]; s, c, k = o['sector'], o['cam'], o['ccd']; f = DATA / f'w_{no}'; DATA.mkdir(exist_ok=True)
    if (DATA / f'w_{no}.json').exists(): m = json.load(open(DATA / f'w_{no}.json')); return m, np.load(str(f) + '.npy'), np.load(str(f) + '_ref.npy')
    t0 = time.time(); K = load.frames(s, c, k); n = len(K); j = n // 3
    P = path_fn(no, known.wcs_of(known.field(s, c, k)))(np.linspace(o['tref'] - 13, o['tref'] + 13, 30)); P = P[(P > -5).all(1) & (P < 2053).all(1)]; q = lambda lo, hi: (max(0, int((lo - MARG) // 32 * 32)), min(2048, int(-(-(hi + MARG) // 32) * 32)))
    xa, xb = q(P[:, 0].min(), P[:, 0].max()); ya, yb = q(P[:, 1].min(), P[:, 1].max())
    dc = DATA / f's{s:04}_{c}_{k}'      # a chip loaded once for several signals
    if (dc / 'meta.json').exists():
        m = json.load(open(dc / 'meta.json')); ya, yb = max(ya, m['rows'][0]), min(yb, m['rows'][1]); xa, xb = max(xa, m['cols'][0]), min(xb, m['cols'][1]); C = np.array(np.load(dc / 'cube.npy', mmap_mode='r')[:, ya:yb, xa:xb], 'f4'); m['win'] = [ya, yb, xa, xb]; return m, C, np.array(np.load(dc / 'ref.npy', mmap_mode='r')[ya:yb, xa:xb])
    while True:
        t, A, h = frame(K[j], 20160, ya, yb); j += 1
        if A is not None: break
    np.save(str(f) + '_ref.npy', A[:, xa:xb]); H = fits.Header.fromstring(h[2880:]); T = np.array([datetime.strptime(re.search(r'tess(\d{13})-', q)[1], '%Y%j%H%M%S').timestamp() / 86400 for q in K]); every = 2 if s >= 56 else 1
    grp = np.floor((T - T[0]) * 24 + .25).astype(int); bins = [np.where(grp == g)[0][::every] for g in np.unique(grp)]; np.lib.format.open_memmap(str(f) + '.npy', mode='w+', dtype='f4', shape=(len(bins), yb - ya, xb - xa)).flush()
    jobs = [(f, b, [K[i] for i in ix], ya, yb, xa, xb) for b, ix in enumerate(bins)]
    with ProcessPoolExecutor(procs) as p: out = [r for R_ in p.map(win_chunk, [jobs[a:a + 16] for a in range(0, len(jobs), 16)]) for r in R_]
    out = [b for _, b in sorted(out, key=lambda q: q[0]) if b]; m = dict(sector=s, cam=c, ccd=k, hours=1., frames=n, every=every, win=[ya, yb, xa, xb], bins=out, wcs=H.tostring(sep='\n')); json.dump(m, open(DATA / f'w_{no}.json', 'w'))
    log(f'{no} S{s} {c}-{k} rows {ya}-{yb} columns {xa}-{xb} {n} frames, every {every}, {len(out)} bins {time.time()-t0:.0f}s'); return m, np.load(str(f) + '.npy'), np.load(str(f) + '_ref.npy')


def templates(ref):
    gy, gx = np.gradient(ref); gyy, gyx = np.gradient(gy); _, gxx = np.gradient(gx); return np.stack([np.ones_like(ref), ref - np.median(ref), gx, gy, gxx, gyy, gyx], -1)


def running_median(X, t, win):
    """Median within +-win/2 days, on a grid of 8 bins, linear between."""
    g = np.arange(0, len(t), 6); g = np.r_[g, len(t) - 1] if g[-1] != len(t) - 1 else g; M = np.stack([np.median(X[np.abs(t - t[i]) <= win / 2][::2], 0) for i in g]); o = np.empty_like(X)
    for a in range(len(g) - 1): i = np.arange(g[a], g[a + 1] + 1); f = ((t[i] - t[g[a]]) / max(t[g[a + 1]] - t[g[a]], 1e-9)).astype('f4')[:, None, None]; o[i] = M[a] * (1 - f) + M[a + 1] * f
    return o


def simple_clean(C, m, ref, mode, block=96, deg=2):
    """Knots 1.5 d (fast) or 6 d (slow). Chosen on the known object 2016 ND21 in S46 1-4: S/N 13.7, against 9.9 with a running median and 16.0 in the survey."""
    t = np.array([b['btjd'] for b in m['bins']]); ix = np.array([b['bin'] for b in m['bins']]); X = np.array(C[ix], 'f4'); X -= np.median(X[::3], 0); T, H, W = X.shape; B = templates(ref).astype('f4'); s0 = np.maximum(1.4826 * np.median(abs(X[::4]), 0), 1e-2)
    Sp = clean.splines(t, 1.5 if mode == 'fast' else 6.)
    for y in range(0, H, block):
        for x in range(0, W, block):
            v = X[:, y:y + block, x:x + block]; sh = v.shape[1:]; w = (1 / s0[y:y + block, x:x + block]).ravel(); A = B[y:y + block, x:x + block].reshape(-1, 7) * w[:, None]; A = A / np.maximum(np.linalg.norm(A, axis=0), 1e-9); Y = v.reshape(T, -1) * w; Y2 = Y; pin = np.linalg.pinv(A)
            for _ in range(3): c = Y2 @ pin.T; M = c @ A.T; Z = Y - M; Y2 = M + np.clip(Z, -3, 3)
            c = (c - np.median(c, 0)) / np.maximum(1.4826 * np.median(abs(c - np.median(c, 0)), 0), 1e-9); c = np.clip(c, -8, 8); D = [Sp, c]
            if deg > 1: D.append(np.stack([c[:, i] * c[:, j] for i in range(1, 4) for j in range(i, 4)], 1))
            D = np.linalg.qr(np.concatenate(D, 1))[0].astype('f4'); nz = np.maximum(1.4826 * np.median(abs(Z), 1), 1e-3); w_ = (np.median(nz) / nz)[:, None].astype('f4'); D = np.linalg.qr(D * w_)[0]; Yw = Z * w_; Y2 = Yw; lim = 3 * 1.4826 * np.median(abs(Yw), 0)
            for _ in range(3): M = D @ (D.T @ Y2); q = Yw - M; lim = 3 * np.maximum(1.4826 * np.median(abs(q[::2]), 0), 1e-3); Y2 = M + np.clip(q, -lim, lim)
            X[:, y:y + block, x:x + block] = (q / w_ / w).reshape(T, *sh)
    nt = 1.4826 * np.median(abs(X[:, ::3, ::3] / s0[::3, ::3]).reshape(T, -1), 1); nt = np.maximum(nt / np.median(nt), .6); nt = np.where(nt > 6, 1e3, nt)
    sg = 1.4826 * np.median(abs(X / nt[:, None, None])[::2], 0); sg = np.maximum(sg, .6 * np.percentile(sg, 20))
    q = X / nt[:, None, None] / sg; g = T // 8; r = q[:g * 8].reshape(g, 8, H, W).mean(1); rho = np.maximum(1, 8 * np.median(r * r, 0) / .455 / 1.8); sd = sg * np.sqrt(rho)
    X = np.clip(X, -5 * nt[:, None, None] * sg, 5 * nt[:, None, None] * sg); return t, X, sd.astype('f4'), nt.astype('f4')


def filt(X, sd, nt, K):
    N = np.empty_like(X)
    from scipy.signal import fftconvolve
    from scipy.ndimage import correlate
    iv = 1 / sd**2
    for i in range(len(X)): N[i] = correlate(X[i] * iv, K, mode='constant') / nt[i]**2
    return N, correlate(iv, K * K, mode='constant').astype('f4')      # variance term of bin i = D / nt^2


@njit(cache=True, fastmath=True)
def sums(N, D, nt, X, Y, G, g):
    """Path sums: X, Y (m, T) window pixels -> numerator, weight per group."""
    m, T = X.shape; H, W = D.shape; a = np.zeros((m, G)); b = np.zeros((m, G))
    for j in range(m):
        for i in range(T):
            x, y = X[j, i], Y[j, i]
            if not (x >= 3 and y >= 3 and x < W - 4 and y < H - 4): continue
            p, q = int(x), int(y); u, v = x - p, y - q; w0, w1, w2, w3 = (1 - u) * (1 - v), u * (1 - v), (1 - u) * v, u * v
            a[j, g[i]] += w0 * N[i, q, p] + w1 * N[i, q, p + 1] + w2 * N[i, q + 1, p] + w3 * N[i, q + 1, p + 1]; b[j, g[i]] += (w0 * D[q, p] + w1 * D[q, p + 1] + w2 * D[q + 1, p] + w3 * D[q + 1, p + 1]) / nt[i]**2
    return a, b


class Win:
    def __init__(s, no, C, m, ref, mode):
        s.m, s.mode = m, mode; ya, yb, xa, xb = m['win']; s.o = np.array([xa, ya]); s.t, s.X, s.sd, s.nt = simple_clean(C, m, ref, mode); P = path_fn(no, load.get_wcs(m)); s.P = P(s.t) - s.o; c = np.median(s.P, 0) + s.o
        s.A = prf.model(m['sector'], m['cam'], m['ccd'], *np.clip(c, 0, 2047)); s.K = prf.kernel(s.A, 3).astype('f4'); s.N, s.D = filt(s.X, s.sd, s.nt, s.K); s.T = len(s.t); s.f = np.clip((s.t - s.t[0]) / (s.t[-1] - s.t[0]), 0, 1); s.g = np.minimum((s.f * 8).astype(int), 7)
    def sn(s, Q, mask=None, G=1):
        nt = s.nt if mask is None else np.where(mask, s.nt, 1e6).astype('f4'); N = s.N; a, b = (sums(N, s.D, nt, Q[..., 0], Q[..., 1], G, s.g if G > 1 else np.zeros(s.T, int))) if mask is None else sums_m(N, s.D, s.nt, Q[..., 0], Q[..., 1], mask); return a, b
    def vary(s, c0, c1): return s.P[None] + np.asarray(c0)[:, None] * (1 - s.f)[None, :, None] + np.asarray(c1)[:, None] * s.f[None, :, None]
    def scale(s, n=6000, seed=0):
        r = np.random.default_rng(seed); H, W = s.D.shape; c = r.uniform([-W, -H], [W, H], (n * 6, 2)); lo, hi = s.P.min(0) + c, s.P.max(0) + c; k = (lo > 3).all(1) & (hi[:, 0] < W - 4) & (hi[:, 1] < H - 4) & (np.hypot(*c.T) > 8)
        if k.sum() < 300: c = r.uniform(-90, 90, (n * 3, 2)); k = np.hypot(*c.T) > 8
        c = c[k][:n]; a, b = s.sn(s.vary(c, c + r.normal(0, 4, c.shape))); s.full = float(np.median(b)); g = b[:, 0] > .3 * s.full; z = a[g, 0] / np.sqrt(b[g, 0]); s.z0 = float(np.median(z)); s.u = float(1.4826 * np.median(abs(z - s.z0))); s.rand = (z - s.z0) / s.u
    def z(s, a, b): return np.where(b > .15 * s.full, (a / np.sqrt(np.maximum(b, 1e-9)) - s.z0) / s.u, -9.)
    def best(s, off=(0, 0), r=2.):
        g = np.arange(-r, r + .1, 1.); c = np.array([[a, b, d, e] for a in g for b in g for d in g for e in g if a * a + b * b <= r * r + .1 and d * d + e * e <= r * r + .1]); cur = None
        for it, st in enumerate((None, .5, .25)):
            if st: q = np.array([-st, 0, st]); c = cur + np.array([[a, b, d, e] for a in q for b in q for d in q for e in q]); c = c[(np.hypot(c[:, 0], c[:, 1]) <= r + .3) & (np.hypot(c[:, 2], c[:, 3]) <= r + .3)]
            a, b = s.sn(s.vary(c[:, :2] + off, c[:, 2:] + off)); z = s.z(a[:, 0], b[:, 0]); j = z.argmax(); cur = c[j]
        return float(z[j]), cur, s.vary(cur[None, :2] + off, cur[None, 2:] + off)[0]


@njit(cache=True)
def sums_m(N, D, nt, X, Y, M):
    m, T = X.shape; H, W = D.shape; a = np.zeros((m, 1)); b = np.zeros((m, 1))
    for j in range(m):
        for i in range(T):
            x, y = X[j, i], Y[j, i]
            if not M[i] or not (x >= 3 and y >= 3 and x < W - 4 and y < H - 4): continue
            p, q = int(x), int(y); u, v = x - p, y - q; w0, w1, w2, w3 = (1 - u) * (1 - v), u * (1 - v), (1 - u) * v, u * v
            a[j, 0] += w0 * N[i, q, p] + w1 * N[i, q, p + 1] + w2 * N[i, q + 1, p] + w3 * N[i, q + 1, p + 1]; b[j, 0] += (w0 * D[q, p] + w1 * D[q, p + 1] + w2 * D[q + 1, p] + w3 * D[q + 1, p + 1]) / nt[i]**2
    return a, b


def stamp(s, Q, r=10):
    """Weighted mean picture of the cleaned (not filtered) frames along the path, whole-pixel shifts to the nearest pixel then linear."""
    n = 2 * r + 1; A = np.zeros((n, n)); B = np.zeros((n, n)); H, W = s.sd.shape; iv = 1 / s.sd**2
    for i, (x, y) in enumerate(Q):
        p, q = int(np.floor(x)), int(np.floor(y)); u, v = x - p, y - q
        if p - r < 0 or q - r < 0 or p + r + 2 > W or q + r + 2 > H or s.nt[i] > 100: continue
        d = s.X[i, q - r:q + r + 2, p - r:p + r + 2]; w = iv[q - r:q + r + 2, p - r:p + r + 2] / s.nt[i]**2; e = d * w; f = lambda Z: (1 - v) * ((1 - u) * Z[:-1, :-1] + u * Z[:-1, 1:]) + v * ((1 - u) * Z[1:, :-1] + u * Z[1:, 1:]); A += f(e); B += f(w)
    return A / np.maximum(B, 1e-9), B


def width(I, B, r=10, R_=6):
    """Sizes (px, sigma) of an elliptical normal curve in the stacked picture: major, minor."""
    from scipy.optimize import least_squares
    y, x = np.mgrid[-r:r + 1, -r:r + 1]; k = np.hypot(x, y) <= R_; w = np.sqrt(B[k]); X, Y, Z = x[k], y[k], I[k]; Z0 = max(float(I[r - 1:r + 2, r - 1:r + 2].max()), 1e-4)
    def f(p): q = np.exp(-.5 * (((X - p[1]) / p[3])**2 + ((Y - p[2]) / p[4])**2 - 2 * p[5] * (X - p[1]) * (Y - p[2]) / p[3] / p[4]) / (1 - p[5]**2)); return (p[0] * q + p[6] - Z) * w
    p = least_squares(f, [Z0, 0, 0, 1.1, 1.1, 0, 0], bounds=([0, -2.5, -2.5, .4, .4, -.9, -np.inf], [np.inf, 2.5, 2.5, 6, 6, .9, np.inf])).x; c = p[5] * p[3] * p[4]; e = np.linalg.eigvalsh([[p[3]**2, c], [c, p[4]**2]]); return [float(np.sqrt(e[1])), float(np.sqrt(max(e[0], 0)))]


def one(no):
    o = TR[no]; m, C, ref = load_win(no); mode = o['mode']; s = Win(no, C, m, ref, mode); s.scale(); V = o['V'] or 22.3; t0 = time.time(); r = dict(no=no, name=o['name'], mode=mode, z_survey=o['z'], half_survey=o['half'], V=V, rows_cols=m['win'], every=m['every'], frames=m['frames'])
    # an eighth of the sector with strongly negative light is a fault of the cleaning (bright star, edge): left out for signal and copies alike
    a, b = s.sn(s.P[None], G=8); bad = (a[0] / s.u / np.sqrt(np.maximum(b[0], 1e-9)) < -4) & (b[0] > 0); cutb = bad[s.g]; r['eighths_left_out'] = (np.where(bad)[0] + 1).tolist(); s.nt[cutb] = 1e3; s.N[cutb] = 0
    if bad.any(): s.scale()
    z, c, Q = s.best(); a, b = s.sn(Q[None]); r.update(z=round(z, 2), z_on_survey_path=round(float(s.z(*[q[:, 0] for q in s.sn(s.P[None])])[0]), 2), shift=c.round(2).tolist(), flux=round(float(a[0, 0] / b[0, 0]), 2), V_reload=round(float(vmag(a[0, 0] / b[0, 0])), 2), weight=round(float(b[0, 0] / s.full), 2))
    a, b = s.sn(Q[None], G=8); fe, ee = a[0] / np.maximum(b[0], 1e-9), s.u / np.sqrt(np.maximum(b[0], 1e-9)); r['flux_eighths'] = fe.round(2).tolist(); r['err_eighths'] = np.minimum(ee, 999).round(2).tolist()
    h = [(a[0, i].sum() / max(b[0, i].sum(), 1e-9), s.u / np.sqrt(max(b[0, i].sum(), 1e-9))) for i in (slice(0, 4), slice(4, 8))]; r['flux_halves'] = [[round(float(x), 2) for x in q] for q in h]; lo, hi = sorted(h); r['half_ratio'] = round(float(lo[0] / hi[0]), 2); r['half_diff_sigma'] = round(float((hi[0] - lo[0]) / np.hypot(lo[1], hi[1])), 2)
    r['z_without_one_eighth_min'] = round(min(float(s.z(*[q[:, 0] for q in s.sn(Q[None], mask=s.g != i)])[0]) for i in range(8)), 2)
    k = s.nt < 5; r['chi2_eighths'] = round(float((((fe - r['flux']) / ee)[b[0] > 0]**2).sum()), 1)
    # bright neighbours: catalogue asteroids, stars from the reference picture (T 11: brightest pixel over 1000 e/s above the surroundings)
    from scipy.ndimage import maximum_filter, minimum_filter, median_filter as mf
    star = ref - mf(ref[:, :], 25) > 1000.; yy, xx = np.where(star & (ref == maximum_filter(ref, 3))); d = np.min(np.hypot(Q[:, None, 0] - xx, Q[:, None, 1] - yy), 1) if len(xx) else np.full(s.T, 99.); near = d < 3; r['bins_near_star'] = int(near.sum()); ast = np.zeros(s.T, bool); names = []; faint = np.zeros(s.T, bool); lent = []
    try:
        for q in known.load_known(o['sector'], o['cam'], o['ccd'], use_horizons=False):
            if len(q.get('track', [])) > 1 and q['V'] >= 15:
                tk = np.array(q['track']); e = np.hypot(np.interp(s.t, tk[:, 0], tk[:, 1], np.nan, np.nan) - s.o[0] - Q[:, 0], np.interp(s.t, tk[:, 0], tk[:, 2], np.nan, np.nan) - s.o[1] - Q[:, 1])
                if (e < 3).any(): faint |= e < (3 if q['V'] > 19 else 4); lent.append((round(float(np.nansum(np.exp(-e**2 / 3.24)) * flux(q['V']) / s.T), 4), q['name'], q['V'], int((e < 3).sum()), round(float(np.nanmin(e)), 1)))
            if q['V'] < 15 and len(q.get('track', [])) > 1:
                tk = np.array(q['track']); e = np.hypot(np.interp(s.t, tk[:, 0], tk[:, 1], np.nan, np.nan) - s.o[0] - Q[:, 0], np.interp(s.t, tk[:, 0], tk[:, 2], np.nan, np.nan) - s.o[1] - Q[:, 1]) < 5
                if e.any(): ast |= e; names.append(q['name'])
        r['bright_asteroids'] = names[:8]; lent.sort(reverse=True); r['lent_light'] = dict(sum=round(sum(q[0] for q in lent), 3), largest=lent[:5]); kp = ~faint; a, b = s.sn(Q[None], mask=kp)
        r['without_catalogued_asteroids'] = dict(bins_cut=int(faint.sum()), z=round(float(s.z(a[:, 0], b[:, 0])[0]), 2), z_expected=round(z * float(np.sqrt(b[0, 0] / max(s.sn(Q[None])[1][0, 0], 1e-9))), 2), flux=round(float(a[0, 0] / max(b[0, 0], 1e-9)), 3))
    except Exception as e: r['bright_asteroids'] = 'no list: ' + repr(e)[:80]
    r['bins_near_asteroid'] = int(ast.sum()); keep = ~(near | ast); r['z_without_bright'] = round(float(s.z(*[q[:, 0] for q in s.sn(Q[None], mask=keep)])[0]), 2)
    # paths of forward and backward orbits of the cloud
    Cl = cloud.Cloud(no, n=12000, sig=8., span=20, track=o); Vw = View(Cl, m); QQ = Vw.q(s.t) - s.o; zz = np.concatenate([s.z(*[q[:, 0] for q in s.sn(QQ[i:i + 2000])]) for i in range(0, len(QQ), 2000)]); inc = Cl.el['i']; r['z_forward_orbits'], r['z_backward_orbits'] = [round(float(zz[g].max()), 2) if g.any() else None for g in (inc < 90, inc >= 90)]
    w = np.exp((np.maximum(zz, 0)**2 - zz.max()**2) / 2); w /= w.sum(); r['orbit_neff'] = round(float(1 / (w**2).sum()), 1); pick = np.random.default_rng(1).choice(len(w), 4000, p=w); r['orbit'] = {q: np.percentile(v[pick], [2.5, 50, 97.5]).round(2).tolist() for q, v in (('r', Cl.el['r']), ('a', Cl.el['a']), ('e', Cl.el['e']), ('i', inc))}
    I, B = stamp(s, Q); wo = width(I, B)
    # copies planted beside the path before cleaning
    H, W = s.D.shape; rg = np.random.default_rng(3); off = []; r_ = 100
    for _ in range(20000):
        q = rg.uniform(-r_, r_, 2); u = s.P + q
        if len(off) >= 36: break
        if np.hypot(*q) > 14 and all(np.hypot(*(q - p)) > 11 for p in off) and ((u > 6) & (u < [W - 7, H - 7])).all(1).mean() > .85 * ((s.P > 6) & (s.P < [W - 7, H - 7])).all(1).mean(): off.append(q)
    fl = float(flux(V)); C2 = np.array(C); bi = np.array([b['bin'] for b in m['bins']]); P = path_fn(no, load.get_wcs(m)); ts = (s.t[:, None] + np.array([-1, 0, 1]) / 72).ravel(); X0 = P(ts).reshape(s.T, 3, 2) - s.o
    for q in off:
        X = X0 + q; c_ = np.rint(X[:, 1]).astype(int); K = sum(prf.stamp(s.A, X[:, j, 0] - c_[:, 0], X[:, j, 1] - c_[:, 1]) for j in range(3)) / 3 * fl
        for i in range(s.T):
            x, y = c_[i]
            if 5 <= x < W - 6 and 5 <= y < H - 6: C2[bi[i], y - 5:y + 6, x - 5:x + 6] += K[i]
    s0z = [s.best(q)[0] for q in off]; s2 = Win(no, C2, m, ref, mode); s2.nt[cutb] = 1e3; s2.N[cutb] = 0; s2.z0, s2.u, s2.full = s.z0, s.u, s.full; bb = [s2.best(q) for q in off]; pz = np.array([b[0] for b in bb]); ws = []; Is = 0
    for b_ in bb: J, BJ = stamp(s2, b_[2]); ws.append(width(J, BJ)); Is = Is + J
    ws = np.array(ws); wm = width(Is / max(len(bb), 1), BJ * max(len(bb), 1)); r['planted'] = dict(V=round(float(V), 2), n=len(off), z_pct_5_50_95=np.percentile(pz, [5, 50, 95]).round(2).tolist(), share_over_6p5=round(float((pz >= 6.5).mean()), 2), empty_places_pct_50_95_max=np.percentile(s0z, [50, 95, 100]).round(2).tolist())
    r['width'] = dict(signal=np.round(wo, 2).tolist(), star=np.round(wm, 2).tolist(), ratio=np.round(np.array(wo) / wm, 2).tolist(), copies_ratio_95=np.percentile(ws / wm, 95, axis=0).round(2).tolist())
    r['random_paths_max'] = round(float(s.rand.max()), 2); z = r['z']; p = r['planted']; F = []
    if z < 4 and p['share_over_6p5'] >= .95: F.append('F4')
    if z >= 5 and max(r['width']['ratio']) > 1.6 and any(a > b for a, b in zip(r['width']['ratio'], r['width']['copies_ratio_95'])): F.append('F3 wide')
    if z >= 5 and r['z_without_bright'] < 5 and (near | ast).any(): F.append('F3 bright neighbour')
    if r['half_ratio'] < .35 and r['half_diff_sigma'] > 3.5: F.append('F3 one half')
    r['rules'] = F; json.dump(r, open(SC / f'p2_{no}.json', 'w')); log(json.dumps({k: r[k] for k in ('no', 'z_survey', 'z', 'z_on_survey_path', 'planted', 'V', 'V_reload', 'flux_eighths', 'half_ratio', 'half_diff_sigma', 'z_without_bright', 'without_catalogued_asteroids', 'lent_light', 'width', 'z_forward_orbits', 'z_backward_orbits', 'rules')}), f'{time.time()-t0:.0f}s')
    import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt; f, ax = plt.subplots(1, 4, figsize=(11, 2.9)); n = np.sqrt(np.maximum(B, 1e-9)) / 1.; v = 3 * np.std(I[:5]) + .05
    ax[0].imshow(I, origin='lower', vmin=-v, vmax=2.5 * v, cmap='gray'); ax[0].set_title(f'{no} stack z {z:.1f}', fontsize=9); ax[1].imshow(Is / max(len(bb), 1), origin='lower', vmin=-v, vmax=2.5 * v, cmap='gray'); ax[1].set_title('mean of planted copies', fontsize=9)
    ax[2].imshow(np.arcsinh((ref - np.median(ref)) / 20), origin='lower', cmap='gray_r', aspect='auto'); ax[2].plot(Q[:, 0], Q[:, 1], 'r', lw=.8); ax[2].set_title('path on the star image', fontsize=9); ax[3].errorbar(range(1, 9), fe, np.minimum(ee, 9), fmt='o'); ax[3].axhline(fl, ls=':', c='k'); ax[3].axhline(0, c='k', lw=.5); ax[3].set_title('flux e/s per eighth, dotted: survey V', fontsize=9)
    f.tight_layout(); f.savefig(SC / f'p2_{no}.png', dpi=70); plt.close(f)
    if not os.environ.get('KEEP'):
        for q in ('.npy', '_ref.npy', '.json'): (DATA / f'w_{no}{q}').unlink(missing_ok=True)


if __name__ == '__main__':
    for no in sys.argv[1:]:
        if (SC / f'p2_{no}.json').exists(): continue
        try: one(no)
        except Exception: import traceback; log('FAIL', no); traceback.print_exc()
