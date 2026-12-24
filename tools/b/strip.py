#!/usr/bin/env python3
"""Stream a strip of full rows of one CCD-sector from the raw frames into 1 h bins (small memory).
strip.py SECTOR CAM CCD ROW0 ROW1 OUT.npz      rows are 0-based as in the trimmed image (row = y)"""
import sys, re, io, json, numpy as np, requests, threading, concurrent.futures as cf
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
    with cf.ThreadPoolExecutor(8) as ex: F = list(ex.map(one, K))
    t = np.array([f[0] for f in F]); q = np.array([f[1] for f in F]); bc = np.array([f[2] for f in F]); I = np.stack([f[3] for f in F]); ok = (q & ~(2048 | 4096)) == 0      # stray-light flags kept
    b = np.floor((t - t[0]) * 24).astype(int); B = [np.where((b == i) & ok)[0] for i in np.unique(b)]; B = [i for i in B if len(i)]
    np.savez(out, t=[t[i].mean() for i in B], bc=[bc[i].mean() for i in B], n=[len(i) for i in B], cube=np.stack([I[i].mean(0) for i in B]), r0=r0); print(len(K), 'frames', ok.sum(), 'used', len(B), 'bins')
if __name__ == '__main__': main(*map(int, sys.argv[1:6]), sys.argv[6])
