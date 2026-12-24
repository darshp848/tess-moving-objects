"""Shutter-open time against DATE-OBS in the headers of all DECam sightings (check from Holman et al. 2026, Appendix E.2). Primary headers only."""
import datetime, io, json, sys, time, urllib.request
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, 'pylib')
from astropy.io import fits
from astropy.time import Time
sys.stdout.reconfigure(encoding='utf-8', line_buffering=True); T0 = time.time(); H = {'Content-Type': 'application/json', 'User-Agent': 'python-urllib'}; API = 'https://astroarchive.noirlab.edu/api/'
def call(u, d=None):
    for k in (1, 2, 3):
        try: return urllib.request.urlopen(urllib.request.Request(u, data=json.dumps(d).encode() if d else None, headers=H), timeout=45).read()
        except Exception as e: err = f'{type(e).__name__} {str(e)[:90]}'; time.sleep(2 * k)
    raise RuntimeError(err)
N = [('signal 3', o['image'], o['mjd_mid_utc']) for o in json.load(open('peak3_final.json'))['observations']] + [('Sector 17', o['image'], o['jd_mid'] - 2400000.5) for o in json.load(open('s17_positions.json')) if o['image'].startswith('c4d')]
def one(w):
    who, n, mid = w
    try:
        d = datetime.date(2000 + int(n[4:6]), int(n[6:8]), int(n[8:10])) - datetime.timedelta(days=0 if int(n[11:13]) >= 15 else 1)
        r = json.loads(call(API + 'adv_search/find/?limit=4000', {'outfields': ['md5sum', 'archive_filename'], 'search': [['instrument', 'decam'], ['proc_type', 'instcal'], ['prod_type', 'image'], ['caldat', str(d), str(d)]]}))[1:]; m = next(x['md5sum'] for x in r if n in x['archive_filename'])
        with fits.open(io.BytesIO(call(API + f'retrieve/{m}/?hdus=0'))) as f: h = f[0].header
        t0 = Time(h['DATE-OBS'], scale='utc').mjd; so = h.get('OPENSHUT'); ds = (Time(so.strip(), scale='utc').mjd - t0) * 86400 if so else None
        return dict(who=who, image=n, openshut_minus_dateobs_s=None if ds is None else round(ds, 2), exptime=h['EXPTIME'], darktime=h.get('DARKTIME'), our_middle_minus_paper_middle_s=round((mid - (t0 + (h['EXPTIME'] + 1.05) / 2 / 86400)) * 86400, 2))
    except Exception as e: return dict(who=who, image=n, error=f'{type(e).__name__} {str(e)[:120]}')
with ThreadPoolExecutor(2) as ex: R = list(ex.map(one, N))
for r in R: print(r)
json.dump(R, open('shutter.json', 'w'), indent=1); print(f'{time.time() - T0:.0f} s')
