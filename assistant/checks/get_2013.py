"""The four 2013 DECam images: find the chip from the headers themselves, since the archive lists no chip centres for them. Headers only; no pixel is looked at."""
import json, os, re, sys, time, urllib.request
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, 'pylib')
import warnings; warnings.filterwarnings('ignore')
from astropy.io import fits
from astropy.wcs import WCS
sys.stdout.reconfigure(encoding='utf-8'); T0 = time.time()
API = 'https://astroarchive.noirlab.edu/api/'; H = {'Content-Type': 'application/json', 'User-Agent': 'python-urllib'}; RA, DE = 260.32536, -28.10813
def ask(u, d=None):
    for k in (1, 2, 3):
        try: return urllib.request.urlopen(urllib.request.Request(u, data=json.dumps(d).encode() if d else None, headers=H), timeout=60).read()
        except Exception as e: err = f'{type(e).__name__} {str(e)[:120]}'; time.sleep(2 * k)
    raise RuntimeError(err)
F = json.loads(ask(API + 'adv_search/find/?limit=4000', {'outfields': ['md5sum', 'archive_filename', 'prod_type', 'filesize', 'exposure', 'ifilter', 'ra_center', 'dec_center', 'proc_type', 'release_date'],
    'search': [['instrument', 'decam'], ['caldat', '2013-05-04', '2013-05-04']]}))[1:]
W = [x for x in F if re.search('c4d_130505_(073310|073454|073640|073824)', x['archive_filename'])]
for x in sorted(W, key=lambda x: x['archive_filename']): print(x['archive_filename'].split('/')[-1], x['prod_type'], x['proc_type'], round(x['filesize'] / 1e6), 'MB', str(x['ifilter'])[:2], x['exposure'], x['ra_center'], x['dec_center'], x['release_date'])
def look(x):
    r = json.loads(ask(API + 'adv_search/find/?limit=400&rectype=hdu', {'outfields': ['md5sum', 'hdu:hdu_idx', 'hdu:EXTNAME', 'hdu:CRVAL1', 'hdu:CRVAL2', 'hdu:CRPIX1', 'hdu:CRPIX2', 'hdu:CD1_1', 'hdu:CD1_2', 'hdu:CD2_1', 'hdu:CD2_2'], 'search': [['md5sum', x['md5sum'], 'exact']]}))
    out = []
    for h in r[1:]:
        try:
            w = WCS(naxis=2); w.wcs.ctype = ['RA---TAN', 'DEC--TAN']; w.wcs.crval = [float(h['hdu:CRVAL1']), float(h['hdu:CRVAL2'])]; w.wcs.crpix = [float(h['hdu:CRPIX1']), float(h['hdu:CRPIX2'])]
            w.wcs.cd = [[float(h['hdu:CD1_1']), float(h['hdu:CD1_2'])], [float(h['hdu:CD2_1']), float(h['hdu:CD2_2'])]]
            px, py = w.all_world2pix(RA, DE, 1); out.append((round(max(1 - px, px - 2046, 1 - py, py - 4094)), h['hdu:hdu_idx'], h.get('hdu:EXTNAME'), round(float(px)), round(float(py))))
        except Exception as e: pass
    return x['archive_filename'].split('/')[-1], len(r) - 1, sorted(out)[:3], (r[1] if len(r) > 1 and not out else '')
with ThreadPoolExecutor(4) as P:
    for q in P.map(look, [x for x in W if x['prod_type'] == 'image']): print(q)
m = json.load(open('wanted/manifest.json')); print('manifest entries now', len(m), [z.get('want') for z in m][:6]); print(round(time.time() - T0), 's')
