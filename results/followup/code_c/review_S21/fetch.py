"""Exposure lists (Legacy Surveys viewer) at given places and single-CCD files, cut to +-HW pixels and stored small. At most 3 requests at a time."""
import re, json, gzip, os, sys, time, io, numpy as np, requests, warnings
from concurrent.futures import ThreadPoolExecutor
from astropy.io import fits; from astropy.wcs import WCS
warnings.filterwarnings('ignore')
W = '/home/user/work/fu_review2/data/'; S = requests.Session(); S.headers['User-Agent'] = 'python-requests'
def get(url, **kw):
    for k in range(4):
        try:
            r = S.get(url, timeout=(15, 240), **kw)
            if r.status_code == 200: return r
            print(' http', r.status_code, url[-60:], flush=True)
        except Exception as e: print(' err', repr(e)[:80], flush=True)
        time.sleep(3 * 2 ** k)
    return None
def lst(ra, de, lay='ls-dr9-north'):
    f = W + f'list_{lay}_{ra:.5f}_{de:.5f}.html'
    if not os.path.exists(f):
        r = get('https://www.legacysurvey.org/viewer/exposures/', params=dict(ra=f'{ra:.5f}', dec=f'{de:.5f}', layer=lay))
        if r is None: return {}
        open(f, 'w').write(r.text)
    t = open(f).read(); out = {}
    for m in re.finditer(r'/viewer/ccd/[\w-]+/((?:90prime|mosaic|decam)-\d+-\w+)\.xhtml[^>]*>\s*\w+ (\w+) \d+ \w+\s*</a>,\s*([\d.]+) sec.*?((?:ksb|k4m|c4d)_\d{6}_\d{6}).*?= MJD ([\d.]+)', t, re.S):
        out[m.group(4)] = dict(chip=m.group(1), band=m.group(2), exptime=float(m.group(3)), mjd=float(m.group(5)))
    return out
def cut(chip, ra, de, tag, lay='ls-dr9-north', hw=700):
    f = W + f'{tag}_{chip}.fits'
    if os.path.exists(f): return f
    r = get(f'https://www.legacysurvey.org/viewer/image-data/{lay}/{chip}')
    if r is None: return None
    b = r.content; b = gzip.decompress(b) if b[:2] == b'\x1f\x8b' else b
    hd = fits.open(io.BytesIO(b)); h = hd[-1]; w = WCS(h.header)
    x, y = w.all_world2pix(ra, de, 0); ny, nx = h.data.shape
    hdr = h.header.copy(); hdr['RV_X'] = float(x); hdr['RV_Y'] = float(y); hdr['RV_NX'] = nx; hdr['RV_NY'] = ny; hdr['RV_NHDU'] = len(hd)
    for k in ('DATE-OBS', 'MJD-OBS', 'EXPTIME', 'TIME-OBS', 'UT'):
        for hh in hd:
            if k in hh.header and k not in hdr: hdr[k] = hh.header[k]
    x0, y0 = int(max(0, round(float(x)) - hw)), int(max(0, round(float(y)) - hw))
    if not (-5 < x < nx + 5 and -5 < y < ny + 5): hdr['RV_OFF'] = True; d = np.zeros((2, 2), 'f4'); x0 = y0 = 0
    else: d = np.array(h.data[y0:y0 + 2 * hw, x0:x0 + 2 * hw], 'f4')
    hdr['RV_X0'] = x0; hdr['RV_Y0'] = y0
    fits.PrimaryHDU(d, hdr).writeto(f + '.t', overwrite=True, output_verify='ignore'); os.rename(f + '.t', f); return f
if __name__ == '__main__':
    P = json.load(open('/home/user/work/fu_review2/pred.json')); t0 = time.time()
    L = {n: lst(p['ra'], p['dec']) for n, p in P.items()}
    json.dump(L, open(W + 'lists.json', 'w'), indent=0)
    jobs = []
    for n, p in P.items():
        e = L[n].get(n); print(n, 'listed here:', e, 'n exposures at place', len(L[n]), flush=True)
        if e: jobs.append((e['chip'], p['ra'], p['dec'], n))
    with ThreadPoolExecutor(3) as ex:
        for j, f in zip(jobs, ex.map(lambda j: cut(*j), jobs)): print(j[3], f and os.path.getsize(f), round(time.time() - t0), flush=True)
