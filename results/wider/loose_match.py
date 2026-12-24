"""A look made AFTER the ecliptic test failed: S44 1-1 fast, the project's own known.match() with a looser speed tolerance (6 px as before).
Does not change the verdict. Run from the repository root: PYTHONPATH=. python3 results/wider/loose_match.py"""
import json, gzip, re, numpy as np
from search import known
K = known.load_known(44, 1, 1); P = np.array([[o['x'], o['y']] for o in K], float)
r = json.load(open('results/part-wider/s0044_1_1.json')); t = r['tref']
M = {}
for l in gzip.open('/home/user/tess_cache/known/MPCORB.DAT.gz', 'rt', errors='ignore'):
    if len(l) >= 194: M[re.sub(r'\s+', ' ', l[166:194].strip())] = int(l[123:126].strip() or 0)
B = [o for o in r['known_in_range'] if o['V'] <= 22 and o['r'] >= 4.5 and o['on_chip'][1] - o['on_chip'][0] >= 20 and M.get(o['name'], 0) >= 2]
good = [h for h in r['peaks']['fwd'] if h['good'] and h['z'] >= 7.5]
for tol in (0.5, 1.5, 2.5):
    found = set(); unm = []
    for h in good:
        i = np.where(np.hypot(*(P - [h['x'], h['y']]).T) < 400)[0]; known.load_known = lambda *a, **k: [K[j] for j in i]
        m = known.match(44, 1, 1, t, h['x'], h['y'], h['vx'], h['vy'], tol_v=tol)
        found |= {q['name'] for q in m}
        if not m: unm.append(round(h['z'], 1))
    print(f'speed tolerance {tol}: bright known listed {sum(o["name"] in found for o in B)} of {len(B)}; listed peaks with no match {len(unm)} of {len(good)}, over z 12: {sum(z > 12 for z in unm)}')
