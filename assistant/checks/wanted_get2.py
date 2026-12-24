"""Fetch single calibrated DECam chips (image + quality map) that the cloud asked for, from NOIRLab's public archive. Headers only are checked here; no pixel is looked at."""
import datetime, hashlib, json, math, os, re, sys, time, urllib.request
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, 'pylib')
import warnings; warnings.filterwarnings('ignore')
from astropy.io import fits
from astropy.wcs import WCS
sys.stdout.reconfigure(encoding='utf-8', line_buffering=True); T0 = time.time(); H = {'Content-Type': 'application/json', 'User-Agent': 'python-urllib'}; API = 'https://astroarchive.noirlab.edu/api/'; CAP = 40_000_000; os.makedirs('wanted', exist_ok=True)
WANT = [('S11', 'c4d_180713_004850', 214.95295, -28.06764), ('S11', 'c4d_180713_004947', 214.95292, -28.06763), ('S11', 'c4d_180713_005044', 214.95290, -28.06762), ('S11', 'c4d_200202_082532', 209.69678, -30.81184),
        ('S11', 'c4d_180523_045310', 218.24392, -29.08672), ('S11', 'c4d_180523_045458', 218.24392, -29.08672), ('S11', 'c4d_180523_045645', 218.24392, -29.08672),
        ('G-b2', 'c4d_190111_034231', 110.16813, 9.05801), ('G-b2', 'c4d_190111_035123', 110.16749, 9.05798), ('G-b2', 'c4d_190112_034349', 110.06592, 9.05349), ('G-b2', 'c4d_190112_035511', 110.06513, 9.05346),
        ('G-b5', 'c4d_190306_034706', 142.18577, 7.75037), ('G-b5', 'c4d_190307_032329', 142.13023, 7.78137),
        ('S2', 'c4d_191008_042805', 10.87432, -7.13939), ('S2', 'c4d_191009_030209', 10.78873, -7.16260)] + [('S11', f'c4d_180523_{t}', 218.24392, -29.08672) for t in ('044748', '044935', '045122', '045832', '050003', '050134')]
if len(sys.argv) > 1: WANT = [tuple(w) for w in json.loads(sys.argv[1])]
def post(u, d):
    for k in (1, 2, 3):
        try: return json.loads(urllib.request.urlopen(urllib.request.Request(u, data=json.dumps(d).encode(), headers=H), timeout=45).read())
        except Exception as e: err = f'{type(e).__name__} {str(e)[:100]}'; time.sleep(2 * k)
    raise RuntimeError(err)
def night(n): return str(datetime.date(2000 + int(n[4:6]), int(n[6:8]), int(n[8:10])) - datetime.timedelta(days=0 if int(n[11:13]) >= 15 else 1))
def files(d): return post(API + 'adv_search/find/?limit=4000', {'outfields': ['md5sum', 'archive_filename', 'prod_type', 'filesize', 'exposure', 'ifilter', 'dateobs_center'], 'search': [['instrument', 'decam'], ['proc_type', 'instcal'], ['prod_type', 'image', 'dqmask'], ['caldat', d, d]]})[1:]
def get(u, out):
    if os.path.exists(out): return os.path.getsize(out)
    for k in (1, 2, 3):
        try:
            B = urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'python-urllib'}), timeout=90).read(CAP + 1)
            if len(B) > CAP: raise RuntimeError('larger than expected')
            open(out + '.part', 'wb').write(B); os.replace(out + '.part', out); return len(B)
        except Exception as e: err = f'{type(e).__name__} {str(e)[:100]}'; time.sleep(2 * k)
    raise RuntimeError(err)
