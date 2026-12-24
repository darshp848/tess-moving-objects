"""Stream calibrated FFIs of one CCD-sector into time bins. No raw frame is written.

python -m search.load SECTOR CAM CCD [binhours]
Output data/sSSSS_C_D/: cube.npy (float16, bins x 2048 x 2048, e/s, minus ref.npy and minus a
smooth per-frame background), ref.npy, meta.json (time, frame count, background, noise, WCS).
"""
import io, json, re, sys, time, threading, warnings
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import numpy as np, requests
from astropy.io import fits
from astropy.wcs import WCS
from scipy.ndimage import zoom
warnings.filterwarnings('ignore')
B = 'https://stpubdata.s3.amazonaws.com/'
ROOT = Path(__file__).resolve().parent.parent / 'data'
tls = threading.local()
BADBITS = ~(2048 | 4096) & 0xFFFF   # stray-light flags are handled by weighting


def sess():
    if not hasattr(tls, 's'): tls.s = requests.Session()
    return tls.s


def get(url, tries=6, **k):
    for i in range(tries):
        try:
            r = sess().get(url, timeout=(10, 60), **k); r.raise_for_status(); return r
        except Exception as e:
            if i == tries - 1: raise
            time.sleep(1 + 2 * i)


def ls(prefix, delim=None):
    out, tok = [], None
    while True:
        q = {'list-type': '2', 'prefix': prefix}
        if delim: q['delimiter'] = delim
        if tok: q['continuation-token'] = tok
        r = get(B, params=q).text
        out += re.findall('<CommonPrefixes><Prefix>(.*?)</Prefix>', r) if delim else re.findall('<Key>(.*?)</Key>', r)
        m = re.search('<NextContinuationToken>(.*?)</Next', r)
        if not m: return out
        tok = m[1]


def frames(sec, cam, ccd):
    days = [d for y in ls(f'tess/public/ffi/s{sec:04}/', '/') for d in ls(y, '/')]
    with ThreadPoolExecutor(8) as p:
        k = [x for l in p.map(lambda d: ls(f'{d}{cam}-{ccd}/'), days) for x in l]
    return sorted(x for x in k if x.endswith('ffic.fits'))


def grab(key):
    raw = get(B + key, headers={'Range': 'bytes=0-17999999'}).content
    with fits.open(io.BytesIO(raw), lazy_load_hdus=True) as hd:
        h = hd[1].header
        assert (h['SCCSA'], h['SCCED'], h['SCIROWS'], h['SCIROWE']) == (45, 2092, 1, 2048)
        info = dict(btjd=(h['TSTART'] + h['TSTOP']) / 2, q=int(h['DQUALITY']), key=key)
        if info['q'] & BADBITS: return info, None, None
        A = hd[1].data[:2048, 44:2092].astype('f4')
        if np.isfinite(A).mean() < .95: return info, None, None
    return info, np.nan_to_num(A), h


def smooth_bg(D, n=32):
    """Median in n-px cells, 3x3 median of cells, bilinear back to pixels."""
    from scipy.ndimage import median_filter
    c = 2048 // n
    s = D.reshape(c, n, c, n).transpose(0, 2, 1, 3)[:, :, ::2, ::2].reshape(c, c, -1)
    g = median_filter(np.median(s, axis=2), 3, mode='nearest')
    return g


def expand(g, n=32):
    c = len(g); x = np.clip((np.arange(2048) + .5) / n - .5, 0, c - 1)
    i = np.minimum(x.astype(int), c - 2); f = (x - i).astype('f4')
    r = g[i] * (1 - f[:, None]) + g[i + 1] * f[:, None]
    return r[:, i] * (1 - f) + r[:, i + 1] * f


_ref = {}


