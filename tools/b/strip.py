#!/usr/bin/env python3
"""Stream a strip of full rows of one CCD-sector from the raw frames into 1 h bins (small memory).
strip.py SECTOR CAM CCD ROW0 ROW1 OUT.npz [COL0 COL1]      rows are 0-based as in the trimmed image (row = y)"""
import sys, re, io, os, json, numpy as np, requests, threading, concurrent.futures as cf
from datetime import datetime
from astropy.io import fits
S3 = 'https://stpubdata.s3.amazonaws.com/'; tl = threading.local()
def get(u, **k):
    for i in range(6):
        try:
            if not hasattr(tl, 's'): tl.s = requests.Session()
            r = tl.s.get(u, timeout=(10, 40), **k); r.raise_for_status(); return r
        except requests.RequestException: tl.s = requests.Session()
    raise IOError(u)
def ls(p, d=''):
    o, t = [], None
    while True:
        s = get(S3, params={'list-type': 2, 'prefix': p, 'delimiter': d, **({'continuation-token': t} if t else {})}).text
        o += re.findall(r'<Prefix>([^<]+)</Prefix>', s)[1:] if d else re.findall(r'<Key>([^<]+)</Key>', s)
        t = (re.findall(r'<NextContinuationToken>([^<]+)<', s) or [None])[0]
        if not t: return o
def main(sec, cam, ccd, r0, r1, out):
    days = [d for y in ls(f'tess/public/ffi/s{sec:04}/', '/') for d in ls(y, '/')]
    with cf.ThreadPoolExecutor(6) as ex: K = sorted(k for q in ex.map(lambda d: ls(f'{d}{cam}-{ccd}/'), days) for k in q if k.endswith('ffic.fits'))
    def one(k):
        b = get(S3 + k, headers={'Range': 'bytes=0-51839'}).content; pos = 0; hs = []
        for _ in range(2):
            e = pos
            while True:
                blk = b[e:e + 2880]; e += 2880
                if re.search(rb'END {77}', blk): break
                if e > len(b): raise IOError('header longer than expected')
            hs.append(fits.Header.fromstring(b[pos:e].decode('ascii'))); pos = e
        h = hs[1]; n1 = h['NAXIS1']
        d = get(S3 + k, headers={'Range': f'bytes={pos + r0 * n1 * 4}-{pos + r1 * n1 * 4 - 1}'}).content
        return (h['TSTART'] + h['TSTOP']) / 2, h['DQUALITY'], h.get('BARYCORR', 0), np.frombuffer(d, '>f4').reshape(r1 - r0, n1)[:, 44:44 + 2048].astype('f4')
    c0, c1 = COLS; ts = np.array([datetime.strptime(re.search(r'tess(\d{13})-', k)[1], '%Y%j%H%M%S').timestamp() / 3600 for k in K]); g = np.floor(ts - ts[0]).astype(int); G = [np.where(g == u)[0] for u in np.unique(g)]
    def binned(ix):                              # one hour at a time, so memory stays small
        A = 0; m = 0; t = b = 0
        for f in map(one, [K[i] for i in ix]):
            if (f[1] & ~(2048 | 4096)) or not np.isfinite(f[3]).mean() > .9: continue
            A = A + np.nan_to_num(f[3][:, c0:c1]).astype('f8'); m += 1; t += f[0]; b += f[2]
        return (t / m, b / m, m, (A / m).astype('f4')) if m else None
    with cf.ThreadPoolExecutor(8) as ex: F = [f for f in ex.map(binned, G) if f]
    np.savez(out, t=[f[0] for f in F], bc=[f[1] for f in F], n=[f[2] for f in F], cube=np.stack([f[3] for f in F]), r0=r0, c0=c0); print(len(K), 'frames', sum(f[2] for f in F), 'used', len(F), 'bins')
COLS = (int(sys.argv[7]), int(sys.argv[8])) if len(sys.argv) > 8 else (0, 2048)
if __name__ == '__main__': main(*map(int, sys.argv[1:6]), sys.argv[6])
