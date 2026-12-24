"""Known minor planets and comets on one TESS CCD in one sector, seen from TESS.

python -m search.known SECTOR CAM CCD [...more triples]      writes known/sSSSS_cC_ccdD.json

How it works
 1. Orbits: today's MPCORB.DAT (all numbered, unnumbered and one-opposition objects, which includes the
    Distant list) plus JPL SBDB comets. Every orbit is integrated numerically from its own epoch to the
    middle of the sector under the Sun and 8 planets (DE440). SkyBoT is not needed.
 2. Positions are astrometric ICRF (light time, no aberration) from the JPL trajectory of TESS (-95).
 3. For r > 5.5 au (V < 23.5), comets, and other slow objects (rate < 20 px/day, r > 4.5 au, V < 22) the
    track is replaced by JPL Horizons (CENTER=500@-95). `src` says which one was used.
Pixels: 0-based x = column-44, y = row in the trimmed 2048 x 2048 image. BTJD = BJD(TDB) - 2457000.
The magnitude is V from H and G (comets: total magnitude). Published H values can be wrong by 0.3 mag.

Cache (about 1 GB for 55 sectors): $TESS_KNOWN_CACHE or /home/user/tess_cache/known. The first call for a new
set of 13 sectors runs the integration (about 90 s on one core). After that one CCD takes 2-20 s.
Asteroids with rate >= 25 px/day are kept to V = 21; if fainter than V = 19 they carry no `track`, `type`, `src` or `bend_px`.
"""
import gzip, io, json, os, re, sys, threading, time, warnings
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import numpy as np, requests
from numba import njit
from astropy.io import fits
from astropy.wcs import WCS
from scipy.interpolate import CubicSpline
warnings.filterwarnings('ignore')

OUT = Path(__file__).resolve().parent.parent / 'known'
CACHE = Path(os.environ.get('TESS_KNOWN_CACHE', '/home/user/tess_cache/known'))
S3 = 'https://stpubdata.s3.amazonaws.com/'
HZ = 'https://ssd.jpl.nasa.gov/api/horizons.api'
GMS = 0.01720209894846 ** 2
CLIGHT = 173.144632674                      # au/day
# DE440 GM ratios to the Sun: Mercury, Venus, Earth+Moon, Mars, Jupiter, Saturn, Uranus, Neptune
GMP = GMS / np.array([6023657.9, 408523.72, 328900.56, 3098703.6, 1047.348625, 3497.9018, 22902.944, 19412.26])
EPS = np.deg2rad(84381.448 / 3600)
VMAX_FAST, VMAX_FAR = 21.5, 23.5            # r < 4.5 au, r > 4.5 au
TRACK_RATE = 25.
tls = threading.local()


def get(url, params=None, tries=6, timeout=60, check=None, **k):
    for i in range(tries):
        try:
            if not hasattr(tls, 's'): tls.s = requests.Session()
            r = tls.s.get(url, params=params, timeout=(10, timeout), **k); r.raise_for_status()
            if check and not check(r): raise IOError('incomplete answer: ' + r.text[:200])
            return r
        except Exception:
            if i == tries - 1: raise
            time.sleep(1.5 * 2 ** i)


def cached(name, url):
    f = CACHE / name
    if not f.exists():
        CACHE.mkdir(parents=True, exist_ok=True)
        b = get(url, timeout=300).content; t = f.with_suffix(f'.tmp{os.getpid()}'); t.write_bytes(b); t.rename(f)
    return f


# ---------------------------------------------------------------- TESS frames
def ls(prefix, delim=None):
    out, tok = [], None
    while True:
        q = {'list-type': '2', 'prefix': prefix}
        if delim: q['delimiter'] = delim
        if tok: q['continuation-token'] = tok
        r = get(S3, q).text
        out += re.findall('<CommonPrefixes><Prefix>(.*?)</Prefix>' if delim else '<Key>(.*?)</Key>', r)
        m = re.search('<NextContinuationToken>(.*?)</Next', r)
        if not m: return out
        tok = m[1]


def key_btjd(key):
    """Start time in the file name (UTC) as TDB - 2457000, not barycentred."""
    m = re.search(r'tess(\d{4})(\d{3})(\d\d)(\d\d)(\d\d)-', key)
    y, d, H, M, S = map(int, m.groups())
    return (np.datetime64(f'{y}-01-01') - np.datetime64('2000-01-01')).astype(int) + d - 1 + 2451544.5 - 2457000 \
        + (H + (M + S / 60) / 60) / 24 + 69.184 / 86400


LAST = 111


def sector_days():
    """{sector: [day prefixes]} for Sectors 1 to LAST that are in the bucket."""
    f = CACHE / 'sector_days.json'; r = json.loads(f.read_text()) if f.exists() else {}
    todo = [s for s in range(1, LAST + 1) if str(s) not in r]
    if todo:
        def one(s): return [d for y in ls(f'tess/public/ffi/s{s:04}/', '/') for d in ls(y, '/')]
        with ThreadPoolExecutor(8) as p: r.update(zip(map(str, todo), p.map(one, todo)))
        CACHE.mkdir(parents=True, exist_ok=True); t = f.with_suffix(f'.tmp{os.getpid()}'); t.write_text(json.dumps(r)); t.rename(f)
    return {int(k): v for k, v in r.items() if v}