def one_bin(d, b, ks):
    if d not in _ref: _ref[d] = np.load(Path(d) / 'ref.npy'), np.lib.format.open_memmap(Path(d) / 'cube.tmp.npy', mode='r+')
    ref, cube = _ref[d]; acc = 0; ts = []; bg = 0; nz = []
    for key in ks:
        info, A, _ = grab(key)
        if A is None: continue
        D = A - ref; g = smooth_bg(D); D -= expand(g); acc = acc + D; bg = bg + g; ts.append(info['btjd']); nz.append(float(1.4826 * np.median(abs(D[::8, ::8]))))
    m = len(ts)
    if not m: return b, None, len(ks)
    cube[b] = np.clip(acc / m, -6e4, 6e4); g = bg / m
    return b, dict(bin=b, btjd=float(np.mean(ts)), n=m, bg=float(np.median(g)), bgmax=float(g.max()), noise=float(np.median(nz))), len(ks)


def chunk(d, todo):
    with ThreadPoolExecutor(2) as p: return list(p.map(lambda a: one_bin(d, *a), todo))


def main(sec, cam, ccd, hours=1.0):
    d = ROOT / f's{sec:04}_{cam}_{ccd}'; d.mkdir(parents=True, exist_ok=True)
    if (d / 'meta.json').exists(): return d
    t0 = time.time(); keys = frames(sec, cam, ccd); n = len(keys)
    assert n > 200
    mid = next(x for x in (grab(keys[j]) for j in range(n // 3, n)) if x[1] is not None)
    ref = mid[1]; np.save(d / 'ref.npy', ref)
    w = WCS(mid[2]).celestial; hd = w.to_header(relax=True); wcs = mid[2]
    step = int(round(hours / (24 * (float(mid[2]['TSTOP']) - float(mid[2]['TSTART'])))))
    step = max(step, 1)
    # frames are grouped by their time from the first frame, so gaps do not mix
    from datetime import datetime
    T = np.array([datetime.strptime(re.search(r'tess(\d{13})-', k)[1], '%Y%j%H%M%S').timestamp() / 86400 for k in keys])
    grp = np.floor((T - T[0]) / (hours / 24) + 0.25).astype(int)
    bins = [np.where(grp == g)[0] for g in np.unique(grp)]
    np.lib.format.open_memmap(d / 'cube.tmp.npy', mode='w+', dtype='f2', shape=(len(bins), 2048, 2048)).flush()
    from . import fast
    if fast.on('load'): out = fast.fill(d, ref, bins, keys, t0)
    else:
        from multiprocessing import get_context
        from concurrent.futures import ProcessPoolExecutor, as_completed
        out = [None] * len(bins); done = 0; W = 4                     # 4 processes with 2 connections each
        with ProcessPoolExecutor(W, mp_context=get_context('spawn')) as p:
            for i, f in enumerate(as_completed([p.submit(chunk, str(d), [(b, [keys[j] for j in bins[b]]) for b in range(c, min(c + 6, len(bins)))]) for c in range(0, len(bins), 6)])):
                for b, o, k in f.result(): out[b] = o; done += k
                if i % 8 == 0: print(f'{time.time()-t0:.0f}s frames {done}/{n}', flush=True)
    (d / 'cube.tmp.npy').rename(d / 'cube.npy')
    json.dump(dict(sector=sec, cam=cam, ccd=ccd, hours=hours, frames=n, seconds=time.time() - t0,
                   bins=[o for o in out if o], wcs=wcs.tostring(sep='\n')), open(d / 'meta.json', 'w'))
    print('loaded', d.name, len(bins), 'bins', f'{time.time()-t0:.0f}s', flush=True)
    return d


def get_wcs(meta):
    w = WCS(fits.Header.fromstring(meta['wcs'], sep='\n')).celestial
    # the SIP distortion has its own reference pixel, which must move with the trimmed columns
    if w.sip is not None:
        from astropy.wcs import Sip
        w.sip = Sip(w.sip.a, w.sip.b, w.sip.ap, w.sip.bp, w.sip.crpix - np.array([44., 0]))
    w.wcs.crpix[0] -= 44
    return w


if __name__ == '__main__':
    a = sys.argv[1:]; main(*map(int, a[:3]), *(map(float, a[3:])))
