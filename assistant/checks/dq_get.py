"""Fetch the observatory's own bad-pixel maps (dqmask, all chips, 4 to 8 MB each) for the 16 DECam sightings. Public NOIRLab files."""
import datetime, json, os, sys, time, urllib.request
from concurrent.futures import ThreadPoolExecutor
sys.stdout.reconfigure(encoding='utf-8', line_buffering=True); T0 = time.time(); os.makedirs('dq', exist_ok=True); CAP = 12_000_000
H = {'Content-Type': 'application/json', 'User-Agent': 'python-urllib'}
W = [('3', o['image'], o['ccdnum'], o['x_px'], o['y_px'], o['ra_deg'], o['dec_deg'], o['snr']) for o in json.load(open('peak3_final.json'))['observations']]
for o in json.load(open('s17_positions.json')):
    if o.get('x') is not None: W.append(('S17', o['image'], None, o['x'], o['y'], o.get('ra'), o.get('dec'), o['snr']))
names = sorted({w[1] for w in W})
def one(n):
    d = datetime.date(2000 + int(n[4:6]), int(n[6:8]), int(n[8:10])) - datetime.timedelta(days=1); out = f'dq/{n}.fits.fz'
    if os.path.exists(out): return n, 'have it', os.path.getsize(out)
    q = {'outfields': ['md5sum', 'archive_filename', 'filesize'], 'search': [['instrument', 'decam'], ['proc_type', 'instcal'], ['prod_type', 'dqmask'], ['caldat', str(d), str(d)]]}
    for k in (1, 2):
        try:
            r = json.loads(urllib.request.urlopen(urllib.request.Request('https://astroarchive.noirlab.edu/api/adv_search/find/?limit=2000', data=json.dumps(q).encode(), headers=H), timeout=40).read())
            L = sorted((x for x in r[1:] if n in x['archive_filename']), key=lambda x: ('_v1' not in x['archive_filename'], x['archive_filename']))
            if not L: return n, f'no map among {len(r) - 1} files of {d}', 0
            x = L[0]
            if x['filesize'] > CAP: return n, 'too large', x['filesize']
            B = urllib.request.urlopen(urllib.request.Request(f"https://astroarchive.noirlab.edu/api/retrieve/{x['md5sum']}/", headers={'User-Agent': 'python-urllib'}), timeout=60).read(CAP)
            if len(B) != x['filesize']: err = f'size {len(B)} instead of {x["filesize"]}'; continue
            open(out + '.part', 'wb').write(B); os.replace(out + '.part', out); return n, x['archive_filename'].split('/')[-1], len(B)
        except Exception as e: err = f'{type(e).__name__} {str(e)[:100]}'
    return n, 'FAILED ' + err, 0
json.dump(W, open('dq/list.json', 'w'))
with ThreadPoolExecutor(3) as ex:
    for r in ex.map(one, names): print(*r, f'{time.time() - T0:.0f} s')
