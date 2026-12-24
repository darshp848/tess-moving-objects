"""ZTF image list from IRSA along the family, for a date window. zlist.py MJD0 MJD1 out.json"""
import sys, json, csv, io, time, numpy as np, requests; sys.path.insert(0, '/home/user/data/fu/review_s6/code')
from rorb import *; from concurrent.futures import ThreadPoolExecutor
import warnings; warnings.filterwarnings('ignore')
F = json.load(open('/home/user/data/fu/review_s6/misc/family.json')); ep = F['epoch']; m0, m1 = float(sys.argv[1]), float(sys.argv[2])
fam = F['fam']; sel = fam if len(sys.argv) < 5 else [f for f in fam if abs(f['lam'] - float(sys.argv[4])) < float(sys.argv[5])]
orbs = [Orbit(np.array(f['state']), ep, min(ep, m0 + 2400000.5) - 3, max(ep, m1 + 2400000.5) + 3) for f in sel]; mid = orbs[len(orbs) // 2]
S = requests.Session(); S.headers['User-Agent'] = 'research-client/1.0'
def q(d):
    jd, ob = observer(d, 'ztf'); ra, de, _ = mid.radec(jd, ob)
    for k in range(5):
        try:
            r = S.get('https://irsa.ipac.caltech.edu/ibe/search/ztf/products/sci', params=dict(POS=f'{ra:.5f},{de:.5f}', ct='csv', WHERE=f'obsjd>{d+2400000.5-3.01} AND obsjd<{d+2400000.5+3.01}'), timeout=(10, 90))
            if r.ok and 'obsjd' in r.text: return list(csv.DictReader(io.StringIO(r.text)))
        except requests.RequestException: pass
        time.sleep(2 + 2 * k)
    print('no answer for', d, flush=True); return []
with ThreadPoolExecutor(3) as p: R = sum(p.map(q, np.arange(m0 + 3, m1, 6)), [])
out = {}
for x in R:
    if int(x['infobits']) >= 33554432: continue
    m = float(x['obsjd']) - 2400000.5 + float(x['exptime']) / 2 / 86400; jd, ob = observer(m, 'ztf'); P = [o.radec(jd, ob)[:2] for o in orbs]
    ff = x['filefracday']; nm = f"ztf_{ff}_{int(x['field']):06d}_{x['filtercode']}_c{int(x['ccdid']):02d}_o_q{x['qid']}"
    out[nm] = dict(name=nm, url=f"https://irsa.ipac.caltech.edu/ibe/data/ztf/products/sci/{ff[:4]}/{ff[4:8]}/{ff[8:]}/{nm}_scimrefdiffimg.fits.fz", mjd=m, filt=x['filtercode'], seeing=float(x['seeing']), maglim=float(x['maglimit']), exptime=float(x['exptime']), lam=[f['lam'] for f in sel], ra=[p[0] for p in P], dec=[p[1] for p in P])
L = sorted(out.values(), key=lambda r: r['mjd']); json.dump(L, open(sys.argv[3], 'w')); import collections
print(len(L), 'images', collections.Counter(r['filt'] for r in L), 'usable (seeing<4, maglim>19.5)', sum(r['seeing'] < 4 and r['maglim'] > 19.5 for r in L), 'median maglim', np.median([r['maglim'] for r in L]) if L else None)
