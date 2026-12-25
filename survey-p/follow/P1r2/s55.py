"""P1 in Sector 55 1-4. Rule: s55_rule.md. Steps: head get known run.   Reader and star subtraction after P4second/tess56.py (second program)."""
import sys, json, time, re, os
for _k in ('OPENBLAS_NUM_THREADS', 'NUMBA_NUM_THREADS', 'OMP_NUM_THREADS'): os.environ.setdefault(_k, '1')
from pathlib import Path
sys.path[:0] = [str(Path(__file__).resolve().parents[2])]
from follow import *
import requests
from concurrent.futures import ThreadPoolExecutor
URL = 'https://stpubdata.s3.amazonaws.com/tess/public/mast/tess-s0055-1-4-cube.fits'; D = fi.W / 's55'; D.mkdir(exist_ok=True); S = requests.Session(); X0, X1, R0, R1 = 640, 1510, 0, 113; ME = Path(__file__).resolve().parent


def rng_(a, b):
    for i in range(6):
        try:
            r = S.get(URL, headers={'Range': f'bytes={a}-{b - 1}'}, timeout=120)
            if r.status_code == 206 and len(r.content) == b - a: return r.content
        except requests.RequestException: pass
        time.sleep(2 ** i)
    raise IOError('range')


def head():
    from astropy.io import fits
    b = rng_(0, 2880 * 80); p = 0; H = []
    while len(H) < 2:
        c = ''
        while not re.search(r'END {77}', c): c += b[p:p + 2880].decode('ascii', 'replace'); p += 2880
        H.append(fits.Header.fromstring(c))
    h = H[1]; NT, NX, NY = h['NAXIS2'], h['NAXIS3'], h['NAXIS4']; print({k: h[k] for k in ('BITPIX', 'NAXIS1', 'NAXIS2', 'NAXIS3', 'NAXIS4')}); size = abs(h['BITPIX']) // 8 * h['NAXIS1'] * NT * NX * NY; end = p + (size + 2879) // 2880 * 2880; t = rng_(end, end + 2880 * 400); q = 0; c = ''
    while not re.search(r'END {77}', c): c += t[q:q + 2880].decode('ascii', 'replace'); q += 2880
    T = fits.Header.fromstring(c); w = T['NAXIS1']; n = T['NAXIS2']; off = {}; o = 0
    for i in range(1, T['TFIELDS'] + 1): f = T[f'TFORM{i}']; m = re.match(r'(\d*)([A-Z])', f); k = int(m[1] or 1); s = dict(L=1, A=1, B=1, I=2, J=4, K=8, E=4, D=8)[m[2]] * k; off[T[f'TTYPE{i}'].strip()] = (o, m[2], s); o += s
    raw = np.frombuffer(rng_(end + q, end + q + w * n), 'u1').reshape(n, w); g = lambda k: np.frombuffer(raw[:, off[k][0]:off[k][0] + off[k][2]].tobytes(), {'D': '>f8', 'J': '>i4', 'E': '>f4', 'K': '>i8', 'I': '>i2'}[off[k][1]]).astype('f8'); np.savez(D / 'head.npz', t0=g('TSTART'), t1=g('TSTOP'), q=g('DQUALITY').astype(int), NT=NT, NX=NX, NY=NY, off=p); print('frames', n, 'BTJD', np.nanmin(g('TSTART')), np.nanmax(g('TSTOP')), 'offset', p)


