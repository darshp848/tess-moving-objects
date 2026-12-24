"""Persistence: was a saturated star on the same chip pixels in one of the three DECam exposures taken before each sighting? Bad-pixel map of that chip only (about 0.1 MB)."""
import datetime, io, json, os, sys, time, urllib.request, warnings
sys.path.insert(0, 'pylib'); warnings.filterwarnings('ignore')
import numpy as np
from concurrent.futures import ThreadPoolExecutor
from astropy.io import fits
from astropy.wcs import WCS
sys.stdout.reconfigure(encoding='utf-8', line_buffering=True); T0 = time.time(); H = {'Content-Type': 'application/json', 'User-Agent': 'python-urllib'}; os.makedirs('dq/before', exist_ok=True)
def place(w):
    _, n, num, x, y, ra, de, sn = w
    with fits.open(f'dq/{n}.fits.fz') as F:
        for k, h in enumerate(F[1:], 1):
            if num is not None and h.header.get('CCDNUM') != num: continue
            px, py = WCS(h.header).all_world2pix(ra, de, 1, quiet=True)
            if 0 < px < 2047 and 0 < py < 4095: return k, h.header['CCDNUM'], float(px), float(py)
def night(d):
    f = f'dq/before/list_{d}.json'
    if os.path.exists(f): return json.load(open(f))
    q = {'outfields': ['md5sum', 'archive_filename', 'dateobs_center', 'exposure'], 'search': [['instrument', 'decam'], ['proc_type', 'instcal'], ['prod_type', 'dqmask'], ['caldat', d, d]]}
    r = json.loads(urllib.request.urlopen(urllib.request.Request('https://astroarchive.noirlab.edu/api/adv_search/find/?limit=2000', data=json.dumps(q).encode(), headers=H), timeout=40).read())[1:]; json.dump(r, open(f, 'w')); return r
def one(w):
    n = w[1]; k, num, px, py = place(w); d = str(datetime.date(2000 + int(n[4:6]), int(n[6:8]), int(n[8:10])) - datetime.timedelta(days=1)); best = {}
    for x in night(d):
        b = x['archive_filename'].split('/')[-1]; s = b[:17]
        if s < n and (s not in best or '_v1' in b): best[s] = x
    out = [f'{w[0]} {n} chip {num} S/N {w[7]:.1f}:']; me = datetime.datetime.strptime(n[4:], '%y%m%d_%H%M%S')
    for s in sorted(best)[-3:][::-1]:
        gap = (me - datetime.datetime.strptime(s[4:], '%y%m%d_%H%M%S')).total_seconds() / 60; f = f'dq/before/{s}_{num}.fits'
        try:
            for e in (k, k - 1, k + 1):
                if os.path.exists(f): break
                B = urllib.request.urlopen(urllib.request.Request(f"https://astroarchive.noirlab.edu/api/retrieve/{best[s]['md5sum']}/?hdus=0,{e}", headers={'User-Agent': 'python-urllib'}), timeout=40).read(3_000_000)
                with fits.open(io.BytesIO(B)) as F:
                    if F[1].header.get('CCDNUM') == num: open(f, 'wb').write(B)
            with fits.open(f) as F: M = F[1].data
        except Exception as x: out.append(f'   {s} {gap:.1f} min before: no answer, {type(x).__name__}'); continue
        Y, X = np.ogrid[:M.shape[0], :M.shape[1]]; R = np.hypot(X - px + 1, Y - py + 1); hot = np.isin(M, (3, 4)); out.append(f'   {s} {gap:.1f} min before: saturated or bleed within 5 px {int((hot & (R <= 5)).sum())}, within 20 px {int((hot & (R <= 20)).sum())}; nearest {R[hot].min() if hot.any() else -1:.0f} px; same column (within 3 px) {int(hot[:, max(0, int(px) - 4):int(px) + 3].sum())}')
    if len(out) == 1: out.append('   no earlier exposure that night')
    return '\n'.join(out)
W = json.load(open('dq/list.json')); part = int(sys.argv[1]); W = W[part::2]
with ThreadPoolExecutor(2) as ex:
    for s in ex.map(one, W): print(s)
print('seconds', round(time.time() - T0))
