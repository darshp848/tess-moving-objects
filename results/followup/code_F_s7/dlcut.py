"""Session F: cutouts of DECam InstCal images from the NOIRLab Data Lab cutout service (anonymous, read-only).
The service needs the file name and the FITS extension of the CCD; the extension is found by trying all 62 (8 at a time).
    dlcut.py NAME(c4d_yymmdd_hhmmss) FILTER RA DEC [SIZE_deg]   -> W/cut/NAME_RA_DEC.fits"""
import sys, os, io, time, numpy as np, requests
from concurrent.futures import ThreadPoolExecutor
from astropy.io import fits
W = '/home/user/w7/'; UA = {'User-Agent': 'python-requests'}; U = 'https://datalab.noirlab.edu/svc/cutout'
def one(name, filt, ext, ra, de, size, kind='ooi'):
    for k in range(3):
        try:
            r = requests.get(U, params=dict(col='', siaRef=f'{name}_{kind}_{filt}_v1.fits.fz', extn=ext, POS=f'{ra:.6f},{de:.6f}', SIZE=f'{size},{size}'), timeout=(15, 240), headers=UA)
            if r.status_code == 200 and r.content[:6] == b'SIMPLE':
                h = fits.open(io.BytesIO(r.content)); d = next((x for x in h if x.data is not None), None)
                if d is not None and min(d.data.shape) > 40 and np.isfinite(d.data).mean() > .5 and np.nanstd(d.data) > 0: return ext, r.content
                return ext, None
            if r.status_code == 500: return ext, 500
        except requests.RequestException: pass
        time.sleep(4)
    return ext, 'no answer'
def cut(name, filt, ra, de, size=0.05, exts=None):
    f = W + f'cut/{name}_{ra:.5f}_{de:.5f}.fits'
    if os.path.exists(f): return f
    e0, r0 = one(name, filt, 1, ra, de, 0.005)                       # does the file exist at all?
    if r0 == 500: return 'HTTP 500 (file not served)'
    from astropy.wcs import WCS
    def inside(b):
        hh = fits.open(io.BytesIO(b)); dd = next(x for x in hh if x.data is not None); x, y = WCS(dd.header).all_world2pix(ra, de, 0); return 5 < x < dd.data.shape[1] - 5 and 5 < y < dd.data.shape[0] - 5 and max(dd.data.shape) < 2000
    with ThreadPoolExecutor(1) as p:      # one at a time: parallel calls to this service returned wrong CCDs
        for ext, r in p.map(lambda e: one(name, filt, e, ra, de, 0.005), exts or range(1, 63)):
            if isinstance(r, bytes) and inside(r):
                for sz in (size, 0.035, 0.025, 0.015, 0.008):          # a box that crosses the CCD edge comes back as a wrong full CCD: check with the WCS
                    e2, b = one(name, filt, ext, ra, de, sz)
                    if not isinstance(b, bytes): continue
                    from astropy.wcs import WCS
                    hh = fits.open(io.BytesIO(b)); dd = next(x for x in hh if x.data is not None); x, y = WCS(dd.header).all_world2pix(ra, de, 0)
                    if 5 < x < dd.data.shape[1] - 5 and 5 < y < dd.data.shape[0] - 5 and max(dd.data.shape) < 2000: open(f, 'wb').write(b); return f + f' size {sz} ext {ext}'
                return 'on extension %d but no cutout size worked' % ext
    return 'place not on a CCD (no extension gave data)'
if __name__ == '__main__':
    first = [int(x) for x in sys.argv[6].split(',')] if len(sys.argv) > 6 else []
    print(cut(sys.argv[1], sys.argv[2], float(sys.argv[3]), float(sys.argv[4]), float(sys.argv[5]) if len(sys.argv) > 5 else 0.05, exts=first + [e for e in range(1, 63) if e not in first]))
