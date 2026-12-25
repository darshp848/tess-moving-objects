"""All public ZTF images (g, r, i) from August 2018 to June 2024 whose quadrant holds the middle of the strip. Archive tables only, no image is opened.
list_ztf.py WORKDIR -> a14-blind/ztf_all.json"""
import sys, os, io, csv, json, time, requests; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from family import *; from concurrent.futures import ThreadPoolExecutor as TP
W = sys.argv[1] + '/ztf/'; os.makedirs(W, exist_ok=True); F = Family(); M = np.arange(58340, 60480, 4.); N = F.nodes(Time(M, format='mjd').isot, 'I41', T=(0,))[0][list(F.s).index(0.)]
ses = requests.Session()
def ask(a):
    m, ra, de = a; f = W + f'q{m:.0f}.csv'
    for t in range(6):
        if os.path.exists(f): break
        try: r = ses.get('https://irsa.ipac.caltech.edu/ibe/search/ztf/products/sci', params=dict(POS='%.5f,%.5f' % (ra, de), WHERE='obsjd>=%.4f and obsjd<%.4f' % (m + 2400000.5 - 2, m + 2400000.5 + 2), ct='csv'), headers={'User-Agent': 'python-astro-client'}, timeout=40); r.raise_for_status(); open(f, 'w').write(r.text)
        except Exception as e: print(m, repr(e)[:60], flush=True); time.sleep(4 + 6 * t)
    return list(csv.DictReader(open(f))) if os.path.exists(f) else None
with TP(4) as p: R = list(p.map(ask, [(m, *n[:2]) for m, n in zip(M, N)]))
print('windows', len(R), 'without answer', [M[i] for i, r in enumerate(R) if r is None]); L = {}
for r in R:
    for q in r or []: L[q['pid']] = q
L = sorted(L.values(), key=lambda q: float(q['obsjd'])); keep = ('pid', 'obsjd', 'exptime', 'fid', 'field', 'ccdid', 'qid', 'filefracday', 'filtercode', 'imgtypecode', 'seeing', 'maglimit', 'magzp', 'infobits', 'ipac_gid'); L = [{k: q.get(k) for k in keep} for q in L]; json.dump(L, open(HERE + '/ztf_all.json', 'w'), indent=0)
from collections import Counter; print(len(L), Counter((q['filtercode'], q['ipac_gid']) for q in L), Counter((Time(float(q['obsjd']), format='jd').datetime.year, q['filtercode']) for q in L)); print(open(W + 'q59224.csv').readline() if os.path.exists(W + 'q59224.csv') else '')
