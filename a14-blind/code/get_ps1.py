"""Cut 350 arcsec around the strip out of every listed warp and out of the stack of the same cell and filter (byte ranges, 4 requests at a time).
get_ps1.py WORKDIR  (reads a14-blind/ps1_all.json, writes WORKDIR/cut/*.npz)"""
import sys, os, io, json, time, requests, threading, numpy as np, warnings; warnings.filterwarnings('ignore'); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from family import *; from astropy.io import fits; from astropy.wcs import WCS; from concurrent.futures import ThreadPoolExecutor as TP
W = sys.argv[1] + '/cut/'; os.makedirs(W, exist_ok=True); B = 'https://stpubdata.s3.amazonaws.com/panstarrs/ps1/public'; H = 700; BL = 1 << 20; GATE = threading.Semaphore(4)
class R(io.RawIOBase):
    def __init__(s, u): s.u, s.p, s.c, s.s = u, 0, {}, requests.Session(); s.n = int(s.get(0, 1).headers['Content-Range'].split('/')[1])
    def get(s, k, m):
        for t in range(5):
            try:
                with GATE: r = s.s.get(s.u, headers={'User-Agent': 'python-astro-client', 'Range': f'bytes={k*BL}-{(k+m)*BL-1}'}, timeout=(10, 60))
                if r.status_code == 206:
                    for i in range(0, len(r.content), BL): s.c[k + i // BL] = r.content[i:i+BL]
                    return r
                if r.status_code in (403, 404): raise FileNotFoundError(s.u)
            except requests.RequestException: pass
            time.sleep(2 + 4 * t)
        raise OSError('range ' + s.u)
    def seekable(s): return True
    def readable(s): return True
    def tell(s): return s.p
    def seek(s, o, w=0): s.p = o if w == 0 else s.p + o if w == 1 else s.n + o; return s.p
    def readinto(s, b):
        k = s.p // BL
        if s.p >= s.n: return 0
        if k not in s.c: s.get(k, 2)
        d = s.c[k][s.p - k * BL:][:len(b)]; b[:len(d)] = d; s.p += len(d); return len(d)
def cut(fn, ra, de, out):
    if os.path.exists(out): return
    h = fits.open(io.BufferedReader(R(B + fn), 1 << 16)); q = h[1]; hd = q.header; x, y = map(float, WCS(hd).all_world2pix(ra, de, 0)); x0, y0 = int(max(0, x - H)), int(max(0, y - H)); x1, y1 = int(min(hd['NAXIS1'] if hd['NAXIS'] == 2 else 1e9, x + H)), int(min(hd['NAXIS2'], y + H))
    if x1 - x0 < 60 or y1 - y0 < 60: np.savez(out, empty=1); return
    d = np.asarray(q.section[y0:y1, x0:x1], np.float32); keep = {k: hd[k] for k in ('MJD-OBS', 'EXPTIME', 'BOFFSET', 'BSOFTEN', 'CELL.GAIN', 'HIERARCH CELL.GAIN', 'HIERARCH FPA.ZP', 'FPA.ZP', 'HIERARCH FPA.FILTER') if k in hd}
    np.savez(out + '.part.npz', d=d, wcs=WCS(hd)[y0:y1, x0:x1].to_header_string(), hd=json.dumps(keep, default=str)); os.replace(out + '.part.npz', out)
def name(fn): return W + fn.split('/')[-1].replace('rings.v3.skycell.', '') + '.npz'
def jobs():
    F = Family(); L = json.load(open(HERE + '/ps1_all.json')); N = F.nodes([Time(q['mjd'], format='mjd', scale='tai').utc.isot for q in L], 'F51', T=(0,))[0][list(F.s).index(0.)]; J = {}
    for q, n in zip(L, N):
        for f in q['files']:
            J[name(f)] = (f, n[0], n[1])
            st = f.split('.wrp.')[0] + f'.stk.{q["band"]}.unconv.fits'; J[name(st) .replace('.npz', '.%d.npz' % int(q['mjd']))] = (st, n[0], n[1])
    return J
if __name__ == '__main__':
    J = jobs(); t0 = time.time(); done = [0]
    def one(a):
        o, (f, ra, de) = a
        try: cut(f, ra, de, o)
        except Exception as e: print('FAILED', f, repr(e)[:120], flush=True)
        done[0] += 1
        if done[0] % 20 == 0: print(done[0], 'of', len(J), '%.0f s' % (time.time() - t0), flush=True)
    with TP(4) as p: list(p.map(one, J.items()))
    print('done')
