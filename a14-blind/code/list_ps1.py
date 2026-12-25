"""All Pan-STARRS DR2 warps in which the strip lies. No image is opened: only the archive's file list is asked.
list_ps1.py WORKDIR -> a14-blind/ps1_all.json"""
import sys, os, io, json, csv, time, requests, numpy as np; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from family import *; from concurrent.futures import ThreadPoolExecutor as TP
W = sys.argv[1] + '/'; F = Family(); ses = requests.Session()
def batch(a):
    """many places in one request (the archive's own way: a posted list). Files are stored by place."""
    n, Q = a; f = W + f'batch_{n}.csv'
    for t in range(5):
        if os.path.exists(f): break
        try:
            r = ses.post('https://ps1images.stsci.edu/cgi-bin/ps1filenames.py', data=dict(filters='grizy', type='warp', sep='comma'), files=dict(file=io.StringIO('\n'.join('%.5f %.5f' % q[1:] for q in Q))), headers={'User-Agent': 'python-astro-client'}, timeout=110); r.raise_for_status(); assert r.text.startswith('projcell'), r.text[:200]; open(f, 'w').write(r.text)
        except Exception as e: print(n, repr(e)[:200], flush=True); time.sleep(3 + 5 * t)
    G = {}
    for q in csv.DictReader(open(f)): G.setdefault((round(float(q['ra']), 4), round(float(q['dec']), 4)), []).append(q)
    return [(q[0], G.get((round(q[1], 4), round(q[2], 4)), [])) for q in Q]
def asks(p, Q, tag, n=25): return [y for z in p.map(batch, [(f'{tag}{i}', Q[i:i+n]) for i in range(0, len(Q), n)]) for y in z]
M = np.arange(54990, 57160, 3.); utc = Time(M, format='mjd').isot; N = F.nodes(utc, 'F51', T=(0,))[0]; k0 = list(F.s).index(0.)
nights = {}
with TP(4) as p:
    for key, L in asks(p, [('a%d' % m, *N[k0, i, :2]) for i, m in enumerate(M)], 'a'):
        for q in L:
            if abs(float(q['mjd']) - int(key[1:])) < 3.5: nights.setdefault(int(float(q['mjd'])), 0)
print('nights with a file near the path', len(nights), flush=True)
nn = sorted(nights); mid = [n + .4 for n in nn]; N = F.nodes(Time(mid, format='mjd').isot, 'F51', T=(0,))[0]; J = []
for i, n in enumerate(nn):
    for s in (-70., 0., 70.): J.append(('b%d_%d' % (n, s), *N[list(F.s).index(s), i, :2]))
O = {}
with TP(4) as p:
    for key, L in asks(p, J, 'b'):
        n = int(key[1:].split('_')[0])
        for q in L:
            if int(float(q['mjd'])) == n: O.setdefault((q['mjd'], q['filter']), {})[q['filename']] = dict(badflag=q['badflag'])
out = [dict(id=f'{f}{m}', mjd=float(m), band=f, files=sorted(v), badflag=sorted({x['badflag'] for x in v.values()})) for (m, f), v in sorted(O.items(), key=lambda z: float(z[0][0]))]
json.dump(out, open(HERE + '/ps1_all.json', 'w'), indent=0); from collections import Counter
print(len(out), 'exposures', Counter(q['band'] for q in out), 'files', sum(len(q['files']) for q in out), 'nights', len({int(q['mjd']) for q in out}))
