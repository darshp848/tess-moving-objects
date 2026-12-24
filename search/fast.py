"""Faster versions of the four steps of one field, with the same arithmetic (SPEED.md on branch `speed`).

Off by default. TESS_FAST=1 turns all of it on, TESS_FAST=load,clean,search,depth only the parts named.
"""
import ctypes, functools, json, os, subprocess, sys, threading, time, numpy as np
from pathlib import Path
H = Path(__file__).parent


def on(part): v = os.environ.get('TESS_FAST', ''); return v not in ('', '0') and (v == '1' or part in v.split(','))


def lib(name='fast', flags=('-ffp-contract=off', '-fno-math-errno', '-fno-trapping-math')):
    so = H / f'_{name}.so'
    if not so.exists() or so.stat().st_mtime < max((H / q).stat().st_mtime for q in (f'{name}.c', 'stack.c')):
        t = f'{so}.{os.getpid()}.tmp'; subprocess.check_call(['gcc', '-O3', '-march=native', *flags, '-shared', '-fPIC', '-o', t, str(H / f'{name}.c'), '-lm']); os.replace(t, so)
    return ctypes.CDLL(str(so))


P = ctypes.c_void_p; I = ctypes.c_int; G = ctypes.c_long; F = ctypes.c_float


def _open():
    L = lib()
    L.fr_read.argtypes = [P, I, I, P, P]; L.fr_read.restype = G; L.fr_cells.argtypes = [P, P]; L.fr_add.argtypes = [P, P, P, I]; L.fr_add.restype = F; L.fr_half.argtypes = [P, I, P]
    L.cl_read.argtypes = [P, I, I, I, P, P, I, I, I, I, I, P]; L.med0.argtypes = [P, I, I, I, I, P]; L.take.argtypes = [P, I, I, I, I, P, P]; L.submed.argtypes = [P, I, I, P]
    L.divclip.argtypes = [P, I, I, P, F]; L.unclip.argtypes = [P, P, I, I, P, P]; L.put.argtypes = [P, I, I, I, I, P]; L.rowrms.argtypes = [P, I, I, P, P, P]
    L.finish.argtypes = [P, I, I, P, P, P, F, I, I, P]; L.filt.argtypes = [P, P, P, P, I, I, I, I, P, P, G, ctypes.c_double, F, P, P, I, I, I]; L.filt.restype = F
    L.stamps_c.argtypes = [P, I, I, I, P, ctypes.c_double, P]
    for _f in (L.stamps_c, L.fr_cells, L.fr_half, L.cl_read, L.med0, L.take, L.submed, L.divclip, L.unclip, L.put, L.rowrms, L.finish): _f.restype = None
    return L


class _Later:
    """The library is compiled and opened at the first call, so the old path never needs it."""
    lock = threading.Lock()

    def __getattr__(s, k):
        with s.lock: s.__dict__['lib'] = s.__dict__.get('lib') or _open()
        f = getattr(s.lib, k); s.__dict__[k] = f; return f


L = _Later()
p = lambda a: a.ctypes.data


# ------------------------------------------------------------------ load: one process, threads, no copies
NEED = 17_600_000        # bytes: both headers and the first 2048 rows
CONN = int(os.environ.get('TESS_CONN', '4'))
_t = threading.local()


def grab(key, tries=6):
    """Header facts and the raw bytes of one frame, read straight into a buffer that is kept per thread."""
    from . import load
    from astropy.io import fits
    if not hasattr(_t, 'buf'): _t.buf = np.empty(NEED, 'u1'); _t.D = np.empty((2048, 2048), 'f4')
    b = memoryview(_t.buf)
    for i in range(tries):
        try:
            with load.sess().get(load.B + key, headers={'Range': f'bytes=0-{NEED-1}'}, timeout=(10, 60), stream=True) as r:
                r.raise_for_status(); n = 0; f = r.raw._fp                    # the plain http.client response: recv straight into the buffer
                while n < NEED:
                    k = f.readinto(b[n:])
                    if not k: break
                    n += k
                r.raw.release_conn()
            if n != NEED: raise IOError(f'{n} bytes')
            break
        except Exception:
            if i == tries - 1: raise
            time.sleep(1 + 2 * i)
    o = 0
    for hdu in range(2):
        a = o
        while True:
            c = bytes(b[o:o + 2880]); o += 2880
            if any(c[k:k + 8] == b'END     ' for k in range(0, 2880, 80)): break
    h = fits.Header.fromstring(bytes(b[a:o]).decode('ascii'))
    assert (h['SCCSA'], h['SCCED'], h['SCIROWS'], h['SCIROWE'], h['BITPIX'], h['NAXIS1']) == (45, 2092, 1, 2048, -32, 2136) and o + 2048 * 2136 * 4 <= NEED and 'BSCALE' not in h
    return dict(btjd=(h['TSTART'] + h['TSTOP']) / 2, q=int(h['DQUALITY']), key=key), h, _t.buf[o:]


