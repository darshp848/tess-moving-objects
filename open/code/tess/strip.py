"""Load only some rows of all frames of one CCD-sector into 1 h bins (HTTP Range on the uncompressed calibrated frames).
  strip.load_rows(sec, cam, ccd, ya, yb)   ->  DATA/sSSSS_C_D/ in the survey's layout; cube.npy is a sparse 2048 x 2048 file with only these rows filled.
Same steps as search/load.py: minus a mid-sector frame, minus a smooth 32 px background per frame, mean per bin. every=n reads each n-th frame."""
from common import *
import cleanmem
import re, warnings
from datetime import datetime
from concurrent.futures import ThreadPoolExecutor, ProcessPoolExecutor
from astropy.io import fits
from astropy.wcs import WCS
from scipy.ndimage import median_filter
warnings.filterwarnings('ignore'); ROW = 2136 * 4


def hdr_end(b):
    p = 0
    for n in range(2):
        while True:
            q = b[p:p + 2880]; p += 2880; assert len(q) == 2880
            if any(q[j:j + 80].startswith(b'END     ') for j in range(0, 2880, 80)): break
    return p


def num(h, k): m = re.search(rf'{k:8}=\s*([-\d.E+]+)'.encode(), h); return float(m[1])


def frame(key, off, ya, yb, cols=(0, 2048)):
    h = load.get(load.B + key, headers={'Range': f'bytes=0-{off+5759}'}).content; e = hdr_end(h); h = h[:e]      # a few frames have a shorter header
    t = (num(h, 'TSTART') + num(h, 'TSTOP')) / 2; q = int(num(h, 'DQUALITY'))
    if q & load.BADBITS: return t, None, h
    a = e + ROW * ya; r = load.get(load.B + key, headers={'Range': f'bytes={a}-{a+ROW*(yb-ya)-1}'}).content; assert len(r) == ROW * (yb - ya)
    A = np.frombuffer(r, '>f4').reshape(yb - ya, 2136)[:, 44 + cols[0]:44 + cols[1]].astype('f4')
    if np.isfinite(A).mean() < .95: return t, None, h
    return t, np.nan_to_num(A), h


def smooth(D, n=32):
    a, b = D.shape[0] // n, D.shape[1] // n; s = D.reshape(a, n, b, n).transpose(0, 2, 1, 3)[:, :, 1::4, ::3].reshape(a, b, -1); return median_filter(np.median(s, axis=2), 3, mode='nearest')
def expand(g, n=32):
    def ax(c, m): x = np.clip((np.arange(m) + .5) / n - .5, 0, c - 1); i = np.minimum(x.astype(int), max(c - 2, 0)); return i, (x - i).astype('f4')
    i, f = ax(g.shape[0], g.shape[0] * n); r = g[i] * (1 - f[:, None]) + g[i + 1] * f[:, None]; i, f = ax(g.shape[1], g.shape[1] * n); return r[:, i] * (1 - f) + r[:, i + 1] * f


def one_bin(a):
    d, b, ks, off, ya, yb, cols = a; ref = np.array(np.load(d / 'ref.npy', mmap_mode='r')[ya:yb, cols[0]:cols[1]]); acc = 0; ts, nz, gs = [], [], 0
    for k in ks:
        t, A, _ = frame(k, off, ya, yb, cols)
        if A is None: continue
        D = A - ref; g = smooth(D); D -= expand(g); acc = acc + D; gs = gs + g; ts.append(t); nz.append(float(1.4826 * np.median(abs(D[::4, ::8]))))
    m = len(ts)
    if not m: return b, None
    C = np.lib.format.open_memmap(d / 'cube.npy', mode='r+'); C[b, ya:yb, cols[0]:cols[1]] = np.clip(acc / m, -6e4, 6e4); g = gs / m
    return b, dict(bin=b, btjd=float(np.mean(ts)), n=m, bg=float(np.median(g)), bgmax=float(g.max()), noise=float(np.median(nz)))


def chunk(L):
    with ThreadPoolExecutor(min(3, int(os.environ.get('CONN', '2')))) as p: return list(p.map(one_bin, L))


