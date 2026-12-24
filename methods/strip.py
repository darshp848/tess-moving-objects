"""Strip loader: only rows y0..y1 of a CCD-sector, by HTTP range. python -m methods.strip SECTOR CAM CCD Y0 Y1 OUTDIR
Writes the same files as search.load (cube.npy, ref.npy, meta.json) with zeros outside the strip, so clean.work and the forced
stack run unchanged on the rows inside. Y0 and Y1 are widened to blocks of 128 rows plus 32 rows for the background."""
import search, json, re, sys, threading, time, numpy as np
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor, as_completed
from datetime import datetime
from multiprocessing import get_context
from pathlib import Path
from astropy.io import fits
from scipy.ndimage import median_filter
from search import load, known
HEAD = 23040


def header(raw):
    p, H = 0, []
    while len(H) < 2:
        h = b''
        while True:
            b = raw[p:p + 2880]; h += b; p += 2880
            if len(b) < 2880: raise ValueError('header longer than expected')
            if any(b[i:i + 8] == b'END     ' for i in range(0, 2880, 80)): break
        H.append(h)
    return p, fits.Header.fromstring(H[1].decode('latin1'))


TAB = {}


def table(sec):
    """Time, quality flag and data offset per frame, saved by the first strip of a sector (the same for all its CCDs)."""
    f = Path(known.CACHE) / f'strip_heads_s{sec:04}.json'
    if sec not in TAB: TAB[sec] = json.load(open(f)) if f.exists() else {}
    return TAB[sec]


def grab(key, y0, y1):
    """info, rows y0..y1 (columns trimmed), header"""
    m = re.search(r'tess(\d{13})-s(\d{4})', key); q = table(int(m[2])).get(m[1])
    if q:
        info = dict(btjd=q[0], q=q[1], off=q[2])
        if q[1] & load.BADBITS: return info, None, None
        a = q[2] + y0 * 2136 * 4; A = np.frombuffer(load.get(load.B + key, headers={'Range': f'bytes={a}-{a + (y1 - y0) * 2136 * 4 - 1}'}).content, '>f4').reshape(y1 - y0, 2136)[:, 44:2092].astype('f4'); return (info, np.nan_to_num(A), None) if np.isfinite(A).mean() > .95 else (info, None, None)
    o, h = header(load.get(load.B + key, headers={'Range': f'bytes=0-{HEAD-1}'}).content); assert (h['SCCSA'], h['SCCED'], h['SCIROWS'], h['SCIROWE'], h['NAXIS1'], h['BITPIX']) == (45, 2092, 1, 2048, 2136, -32); info = dict(btjd=(h['TSTART'] + h['TSTOP']) / 2, q=int(h['DQUALITY']), off=o)
    if info['q'] & load.BADBITS: return info, None, None
    a = o + y0 * 2136 * 4; r = load.get(load.B + key, headers={'Range': f'bytes={a}-{a + (y1 - y0) * 2136 * 4 - 1}'}).content; A = np.frombuffer(r, '>f4').reshape(y1 - y0, 2136)[:, 44:2092].astype('f4'); return (info, np.nan_to_num(A), h) if np.isfinite(A).mean() > .95 else (info, None, None)


def background(D, n=32):
    """As load.smooth_bg and load.expand, for a strip whose height is a multiple of 32."""
    m = D.shape[0] // n; s = D.reshape(m, n, 64, n).transpose(0, 2, 1, 3)[:, :, ::2, ::2].reshape(m, 64, -1); g = median_filter(np.median(s, axis=2), 3, mode='nearest')
    def ax(c, size): x = np.clip((np.arange(size) + .5) / n - .5, 0, c - 1); i = np.minimum(x.astype(int), c - 2); return i, (x - i).astype('f4')
    i, f = ax(m, D.shape[0]); j, e = ax(64, 2048); r = g[i] * (1 - f[:, None]) + g[i + 1] * f[:, None]; return g, r[:, j] * (1 - e) + r[:, j + 1] * e


def chunk(d, todo, y0, y1):
    ref = np.load(Path(d) / 'ref.npy', mmap_mode='r')[y0:y1]; cube = np.lib.format.open_memmap(Path(d) / 'cube.tmp.npy', mode='r+')
    def one(a):
        b, keys = a; hd = {}; acc, bg, nz, t = 0, 0, [], []
        for k in keys:
            info, A, _ = grab(k, y0, y1); hd[re.search(r'tess(\d{13})-', k)[1]] = [info['btjd'], info['q'], info['off']]
            if A is None: continue
            D = A - ref; g, m = background(D); D -= m; acc = acc + D; bg = bg + g; nz.append(float(1.4826 * np.median(abs(D[::8, ::8])))); t.append(info['btjd'])
        n = len(t)
        if not n: return b, None, hd
        cube[b, y0:y1] = np.clip(acc / n, -6e4, 6e4); g = bg / n; return b, dict(bin=b, btjd=float(np.mean(t)), n=n, bg=float(np.median(g)), bgmax=float(g.max()), noise=float(np.median(nz))), hd
    with ThreadPoolExecutor(2) as p: return list(p.map(one, todo)), sum(len(q[1]) for q in todo)


