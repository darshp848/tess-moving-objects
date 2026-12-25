"""Cutouts of ZTF difference images, PSFs and masks for one signal: python fetch.py C16 [DAYS]. -> $S/ztf/cut/<no>/<image>.npz (resumable).
Kept images: infobits < 2^25, seeing under 4 arcsec; when there are more than NMAX, those with the most expected signal (depth, colour), at most 6 per night and band first.
Each cutout is centred on the middle of the cloud at mid-exposure, half size = reach of the cloud (99.5%) + MARG."""
import sys, os, io, json, time, warnings, numpy as np, zl, cloud
from concurrent.futures import ThreadPoolExecutor, as_completed
from astropy.io import fits; from astropy.wcs import WCS
warnings.filterwarnings('ignore')
MARG = 170; NMAX = int(os.environ.get('NMAX', 60)); COL = dict(zg=.7, zr=0., zi=-.2); S = os.environ['S'] + '/ztf/'
def pick(L):
    g = [r for r in L if r['info'] < 33554432 and r['see'] < 4 and r['mlim'] > 19.]
    for r in g: r['w'] = 10**(.8 * (r['mlim'] - COL[r['f']]))
    if not g: return g
    g.sort(key=lambda r: -r['w']); n = {}; a, b = [], []
    for r in g: k = (int(r['t']), r['f']); n[k] = n.get(k, 0) + 1; (a if n[k] <= 6 else b).append(r)
    s = (a + b)[:NMAX]; m = sum(r['w'] for r in s) / len(s); return sorted([r for r in s if r['w'] > .08 * m], key=lambda r: r['t'])
def cut(r, d, ra, de, half):
    f = f"{d}/{r['name']}.npz"
    if os.path.exists(f): return 'have'
    q = dict(center='%.6f,%.6f' % (ra, de), size='%darcsec' % (2 * half + 40), gzip='false')
    h = next(x for x in fits.open(io.BytesIO(zl.get(zl.url(r['name'], 'scimrefdiffimg.fits.fz'), q, timeout=30).content)) if x.data is not None and x.data.ndim == 2); D = h.data.astype('f4'); H = h.header
    psf = fits.open(io.BytesIO(zl.get(zl.url(r['name'], 'diffimgpsf.fits'), timeout=20).content))[0].data.astype('f4')
    try: M = fits.open(io.BytesIO(zl.get(zl.url(r['name'], 'mskimg.fits'), q, timeout=30).content)); m0 = next(x for x in M if x.data is not None).data; m0 = m0 if m0.shape == D.shape else None; m = None if m0 is None else (m0 & 6141) > 0
    except Exception: m = m0 = None
    if m is not None: D[m] = np.nan
    n = np.arange(-half, half + 1.); G = np.arange(-half, half + 1, 20.); E, N = np.meshgrid(G, G); X, Y = WCS(H).world_to_pixel_values(ra + E / 3600 / np.cos(np.radians(de + N / 3600)), de + N / 3600)
    A = np.c_[np.ones(E.size), E.ravel(), N.ravel()]; cx, *_ = np.linalg.lstsq(A, X.ravel(), rcond=None); cy, *_ = np.linalg.lstsq(A, Y.ravel(), rcond=None); res = max(np.abs(A @ cx - X.ravel()).max(), np.abs(A @ cy - Y.ravel()).max())
    np.savez(f + '.tmp.npz', d=D, psf=psf, cx=cx, cy=cy, zp=H['MAGZP'], ra=ra, de=de, half=half, res=res, masked=m is not None, star=np.packbits((m0 & 2) > 0) if m0 is not None else np.zeros(0, 'u1'), t=r['t'], obsjd=H.get('OBSJD', 0), exp=r['exp']); os.replace(f + '.tmp.npz', f); return 'ok'
if __name__ == '__main__':
    no = sys.argv[1]; days = int(sys.argv[2]) if len(sys.argv) > 2 else 32; L = pick(json.load(open(f'{S}lists/{no}_{days}.json'))); d = f'{S}cut/{no}'; os.makedirs(d, exist_ok=True); C = cloud.Cloud(no, n=3000) if no[0] == 'C' else __import__('controls').make(no); t0 = time.time(); J = []
    for r in L: ra, de, x, y = zl.mid(C, r['t']); J.append((r, d, ra, de, int(max(np.percentile(np.abs(x), 99.5), np.percentile(np.abs(y), 99.5))) + MARG))
    J = [j for j in J if j[4] < 800]; json.dump([j[0] for j in J], open(d + '/list.json', 'w')); print(no, 'to fetch', len(J), 'half', min(j[4] for j in J), max(j[4] for j in J), flush=True); c = {}
    with ThreadPoolExecutor(int(os.environ.get('NCON', 2)) + 1) as ex:
        for i, q in enumerate(as_completed([ex.submit(cut, *j) for j in J])):
            try: k = q.result()
            except Exception as e: k = str(e)[:50]
            c[k] = c.get(k, 0) + 1
            if i % 15 == 0: print(no, i, c, '%.0fs' % (time.time() - t0), flush=True)
    print(no, 'done', c, '%.0fs' % (time.time() - t0), flush=True)