def frame(key, ref):
    """(info, header) with the frame minus ref in _t.D, or (info, None) if it is not used."""
    from . import load
    info, h, raw = grab(key)
    if info['q'] & load.BADBITS or L.fr_read(p(raw), 2136, 44, p(ref) if ref is not None else None, p(_t.D)) / 2048**2 < .95: return info, None
    return info, h


def one_bin(ref, cube, b, ks):
    from scipy.ndimage import median_filter
    if not hasattr(_t, 'acc'): _t.acc = np.empty((2048, 2048), 'f4'); _t.g = np.empty((64, 64), 'f4')
    ts = []; bg = 0; nz = []
    for key in ks:
        info, h = frame(key, ref)
        if h is None: continue
        L.fr_cells(p(_t.D), p(_t.g)); g = median_filter(_t.g, 3, mode='nearest')
        nz.append(float(L.fr_add(p(_t.D), p(g), p(_t.acc), int(not ts)))); bg = bg + g; ts.append(info['btjd'])
    m = len(ts)
    if not m: return b, None, len(ks)
    L.fr_half(p(_t.acc), m, p(cube[b])); g = bg / m
    return b, dict(bin=b, btjd=float(np.mean(ts)), n=m, bg=float(np.median(g)), bgmax=float(g.max()), noise=float(np.median(nz))), len(ks)


def fill(d, ref, bins, keys, t0):
    """The loop over bins of load.main."""
    from concurrent.futures import ThreadPoolExecutor, as_completed
    cube = np.lib.format.open_memmap(d / 'cube.tmp.npy', mode='r+'); out = [None] * len(bins); done = 0; last = t0
    with ThreadPoolExecutor(CONN) as pool:
        for f in as_completed([pool.submit(one_bin, ref, cube, b, [keys[j] for j in bins[b]]) for b in range(len(bins))]):
            b, o, k = f.result(); out[b] = o; done += k
            if time.time() - last > 10: last = time.time(); print(f'{last-t0:.0f}s frames {done}/{len(keys)}', flush=True)
    return out


# ------------------------------------------------------------------ clean: in pieces that fit the cache, one spectrum of variances per block
CH = 1088
_buf = {}


