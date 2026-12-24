"""Session F, T3 link (amendment 2 e): for every candidate, the family orbits that pass within 1.5 arcsec of it, and
which candidates of other nights lie within 2.5 arcsec of the place of one of THOSE orbits.  linkall.py PEAK [el.json]"""
import sys, json, pickle, numpy as np, t8, fam3, link3
from scipy.spatial import cKDTree
W = t8.W; pk = sys.argv[1]; el = t8.TNO8
if len(sys.argv) > 2: el = json.load(open(sys.argv[2])); el.pop('rr', None)
C = []
N = json.load(open(W + f'famnsc_eval_{pk}.json'))
for key, v in N.items():
    for o in v['candidates']: C.append(dict(night=v['exposure'][:10], exposure=v['exposure'][:17], ra=float(o['ra']), dec=float(o['dec']), mag=float(o[dict(V='vrmag', z='zmag', g='gmag', r='rmag', i='imag')[v['exposure'].split('_')[-2][:1]]]), src='nsc'))
Px = json.load(open(W + f'fampix_{pk}.json'))
for key, v in Px.items():
    for o in v.get('candidates', []): C.append(dict(night=v['exposure'][:10], exposure=v['exposure'], ra=o['ra'], dec=o['dec'], mag=o['mag'], src='pix'))
U = []
for q in C:
    if not any(u['night'] == q['night'] and np.hypot((u['ra'] - q['ra']) * np.cos(np.radians(q['dec'])), u['dec'] - q['dec']) * 3600 < 1 for u in U): U.append(q)
print(len(U), 'distinct candidates:', [(u['exposure'], round(u['ra'], 5), round(u['dec'], 5), round(u['mag'], 2)) for u in U], flush=True); res = []
for u in U:
    out, rows = link3.through(pk, u['exposure'][:10], u['ra'], u['dec'], el, n=2500); hit = []
    for b, o in out.items():
        for q in link3.places(o, rows):
            for v in U:
                if v['night'] == u['night'] or not q['exposure'].startswith(v['night']): continue
                cd = np.cos(np.radians(q['dec'])); p = np.array([(v['ra'] - q['ra']) * cd * 3600, (v['dec'] - q['dec']) * 3600]); d = float(cKDTree(q['X']).query(p)[0])
                if d <= 2.5: hit.append((b, v['exposure'], round(v['ra'], 5), round(v['dec'], 5), round(d, 2), len(o['bary'])))
    res.append(dict(cand=u, links=sorted(set(hit)))); print(u['exposure'], round(u['ra'], 5), round(u['dec'], 5), 'links:', sorted(set(hit)), flush=True)
json.dump(res, open(W + f'linkall_{pk}.json', 'w'))
