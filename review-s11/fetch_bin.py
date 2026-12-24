"""Loader for 200 s sectors: row band, averaged into 1 h bins while loading (frames with flags other than stray light dropped).
usage: fetch_bin.py SECTOR CAM CCD Y0 Y1 X0 X1 OUTDIR   -> s{sec}_{cam}_{ccd}_binned.npz (sum/count per bin), resumable."""
import sys, re, json, time, os, threading, datetime
import numpy as np, requests
from astropy.io import fits
from concurrent.futures import ThreadPoolExecutor
sec, cam, ccd, y0, y1, x0, x1 = [int(v) for v in sys.argv[1:8]]; out = sys.argv[8]
B = 'https://stpubdata.s3.amazonaws.com/'; UA = {'User-Agent': 'research-script/1.0'}
tag = f'{out}/s{sec:04d}_{cam}_{ccd}'
def listing():
    f = tag + '_keys.json'
    if os.path.exists(f): return json.load(open(f))
    keys = []; tok = None
    while True:
        u = B + f'?list-type=2&prefix=tess/public/ffi/s{sec:04d}/'
        if tok: u += '&continuation-token=' + requests.utils.quote(tok, safe='')
        for trial in range(6):
            try:
                r = requests.get(u, headers=UA, timeout=60); r.raise_for_status(); break
            except Exception as e:
                if trial == 5: raise
                time.sleep(2 + 2 * trial)
        keys += re.findall(r'<Key>([^<]*-%d-%d-\d+-s_ffic\.fits)</Key>' % (cam, ccd), r.text)
        m = re.search(r'<NextContinuationToken>([^<]+)<', r.text)
        if not m: break
        tok = m.group(1)
    keys = sorted(set(keys)); json.dump(keys, open(f, 'w')); return keys
keys = listing(); n = len(keys); nr = y1 - y0
def ftime(k):
    m = re.search(r'tess(\d{4})(\d{3})(\d{2})(\d{2})(\d{2})-', k); y, d, H, M, S = map(int, m.groups())
    return (datetime.datetime(y, 1, 1) + datetime.timedelta(days=d - 1, hours=H, minutes=M, seconds=S)).timestamp() / 86400.
ft = np.array([ftime(k) for k in keys]); bidx = np.floor((ft - ft[0]) * 24).astype(int); nb = bidx.max() + 1
print(sec, cam, ccd, 'frames', n, 'bins', nb, flush=True)
st = tag + '_state.npz'
if os.path.exists(st):
    z = np.load(st); acc = z['acc']; cnt = z['cnt']; tsum = z['tsum']; bsum = z['bsum']; done = z['done']; nstray = z['nstray']; nbad = z['nbad']
else:
    acc = np.zeros((nb, nr, x1 - x0), 'f4'); cnt = np.zeros(nb, 'i4'); tsum = np.zeros(nb); bsum = np.zeros(nb); done = np.zeros(n, bool); nstray = np.zeros(nb, 'i4'); nbad = np.zeros(1, 'i4')
hdr = {}
lock = threading.Lock(); tls = threading.local()
def grab(i):
    if done[i]: return
    if not hasattr(tls, 's'): tls.s = requests.Session()
    url = B + keys[i]
    for trial in range(5):
        try:
            raw = tls.s.get(url, headers={**UA, 'Range': 'bytes=0-57599'}, timeout=(10, 60)).content
            ends = [p for p in range(0, len(raw) - 2879, 2880) if any(raw[p + k:p + k + 8] == b'END     ' for k in range(0, 2880, 80))]
            q = ends[1] + 2880; h1 = fits.Header.fromstring(raw[ends[0] + 2880:q].decode('ascii', 'replace'))
            assert h1['NAXIS1'] == 2136 and h1['BITPIX'] == -32 and h1['CAMERA'] == cam and h1['CCD'] == ccd
            dq = int(h1['DQUALITY'])
            if (dq & ~(2048 | 4096)) != 0:
                with lock: done[i] = True; nbad[0] += 1
                return
            a = q + y0 * 2136 * 4; b = q + y1 * 2136 * 4 - 1
            r2 = tls.s.get(url, headers={**UA, 'Range': f'bytes={a}-{b}'}, timeout=(10, 120)); r2.raise_for_status()
            arr = np.frombuffer(r2.content, dtype='>f4').reshape(nr, 2136)[:, x0:x1].astype('f4')
            with lock:
                k = bidx[i]; acc[k] += arr; cnt[k] += 1; tsum[k] += (h1['TSTART'] + h1['TSTOP']) / 2; bsum[k] += float(h1.get('BARYCORR', 0)); nstray[k] += int(dq != 0); done[i] = True
                if 'hdr' not in hdr or i == n // 2: hdr['hdr'] = h1.tostring(sep='\n')
            return
        except Exception as e:
            if trial == 4: print('FAIL', keys[i], repr(e), flush=True)
            time.sleep(1 + 2 * trial)
t0 = time.time(); last = t0
def save(final=False):
    with lock: np.savez(st + '.tmp.npz', acc=acc, cnt=cnt, tsum=tsum, bsum=bsum, done=done, nstray=nstray, nbad=nbad); os.replace(st + '.tmp.npz', st)
    if 'hdr' in hdr: json.dump(dict(hdr=hdr['hdr'], y0=y0, y1=y1, x0=x0, x1=x1, nframes=n), open(tag + '_binmeta.json', 'w'))
with ThreadPoolExecutor(4) as pool:
    for k, _ in enumerate(pool.map(grab, range(n))):
        if time.time() - last > 45:
            last = time.time(); print(f'{k}/{n} {time.time()-t0:.0f}s', flush=True)
            if k % 5 == 0: pass
        if k and k % 2500 == 0: save()
save(); print('finished', int(done.sum()), 'of', n, 'dropped for quality', int(nbad[0]), f'{time.time()-t0:.0f}s', flush=True)
