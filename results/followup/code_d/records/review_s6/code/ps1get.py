import sys, json, os, time, numpy as np, requests, warnings; warnings.filterwarnings('ignore')
from astropy.io import fits; from astropy.wcs import WCS
from concurrent.futures import ThreadPoolExecutor
L = json.load(open('/home/user/data/fu/review_s6/misc/ps1list.json')); D = '/home/user/data/fu/review_s6/ps1/'; H = 480
S = requests.Session(); S.headers['User-Agent'] = 'research-client/1.0'
def get(r):
    nm = r['file'].split('/')[-1]; out = D + nm.replace('.fits', '.cut.fits')
    if os.path.exists(out): return 1
    tmp = D + nm + '.tmp'
    for k in range(3):
        try:
            q = S.get('https://ps1images.stsci.edu' + r['file'], timeout=(15, 180))
            if q.ok and q.content[:6] == b'SIMPLE': open(tmp, 'wb').write(q.content); break
            if q.status_code == 404: return -1
        except requests.RequestException: pass
        time.sleep(3 + 3 * k)
    else: return -1
    try:
        h = fits.open(tmp)[1]; hd = h.header; w = WCS(hd); ra = np.interp(0.448, r['lam'], r['ra']); de = np.interp(0.448, r['lam'], r['dec']); x, y = map(float, w.all_world2pix(ra, de, 0)); X, Y = int(round(x)), int(round(y)); ny, nx = h.data.shape
        x0, x1, y0, y1 = max(X - H, 0), min(X + H, nx), max(Y - H, 0), min(Y + H, ny)
        if x1 - x0 < 100 or y1 - y0 < 100: os.remove(tmp); return 0
        d = h.data[y0:y1, x0:x1].astype('f4'); nh = w[y0:y1, x0:x1].to_header(); 
        for k in ('FPA.ZP', 'EXPTIME', 'CHIP.SEEING', 'MJD-OBS', 'BSOFTEN', 'BOFFSET'):
            if k in hd: nh['HIERARCH ' + k if '.' in k else k] = hd[k]
        fits.PrimaryHDU(d, nh).writeto(out, overwrite=True); os.remove(tmp); return 1
    except Exception as e:
        print('bad', nm, repr(e)[:120], flush=True)
        if os.path.exists(tmp): os.remove(tmp)
        return -1
with ThreadPoolExecutor(4) as p:
    R = []
    for i, v in enumerate(p.map(get, L)):
        R.append(v)
        if i % 20 == 19: print(i + 1, 'of', len(L), 'ok', R.count(1), 'off cell', R.count(0), 'failed', R.count(-1), flush=True)
print('done', len(L), 'ok', R.count(1), 'off cell', R.count(0), 'failed', R.count(-1))
