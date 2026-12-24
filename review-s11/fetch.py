"""Own loader for the S11 review: full-width row bands of SPOC calibrated FFIs by HTTP range.
usage: fetch.py SECTOR CAM CCD Y0 Y1 OUTDIR
Writes OUTDIR/s{sec}_{cam}_{ccd}_band.f32 (memmap nframes x (Y1-Y0) x 2136), _meta.json (times, quality, wcs header).
Resumable: frames already done are skipped (done flags in _done.npy). At most 4 parallel requests.
"""
import sys, re, io, json, time, os, threading
import numpy as np, requests
from astropy.io import fits
from concurrent.futures import ThreadPoolExecutor
sec, cam, ccd, y0, y1 = [int(v) for v in sys.argv[1:6]]; out = sys.argv[6]; suf = sys.argv[7] if len(sys.argv) > 7 else ''
B = 'https://stpubdata.s3.amazonaws.com/'
UA = {'User-Agent': 'research-script/1.0'}
tag = f'{out}/s{sec:04d}_{cam}_{ccd}{suf}'
def listing():
    f = tag + '_keys.json'
    if os.path.exists(f): return json.load(open(f))
    keys = []; tok = None
    while True:
        u = B + f'?list-type=2&prefix=tess/public/ffi/s{sec:04d}/'
        if tok: u += '&continuation-token=' + requests.utils.quote(tok, safe='')
        r = requests.get(u, headers=UA, timeout=60); r.raise_for_status()
        keys += re.findall(r'<Key>([^<]*-%d-%d-\d+-s_ffic\.fits)</Key>' % (cam, ccd), r.text)
        m = re.search(r'<NextContinuationToken>([^<]+)<', r.text)
        if not m: break
        tok = m.group(1)
    keys = sorted(set(keys)); json.dump(keys, open(f, 'w')); return keys
keys = listing(); n = len(keys); nr = y1 - y0
print(sec, cam, ccd, 'frames', n, flush=True)
mm = np.lib.format.open_memmap(tag + '_band.npy', mode='r+' if os.path.exists(tag + '_band.npy') else 'w+', dtype='f4', shape=(n, nr, 2136))
donef = tag + '_done.npy'
done = np.load(donef) if os.path.exists(donef) else np.zeros(n, bool)
metaf = tag + '_meta.json'
meta = json.load(open(metaf)) if os.path.exists(metaf) else {'keys': keys, 'y0': y0, 'y1': y1, 'frames': [None] * n}
tls = threading.local()
def grab(i):
    if done[i]: return i
    if not hasattr(tls, 's'): tls.s = requests.Session()
    url = B + keys[i]
    for trial in range(5):
        try:
            r = tls.s.get(url, headers={**UA, 'Range': 'bytes=0-57599'}, timeout=(10, 60)); r.raise_for_status()
            raw = r.content
            h0 = fits.Header.fromstring(raw[:2880 * 2].decode('ascii', 'replace'))  # primary
            # find start of ext header: primary header blocks until END
            p = 0
            while b'END     ' not in raw[p:p + 2880] or not any(raw[p + k:p + k + 8] == b'END     ' for k in range(0, 2880, 80)): p += 2880
            p += 2880
            q = p
            while not any(raw[q + k:q + k + 8] == b'END     ' for k in range(0, 2880, 80)): q += 2880
            q += 2880
            h1 = fits.Header.fromstring(raw[p:q].decode('ascii', 'replace'))
            assert h1['NAXIS1'] == 2136 and h1['BITPIX'] == -32 and h1['CAMERA'] == cam and h1['CCD'] == ccd
            a = q + y0 * 2136 * 4; b = q + y1 * 2136 * 4 - 1
            r2 = tls.s.get(url, headers={**UA, 'Range': f'bytes={a}-{b}'}, timeout=(10, 120)); r2.raise_for_status()
            arr = np.frombuffer(r2.content, dtype='>f4').reshape(nr, 2136)
            mm[i] = arr
            fr = dict(t=(h1['TSTART'] + h1['TSTOP']) / 2, tstart=h1['TSTART'], tstop=h1['TSTOP'], q=int(h1['DQUALITY']), bary=float(h1.get('BARYCORR', 0)))
            meta['frames'][i] = fr
            if i == n // 2 or 'hdr' not in meta: meta['hdr'] = h1.tostring(sep='\n'); meta['hdr0'] = h0.tostring(sep='\n')
            done[i] = True
            return i
        except Exception as e:
            if trial == 4: print('FAIL', keys[i], repr(e), flush=True); return -1
            time.sleep(1 + 2 * trial)
t0 = time.time(); last = t0
with ThreadPoolExecutor(4) as pool:
    for k, v in enumerate(pool.map(grab, range(n))):
        if time.time() - last > 30:
            last = time.time(); print(f'{k}/{n} {time.time()-t0:.0f}s', flush=True)
            np.save(donef, done); json.dump(meta, open(metaf, 'w'))
mm.flush(); np.save(donef, done); json.dump(meta, open(metaf, 'w'))
print('finished', int(done.sum()), 'of', n, f'{time.time()-t0:.0f}s', flush=True)