def get():
    Q = np.load(D / 'head.npz'); NT, NX, off = int(Q['NT']), int(Q['NX']), int(Q['off']); tm = (Q['t0'] + Q['t1']) / 2; use = ((Q['q'] & 191) == 0) & np.isfinite(tm) & (tm > 1000); b = np.where(use, np.floor((tm - tm[use].min()) * 8), -1).astype(int); B = [k for k in (np.where(b == i)[0] for i in range(b.max() + 1)) if len(k) >= 8]; nx = X1 - X0; (D / 'rows').mkdir(exist_ok=True); t0 = time.time()
    def row(y):
        f = D / 'rows' / f'{y}.npy'
        if f.exists(): return
        o = np.empty((len(B), nx), 'f4')
        for x in range(0, nx, 145):                      # pieces of 145 columns, about 4.4 MB each
            n = min(145, nx - x); a = off + ((y * NX + X0 + x + 44) * NT) * 8; v = np.frombuffer(rng_(a, a + n * NT * 8), '>f4').reshape(n, NT, 2)[..., 0].astype('f4')
            for i, k in enumerate(B): s = np.sort(v[:, k], 1); c = max(1, len(k) // 8); o[i, x:x + n] = s[:, c:-c].mean(1)
        np.save(f, o)
        if y % 10 == 0: print('row', y, f'{time.time() - t0:.0f} s', flush=True)
    with ThreadPoolExecutor(4) as ex: list(ex.map(row, range(R0, R1)))
    np.savez(D / 'c55.npz', c=np.stack([np.load(D / 'rows' / f'{y}.npy') for y in range(R0, R1)], 1), t=np.array([tm[k].mean() for k in B]), n=np.array([len(k) for k in B])); print('bins', len(B), f'{time.time() - t0:.0f} s')


def clean(c, npc=5):
    from scipy.ndimage import median_filter
    T, h, w = c.shape; med = np.median(c, 0); r = c - med; r -= np.median(r, (1, 2), keepdims=True); d = np.empty_like(r)
    for x in range(0, w, 174):          # columns in blocks, to keep memory low and follow the changing scattered light
        R_ = r[:, :, x:x + 174].reshape(T, -1); M = R_.copy(); sp = 1.48 * np.median(abs(M), 0) + 1e-3 * np.maximum(med[:, x:x + 174].ravel(), 1) + .3
        for _ in range(3): U, s_, V = np.linalg.svd(M / sp, full_matrices=False); L = (U[:, :npc] * s_[:npc]) @ V[:npc] * sp; e = R_ - L; s = 1.48 * np.median(abs(e), 0) + .02; M = L + np.clip(e, -2.5 * s, 2.5 * s)
        d[:, :, x:x + 174] = e.reshape(T, h, -1)
    for k in range(T): d[k] -= median_filter(d[k], (17, 17), mode='nearest')
    sp = 1.48 * np.median(abs(d - np.median(d, 0)), 0) + .01; d -= np.median(d, 0); st = np.array([1.48 * np.median(abs(d[k] / sp)) for k in range(T)]); st /= np.median(st); print('bins with noise over 3 times the median:', int((st > 3).sum()), 'of', T); var = ((sp[None] * st[:, None, None]) ** 2).astype('f4'); var[:, sp > 4 * np.median(sp)] = 1e12; var[st > 3] = 1e12; lim = 6 * np.sqrt(var); return np.clip(d, -lim, lim), var, st


def wcs(): return known.wcs_of(known.field(55, 1, 4))


def known_():
    """Asteroids to V 20 near the band every third day, seen from TESS (SkyBoT, observer code C57)."""
    z = np.load(D / 'c55.npz')['t']; w = wcs(); ra, de = w.all_pix2world([[1075, 56]], 0)[0]; A = {}; bad = []
    def one(t):
        try: r = fi.get('https://ssp.imcce.fr/webservices/skybot/api/conesearch.php', {'-ep': f'{t + 2457000:.4f}', '-ra': f'{ra:.4f}', '-dec': f'{de:.4f}', '-rd': '2.7', '-mime': 'text', '-output': 'basic', '-loc': 'C57', '-filter': 0, '-objFilter': '111', '-from': 'client'}, timeout=120, tries=4).text
        except IOError as e: return t, str(e)
        return t, r
    from astropy.coordinates import Angle
    with ThreadPoolExecutor(3) as ex:
        for t, r in ex.map(one, np.arange(z[0], z[-1] + 2, 3.)):
            L = [l.split('|') for l in r.splitlines() if l.count('|') >= 7 and l[0] != '#']
            if not L: bad.append((float(t), r[:120])); continue
            for l in L:
                V = float(l[5]) if re.match(r'\s*[\d.]+\s*$', l[5]) else 99
                if V > 20: continue
                a, d = [float(v) for v in (l[2], l[3])] if ':' not in l[2] and l[2].strip().count(' ') == 0 else (Angle(l[2].strip() + ' hours').deg, Angle(l[3].strip() + ' degrees').deg); a = a * 15 if l[2].strip().count(' ') == 0 and a < 24 and ra > 24 else a; x, y = known.sky2pix(w, a, d); A.setdefault(l[1].strip(), []).append([float(t), float(x[0]), float(y[0]), V])
    json.dump(A, open(D / 'ast.json', 'w')); near = {k: v for k, v in A.items() if any(X0 - 20 < q[1] < X1 + 20 and -20 < q[2] < R1 + 20 for q in v)}; print('objects to V 20:', len(A), 'near these rows:', len(near), 'days without answer', len(bad), bad[:1])


def jpl():
    """SkyBoT gives places from the Earth's centre although TESS (C57) was asked: up to 20 px off. So the list is SkyBoT's, the places are JPL's, seen from TESS."""
    A = json.load(open(D / 'ast.json')); t = np.load(D / 'c55.npz')['t']; w = wcs(); L = [n for n, q in A.items() if any(X0 - 50 < p[1] < X1 + 50 and -50 < p[2] < R1 + 50 for p in q)]; Z = {}; bad = []
    def one(n):
        p = dict(format='text', COMMAND=f"'{n};'", OBJ_DATA="'NO'", MAKE_EPHEM="'YES'", EPHEM_TYPE="'OBSERVER'", CENTER="'500@-95'", START_TIME=f"'JD{2457000 + t[0] - .3:.4f}'", STOP_TIME=f"'JD{2457000 + t[-1] + .3:.4f}'", STEP_SIZE="'12h'", TIME_TYPE="'TT'", QUANTITIES="'1,9'", CSV_FORMAT="'YES'", ANG_FORMAT="'DEG'", CAL_FORMAT="'JD'", EXTRA_PREC="'YES'")
        try: r = fi.get('https://ssd.jpl.nasa.gov/api/horizons.api', p, timeout=60, tries=4).text
        except IOError: return n, None
        return n, [[float(v) for v in np.array(l.split(','))[[0, 3, 4]]] for l in r.split('$$SOE')[1].split('$$EOE')[0].strip().split('\n')] if '$$SOE' in r else None
    with ThreadPoolExecutor(4) as ex:
        for n, q in ex.map(one, L):
            if q is None: bad.append(n); continue
            q = np.array(q); x, y = known.sky2pix(w, q[:, 1], q[:, 2]); Z[n] = [[float(a - 2457000), float(b), float(c), A[n][0][3]] for a, b, c in zip(q[:, 0], x, y) if np.isfinite(b)]
    json.dump(Z, open(D / 'ast_jpl.json', 'w')); print('asteroids asked', len(L), 'placed', len(Z), 'not found', len(bad), bad[:12])


def bundle(t):
    """Pixel paths of the allowed orbits at bin times t (barycentric BTJD), one of each kind."""
    P = json.load(open(out('P1r2') / 'cloud.json')); C = cloud_of(P, n=2000, seed=1); O = known.tess(55); w = wcs(); u = known.sky2unit(*w.all_pix2world([[1075, 47]], 0)[0]); tn = np.linspace(t[0] - .1, t[-1] + .1, 15); ts = tn - np.array([O(a) @ u for a in tn]) / core.C; X = np.empty((len(C.X), 15, 2)); ob = np.array([O(a) for a in ts])
    G = np.array([core.look(x, C.t0, ts + 2457000, ob, core.P, core.MASS) for x in C.X]); G /= np.linalg.norm(G, axis=2)[..., None]
    for k in range(15): X[:, k] = np.array(known.sky2pix(w, *known.unit2sky(G[:, k].T))).T
    ok = np.isfinite(X).all((1, 2)); X = X[ok]; Cx = C.X[ok]; _, i = np.unique(np.rint(X[:, [0, 7, 14]].reshape(-1, 6) / .4).astype(int), axis=0, return_index=True); from scipy.interpolate import CubicSpline; print('orbits', len(X), 'separate paths', len(i)); return CubicSpline(tn, X[i], axis=1)(t), Cx[i], C.t0


def run():
    from search import prf
    z = np.load(D / 'c55.npz'); t = z['t']; d, var, st = clean(z['c']); A = json.load(open(D / 'ast_jpl.json')) if (D / 'ast_jpl.json').exists() else {}; nm = 0; yy, xx = np.mgrid[R0:R1, X0:X1]
    for q in A.values():
        q = np.array(sorted(q))
        if len(q) < 2: continue
        from scipy.interpolate import interp1d; kd = 'cubic' if len(q) > 3 else 'linear'; x, y = [interp1d(q[:, 0], q[:, i], kd, bounds_error=False)(t) for i in (1, 2)]
        for k in np.where(np.isfinite(x) & (x > X0 - 3) & (x < X1 + 3) & (y > R0 - 3) & (y < R1 + 3))[0]:
            i0, i1, j0, j1 = max(0, int(x[k]) - X0 - 4), int(x[k]) - X0 + 6, max(0, int(y[k]) - R0 - 4), int(y[k]) - R0 + 6; m = np.hypot(xx[j0:j1, i0:i1] - x[k], yy[j0:j1, i0:i1] - y[k]) <= 2.; var[k, j0:j1, i0:i1][m] = 1e12; nm += int(m.sum())
    print('pixels masked for asteroids', nm); B, Cx, tc = bundle(t); mid = B.mean(1, keepdims=True); PM = prf.model(55, 1, 4, 1070, 47); v, u = np.mgrid[-2:3, -2:3]; T = np.arange(len(t))
    g = 8; ST = np.stack([[prf.stamp(PM, np.array([a / g]), np.array([b / g]), 4)[0] for a in range(-4, 5)] for b in range(-4, 5)]) ; ST = np.asarray(ST, 'f4')[:, :, 2:7, 2:7]      # star shape at steps of 1/8 px
    iv = np.where(var < 1e11, 1 / var, 0); N = np.zeros((g + 1, g + 1), object)
    from scipy.ndimage import correlate
    def score(Q):
        """S/N and weight of paths Q (n, T, 2)."""
        cx, cy = np.rint(Q[..., 0]).astype(int), np.rint(Q[..., 1]).astype(int); a, b = np.rint((Q[..., 0] - cx) * g).astype(int) + 4, np.rint((Q[..., 1] - cy) * g).astype(int) + 4; num = np.zeros(len(Q)); den = np.zeros(len(Q))
        for k in T:
            K = ST[b[:, k], a[:, k]]; x, y = cx[:, k, None, None] - X0 + u, cy[:, k, None, None] - R0 + v; ok = (x >= 0) & (x < X1 - X0) & (y >= 0) & (y < R1 - R0); x, y = np.clip(x, 0, X1 - X0 - 1), np.clip(y, 0, R1 - R0 - 1); w = iv[k, y, x] * ok; num += (d[k, y, x] * w * K).sum((1, 2)); den += (w * K * K).sum((1, 2))
        return num / np.sqrt(np.maximum(den, 1e-12)), den
    def band(dy, sp):
        Q = mid + (B - mid) * sp if sp > 0 else mid + (B[:, ::-1] - mid) * -sp; best = -9, None; W = []; allz = []
        for o in (-1, -.5, 0, .5, 1): zz, w = score(Q + [0, dy + o]); W.append(w); allz.append(zz); j = int(np.argmax(zz)); best = max(best, (float(zz[j]), j, o), key=lambda r: r[0])
        return best, float(np.median(W)), np.concatenate(allz)
    _, w0 = score(B); F = 10 ** (-.4 * (22.16 - 21.09)); ctl = []; 
    for sp in (1., -1., .8, 1.2, -.8, -1.2):
        for dy in range(-12, 61, 3):
            if sp == 1. and abs(dy) < 3: continue
            b, w, a = band(dy, sp); ctl.append((sp, dy, b[0], w, float(np.median(a)), float(1.4826 * np.median(abs(a - np.median(a))))))
    ctl = np.array(ctl); g_ = ctl[:, 3] > .6 * np.median(w0); ctl = ctl[g_]; md, sd = float(np.median(ctl[:, 4])), float(np.median(ctl[:, 5])); sd = max(sd, 1.); ex = F * np.sqrt(np.median(w0)) / sd; print(f'displaced bands {len(ctl)}, scatter {sd:.2f}, expected S/N of P1 {ex:.1f} for {F:.2f} e/s (known before the band is read)', flush=True)
    b, w, a = band(0, 1.); c = (ctl[:, 2] - md) / sd; s = (b[0] - md) / sd; k = b[1]; p = B[k] + [0, b[2]]; _, wk = score(p[None]); fl = b[0] / np.sqrt(wk[0]); h = len(t) // 2; hv = [float((lambda r: r[0][0])(part(d, iv, p, sel, ST, g, u, v))) / sd for sel in (T[:h], T[h:])]; R = dict(when=time.strftime('%Y-%m-%d %H:%M UTC', time.gmtime()), bins=len(t), bins_used=int((st <= 3).sum()), paths=len(B), displaced_bands=len(ctl), scatter=round(sd, 2), expected_sn=round(float(ex), 1), best_sn=round(float(s), 2), displaced_as_high=int((c >= s).sum()), displaced_median=round(float(np.median(c)), 2), displaced_max=round(float(c.max()), 2), chance=round(float((1 + (c >= s).sum()) / (1 + len(c))), 3), best_path_middle=[round(float(q), 1) for q in p[h]], across=b[2], flux_e_s=round(float(fl), 3), halves=[round(q, 1) for q in hv], passes=bool(s >= 5 and (c >= s).mean() < .01)); json.dump(R, open(ME / 's55.json', 'w'), indent=1); np.savez(D / 'best.npz', X=Cx[k], t0=tc, path=p, t=t); print(json.dumps(R))


def part(d, iv, p, sel, ST, g, u, v):
    n = e = 0.
    for k in sel: cx, cy = [int(np.rint(q)) for q in p[k]]; K = ST[int(np.rint((p[k, 1] - cy) * g)) + 4, int(np.rint((p[k, 0] - cx) * g)) + 4]; x, y = cx - X0 + u, cy - R0 + v; ok = (x >= 0) & (x < d.shape[2]) & (y >= 0) & (y < d.shape[1]); x, y = np.clip(x, 0, d.shape[2] - 1), np.clip(y, 0, d.shape[1] - 1); w = iv[k, y, x] * ok; n += (d[k, y, x] * w * K).sum(); e += (w * K * K).sum()
    return (n / np.sqrt(max(e, 1e-12)),), e


if __name__ == '__main__': [dict(head=head, get=get, known=known_, jpl=jpl, run=run)[a]() for a in sys.argv[1:]]
