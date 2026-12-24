"""Which chip of the three raw 30 s r exposures of 13 July 2018 holds the place? Chip offsets come from a finished exposure of the same night; then fetch the raw chip and check its own header. No pixel is looked at."""
import hashlib, json, math, os, sys, time, urllib.request, warnings
warnings.filterwarnings('ignore'); sys.path.insert(0, 'pylib')
from astropy.io import fits
from astropy.wcs import WCS
sys.stdout.reconfigure(encoding='utf-8', line_buffering=True); T0 = time.time(); H = {'Content-Type': 'application/json', 'User-Agent': 'python-urllib'}; API = 'https://astroarchive.noirlab.edu/api/'
def call(u, d=None, cap=60_000_000):
    for k in (1, 2, 3):
        try:
            B = urllib.request.urlopen(urllib.request.Request(u, data=json.dumps(d).encode() if d else None, headers=H), timeout=60).read(cap + 1)
            if len(B) > cap: raise RuntimeError('larger than expected')
            return B
        except Exception as e: err = f'{type(e).__name__} {str(e)[:90]}'; time.sleep(2 * k)
    raise RuntimeError(err)
def find(s, out, kind=''): return json.loads(call(API + 'adv_search/find/?limit=400' + kind, {'outfields': out, 'search': s}))[1:]
CCD = ['', 'S29','S30','S31','S25','S26','S27','S28','S20','S21','S22','S23','S24','S14','S15','S16','S17','S18','S19','S8','S9','S10','S11','S12','S13','S1','S2','S3','S4','S5','S6','S7','N1','N2','N3','N4','N5','N6','N7','N8','N9','N10','N11','N12','N13','N14','N15','N16','N17','N18','N19','N20','N21','N22','N23','N24','N25','N26','N27','N28','N29','N30','N31']
# chip offsets from one finished exposure of the same night
g = find([['instrument', 'decam'], ['caldat', '2018-07-12', '2018-07-12'], ['proc_type', 'instcal'], ['prod_type', 'image']], ['md5sum', 'archive_filename', 'ra_center', 'dec_center'])
OFF = {}
for x in g[:6]:
    h = [r for r in find([['md5sum', x['md5sum'], 'exact']], ['md5sum', 'hdu:hdu_idx', 'hdu:ra_center', 'hdu:dec_center'], '&rectype=hdu') if r.get('hdu:ra_center') is not None]
    if len(h) < 60: continue
    for r in h:
        n = r['hdu:hdu_idx'] + 1; n = n if n <= 60 else 62; OFF[n] = ((r['hdu:ra_center'] - x['ra_center']) * math.cos(math.radians(r['hdu:dec_center'])), r['hdu:dec_center'] - x['dec_center'])
    print('offsets from', x['archive_filename'].split('/')[-1], len(OFF), 'chips', f'{time.time() - T0:.0f} s'); break
P = {'c4d_180713_004850': (214.0118083, -28.9547831), 'c4d_180713_004947': (214.9302458, -28.955695), 'c4d_180713_005044': (215.1684, -28.9559361)}; ra, de = 214.95292, -28.06763
for n, (a, d) in P.items():
    dx, dy = (ra - a) * math.cos(math.radians(de)), de - d; L = sorted((max(abs(dx - o[0]) / .1495, abs(dy - o[1]) / .0746), c) for c, o in OFF.items()); print(n, f'place is {dx:+.3f} E {dy:+.3f} N of the pointing (deg); nearest chips:', [(CCD[c], c, 'inside' if f < 1 else f'outside x{f:.2f}') for f, c in L[:3]])
R = {x['archive_filename'].split('/')[-1][:17]: x['md5sum'] for x in json.load(open('raw_files.json'))}; M = []
n = 'c4d_180713_005044'; dx, dy = (ra - P[n][0]) * math.cos(math.radians(de)), de - P[n][1]; c0 = min(OFF, key=lambda c: max(abs(dx - OFF[c][0]) / .1495, abs(dy - OFF[c][1]) / .0746))
seen = {}
for k in [c0, c0 + 1, c0 - 1, c0 + 2, c0 - 2, c0 + 8]:
    if time.time() - T0 > 85: break
    B = call(API + f'retrieve/{R[n]}/?hdus=0,{k}'); out = f'wanted/{n}_ori_hdu{k}.fits.fz'; open(out, 'wb').write(B)
    with fits.open(out) as f: p, c = f[0].header, next(e.header for e in f[1:] if e.header.get('CCDNUM') or e.header.get('EXTNAME'))
    px, py = WCS(c).all_world2pix(ra, de, 1); ok = -20 < px < c['NAXIS1'] + 20 and -20 < py < c['NAXIS2'] + 20; print('  hdu', k, 'chip', c.get('CCDNUM'), c.get('DETPOS'), f'place at {float(px):.0f} {float(py):.0f} of {c["NAXIS1"]} {c["NAXIS2"]}', len(B), 'bytes', 'HOLDS THE PLACE' if ok else 'other chip', f'{time.time() - T0:.0f} s')
    if ok: M.append(dict(want='S11', image=n, state='ok, RAW (not calibrated)', file=os.path.basename(out), archive_md5=R[n], hdu=k, ccdnum=c['CCDNUM'], detpos=c.get('DETPOS'), x=round(float(px), 1), y=round(float(py), 1), size=[c['NAXIS1'], c['NAXIS2']], date_obs=p['DATE-OBS'], openshut=p.get('OPENSHUT'), exptime=p['EXPTIME'], filter=p['FILTER'][:12], bytes=len(B), sha256=hashlib.sha256(B).hexdigest())); break
    os.remove(out)
json.dump(M, open('wanted/manifest_raw.json', 'w'), indent=1); print('kept', [m['file'] for m in M])