def one(w):
    who, n, ra, de = w
    try:
        F = [x for x in NIGHT[night(n)] if n in x['archive_filename']]; I = sorted((x for x in F if x['prod_type'] == 'image'), key=lambda x: x['archive_filename'])
        if not I: return dict(want=who, image=n, state='NOT in the public archive', night_files=len(NIGHT[night(n)]))
        x = I[-1]; v = re.search(r'_(v\d+|ls\d+|a\d+)\.fits', x['archive_filename']); q = [y for y in F if y['prod_type'] == 'dqmask' and (not v or v[1] in y['archive_filename'])]
        L = []
        for r in post(API + 'adv_search/find/?limit=400&rectype=hdu', {'outfields': ['md5sum', 'hdu:hdu_idx', 'hdu:ra_center', 'hdu:dec_center'], 'search': [['md5sum', x['md5sum'], 'exact']]})[1:]:
            if r.get('hdu:ra_center') is None: continue
            dx, dy = (ra - r['hdu:ra_center']) * math.cos(math.radians(de)) * 3600, (de - r['hdu:dec_center']) * 3600; L.append((min(537 - abs(dx), 268.6 - abs(dy)), r['hdu:hdu_idx']))
        L.sort(reverse=True)
        if not L or L[0][0] < -40: return dict(want=who, image=n, state='place falls in a gap between chips or off the field', nearest_arcsec=round(L[0][0]) if L else None, file=x['archive_filename'].split('/')[-1])
        k = L[0][1] + 1; out = f'wanted/{n}_ooi_hdu{k}.fits.fz'; s = get(API + f"retrieve/{x['md5sum']}/?hdus=0,{k}", out)
        with fits.open(out) as f:
            h = next(e.header for e in f[1:] if e.header.get('CCDNUM') or e.header.get('CTYPE1')); p = f[0].header; px, py = WCS(h).all_world2pix(ra, de, 1); inside = 1 <= px <= h.get('NAXIS1', 0) and 1 <= py <= h.get('NAXIS2', 0)
            R = dict(want=who, image=n, state='ok' if inside else 'CHECK: place outside this chip', file=os.path.basename(out), archive_file=x['archive_filename'].split('/')[-1], archive_md5=x['md5sum'], hdu=k, ccdnum=h.get('CCDNUM'), detpos=h.get('DETPOS'), x=round(float(px), 1), y=round(float(py), 1), size=[h.get('NAXIS1'), h.get('NAXIS2')], date_obs=p.get('DATE-OBS'), mjd_obs=p.get('MJD-OBS'), exptime=p.get('EXPTIME'), filter=str(p.get('FILTER'))[:12], magzero=p.get('MAGZERO') or h.get('MAGZERO'), bytes=s, sha256=hashlib.sha256(open(out, 'rb').read()).hexdigest())
        if q: o2 = f'wanted/{n}_ood_hdu{k}.fits.fz'; R['quality_file'] = os.path.basename(o2); R['quality_bytes'] = get(API + f"retrieve/{q[-1]['md5sum']}/?hdus=0,{k}", o2)
        else: R['quality_file'] = 'none in the archive'
        return R
    except Exception as e: return dict(want=who, image=n, state=f'FAILED {type(e).__name__} {str(e)[:160]}')
D = sorted({night(w[1]) for w in WANT})
with ThreadPoolExecutor(3) as ex: NIGHT = dict(zip(D, ex.map(files, D))); print({d: len(v) for d, v in NIGHT.items()}, f'{time.time() - T0:.0f} s')
M = []
with ThreadPoolExecutor(3) as ex:
    for r in ex.map(one, WANT): M.append(r); print({k: r[k] for k in r if k in ('want', 'image', 'state', 'ccdnum', 'detpos', 'x', 'y', 'date_obs', 'exptime', 'filter', 'bytes', 'quality_bytes', 'nearest_arcsec', 'night_files')}, f'{time.time() - T0:.0f} s')
json.dump(M, open('wanted/manifest.json', 'w'), indent=1); print('total MB', round(sum(os.path.getsize('wanted/' + f) for f in os.listdir('wanted')) / 1e6, 1))
