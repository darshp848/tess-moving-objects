"""ZTF image list from IRSA itself, on the middle of an orbit cloud, one question every STEP days. No pixels.  list1.py ORBIT day0 day1 OUT.json [step]"""
import run, sys, json, pickle, csv, io, time, requests, numpy as np
from concurrent.futures import ThreadPoolExecutor
from zs import D0, f
h, S = pickle.load(open(D0 / sys.argv[1], 'rb')); a, b = map(float, sys.argv[2:4]); st = float(sys.argv[5]) if len(sys.argv) > 5 else 8.; C = f.Cloud(S, 500, a - 30, b + 30); m0 = C.T0 - 2400000.5; out = {}; bad = []
def one(d):
    ra, de, L, W = C.middle(m0 + d, 'ztf')
    for k in range(12):
        try:
            r = requests.get('https://irsa.ipac.caltech.edu/ibe/search/ztf/products/sci', params=dict(POS=f'{ra:.5f},{de:.5f}', ct='csv'), timeout=(10, 60))
            if r.ok and 'obsjd' in r.text: return d, r.text
        except requests.RequestException: pass
        time.sleep(1 + k / 2)
    return d, None
with ThreadPoolExecutor(5) as p:
    for d, t in p.map(one, np.arange(a + st / 2, b + st / 2, st)):
        if t is None: bad.append(float(d)); continue
        for x in csv.DictReader(io.StringIO(t)):
            j = float(x['obsjd']) - 2400000.5
            if abs(j - m0 - d) <= st / 2 + .01 and int(x['infobits']) < 33554432: im = f"ztf_{x['filefracday']}_{int(x['field']):06d}_{x['filtercode']}_c{int(x['ccdid']):02d}_o_q{x['qid']}_sciimg.fits"; out[im] = dict(archive='ztf', image=im, mjd=j, day=j - m0, filt=x['filtercode'], exptime=float(x['exptime']), maglim=float(x['maglimit']))
L = sorted(out.values(), key=lambda r: r['mjd']); json.dump(L, open(D0 / sys.argv[4], 'w')); q = np.array([r['day'] for r in L]); c = (a + b) / 2; print('ZTF', len(L), 'no answer', bad, 'within 16.5 d of the middle', (abs(q - c) <= 16.5).sum(), 'within 33', (abs(q - c) <= 33).sum()); print([(round(r['day'], 1), r['filt'], round(r['maglim'], 1)) for r in L])
