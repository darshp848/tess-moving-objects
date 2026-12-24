"""Order of the chips in the raw file: read only the first 150 kB (headers) of single-chip requests, then fetch the two chips that hold the place."""
import hashlib, json, os, re, sys, time, urllib.request, warnings
from concurrent.futures import ThreadPoolExecutor
warnings.filterwarnings('ignore'); sys.path.insert(0, 'pylib')
from astropy.io import fits
from astropy.wcs import WCS
sys.stdout.reconfigure(encoding='utf-8', line_buffering=True); T0 = time.time(); API = 'https://astroarchive.noirlab.edu/api/'
R = {x['archive_filename'].split('/')[-1][:17]: x['md5sum'] for x in json.load(open('raw_files.json'))}; ra, de = 214.95292, -28.06763
def get(n, k, cap):
    with urllib.request.urlopen(urllib.request.Request(API + f'retrieve/{R[n]}/?hdus=0,{k}', headers={'User-Agent': 'python-urllib'}), timeout=55) as r: return r.read(cap)
def chip(k):
    try: B = get('c4d_180713_005044', k, 150_000); m = [int(x) for x in re.findall(rb"CCDNUM\s*=\s*(\d+)", B)]; e = re.findall(rb"DETPOS\s*=\s*'(\w+)", B); return k, (m, [x.decode() for x in e])
    except Exception as e: return k, f'{type(e).__name__}'
if len(sys.argv) == 1:
    with ThreadPoolExecutor(3) as ex:
        for k, c in ex.map(chip, (29, 30, 3)): print('hdu', k, 'chip', c, f'{time.time() - T0:.0f} s')
else:
    n, k = sys.argv[1], int(sys.argv[2]); B = get(n, k, 20_000_000); out = f'wanted/{n}_ori_hdu{k}.fits.fz'; open(out, 'wb').write(B)
    with fits.open(out) as f: p, c = f[0].header, next(e.header for e in f[1:] if e.header.get('CCDNUM'))
    px, py = WCS(c).all_world2pix(ra, de, 1); ok = 0 < px < c['NAXIS1'] and 0 < py < c['NAXIS2']; print(n, 'hdu', k, 'chip', c['CCDNUM'], c.get('DETPOS'), f'place at {float(px):.0f} {float(py):.0f} of {c["NAXIS1"]} {c["NAXIS2"]}', len(B), 'HOLDS THE PLACE' if ok else 'other chip', f'{time.time() - T0:.0f} s')
    if ok: json.dump(dict(want='S11', image=n, state='ok, RAW (not calibrated)', file=os.path.basename(out), archive_file=n + '_ori.fits.fz', archive_md5=R[n], hdu=k, ccdnum=c['CCDNUM'], detpos=c.get('DETPOS'), x=round(float(px), 1), y=round(float(py), 1), size=[c['NAXIS1'], c['NAXIS2']], date_obs=p['DATE-OBS'], openshut=p.get('OPENSHUT'), exptime=p['EXPTIME'], filter=p['FILTER'][:12], bytes=len(B), sha256=hashlib.sha256(B).hexdigest()), open(f'raw_{n}.json', 'w'))
    else: os.remove(out)