def load_rows(sec, cam, ccd, ya, yb, hours=1., every=1, procs=2, log=print, cols=(0, 2048)):
    ya, yb = max(0, ya // 32 * 32), min(2048, -(-yb // 32) * 32); d = DATA / f's{sec:04}_{cam}_{ccd}'; d.mkdir(parents=True, exist_ok=True); f = d / 'meta.json'
    if f.exists():
        m = json.load(open(f))
        if m['rows'][0] <= ya and m['rows'][1] >= yb and m.get('cols', [0, 2048])[0] <= cols[0] and m.get('cols', [0, 2048])[1] >= cols[1]: return d
    t0 = time.time(); K = load.frames(sec, cam, ccd); n = len(K); off = hdr_end(load.get(load.B + K[n // 2], headers={'Range': 'bytes=0-57599'}).content); j = n // 3
    while True:
        t, A, h = frame(K[j], off, ya, yb); j += 1
        if A is not None: break
    for nm, s in (('ref.npy', (2048, 2048)),): r = np.lib.format.open_memmap(d / nm, mode='w+', dtype='f4', shape=s); r[ya:yb] = A; r.flush(); del r
    H = fits.Header.fromstring(h[2880:]); T = np.array([datetime.strptime(re.search(r'tess(\d{13})-', k)[1], '%Y%j%H%M%S').timestamp() / 86400 for k in K])
    grp = np.floor((T - T[0]) / (hours / 24) + .25).astype(int); bins = [np.where(grp == g)[0][::every] for g in np.unique(grp)]
    np.lib.format.open_memmap(d / 'cube.npy', mode='w+', dtype='f2', shape=(len(bins), 2048, 2048)).flush()
    jobs = [(d, b, [K[i] for i in ix], off, ya, yb, cols) for b, ix in enumerate(bins)]; out = []; S = 16
    with ProcessPoolExecutor(procs) as p:
        for i, r in enumerate(p.map(chunk, [jobs[a:a + S] for a in range(0, len(jobs), S)])):
            out += r
            if i % 8 == 0: log(f'  {d.name} rows {ya}-{yb} bins {len(out)}/{len(bins)} of {n} frames {time.time()-t0:.0f}s', flush=True)
    json.dump(dict(sector=sec, cam=cam, ccd=ccd, hours=hours, frames=n, every=every, rows=[ya, yb], cols=list(cols), bins=[o for _, o in sorted(out, key=lambda q: q[0]) if o], wcs=H.tostring(sep='\n')), open(f, 'w'))
    log(f'loaded {d.name} rows {ya}-{yb}, {len(bins)} bins, {time.time()-t0:.0f}s', flush=True); return d


def clean_rows(d, mode, tag='', procs=2, log=print, cols=(0, 2048)):
    """The survey's own cleaning (search/clean.py) on the 128-row blocks that are fully loaded."""
    d = Path(d); m = json.load(open(d / 'meta.json')); ya, yb = m['rows']; B = clean.groups(m, clean.CFG[mode]['hours']); T = len(B); t0 = time.time()
    for n, s, ty in ((f'N_{mode}{tag}.npy', (T, 2048, 2048), 'i1'), (f'D_{mode}{tag}.npy', (T, 2048, 2048), 'i1'), (f'norm_{mode}{tag}.npy', (16, 16), 'f4')): np.lib.format.open_memmap(d / n, mode='w+', dtype=ty, shape=s).flush()
    prf.raw(m['sector'], m['cam'], m['ccd']); clean.asteroids(m); J = [(str(d), y, mode, tag, B, 'cube.npy', *cols) for y in range(0, 2048, 128) if y >= ya and y + 128 <= yb]
    with ProcessPoolExecutor(procs) as p: list(p.map(cleanmem.work, J))
    b = m['bins']; json.dump([float(np.mean([b[i]['btjd'] for i in g])) for g in B], open(d / f't_{mode}.json', 'w')); log(f'clean {d.name} {mode}{tag} {len(J)} blocks {time.time()-t0:.0f}s', flush=True)


def plant(d, L, undo=None):
    """Add moving stars to the raw binned frames in place. L: list of (path function t -> (n, 2) px, flux e/s). Motion inside a bin in three steps. Returns the old pixels."""
    d = Path(d); m = json.load(open(d / 'meta.json')); ya, yb = m['rows']; C = np.lib.format.open_memmap(d / 'cube.npy', mode='r+'); b = m['bins']; t = np.array([q['btjd'] for q in b]); ts = (t[:, None] + np.array([-1, 0, 1]) / 3 * m['hours'] / 24).ravel(); old = []
    for f, fl in L:
        X = f(ts).reshape(len(t), 3, 2); c = np.rint(X[:, 1]).astype(int); g = (c[:, 0] >= 5) & (c[:, 0] < 2043) & (c[:, 1] >= ya + 5) & (c[:, 1] < yb - 5); q = X[:, 1][g]
        if not len(q): continue
        A = prf.model(m['sector'], m['cam'], m['ccd'], *q.mean(0)); K = sum(prf.stamp(A, X[:, k, 0] - c[:, 0], X[:, k, 1] - c[:, 1]) for k in range(3)) / 3 * fl
        for i in np.where(g)[0]: s = (b[i]['bin'], slice(c[i, 1] - 5, c[i, 1] + 6), slice(c[i, 0] - 5, c[i, 0] + 6)); old.append((s, C[s].copy())); C[s] = C[s].astype('f4') + K[i]
    C.flush(); return old


def unplant(d, old):
    C = np.lib.format.open_memmap(Path(d) / 'cube.npy', mode='r+')
    for s, v in reversed(old): C[s] = v
    C.flush()
