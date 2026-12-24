"""Deep Pan-STARRS stack images at the fixed places of all single nights: is a source there? Matched S/N at the place, and what a fixed source as bright as the measured one would give. python stackfixed.py s17|p4|peak3 OUT [POSITIONS.json]"""
import sys, json, io, numpy as np, requests, time
from astropy.io import fits; from astropy.wcs import WCS; from concurrent.futures import ThreadPoolExecutor
from scipy.ndimage import gaussian_filter, map_coordinates, median_filter
nm, out = sys.argv[1:3]; P = [p for p in json.load(open(sys.argv[3] if len(sys.argv) > 3 else f'../../results/archive/{nm}_positions.json')) if p.get('use', True)]
B = dict(s17=dict(g=22.87, r=21.94, i=21.55), p4=dict(g=22.95, r=22.35, i=22.1), peak3=dict(g=23.1, r=22.4, i=22.1))[nm]
def get(u, p=None):
    for k in range(5):
        try:
            r = requests.get(u, params=p, timeout=40)
            if r.ok: return r.content
        except requests.RequestException: pass
        time.sleep(1 + k)
    raise IOError(u)
class Far(io.RawIOBase):
    """A remote file read in pieces of 1 MB."""
    def __init__(s, u):
        s.u, s.p, s.c = u, 0, {}
        for k in range(5):
            try: s.n = int(requests.head(u, timeout=30).headers['content-length']); return
            except Exception: time.sleep(1 + k)
        raise IOError(u)
    def readable(s): return True
    def seekable(s): return True
    def tell(s): return s.p
    def seek(s, o, w=0): s.p = o + (0, s.p, s.n)[w]; return s.p
    def read(s, n=-1):
        n = s.n - s.p if n is None or n < 0 else min(n, s.n - s.p); o = b''; K = 2 ** 20
        while len(o) < n:
            b, r = divmod(s.p + len(o), K)
            if b not in s.c:
                for k in range(6):
                    try:
                        z = requests.get(s.u, headers={'Range': f'bytes={b * K}-{min((b + 1) * K, s.n) - 1}'}, timeout=40)
                        if z.status_code == 206: s.c[b] = z.content; break
                    except requests.RequestException: pass
                    time.sleep(1 + k)
                else: raise IOError('range')
            o += s.c[b][r:r + n - len(o)]
        s.p += n; return o
def one(p):
    t = get('https://ps1images.stsci.edu/cgi-bin/ps1filenames.py', dict(ra=p['ra'], dec=p['dec'], filters='gri', type='stack')).decode().strip().split('\n'); h = t[0].split(); o = {}
    for l in t[1:]:
        v = dict(zip(h, l.split())); d = next(q for q in fits.open(Far('https://ps1images.stsci.edu' + v['filename']), lazy_load_hdus=True) if q.header.get('NAXIS') == 2 and hasattr(q, 'section')); H = d.header; x0, y0 = map(int, WCS(H).all_world2pix(p['ra'], p['dec'], 0)); u0, v0 = max(x0 - 200, 0), max(y0 - 200, 0); a = np.array(d.section[v0:y0 + 201, u0:x0 + 201], float)
        if 'BSOFTEN' in H: x = a * .4 * np.log(10); a = H['BOFFSET'] + H['BSOFTEN'] * (np.exp(x) - np.exp(-x))
        bad = ~np.isfinite(a); a[bad] = np.nanmedian(a); a = a - median_filter(a, 41); sg = 1.25 / 2.355 / .25; m = gaussian_filter(a, sg); q = 1.4826 * np.median(abs(m - np.median(m))); x, y = WCS(H).all_world2pix(p['ra'], p['dec'], 0); x, y = x - u0, y - v0; s = float(map_coordinates(m, [[y], [x]], order=1)[0] / q); yy, xx = np.mgrid[:a.shape[0], :a.shape[1]]; near = np.hypot(xx - x, yy - y) < 4; zp = 25 + 2.5 * np.log10(H['EXPTIME']); amp = 10 ** (.4 * (zp - B[v['filter']])) / (4 * np.pi * sg ** 2)
        o[v['filter']] = dict(at_place=round(s, 1), max_1arcsec=round(float(m[near].max() / q), 1), if_fixed=round(float(amp / q), 1), masked=bool(bad[near].any()))
    return dict(image=p['image'], ra=p['ra'], dec=p['dec'], stack=o)
with ThreadPoolExecutor(4) as ex: R = list(ex.map(one, P))
for r in R: print(r['image'], {k: (v['at_place'], v['max_1arcsec'], v['if_fixed']) for k, v in r['stack'].items()})
json.dump(R, open(out, 'w'), indent=0)