def day_btjd(prefix):
    y, d = prefix.strip('/').split('/')[-2:]
    return key_btjd(f'tess{y}{d}000000-')


def mids():
    """Reference epoch per sector, JD(TDB) at n+0.5."""
    return {s: np.floor((day_btjd(d[0]) + day_btjd(d[-1]) + 1) / 2) + 2457000.5 for s, d in sector_days().items()}


def trimmed_wcs(h):
    h = h.copy(); h['CRPIX1'] -= 44; h['NAXIS1'] = h['NAXIS2'] = 2048
    return WCS(h)


def field(sector, cam, ccd):
    """dict: header of one good mid-sector frame, first and last frame time (BTJD, start and end)."""
    f = CACHE / f'hdr_s{sector:04}_{cam}_{ccd}.json'
    if f.exists(): return json.loads(f.read_text())
    days = sector_days()[sector]
    ffic = lambda d: sorted(k for k in ls(f'{d}{cam}-{ccd}/') if k.endswith('ffic.fits'))
    nz = lambda ds: next(k for k in map(ffic, ds) if k)
    a, b = nz(days)[0], nz(days[::-1])[-1]
    mid = (key_btjd(a) + key_btjd(b)) / 2
    best = None
    for d in sorted(days, key=lambda d: abs(day_btjd(d) + .5 - mid)):
        ks = ffic(d)
        for k in ks[len(ks) // 2::max(1, len(ks) // 4)]:
            raw = get(S3 + k, headers={'Range': 'bytes=0-287999'}).content
            h = header1(raw)
            if h is None or 'CRVAL1' not in h or h.get('CTYPE1', '').find('SIP') < 0: continue
            if best is None: best = (k, h)
            if h.get('DQUALITY', 0) == 0: best = (k, h); break
        else: continue
        break
    k, h = best
    keep = 'NAXIS|CTYPE|CUNIT|CRVAL|CRPIX|CD\\d_|PC\\d_|CDELT|A_|B_|AP_|BP_|A_ORDER|WCSAXES|RADESYS|EQUINOX|DQUALITY|TSTART|TSTOP'
    H = {c: h[c] for c in h if re.match(keep, c) and h[c] is not None}
    exp = 0.0208 if sector <= 26 else 0.0069 if sector <= 55 else 0.0023
    o = dict(key=k, t0=key_btjd(a), t1=key_btjd(b) + exp, header=H)
    f.write_text(json.dumps(o)); return o


def header1(raw):
    """Header of HDU 1 from the first bytes of the file."""
    pos = 0
    for n in range(2):
        cards = []
        while True:
            blk = raw[pos:pos + 2880]
            if len(blk) < 2880: return None
            cards.append(blk.decode('ascii', 'replace')); pos += 2880
            if re.search(r'END {77}$|END {77}', blk.decode('ascii', 'replace')) : break
        h = fits.Header.fromstring(''.join(cards))
        if n == 1: return h
        assert h['NAXIS'] == 0


def wcs_of(fd):
    h = fits.Header()
    for k, v in fd['header'].items(): h[k] = v
    h['NAXIS'] = 2
    return trimmed_wcs(h)


def sky2pix(w, ra, dec):
    """0-based trimmed pixels, nan when far off the field."""
    ra, dec = np.atleast_1d(ra).astype(float), np.atleast_1d(dec).astype(float)
    a0, d0 = np.deg2rad(w.wcs.crval); a, d = np.deg2rad(ra), np.deg2rad(dec)
    near = np.sin(d) * np.sin(d0) + np.cos(d) * np.cos(d0) * np.cos(a - a0) > np.cos(np.deg2rad(20))
    x = np.full(ra.shape, np.nan); y = x.copy()
    if not near.any(): return x, y
    X = np.array(w.wcs_world2pix(ra[near], dec[near], 0)).T       # linear part
    ok = (np.abs(X - 1024) < 1700).all(1); foc = X[ok]; P = foc.copy()
    for _ in range(12): P += foc - np.array(w.pix2foc(P[:, 0], P[:, 1], 0)).T   # invert SIP
    good = np.abs(foc - np.array(w.pix2foc(P[:, 0], P[:, 1], 0)).T).max(1, initial=0) < .01
    P[~good] = np.nan; Q = np.full(X.shape, np.nan); Q[ok] = P; x[near], y[near] = Q.T
    return x, y


# ---------------------------------------------------------------- Solar System
_eph = None
def eph():
    global _eph
    if _eph is None:
        from jplephem.spk import SPK
        _eph = SPK.open(str(cached('de440s.bsp', 'https://naif.jpl.nasa.gov/pub/naif/generic_kernels/spk/planets/de440s.bsp')))
    return _eph


AU = 149597870.7
def body(i, jd):
    return eph()[0, i].compute(jd, 0.).T / AU
def sun_state(jd):
    p, v = eph()[0, 10].compute_and_differentiate(np.atleast_1d(jd), 0.)
    return p.T / AU, v.T / AU
def bodies(jd):
    """(T, 9, 3) barycentric positions, the Sun first, order matching MASS."""
    return np.stack([body(i, jd) for i in (10, 1, 2, 3, 4, 5, 6, 7, 8)], 1)
MASS = np.r_[GMS, GMP]


def tess(sector):
    """Spline of the barycentric TESS position (au) over the sector, argument BTJD (TDB)."""
    f = CACHE / f'tess_s{sector:04}.npy'
    if not f.exists():
        m = mids()[sector]
        q = dict(format='text', COMMAND="'-95'", OBJ_DATA="'NO'", MAKE_EPHEM="'YES'", EPHEM_TYPE="'VECTORS'", CENTER="'500@0'",
                 START_TIME=f"'JD{m-17}'", STOP_TIME=f"'JD{m+17}'", STEP_SIZE="'1h'", VEC_TABLE="'1'", CSV_FORMAT="'YES'",
                 REF_PLANE="'FRAME'", OUT_UNITS="'AU-D'")
        r = get(HZ, q, check=lambda r: '$$EOE' in r.text).text
        rows = [l.split(',') for l in r.split('$$SOE')[1].split('$$EOE')[0].strip().split('\n')]
        np.save(f, np.array([[float(c[0]) - 2457000] + [float(v) for v in c[2:5]] for c in rows]))
    A = np.load(f); return CubicSpline(A[:, 0], A[:, 1:])


def coef(order=9):
    k = np.arange(order); j = np.arange(order)
    A = np.array([(-j.astype(float)) ** q for q in k]); b = (1 + (-1.) ** k) / ((k + 1) * (k + 2))
    return np.linalg.solve(A, b)


@njit(fastmath=True, cache=True)
def acc(P, B, M, A):
    n = P.shape[1]; A[:] = 0
    for b in range(B.shape[0]):
        bx, by, bz, m = B[b, 0], B[b, 1], B[b, 2], M[b]
        for i in range(n):
            x = bx - P[0, i]; y = by - P[1, i]; z = bz - P[2, i]
            r2 = x * x + y * y + z * z + 1e-7
            f = m / (r2 * np.sqrt(r2))
            A[0, i] += f * x; A[1, i] += f * y; A[2, i] += f * z


@njit(fastmath=True, cache=True)
def rk4(P, V, B, M, h):
    """One step; B holds bodies at t, t+h/2, t+h."""
    a1 = np.empty_like(P); a2 = a1.copy(); a3 = a1.copy(); a4 = a1.copy()
    acc(P, B[0], M, a1); acc(P + h / 2 * V, B[1], M, a2)
    acc(P + h / 2 * V + h * h / 4 * a1, B[1], M, a3); acc(P + h * V + h * h / 2 * a2, B[2], M, a4)
    return P + h * V + h * h / 6 * (a1 + a2 + a3), V + h / 6 * (a1 + 2 * a2 + 2 * a3 + a4)


@njit(fastmath=True, cache=True)
def march(P, V, B, M, C, h, nout, out):
    """Explicit Stormer steps of h days. B: bodies every h/8. out[k]: state at step nout[k]."""
    K = len(C); n = P.shape[1]; N = nout.max() + 2
    X = np.empty((5, 3, n)); F = np.empty((K, 3, n))
    X[0] = P; acc(P, B[0], M, F[0]); s = 0; t8 = 0
    while s < K + 4:                                  # start: RK4 with h/4
        for q in range(4):
            P, V = rk4(P, V, B[t8:t8 + 3], M, h / 4); t8 += 2
        s += 1; X[s % 5] = P; acc(P, B[8 * s], M, F[s % K])
        for k in range(len(nout)):
            if nout[k] == s: out[k, :3] = P; out[k, 3:] = V
    while s < N:
        a = X[s % 5]; b = X[(s - 1) % 5]; o = X[(s + 1) % 5]
        for d in range(3):
            for i in range(n): o[d, i] = 2 * a[d, i] - b[d, i]
        for j in range(K):
            c = C[j] * h * h; f = F[(s - j) % K]
            for d in range(3):
                for i in range(n): o[d, i] += c * f[d, i]
        s += 1; acc(o, B[8 * s], M, F[s % K])
        for k in range(len(nout)):
            if nout[k] == s - 2 and nout[k] > K + 4:
                for d in range(3):
                    for i in range(n):
                        out[k, d, i] = X[(s - 2) % 5][d, i]
                        out[k, 3 + d, i] = (8 * (X[(s - 1) % 5][d, i] - X[(s - 3) % 5][d, i]) - (X[s % 5][d, i] - X[(s - 4) % 5][d, i])) / (12 * h)


def kepler_state(q, e, M, inc, node, peri):
    """Heliocentric ICRF state from elements in radians; M is the mean anomaly (e<1) or n*(t-Tp) otherwise."""
    q, e, M = map(np.asarray, (q, e, M)); E = np.empty_like(q); el = e < 1
    m = np.mod(M[el] + np.pi, 2 * np.pi) - np.pi; ee = e[el]; x = m + np.sign(m) * .85 * ee
    for _ in range(60): x -= np.clip((x - ee * np.sin(x) - m) / (1 - ee * np.cos(x)), -1, 1)
    E[el] = x
    hy = ~el; eh = np.maximum(e[hy], 1 + 1e-9); mh = M[hy]; x = np.arcsinh(mh / eh)
    for _ in range(100): x -= np.clip((eh * np.sinh(x) - x - mh) / (eh * np.cosh(x) - 1), -1, 1)
    E[hy] = x; e = np.where(el, e, np.maximum(e, 1 + 1e-9)); a = q / np.abs(1 - e); n = np.sqrt(GMS / a ** 3)
    s = np.sqrt(np.abs(1 - e * e))
    c, sn = np.where(el, np.cos(E), np.cosh(np.clip(E, -50, 50))), np.where(el, np.sin(E), np.sinh(np.clip(E, -50, 50)))
    sg = np.where(el, 1, -1); X = a * sg * (c - e); Y = a * s * sn; rr = a * np.abs(1 - e * c)
    vx = -a * a * n / rr * sn; vy = a * a * n / rr * s * c
    co, so, cn, sN, ci, si = np.cos(peri), np.sin(peri), np.cos(node), np.sin(node), np.cos(inc), np.sin(inc)
    Pv = np.array([co * cn - so * sN * ci, co * sN + so * cn * ci, so * si])
    Q = np.array([-so * cn - co * sN * ci, -so * sN + co * cn * ci, co * si])
    R = np.array([[1, 0, 0], [0, np.cos(EPS), -np.sin(EPS)], [0, np.sin(EPS), np.cos(EPS)]])
    return R @ (Pv * X + Q * Y), R @ (Pv * vx + Q * vy)


# ---------------------------------------------------------------- orbit catalogue
def unpack(s):
    """MPC packed provisional designation or number to readable form."""
    s = s.strip(); L = '0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz'
    if len(s) == 5:
        if s[0] == '~': return str(620000 + sum(L.index(c) * 62 ** (3 - i) for i, c in enumerate(s[1:])))
        return str(L.index(s[0]) * 10000 + int(s[1:]))
    if s[0] == '_':
        n = sum(L.index(c) * 62 ** (3 - i) for i, c in enumerate(s[3:]))
        y = 2000 + L.index(s[1]); n += 15500; q, r = divmod(n, 25); H = 'ABCDEFGHJKLMNOPQRSTUVWXYZ'
        return f'{y} {s[2]}{H[r]}{q}'
    if s[:2] in ('PL', 'T1', 'T2', 'T3'): return f'{s[3:]} {s[0]}-{s[1]}'
    n = L.index(s[4]) * 10 + int(s[5])
    return f'{L.index(s[0])}{s[1:3]} {s[3]}{s[6]}{n or ""}'


def load_orbits():
    """Arrays for every orbit that could reach the magnitude limits, sorted by epoch."""
    f = CACHE / 'orbits.npz'
    if f.exists(): return dict(np.load(f, allow_pickle=False))
    raw = gzip.open(cached('MPCORB.DAT.gz', 'https://www.minorplanetcenter.net/iau/MPCORB/MPCORB.DAT.gz')).read()
    raw = raw[raw.index(b'\n', raw.index(b'\n-----') + 1) + 1:]
    L = [l for l in raw.split(b'\n') if len(l) > 150]; W = 194
    A = np.frombuffer(b''.join(l[:W].ljust(W) for l in L), 'S1').reshape(-1, W); del raw, L
    col = lambda a, b: np.ascontiguousarray(A[:, a:b]).view(f'S{b-a}')[:, 0]
    num = lambda a, b, d=np.nan: np.array([float(x) if x.strip() else d for x in col(a, b).tolist()])
    H, G = num(8, 13), num(14, 19, .15)
    ep = col(20, 25); u, iv = np.unique(ep, return_inverse=True); D = b'0123456789ABCDEFGHIJKLMNOPQRSTUV'
    jd = np.array([(np.datetime64(f"{D.index(x[:1])}{x[1:3].decode()}-{D.index(x[3:4]):02}-{D.index(x[4:5]):02}") - np.datetime64('2000-01-01')).astype(int) + 2451544.5 for x in u.tolist()])[iv]
    M, w, O, i = [np.deg2rad(num(a, a + b)) for a, b in ((26, 9), (37, 9), (48, 9), (59, 9))]
    e, a = num(70, 79), num(92, 103); q = a * (1 - e)
    dist = np.maximum(q, 1.02)
    best = H + 5 * np.log10(np.maximum(q, .3) * np.maximum(dist - 1.02, .02))      # brightest possible
    ok = np.isfinite(H) & (best < np.where(a * (1 + e) > 4.5, VMAX_FAR, VMAX_FAST)) & (jd > 2451544) & (e < .999)
    ix = np.where(ok)[0]
    name = np.array([re.sub(r'\s+', ' ', x.decode('latin1')).strip() for x in col(166, 194)[ix].tolist()])
    desig = np.array([unpack(x.decode()) for x in col(0, 7)[ix].tolist()])
    P, V = kepler_state(q[ix], e[ix], M[ix], i[ix], O[ix], w[ix]); jd = jd[ix]; H = H[ix]; G = G[ix]; kind = np.zeros(len(ix), 'i1')
    # comets from JPL
    t = cached('comets.json', 'https://ssd-api.jpl.nasa.gov/sbdb_query.api?fields=full_name,pdes,epoch,e,q,i,om,w,tp,M1,K1,M2,K2&sb-kind=c&full-prec=true')
    F = lambda x: float(x) if x not in (None, '') else np.nan
    C = [r for r in json.loads(t.read_text())['data'] if F(r[2]) > 2455000]
    c = np.array([[F(v) for v in r[2:]] for r in C]); ce, cq = c[:, 1], c[:, 2]
    n = np.sqrt(GMS / (cq / np.maximum(np.abs(1 - ce), 1e-9)) ** 3)
    cM = n * (c[:, 0] - c[:, 6]); Pc, Vc = kepler_state(cq, ce, cM, *np.deg2rad(c[:, [3, 4, 5]].T))
    g = np.isfinite(Pc).all(0) & np.isfinite(Vc).all(0); g &= np.abs(c[:, 0] - np.floor(c[:, 0]) - .5) < 1e-6
    H = np.r_[H, np.where(np.isfinite(c[:, 7]), c[:, 7], c[:, 9])[g]]; G = np.r_[G, np.where(np.isfinite(c[:, 8]), c[:, 8], 8.)[g]]
    H = np.where(np.isfinite(H), H, 99.)
    P = np.c_[P, Pc[:, g]]; V = np.c_[V, Vc[:, g]]; jd = np.r_[jd, c[g, 0]]; kind = np.r_[kind, np.ones(g.sum(), 'i1')]
    name = np.r_[name, [r[0].strip() for r, k in zip(C, g) if k]]; desig = np.r_[desig, [r[1] for r, k in zip(C, g) if k]]
    s, sv = [z.T for z in sun_state(jd)]
    o = np.argsort(jd, kind='stable')
    r = dict(P=(P + s)[:, o], V=(V + sv)[:, o], jd=jd[o], H=H[o].astype('f4'), G=G[o].astype('f4'), kind=kind[o], name=name[o], desig=desig[o])
    t = CACHE / f'orbits{os.getpid()}.npz'; np.savez(t, **r); t.rename(f); return r


def states(sector, log=print):
    """Barycentric states (6, N) at the sector reference epoch, for all orbits."""
    f = CACHE / f'state_s{sector:04}.npy'
    if f.exists(): return np.load(f, mmap_mode='r')
    T = mids(); first = (sector - 1) // 13 * 13 + 1
    secs = [s for s in range(first, min(first + 13, LAST + 1)) if s in mids()]
    o = load_orbits(); n = len(o['jd']); t0 = time.time()
    log(f'integrating {n} orbits to sectors {secs[0]}-{secs[-1]}', flush=True)
    out = np.zeros((len(secs), 6, n), 'f4'); jd = o['jd']; tj = np.array([T[s] for s in secs]); C = coef()
    lo, hi = min(tj.min(), jd.min()) - 16, max(tj.max(), jd.max()) + 16
    grid = np.arange(int((hi - lo) * 4) + 9) / 4 + lo; B = bodies(grid)              # every 0.25 d
    ue, st, ct = np.unique(jd, return_index=True, return_counts=True); done = 0; mark = time.time()
    for e, s, c in zip(ue, st, ct):
        for sg in (-1, 1):
            k = np.where((tj <= e) if sg < 0 else (tj > e))[0]
            if not len(k): continue
            nst = np.abs(tj[k] - e) // 2; rem = tj[k] - (e + sg * 2 * nst)           # 0 or +-1 day left over
            i0 = int(round((e - lo) * 4)); need = 8 * (int(max(nst.max(), 13)) + 5)
            idx = i0 + sg * np.arange(need); Bk = np.ascontiguousarray(B[np.clip(idx, 0, len(B) - 1)])
            for a in range(s, s + c, 1024):
                b = min(a + 1024, s + c); w = np.zeros((len(k), 6, b - a))
                P, V = np.ascontiguousarray(o['P'][:, a:b]), np.ascontiguousarray(o['V'][:, a:b])
                march(P, V, Bk, MASS, C, 2. * sg, nst.astype(np.int64), w)
                for j in range(len(k)):
                    p, v = (P, V) if nst[j] == 0 else (w[j, :3].copy(), w[j, 3:].copy())
                    if rem[j]:
                        ta = tj[k[j]] - rem[j]; p, v = rk4(p, v, bodies(ta + rem[j] * np.array([0, .5, 1])), MASS, float(rem[j]))
                    out[k[j], :3, a:b] = p; out[k[j], 3:, a:b] = v
                if time.time() - mark > 30: mark = time.time(); log(f'  {b}/{n} orbits, {mark-t0:.0f} s', flush=True)
    for j, s in enumerate(secs):
        t = CACHE / f'state_s{s:04}_{os.getpid()}.tmp.npy'; np.save(t, out[j]); t.rename(CACHE / f'state_s{s:04}.npy')
    log(f'  integration took {time.time()-t0:.0f} s', flush=True)
    return np.load(f, mmap_mode='r')


def vmag(H, G, kind, r, d, R):
    ca = np.clip((r * r + d * d - R * R) / (2 * r * d), -1, 1); al = np.arccos(ca); t = np.tan(al / 2)
    ph = (1 - G) * np.exp(-3.33 * t ** .63) + G * np.exp(-1.87 * t ** 1.22)
    return np.where(kind == 0, H + 5 * np.log10(r * d) - 2.5 * np.log10(np.maximum(ph, 1e-9)), H + 5 * np.log10(d) + G * np.log10(r))


def unit2sky(u): return np.rad2deg(np.arctan2(u[1], u[0])) % 360, np.rad2deg(np.arcsin(np.clip(u[2], -1, 1)))
def sky2unit(ra, dec):
    a, d = np.deg2rad(ra), np.deg2rad(dec); return np.array([np.cos(d) * np.cos(a), np.cos(d) * np.sin(a), np.sin(d)])


def horizons(desig, comet, t0, t1, step='6h'):
    """Astrometric ICRF track from TESS: arrays (spacecraft BTJD in TDB, ra, dec, V, r, delta), or None if JPL lacks it."""
    if comet: cmd = f"'DES={desig};CAP;NOFRAG'"
    else: cmd = f"'{desig};'" if desig.isdigit() else f"'DES={desig};'"
    q = dict(format='text', COMMAND=cmd, OBJ_DATA="'NO'", MAKE_EPHEM="'YES'", EPHEM_TYPE="'OBSERVER'", CENTER="'500@-95'",
             START_TIME=f"'JD{2457000+t0:.6f}'", STOP_TIME=f"'JD{2457000+t1:.6f}'", STEP_SIZE=f"'{step}'", TIME_TYPE="'TT'",
             QUANTITIES="'1,9,19,20'", CSV_FORMAT="'YES'", ANG_FORMAT="'DEG'", CAL_FORMAT="'JD'", EXTRA_PREC="'YES'")
    neg = ('No matches found', 'Matching small-bodies', 'No ephemeris', 'Cannot find', 'Multiple major')
    r = get(HZ, q, check=lambda r: '$$EOE' in r.text or any(s in r.text for s in neg)).text
    if '$$EOE' not in r: return None
    F = lambda s: float(s) if 'n.a' not in s and s.strip() else np.nan
    A = np.array([[F(c[i]) for i in (0, 3, 4, 5, 7, 9)] for c in (l.split(',') for l in r.split('$$SOE')[1].split('$$EOE')[0].strip().split('\n'))])
    A[:, 0] -= 2457000; return A.T


# ---------------------------------------------------------------- main
def fine(sector):
    t = np.arange(-15, 15.01, 1.) + mids()[sector]; return t


def build(sector, cam, ccd, use_horizons=True, log=print):
    t00 = time.time(); fd = field(sector, cam, ccd); w = wcs_of(fd); T = mids()[sector]; tm = T - 2457000
    O = tess(sector); S = np.asarray(states(sector, log)); o = load_orbits()
    centre = sky2unit(*np.array(w.all_pix2world(1023.5, 1023.5, 0)))
    # coarse cut at mid-sector
    P, V = S[:3].astype(float), S[3:].astype(float); R = O(tm)[:, None]; D = P - R; d = np.sqrt((D ** 2).sum(0))
    dV = V - O(tm, 1)[:, None]; mu = np.sqrt(np.maximum((dV ** 2).sum(0) - ((dV * D).sum(0) / d) ** 2, 0)) / d
    sun = sun_state(T)[0][0]; r = np.sqrt(((P - sun[:, None]) ** 2).sum(0)); Rs = np.linalg.norm(O(tm) - sun)
    m = vmag(o['H'], o['G'], o['kind'], r, d, Rs)
    sep = np.arccos(np.clip(centre @ D / d, -1, 1))
    c = np.where((m < np.where(r > 4.5, VMAX_FAR, VMAX_FAST) + .5) & (sep < np.deg2rad(9.5) + 15 * np.minimum(mu + .002, .06)))[0]
    # daily barycentric positions over the sector
    p0, v0 = np.ascontiguousarray(P[:, c]), np.ascontiguousarray(V[:, c]); n = len(c); K = 15
    X = np.empty((2 * K + 1, 3, n)); VV = X.copy(); X[K], VV[K] = p0, v0
    for sg in (-1, 1):
        p, v = p0, v0
        for k in range(1, K + 1):
            p, v = rk4(p, v, bodies(T + sg * (k - 1 + np.array([0, .5, 1]))), MASS, float(sg)); X[K + sg * k], VV[K + sg * k] = p, v
    from scipy.interpolate import CubicHermiteSpline
    orb = CubicHermiteSpline(tm + np.arange(-K, K + 1.), X, VV)
    ts = np.arange(fd['t0'] - .01, fd['t1'] + .25, .25); ts = ts[(ts > tm - K) & (ts < tm + K)]
    bary = lambda ra, dec, t: (O(t).T * sky2unit(ra, dec)).sum(0) / CLIGHT            # Roemer delay, days
    ra = np.empty((len(ts), n)); dec = ra.copy(); rr = ra.copy(); dd = ra.copy()
    for i, t in enumerate(ts):
        o3 = O(t)[:, None]; x = orb(t); lt = np.sqrt(((x - o3) ** 2).sum(0)) / CLIGHT; vv = orb(t, 1)
        for _ in range(2): xx = x - vv * lt; lt = np.sqrt(((xx - o3) ** 2).sum(0)) / CLIGHT
        ra[i], dec[i] = unit2sky((xx - o3) / (lt * CLIGHT)); dd[i] = lt * CLIGHT
        rr[i] = np.sqrt(((xx - sun_state(t + 2457000)[0].T) ** 2).sum(0))
    x, y = [a.reshape(ra.shape) for a in sky2pix(w, ra.ravel(), dec.ravel())]
    on = (x > -.5) & (x < 2047.5) & (y > -.5) & (y < 2047.5)
    near = (x > -30) & (x < 2078) & (y > -30) & (y < 2078)                            # Horizons decides at the edge
    cand = np.where(near.any(0))[0]; jobs, res = [], []
    for j in cand:
        k = c[j]; h = np.argmin(np.where(near[:, j], np.abs(ts - tm), 1e9)); mv = float(vmag(o['H'][k], o['G'][k], o['kind'][k], rr[h, j], dd[h, j], Rs))
        if mv > (VMAX_FAR if rr[h, j] > 4.5 else VMAX_FAST) and not (o['kind'][k] and mv < 24): continue
        g = np.where(near[:, j])[0]; sp = np.hypot(np.gradient(x[:, j], ts), np.gradient(y[:, j], ts)); rate = np.nanmedian(sp[g]) if len(g) > 1 else 99.
        far = rr[h, j] > 5.5 or o['kind'][k] or (rate < 20 and rr[h, j] > 4.5 and mv < 22)
        jobs.append((j, k, mv, rate, bool(far and use_horizons)))
    log(f'  {len(c)} coarse, {len(jobs)} near the chip, {sum(z[4] for z in jobs)} go to Horizons, {time.time()-t00:.0f} s', flush=True)
    ask = [z for z in jobs if z[4]]
    def fetch(z):
        try: return horizons(str(o['desig'][z[1]]), bool(o['kind'][z[1]]), ts[0], ts[-1])
        except Exception as e: return e
    with ThreadPoolExecutor(6) as p: hz = dict(zip([z[0] for z in ask], p.map(fetch, ask)))
    if ask: log(f'  Horizons done, {time.time()-t00:.0f} s', flush=True)
    resid, fails = [], []
    for j, k, mv, rate, far in jobs:
        tt, xx, yy, src, ra1, dec1, r1, d1 = ts, x[:, j], y[:, j], 'mpc', ra[:, j], dec[:, j], rr[:, j], dd[:, j]
        A = hz.get(j) if far else None
        if isinstance(A, Exception): fails.append(str(o['desig'][k])); A = None
        extra = {}
        if A is not None and len(A[0]) > 3:
            X_, Y_ = sky2pix(w, A[1], A[2]); own = np.c_[np.interp(A[0], ts, xx), np.interp(A[0], ts, yy)]
            off = np.nanmedian(np.hypot(X_ - own[:, 0], Y_ - own[:, 1])); extra['mpc_minus_jpl_px'] = round(float(off), 2) if np.isfinite(off) else None
            if np.isfinite(off): resid.append((off, str(o['desig'][k])))
            tt, xx, yy, src, ra1, dec1, r1, d1 = A[0], X_, Y_, 'jpl', A[1], A[2], A[4], A[5]
            if np.isfinite(A[3]).any(): mv = float(np.nanmedian(A[3]))
        q = (xx > -.5) & (xx < 2047.5) & (yy > -.5) & (yy < 2047.5)
        if not q.any(): continue
        tb = tt + bary(ra1, dec1, tt); i = np.where(q)[0]
        s = max(i[0] - 1, 0), min(i[-1] + 2, len(tt)); u = slice(*s); fin = np.isfinite(xx[u]) & np.isfinite(yy[u])
        a, bx, by = tb[u][fin], xx[u][fin], yy[u][fin]; tc = (tb[i[0]] + tb[i[-1]]) / 2
        if len(a) > 2:
            cx, cy = np.polyfit(a - tc, bx, 1), np.polyfit(a - tc, by, 1)
            dev = np.hypot(bx - np.polyval(cx, a - tc), by - np.polyval(cy, a - tc)).max()
        else: cx = cy = (np.nan, np.nan); dev = np.nan
        if not np.isfinite(cx[0]): cx, cy, dev = (np.gradient(xx, tb)[i[0]], xx[i[0]]), (np.gradient(yy, tb)[i[0]], yy[i[0]]), 0.
        h = i[np.argmin(np.abs(tt[i] - tm))]; vl = np.hypot(np.gradient(xx, tb), np.gradient(yy, tb))
        rate = float(np.hypot(cx[0], cy[0]))
        z = dict(name=str(o['name'][k]), desig=str(o['desig'][k]), type='comet' if o['kind'][k] else 'mp', V=round(mv, 2), r_au=round(float(r1[h]), 3),
                 delta_au=round(float(d1[h]), 3), rate_px_day=round(rate, 2), vx=round(float(cx[0]), 3), vy=round(float(cy[0]), 3),
                 btjd_mid=round(float(tc), 3), x=round(float(cx[1]), 1), y=round(float(cy[1]), 1), bend_px=round(float(dev), 2),
                 on_chip=[round(float(tb[i[0]]), 2), round(float(tb[i[-1]]), 2)], src=src, **extra)
        if rate < TRACK_RATE or mv < float(os.environ.get('TESS_TRACK_V', '19')):
            sel = np.unique(np.r_[i[0], np.arange(i[0], i[-1] + 1, 4), i[-1]]); sel = sel[np.isfinite(xx[sel])]
            z['track'] = [[round(float(tb[e]), 3), round(float(xx[e]), 2), round(float(yy[e]), 2)] for e in sel]
        else:                                   # keep files small
            if mv > 21 and r1[h] < 4.5: continue
            for key in ('type', 'src', 'bend_px'): z.pop(key)
        res.append(z)
    res.sort(key=lambda z: z['V'])
    if resid:
        v = np.array([a for a, _ in resid]); log(f'  own orbit minus JPL, px: median {np.median(v):.3f}, 90% {np.percentile(v, 90):.3f}, over 1 px: {[(d, round(float(a), 1)) for a, d in resid if a > 1][:12]}', flush=True)
    if fails: log(f'  WARNING no Horizons answer, own orbit used: {fails}', flush=True)
    OUT.mkdir(exist_ok=True); f = OUT / f's{sector:04}_c{cam}_ccd{ccd}.json'
    t = f.with_suffix(f'.tmp{os.getpid()}'); t.write_text('[' + ',\n'.join(json.dumps(z, separators=(',', ':')) for z in res) + ']\n'); t.rename(f)
    log(f'  {len(res)} objects, {f.stat().st_size/1e6:.2f} MB, {time.time()-t00:.0f} s: {f}', flush=True)
    return res


def load_known(sector, cam, ccd, **k):
    f = OUT / f's{sector:04}_c{cam}_ccd{ccd}.json'
    from . import fast
    if fast.on('report') and f.exists(): return fast.known_list(str(f), f.stat().st_mtime_ns)
    return json.loads(f.read_text()) if f.exists() else build(sector, cam, ccd, **k)


def match(sector, cam, ccd, btjd_ref, x, y, vx, vy, tol_px=6, tol_v=0.5):
    """Known objects within tol_px of (x, y) at btjd_ref and within tol_v px/day of (vx, vy). The known velocity is
    the closest of: whole-track fit, and fits over +-3 and +-6 days around btjd_ref. Objects faster than 25 px/day and fainter than V 17 have a
    straight line only (wrong by up to about 7 px). Sorted by distance; each dict gets sep_px and dv."""
    from . import fast
    if fast.on('report'): return fast.match_known(sector, cam, ccd, btjd_ref, x, y, vx, vy, tol_px, tol_v)
    out = []
    for z in load_known(sector, cam, ccd):
        vs = [(z['vx'], z['vy'])]
        if len(z.get('track', ())) > 1:
            A = np.array(z['track']); t = A[:, 0]
            if not t[0] - 1.5 <= btjd_ref <= t[-1] + 1.5: continue
            if len(t) > 3: X, Y = CubicSpline(t, A[:, 1])(btjd_ref), CubicSpline(t, A[:, 2])(btjd_ref)
            else: X, Y = np.interp(btjd_ref, t, A[:, 1]), np.interp(btjd_ref, t, A[:, 2])
            for hw in (3, 6):
                q = np.abs(t - btjd_ref) <= hw
                if q.sum() > 2: vs.append((np.polyfit(t[q], A[q, 1], 1)[0], np.polyfit(t[q], A[q, 2], 1)[0]))
        else:
            if not z['on_chip'][0] - .5 <= btjd_ref <= z['on_chip'][1] + .5: continue
            X, Y = z['x'] + z['vx'] * (btjd_ref - z['btjd_mid']), z['y'] + z['vy'] * (btjd_ref - z['btjd_mid'])
        s = float(np.hypot(X - x, Y - y)); dv = float(min(np.hypot(a - vx, b - vy) for a, b in vs))
        if s <= tol_px and dv <= tol_v: out.append({**z, 'sep_px': round(s, 2), 'dv': round(dv, 3)})
    return sorted(out, key=lambda z: z['sep_px'])


if __name__ == '__main__':
    a = [int(v) for v in sys.argv[1:]]
    for i in range(0, len(a), 3):
        print('Sector', a[i], 'camera', a[i + 1], 'CCD', a[i + 2], flush=True); L = build(*a[i:i + 3])
        for z in L:
            if z['V'] < 22 and 1 <= z['rate_px_day'] <= 20: print(f"   {z['desig']:>12} {z['name'][:26]:26} V {z['V']:5.2f} r {z['r_au']:6.2f} rate {z['rate_px_day']:5.2f} bend {z['bend_px']:4.1f} ({z['x']:.0f},{z['y']:.0f}) v ({z['vx']:.2f},{z['vy']:.2f}) BTJD {z['on_chip']} {z['src']}")
