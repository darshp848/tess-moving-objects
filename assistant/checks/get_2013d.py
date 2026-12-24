"""Four 2013 DECam images: guess the chip from the layout of another exposure, fetch it, and let its own header decide. Headers only are read."""
import json, math, os, re, sys, time, urllib.request
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, 'pylib')
import warnings; warnings.filterwarnings('ignore')
from astropy.io import fits
from astropy.wcs import WCS
sys.stdout.reconfigure(encoding='utf-8', line_buffering=True); T0 = time.time()
API = 'https://astroarchive.noirlab.edu/api/'; H = {'Content-Type': 'application/json', 'User-Agent': 'python-urllib'}; RA, DE = 260.32536, -28.10813
def ask(u, d=None, cap=60_000_000):
    for k in (1, 2, 3):
        try: return urllib.request.urlopen(urllib.request.Request(u, data=json.dumps(d).encode() if d else None, headers=H), timeout=80).read(cap)
        except Exception as e: err = f'{type(e).__name__} {str(e)[:120]}'; time.sleep(2 * k)
    raise RuntimeError(err)
def night(c, *f): return json.loads(ask(API + 'adv_search/find/?limit=4000', {'outfields': ['md5sum', 'archive_filename', 'prod_type', 'filesize', 'ra_center', 'dec_center', 'proc_type'], 'search': [['instrument', 'decam'], ['caldat', c, c]]}))[1:]
# layout: chip centres against the pointing in an exposure that has them listed
ref = next(x for x in night('2019-01-10') if 'c4d_190111_035123_ooi' in x['archive_filename'])
h = json.loads(ask(API + 'adv_search/find/?limit=400&rectype=hdu', {'outfields': ['md5sum', 'hdu:hdu_idx', 'hdu:ra_center', 'hdu:dec_center'], 'search': [['md5sum', ref['md5sum'], 'exact']]}))[1:]
L = [((float(r['hdu:ra_center']) - float(ref['ra_center'])) * math.cos(math.radians(float(ref['dec_center']))), float(r['hdu:dec_center']) - float(ref['dec_center']), r['hdu:hdu_idx']) for r in h if r.get('hdu:ra_center') is not None]
print('chips in the layout', len(L))
W = {re.search(r'c4d_\d+_\d+', x['archive_filename'])[0] + '_' + x['prod_type']: x for x in night('2013-05-04') if re.search(r'c4d_130505_(073310|073454|073640|073824)_oo[id]', x['archive_filename'])}
os.makedirs('wanted', exist_ok=True)
def one(n):
    x, q = W[n + '_image'], W.get(n + '_dqmask'); dx, dy = (RA - float(x['ra_center'])) * math.cos(math.radians(DE)), DE - float(x['dec_center'])
    c = sorted((max(abs(dx - a) - .149, abs(dy - b) - .0745), k) for a, b, k in L)[:2]; tried = []
    todo = [k + 1 + s for _, k in c for s in (0, 1, -1)]
    for k in dict.fromkeys(todo):
        out = f'wanted/{n}_ooi_hdu{k}.fits.fz'
        if not os.path.exists(out) or not os.path.getsize(out): open(out, 'wb').write(ask(API + f"retrieve/{x['md5sum']}/?hdus=0,{k}"))
        with fits.open(out) as f:
            e = next(e.header for e in f[1:] if e.header.get('CTYPE1')); p = f[0].header; px, py = map(float, WCS(e).all_world2pix(RA, DE, 1)); nx, ny = e['NAXIS1'], e['NAXIS2']
            tried.append((k, e.get('CCDNUM'), round(px), round(py)))
            if -160 <= px <= nx + 160 and -160 <= py <= ny + 160:
                R = dict(want='lead S13 2013', image=n, state='ok' if 1 <= px <= nx and 1 <= py <= ny else 'CHECK: place outside this chip', file=os.path.basename(out), archive_file=x['archive_filename'].split('/')[-1], archive_md5=x['md5sum'], hdu=k,
                         ccdnum=e.get('CCDNUM'), detpos=e.get('DETPOS'), x=round(px, 1), y=round(py, 1), size=[nx, ny], filter=p.get('FILTER') or e.get('FILTER'), exptime=p.get('EXPTIME') or e.get('EXPTIME'), date_obs=p.get('DATE-OBS'), mjd_obs=p.get('MJD-OBS'), propid=p.get('PROPID'))
                if q:
                    o2 = f'wanted/{n}_ood_hdu{k}.fits.fz'
                    if not os.path.exists(o2) or not os.path.getsize(o2): open(o2, 'wb').write(ask(API + f"retrieve/{q['md5sum']}/?hdus=0,{k}"))
                    with fits.open(o2) as g: ok = next(z.header for z in g[1:] if z.header.get('CCDNUM')).get('CCDNUM') == R['ccdnum']
                    if ok: R['quality_file'] = os.path.basename(o2)
                return R
        os.remove(out)
    return dict(want='lead S13 2013', image=n, state='not on a chip', tried=tried)
with ThreadPoolExecutor(4) as P: R = list(P.map(one, sorted({k.rsplit('_', 1)[0] for k in W})))
for r in R: print({k: r[k] for k in r if k not in ('archive_md5',)})
json.dump(R, open('wanted/manifest_2013.json', 'w'), indent=1); print(round(time.time() - T0), 's', sum(os.path.getsize('wanted/' + r[k]) for r in R for k in ('file', 'quality_file') if r.get(k)) // 1000, 'kB')