def main(sec, cam, ccd, ya, yb, out, hours=1.):
    d = Path(out); d.mkdir(parents=True, exist_ok=True); t0 = time.time(); B0, B1 = max(0, ya // 128 * 128), min(2048, -(-yb // 128) * 128); y0, y1 = max(0, B0 - 32), min(2048, B1 + 32); keys = load.frames(sec, cam, ccd); n = len(keys); mid = next(q for q in (grab(keys[j], y0, y1) for j in range(n // 3, n)) if q[1] is not None)
    if mid[2] is None: j = next(j for j in range(n // 3, n) if not table(sec)[re.search(r'tess(\d{13})-', keys[j])[1]][1] & load.BADBITS); mid = (*mid[:2], header(load.get(load.B + keys[j], headers={'Range': f'bytes=0-{HEAD-1}'}).content)[1])
    ref = np.zeros((2048, 2048), 'f4'); ref[y0:y1] = mid[1]; np.save(d / 'ref.npy', ref); T = np.array([datetime.strptime(re.search(r'tess(\d{13})-', k)[1], '%Y%j%H%M%S').timestamp() / 86400 for k in keys]); grp = np.floor((T - T[0]) / (hours / 24) + .25).astype(int); bins = [np.where(grp == g)[0] for g in np.unique(grp)]
    np.lib.format.open_memmap(d / 'cube.tmp.npy', mode='w+', dtype='f2', shape=(len(bins), 2048, 2048)); R = [None] * len(bins); done = 0; H = {}          # sparse file: untouched rows take no disk
    with ProcessPoolExecutor(4, mp_context=get_context('spawn')) as p:
        for i, f in enumerate(as_completed([p.submit(chunk, str(d), [(b, [keys[j] for j in bins[b]]) for b in range(c, min(c + 6, len(bins)))], y0, y1) for c in range(0, len(bins), 6)])):
            q, k = f.result(); done += k
            for b, o, hd in q: R[b] = o; H.update(hd)
            if i % 16 == 0: print(f'{time.time()-t0:.0f}s frames {done}/{n}', flush=True)
    if not table(sec): json.dump(H, open(Path(known.CACHE) / f'strip_heads_s{sec:04}.json', 'w'))
    (d / 'cube.tmp.npy').rename(d / 'cube.npy'); w = mid[2]; json.dump(dict(sector=sec, cam=cam, ccd=ccd, hours=hours, frames=n, seconds=time.time() - t0, rows=[y0, y1], blocks=[B0, B1], bins=[o for o in R if o], wcs=w.tostring(sep='\n')), open(d / 'meta.json', 'w')); print(f'strip rows {y0} to {y1} of S{sec} {cam}-{ccd}: {len(bins)} bins, {time.time()-t0:.0f} s', flush=True); return d


def clean_strip(d, mode, procs=4):
    """clean.run for the blocks of the strip only."""
    from search import clean, prf
    d = Path(d); meta = json.load(open(d / 'meta.json')); bins = clean.groups(meta, clean.CFG[mode]['hours']); T = len(bins)
    for q in 'ND': np.lib.format.open_memmap(d / f'{q}_{mode}.npy', mode='w+', dtype='i1', shape=(T, 2048, 2048))
    np.lib.format.open_memmap(d / f'norm_{mode}.npy', mode='w+', dtype='f4', shape=(16, 16)); prf.raw(meta['sector'], meta['cam'], meta['ccd']); clean.asteroids(meta); b = meta['bins']; json.dump([float(np.mean([b[i]['btjd'] for i in g])) for g in bins], open(d / f't_{mode}.json', 'w'))
    with ProcessPoolExecutor(procs) as p: list(p.map(clean.work, [(str(d), y, mode, '', bins, 'cube.npy') for y in range(*meta['blocks'], 128)]))


def blind(d, mode, procs=4):
    """Blind search, forward and reversed, of all tiles inside the strip. The strip must hold whole tiles (rows in steps of 256)."""
    from search import stack
    a, b = json.load(open(Path(d) / 'meta.json'))['blocks']; G = [(x, y) for y in range(-(-a // 256) * 256, b // 256 * 256, 256) for x in range(0, 2048, 256)]; assert G, 'no whole tile inside'; return stack.run(d, mode, only=G, procs=procs)


if __name__ == '__main__' and sys.argv[1] in ('fast', 'slow'):          # python -m methods.strip slow DIR      after loading: clean and blind search
    clean_strip(sys.argv[2], sys.argv[1]); blind(sys.argv[2], sys.argv[1])
elif __name__ == '__main__': a = sys.argv; main(*map(int, a[1:6]), a[6])