def block(X, t, cfg, tn, O):
    """Same steps as clean.block. The residual times w goes to O (T, P); returns w, sigma per pixel, scale per bin."""
    from .clean import splines
    from .clib import L as C0
    T, Pn = X.shape; s = (np.maximum(tn, 1e-3) / np.median(tn)).astype('f4'); md = np.empty(Pn, 'f4'); L.med0(p(X), T, Pn, 3, 0, p(md)); L.submed(p(X), T, Pn, p(md)); S0 = splines(t, cfg['knot']).astype('f4')
    sg = np.empty(Pn, 'f4'); cuts = [(a, min(a + CH, Pn)) for a in range(0, Pn, CH)]
    def rms(Z, m, s0): L.med0(p(Z), T, m, 9, 1, p(s0)); s0 *= np.float32(1.4826); s0 += np.float32(1e-9); C0.crms0(p(Z), T, m, p(s0)); np.maximum(s0, np.float32(1e-3), out=s0); return s0
    if T not in _buf: _buf.clear(); _buf[T] = {m: [np.empty((T, m), 'f4') for _ in range(4)] for m in {b - a for a, b in cuts}}      # fresh arrays cost more in page faults than the sums
    B = _buf[T] if {b - a for a, b in cuts} <= set(_buf[T]) else _buf[T].update({m: [np.empty((T, m), 'f4') for _ in range(4)] for m in {b - a for a, b in cuts}}) or _buf[T]
    def proj(Q, y, tmp, z, of=None): np.matmul(Q, Q.T @ (y if of is None else of), out=tmp); np.subtract(y, tmp, out=z)
    for it in range(2):
        w = 1 / s; Q = np.linalg.qr(S0 * w[:, None])[0]
        for a, b in cuts:
            m = b - a; y, z, tmp, y2 = B[m]; L.take(p(X), T, Pn, a, m, p(w), p(y)); proj(Q, y, tmp, z); s0 = rms(z, m, np.empty(m, 'f4')); L.divclip(p(z), T, m, p(s0), 4.); L.put(p(O), T, Pn, a, m, p(z))
        # one product of the whole block and the same solver as before: the last component is decided by rounding, and weak peaks follow it
        U = np.linalg.eigh(O @ O.T)[1][:, -cfg['npc']:]; Q = np.linalg.qr(np.c_[Q, U])[0]
        for a, b in cuts:
            m = b - a; y, z, tmp, y2 = B[m]; L.take(p(X), T, Pn, a, m, p(w), p(y)); proj(Q, y, tmp, z); s0 = rms(z, m, np.empty(m, 'f4')); L.unclip(p(y), p(z), T, m, p(s0), p(y2))
            proj(Q, y, tmp, z, y2); sg[a:b] = rms(z, m, np.empty(m, 'f4')); L.put(p(O), T, Pn, a, m, p(z))
        h = (Q * Q).sum(1); f = np.empty(T, 'f4'); L.rowrms(p(O), T, Pn, p(sg), p(f), ctypes.cast(C0.crms1, P)); f = np.maximum(f, 1e-2) / np.sqrt(np.maximum(1 - h, .05))
        if it == 0: s = s * f; s = np.maximum(s / np.median(s), .6).astype('f4')
    s = s * f; s = np.maximum(s, .6 * np.median(s)); s[h > .5] = 1e3
    return w, sg, s.astype('f4')


