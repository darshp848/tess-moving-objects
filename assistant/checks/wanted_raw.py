"""The three July 2018 DECam exposures exist only as raw files. Which chip holds the place, and which bias and flat of that night go with it? Index only, then the single raw chips. No pixel is looked at."""
import json, math, os, sys, time, urllib.request, hashlib, warnings
warnings.filterwarnings('ignore'); sys.path.insert(0, 'pylib')
from astropy.io import fits
from astropy.wcs import WCS
sys.stdout.reconfigure(encoding='utf-8', line_buffering=True); T0 = time.time(); H = {'Content-Type': 'application/json', 'User-Agent': 'python-urllib'}; API = 'https://astroarchive.noirlab.edu/api/'; os.makedirs('wanted', exist_ok=True)
def call(u, d=None, cap=60_000_000):
    for k in (1, 2, 3):
        try:
            B = urllib.request.urlopen(urllib.request.Request(u, data=json.dumps(d).encode() if d else None, headers=H), timeout=60).read(cap + 1)
            if len(B) > cap: raise RuntimeError('larger than expected')
            return B
        except Exception as e: err = f'{type(e).__name__} {str(e)[:90]}'; time.sleep(2 * k)
    raise RuntimeError(err)
def find(s, out): return json.loads(call(API + 'adv_search/find/?limit=3000', {'outfields': out, 'search': s}))[1:]
R = [x for x in find([['instrument', 'decam'], ['caldat', '2018-07-12', '2018-07-12'], ['proc_type', 'raw'], ['ra_center', 213.6, 216.4], ['dec_center', -29.3, -26.8]], ['md5sum', 'archive_filename', 'ra_center', 'dec_center'])]
M = []
for x in sorted(R, key=lambda x: x['archive_filename']):
    n = x['archive_filename'].split('/')[-1][:17]; ra, de = 214.95292, -28.06763
    h = [r for r in json.loads(call(API + 'adv_search/find/?limit=400&rectype=hdu', {'outfields': ['md5sum', 'hdu:hdu_idx', 'hdu:ra_center', 'hdu:dec_center'], 'search': [['md5sum', x['md5sum'], 'exact']]}))[1:] if r.get('hdu:ra_center') is not None]
    L = sorted(((min(537 - abs(ra - r['hdu:ra_center']) * math.cos(math.radians(de)) * 3600, 268.6 - abs(de - r['hdu:dec_center']) * 3600), r['hdu:hdu_idx']) for r in h), reverse=True); print(n, 'pointing', round(x['ra_center'], 3), round(x['dec_center'], 3), len(h), 'chips in the index; best (inside by arcsec, index):', [(round(a), b) for a, b in L[:2]], f'{time.time() - T0:.0f} s')
    if not L or L[0][0] < -60: M.append(dict(image=n, state='place is off the field')); continue
    for k in (L[0][1] + 1, L[0][1]):
        out = f'wanted/{n}_ori_hdu{k}.fits.fz'; B = call(API + f"retrieve/{x['md5sum']}/?hdus=0,{k}"); open(out, 'wb').write(B)
        with fits.open(out) as f: p, c = f[0].header, next(e.header for e in f[1:] if e.header.get('CCDNUM')); px, py = WCS(c).all_world2pix(ra, de, 1); ok = -40 < px < c['NAXIS1'] + 40 and -40 < py < c['NAXIS2'] + 40
        print('   index', k, 'chip', c['CCDNUM'], c.get('DETPOS'), 'place at', round(float(px)), round(float(py)), 'of', c['NAXIS1'], c['NAXIS2'], len(B), 'bytes', 'HOLDS THE PLACE' if ok else 'other chip')
        if ok: M.append(dict(image=n, state='ok, RAW', file=os.path.basename(out), archive_file=x['archive_filename'].split('/')[-1], archive_md5=x['md5sum'], hdu=k, ccdnum=c['CCDNUM'], detpos=c.get('DETPOS'), x=round(float(px), 1), y=round(float(py), 1), date_obs=p['DATE-OBS'], openshut=p.get('OPENSHUT'), exptime=p['EXPTIME'], filter=p['FILTER'][:12], sha256=hashlib.sha256(B).hexdigest())); break
        os.remove(out)
json.dump(M, open('wanted/manifest_raw.json', 'w'), indent=1)
C = find([['instrument', 'decam'], ['caldat', '2018-07-10', '2018-07-14'], ['proc_type', 'mastercal']], ['md5sum', 'archive_filename', 'prod_type', 'obs_type', 'caldat', 'ifilter', 'filesize']); print(len(C), 'master calibration files near that night'); [print('  ', c['archive_filename'].split('/')[-1], c['caldat'], c['obs_type'], str(c['ifilter'])[:8], c['filesize']) for c in sorted(C, key=lambda c: (str(c['caldat']), c['archive_filename'])) if str(c['ifilter'])[:1] == 'r' or 'zero' in str(c['obs_type']).lower() or 'bias' in str(c['obs_type']).lower()][:16]
