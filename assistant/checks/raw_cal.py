"""Bias, dome flat and illumination correction of the nearest night, for chips S29 (1) and S30 (2) only, to go with the raw July 2018 chips."""
import hashlib, json, sys, time, urllib.request, warnings
from concurrent.futures import ThreadPoolExecutor
warnings.filterwarnings('ignore'); sys.path.insert(0, 'pylib')
from astropy.io import fits
sys.stdout.reconfigure(encoding='utf-8', line_buffering=True); T0 = time.time(); H = {'Content-Type': 'application/json', 'User-Agent': 'python-urllib'}; API = 'https://astroarchive.noirlab.edu/api/'
def call(u, d=None): return urllib.request.urlopen(urllib.request.Request(u, data=json.dumps(d).encode() if d else None, headers=H), timeout=55).read(30_000_000)
C = {x['archive_filename'].split('/')[-1]: x['md5sum'] for x in json.loads(call(API + 'adv_search/find/?limit=400', {'outfields': ['md5sum', 'archive_filename'], 'search': [['instrument', 'decam'], ['caldat', '2018-07-10', '2018-07-14'], ['proc_type', 'mastercal']]}))[1:]}
WANT = [('c4d_180713_193404_zci_v1.fits.fz', 'bias'), ('c4d_180713_200242_fci_r_v1.fits.fz', 'dome flat r'), ('c4d_180713_041303_ici_r_v1.fits.fz', 'illumination correction r')]
def one(w):
    (f, what), c = w
    try:
        B = call(API + f'retrieve/{C[f]}/?hdus=0,{c}'); out = f"wanted/{f.split('.')[0]}_ccd{c}.fits.fz"; open(out, 'wb').write(B)
        with fits.open(out) as g: h = next(e.header for e in g[1:] if e.header.get('CCDNUM'))
        return dict(kind='calibration', what=what, file=out.split('/')[-1], archive_file=f, archive_md5=C[f], ccdnum=h['CCDNUM'], right_chip=h['CCDNUM'] == c, size=[h['NAXIS1'], h['NAXIS2']], bytes=len(B), sha256=hashlib.sha256(B).hexdigest())
    except Exception as e: return dict(kind='calibration', what=what, archive_file=f, state=f'FAILED {type(e).__name__} {str(e)[:120]}')
with ThreadPoolExecutor(2) as ex:
    M = []
    for r in ex.map(one, [(w, c) for w in WANT for c in (1, 2)]): M.append(r); print({k: v for k, v in r.items() if k not in ('sha256', 'archive_md5', 'kind')}, f'{time.time() - T0:.0f} s')
json.dump(M, open('wanted/manifest_calibration.json', 'w'), indent=1)