def masked(meta, t, cfg, ya, yb):
    """Flat list (bin, row, column) of the pixels that clean.work blanks around known fast asteroids; rows from ya."""
    from .clean import asteroids, BLK
    ns = max(1, int(cfg['hours'])); sub = ((np.arange(ns) + .5) / ns - .5) * cfg['hours'] / 24; out = []; Hh = yb - ya
    for V, tr, dt in [(*o, q) for o in asteroids(meta) for q in sub]:
        x, y = np.interp(t + dt, tr[:, 0], tr[:, 1], np.nan, np.nan), np.interp(t + dt, tr[:, 0], tr[:, 2], np.nan, np.nan)
        rad = 12 if V < 10 else 8 if V < 13 else 5 if V < 15 else 3.6 if V < 17 else 2.6; m = int(rad)
        for k in np.where(np.isfinite(x) & (y > ya - rad) & (y < yb + rad))[0]:
            cx, cy = int(round(x[k])), int(round(y[k])); a, b = max(cx - m, 0), min(cx + m + 1, 2048); c, e = max(cy - m - ya, 0), min(cy + m + 1 - ya, Hh)
            if a < b and c < e:
                yy, xx = np.ogrid[c:e, a:b]; q = np.nonzero((xx - x[k])**2 + (yy + ya - y[k])**2 <= rad * rad); out.append((k * Hh + q[0] + c) * 2048 + q[1] + a)
    u = np.unique(np.concatenate(out)) if out else np.zeros(0, int)
    return np.c_[u // (2048 * Hh), u // 2048 % Hh, u % 2048].astype('i4')


def work(a, strip=None, half=None):
    """Same job as clean.work. strip: function (cube, first row, last row) -> own copy of these rows, with planted objects. half (0, 1): only that half of the columns."""
    from . import prf
    from .clean import CFG, BLK, UN, UD
    d, y0, mode, tag, bins, srcn = a; tag = tag or ''; d = Path(d); cfg = CFG[mode]; meta = json.load(open(d / 'meta.json'))
    t0 = np.array([b['btjd'] for b in meta['bins']]); idx = np.array([b['bin'] for b in meta['bins']]); tn = np.array([b['noise'] for b in meta['bins']]); cube = np.load(d / srcn, mmap_mode='r')
    ya, yb = max(0, y0 - 4), min(2048, y0 + BLK + 4); h = yb - ya; T = len(bins); cy = min(BLK, 2048 - y0)
    t = np.array([t0[g].mean() for g in bins]); nz = np.array([np.sqrt((tn[g]**2).sum()) / len(g) for g in bins]); go = np.r_[0, np.cumsum([len(g) for g in bins])].astype('i4'); ix = np.concatenate([idx[g] for g in bins]).astype('i4')
    N, D, norm = [np.lib.format.open_memmap(d / f'{n}_{mode}{tag}.npy', mode='r+') for n in ('N', 'D', 'norm')]; mk = masked(meta, t, cfg, ya, yb); R = {}; SG = {}; RT = {}; SC = {}; pool = []; X = np.empty((T, h * BLK), 'f4'); nb = 2048 // BLK; y00 = 0
    k0, k1 = (0, nb) if half is None else (half * nb // 2, (half + 1) * nb // 2)          # blocks to write; their neighbours are cleaned too
    if strip is not None: cube = strip(cube, ya, yb); y00 = ya
    def emit(k):
        tri = [k - 1, k, k + 1]; ok = [0 <= j < nb for j in tri]; q = mk[(mk[:, 2] >= k * BLK - 3) & (mk[:, 2] < (k + 1) * BLK + 3)].copy(); q[:, 2] -= k * BLK; q = np.ascontiguousarray(q)
        arr = lambda M: (P * 3)(*[p(M[j]) if o else None for j, o in zip(tri, ok)])
        K = np.ascontiguousarray(prf.kernel(prf.model(meta['sector'], meta['cam'], meta['ccd'], k * BLK + BLK / 2, y0 + BLK / 2), 3).astype('f4'))
        norm[y0 // BLK, k] = L.filt(arr(R), arr(SG), arr(RT), arr(SC), T, h, y0 - ya, cy, p(K), p(q), len(q), UN, UD, p(N), p(D), 2048, y0, k * BLK)
    for k in range(max(k0 - 1, 0), min(k1 + 1, nb)):
        L.cl_read(p(cube), 2048, cube.shape[1], y00, p(ix), p(go), T, ya, h, k * BLK, BLK, p(X))
        Z = pool.pop() if pool else np.empty_like(X); w, sg, s = block(X, t, cfg, nz, Z)
        sg = np.ascontiguousarray(np.maximum(sg, .6 * np.percentile(sg, 20)), 'f4'); SG[k] = sg; SC[k] = s; RT[k] = np.empty(h * BLK, 'f4'); L.finish(p(Z), T, h * BLK, p(w), p(s), p(sg), cfg['clip'], cfg['red'], int(mode == 'slow'), p(RT[k]))
        q = mk[(mk[:, 2] >= k * BLK) & (mk[:, 2] < (k + 1) * BLK)]; Z.reshape(T, h, BLK)[q[:, 0], q[:, 1], q[:, 2] - k * BLK] = 0; R[k] = Z
        if k - 1 >= k0: emit(k - 1)
        if k - 2 in R: pool.append(R.pop(k - 2))
    if k1 == nb: emit(nb - 1)
    return y0


# ------------------------------------------------------------------ search: same tracks, same sums, same refinement; Python loops moved to C
class Geo(ctypes.Structure): _fields_ = [('T', I)] + [(k, P) for k in ('dt', 'Rn', 'Re', 'Rq', 'co', 'R0', 'n', 'e', 'q')] + [('GM', ctypes.c_double)]
class Ref(ctypes.Structure): _fields_ = [('pxrad', ctypes.c_double), ('J', ctypes.c_double * 4)] + [(k, ctypes.c_double) for k in ('dlo', 'dhi', 'rlo', 'rhi', 'dv')] + [('rg', P), ('ro', P), ('nr', I)]
_S = None


def slib():
    global _S
    if _S is None:
        _S = lib('fsearch', ('-ffast-math', '-fopenmp')); _S.rates_c.argtypes = [P, ctypes.c_double, I, P, P, P, P]; _S.paths_f.argtypes = [P, I, P, P, P, I, P, P, P, P]; _S.direct_t.argtypes = [P, P, I, I, I, P, P, F, F, P, P]
        _S.refine_c.argtypes = [P, P, I, P, P, P, I, I, I, P, P, P, P, F, F]; _S.omp_set_num_threads(1); from .clib import L as C0; _S.search3.argtypes = C0.search2.argtypes
        for f in (_S.rates_c, _S.paths_f, _S.direct_t, _S.refine_c): f.restype = None
    return _S


def make_geo(tile, t, R):
    from .geom import GM
    c = lambda v: np.ascontiguousarray(v, 'f8'); k = dict(dt=c(t - tile.tref), Rn=c(R @ tile.n), Re=c(R @ tile.e), Rq=c(R @ tile.q), co=c(tile.co), R0=c(tile.R0), n=c(tile.n), e=c(tile.e), q=c(tile.q))
    return Geo(T=len(t), GM=GM, **{a: p(b) for a, b in k.items()}), k


def geo(tile):
    if not hasattr(tile, '_geo'): tile._geo = make_geo(tile, tile.t, tile.R)
    return tile._geo[0]


def tracks(tile, cfg):
    """geom.tracks with the dictionary replaced by sorting: same tracks in the same order."""
    tol = cfg['tol']; lo, hi = cfg['delta']; gam = np.geomspace(1 / hi, 1 / lo, 60); t = tile.t; k = np.linspace(0, len(t) - 1, 40).astype(int); tk = t[k]
    A = np.c_[np.ones(len(k)), tk - tile.tref]; Q = np.eye(len(k)) - A @ np.linalg.pinv(A); shapes = np.array([Q @ tile.path(1 / g, 0., 0., tk, R=tile.R[k]) for g in gam]); use = [0]
    for i in range(1, len(gam)):
        if np.abs(shapes[i] - shapes[use[-1]]).max() > tol: use.append(i)
    mid = [(a + b) // 2 for a, b in zip(use, use[1:] + [len(gam) - 1])]; par = []; x = tk - tk.mean(); x = np.ascontiguousarray(x / (x @ x)); S = slib(); gk = make_geo(tile, tk, tile.R[k])
    for i in range(len(use)):
        ds = 1 / gam[use[i]:(use[i + 1] if i + 1 < len(use) else len(gam))]; c = 1 / gam[mid[i]]; R = []
        for d in sorted({ds[0], ds[-1], c, *ds[::6]}):
            a, b = tile.grid(d, cfg['dv']); v = np.empty((len(a), 2)); S.rates_c(ctypes.byref(gk[0]), d, len(a), p(a), p(b), p(x), p(v)); s = np.hypot(*v.T); j = np.where((s >= cfg['rate'][0]) & (s <= cfg['rate'][1]))[0]   # x sums to 0
            R.append(np.c_[np.full(len(j), d), a[j], b[j], v[j]])
        R = np.concatenate(R); key = np.round(R[:, 3:] / cfg['dv']).astype(int); u, first, inv = np.unique(key @ [100003, 1], return_index=True, return_inverse=True)
        o = np.lexsort((np.arange(len(R)), np.abs(R[:, 0] - c), inv)); win = o[np.searchsorted(inv[o], np.arange(len(u)))]; par.append(R[win[np.argsort(first)]])
    return np.concatenate(par), len(use)


def plan(F_, tile, par, sign):
    """order() and plan() once per tile: the reversed tracks have the same shifts with the other sign (rounding is symmetric)."""
    from . import stack
    if not hasattr(tile, '_plan') or tile._plan[0] is not par: o = stack.order(par); tile._plan = par, o, stack.plan(F_, tile, par[o], 1)
    _, o, q = tile._plan
    return (o, q) if sign > 0 else (o, {**q, 'ds': np.ascontiguousarray(-q['ds']), 'ex': np.ascontiguousarray(-q['ex'])})


def noise(F_, tile, par, sign, x0, y0, dmin, n=9000, seed=1):
    """stack.noise with the paths and the sums in C. b comes back as one total per track."""
    from . import stack
    S = slib(); real = stack.score
    class T_:                                                       # same code path for everything but the sums
        @staticmethod
        def paths(dl, va, vb): return _Lazy(dl, va, vb), _Lazy(dl, va, vb)
    def score(_, X, Y):
        dl, va, vb, ox, oy = [np.ascontiguousarray(q, 'f8') for q in (*X.par, X.off, Y.off)]; m = len(dl); T = len(tile.t); px = np.empty((m, T), 'f4'); py = np.empty((m, T), 'f4')
        S.paths_f(ctypes.byref(geo(tile)), m, p(dl), p(va), p(vb), sign, p(ox), p(oy), p(px), p(py)); a = np.empty(m, 'f4'); b = np.empty(m, 'f4')
        from .clean import UN, UD
        S.direct_t(p(F_.N), p(F_.D), F_.N.shape[1], T, m, p(px), p(py), UN, UD, p(a), p(b)); return a[:, None], b[:, None], a / np.sqrt(np.maximum(b, 1e-3))
    stack.score = score
    try: return stack.noise(F_, T_, par, sign, x0, y0, dmin, n, seed)
    finally: stack.score = real


class _Lazy:
    """Stands for sign * paths + offsets until score() needs it."""
    def __init__(s, *par): s.par = par
    def __rmul__(s, sign): return s
    def __add__(s, off): s.off = np.ravel(off); return s


def refine(F_, tile, Pk, sign, xy):
    """stack.refine for all peaks of a tile at once: list of ((x, y, delta, va, vb), score, (seg N, seg D))."""
    from .clean import UN, UD
    from .stack import NG
    m = len(Pk)
    if not m: return []
    tile.reflex(np.zeros(1)); g, o = tile._rf; g = np.ascontiguousarray(g, 'f8'); o = np.ascontiguousarray(o[:, [0, 2, 1, 3]], 'f8'); c = F_.cfg
    pxrad = np.linalg.norm(tile.co[1:3], axis=1).mean() * 100; J = tile.co[1:3].T * 100 / pxrad; lim = np.log([c['delta'][0] * .85, c['delta'][1] * 1.2])
    f = Ref(pxrad=pxrad, J=(ctypes.c_double * 4)(*J.ravel()), dlo=lim[0], dhi=lim[1], rlo=c['rate'][0], rhi=c['rate'][1], dv=c['dv'], rg=p(g), ro=p(o), nr=len(g))
    inp = np.ascontiguousarray(np.c_[xy, Pk[:, :3]], 'f8'); out = np.empty((m, 6)); a = np.empty((m, NG), 'f4'); b = np.empty((m, NG), 'f4'); seg = np.ascontiguousarray(F_.g, 'i4')
    slib().refine_c(p(F_.N), p(F_.D), F_.N.shape[1], ctypes.byref(geo(tile)), ctypes.byref(f), p(seg), NG, sign, m, p(inp), p(out), p(a), p(b), UN, UD)
    return [(tuple(map(float, q[:5])), float(q[5]), (a[i], b[i])) for i, q in enumerate(out)]


# ------------------------------------------------------------------ depth: planted objects only in the rows that are cleaned
def planted(d, mode, add):
    """strip() for work(): copies the rows and adds the stamps with the same rounding as inject.run (float32 sum, stored as float16)."""
    def strip(cube, a, b):
        S = np.array(cube[:, a:b])
        for i, Ls in add.items():
            Q = [(cx, cy, k) for cx, cy, k in Ls if cy + 6 > a and cy - 5 < b]
            if not Q: continue
            z = S[i].astype('f4')
            for cx, cy, k in Q: u, v = max(cy - 5, a), min(cy + 6, b); z[u - a:v - a, cx - 5:cx + 6] += k[u - cy + 5:v - cy + 5]
            S[i] = z
        return S
    return strip


_D = {}


def _depth_job(q): a, half = q; return work(a, planted(*_D['x']), half)


def depth_clean(d, mode, add, rows, bins):
    """The two strips of depth.run as four jobs. The processes are forked and see the stamps without copying."""
    from multiprocessing import get_context
    _D['x'] = d, mode, add
    with get_context('fork').Pool(4) as pool: pool.map(_depth_job, [((str(d), y, mode, '_dep', bins, 'cube.npy'), h) for y in rows for h in (0, 1)], chunksize=1)


# ------------------------------------------------------------------ after the search, and between fields
def unique_tracks(X, r=6., n=2):
    """The loop of report.dedupe, one array operation per peak: indices of tracks that share fewer than n places with a kept one."""
    X = np.asarray(X); K = np.empty_like(X); keep = []
    for i in range(len(X)):
        if keep and ((np.hypot(*(X[i] - K[:len(keep)]).transpose(2, 0, 1)) < r).sum(1) >= n).any(): continue
        K[len(keep)] = X[i]; keep.append(i)
    return keep


@functools.lru_cache(4)
def known_list(f, stamp): return json.loads(Path(f).read_text())      # known.match reads the 1 MB list again for every peak


def alive(f):
    try: c = Path(f'/proc/{int(f.read_text())}/cmdline').read_bytes()
    except (OSError, ValueError): return False
    return b'search.fast' in c and b'ahead' in c


def ahead(sec, cam, ccd):
    """Load the next field and make its list of known objects in a process of low priority. field.main waits for it if it comes to that field."""
    d = H.parent / 'data' / f's{sec:04}_{cam}_{ccd}'; d.mkdir(parents=True, exist_ok=True)
    if alive(d / 'ahead.pid') or (d / 'meta.json').exists(): return      # under way (a restarted field) or ready
    log = open(H.parent / 'data' / f'ahead_{d.name}.log', 'w')
    q = subprocess.Popen(['nice', '-n', '10', sys.executable, '-m', 'search.fast', 'ahead', *map(str, (sec, cam, ccd))], cwd=H.parent, stdout=log, stderr=log, start_new_session=True); (d / 'ahead.pid').write_text(str(q.pid)); return q


@functools.lru_cache(4)
def _at(sector, cam, ccd, t0, stamp):
    """Place and possible velocities of every known object at t0, as known.match computes them, once for all peaks."""
    from .known import load_known, CubicSpline
    Z, XY, VS = [], [], []
    for z in load_known(sector, cam, ccd):
        vs = [(z['vx'], z['vy'])]
        if len(z.get('track', ())) > 1:
            A = np.array(z['track']); t = A[:, 0]
            if not t[0] - 1.5 <= t0 <= t[-1] + 1.5: continue
            if len(t) > 3: X, Y = CubicSpline(t, A[:, 1:3])(t0)
            else: X, Y = np.interp(t0, t, A[:, 1]), np.interp(t0, t, A[:, 2])
            for hw in (3, 6):
                q = np.abs(t - t0) <= hw
                if q.sum() > 2: vs.append((np.polyfit(t[q], A[q, 1], 1)[0], np.polyfit(t[q], A[q, 2], 1)[0]))
        else:
            if not z['on_chip'][0] - .5 <= t0 <= z['on_chip'][1] + .5: continue
            X, Y = z['x'] + z['vx'] * (t0 - z['btjd_mid']), z['y'] + z['vy'] * (t0 - z['btjd_mid'])
        Z.append(z); XY.append((X, Y)); VS.append(vs)
    return Z, np.array(XY, float).reshape(-1, 2), VS


def match_known(sector, cam, ccd, t0, x, y, vx, vy, tol_px, tol_v):
    from .known import OUT, load_known
    f = OUT / f's{sector:04}_c{cam}_ccd{ccd}.json'; f.exists() or load_known(sector, cam, ccd); Z, XY, VS = _at(sector, cam, ccd, t0, f.stat().st_mtime_ns); out = []
    s = np.hypot(XY[:, 0] - x, XY[:, 1] - y)
    for i in np.where(s <= tol_px)[0]:
        dv = float(min(np.hypot(a - vx, b - vy) for a, b in VS[i]))
        if dv <= tol_v: out.append({**Z[i], 'sep_px': round(float(s[i]), 2), 'dv': round(dv, 3)})
    return sorted(out, key=lambda z: z['sep_px'])


def stamps(F_, q, R, T):
    from .clean import UN, UD
    q = np.ascontiguousarray(q, 'f8'); n = 2 * R + 1; N = np.zeros((T, n, n), 'f4'); D = np.zeros_like(N)
    for A, O, s in ((F_.N, N, UN), (F_.D, D, UD)): L.stamps_c(p(A), A.shape[1], T, R, p(q), s, p(O))
    return N, D


def known_aside(sec, cam, ccd):
    from .known import OUT
    if (OUT / f's{sec:04}_c{cam}_ccd{ccd}.json').exists(): return None
    return subprocess.Popen([sys.executable, '-m', 'search.known', *map(str, (sec, cam, ccd))], cwd=H.parent, stdout=subprocess.DEVNULL)


def wait_ahead(sec, cam, ccd):
    """If a process of ahead() is still at work on this field, wait for its end; if it died, the normal way starts from the beginning."""
    f = H.parent / 'data' / f's{sec:04}_{cam}_{ccd}' / 'ahead.pid'
    if not f.exists(): return
    while alive(f): time.sleep(.5)
    f.unlink(missing_ok=True)


if __name__ == '__main__':
    from . import load, known, prf
    a = list(map(int, sys.argv[2:5])); q = known_aside(*a); load.main(*a); q and q.wait(); known.load_known(*a); prf.raw(*a); print('ahead: ready', flush=True)
