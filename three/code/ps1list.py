"""Pan-STARRS DR2 warps whose cell holds the path (file list only, no image). ps1list.py OBJ -> S/q/ps1_OBJ.json"""
import os, sys, io, csv, json, time, requests, numpy as np
from concurrent.futures import ThreadPoolExecutor
o = sys.argv[1]; S = os.environ['S']; Z = np.load(S + '/q/path.npz'); mj = Z['jd'] - 2400000.5; m = Z[o]; T = np.arange(55000, 57100, 2.); ra = np.interp(T, mj, np.degrees(np.unwrap(np.radians(m[:, 0])))) % 360; de = np.interp(T, mj, m[:, 1])
def ask(k):
    i = range(k, min(k + 25, len(T))); e = ''
    for t in range(5):
        try:
            r = requests.post('https://ps1images.stsci.edu/cgi-bin/ps1filenames.py', data=dict(filters='grizy', type='warp', sep='comma'), files=dict(file=io.StringIO('\n'.join('%.5f %.5f' % (ra[j], de[j]) for j in i))), headers={'User-Agent': 'python-astro-client'}, timeout=60); r.raise_for_status(); assert r.text.startswith('projcell'), r.text[:200]; L = list(csv.DictReader(io.StringIO(r.text))); break
        except Exception as x: e = repr(x)[:200]; time.sleep(3 + 4 * t)
    else: return [dict(error=e)]
    G = {(round(ra[j], 4), round(de[j], 4)): T[j] for j in i}; out = []
    for q in L:
        t = G.get((round(float(q['ra']), 4), round(float(q['dec']), 4)))
        if t is not None and abs(float(q['mjd']) - t) <= 1.5: out.append(dict(mjd=float(q['mjd']), band=q['filter'], file=q['filename'], bad=q['badflag']))
    return out
with ThreadPoolExecutor(3) as p: R = [q for r in p.map(ask, range(0, len(T), 25)) for q in r]
E = {}
for q in R:
    if 'error' in q: print('ERR', q); continue
    E.setdefault((q['mjd'], q['band']), set()).add(q['file'])
out = [dict(id=f'{b}{a}', mjd=a, band=b, files=sorted(v)) for (a, b), v in sorted(E.items())]; json.dump(out, open(f'{S}/q/ps1_{o}.json', 'w'), indent=0); from collections import Counter; print(o, len(out), Counter(q['band'] for q in out), Counter(int((q['mjd'] - 51544.5) / 365.25 + 2000) for q in out))
