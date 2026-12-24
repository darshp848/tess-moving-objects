"""After a field, while its cube exists: check peaks against known objects, then compute the orbit cloud and the other TESS
sectors for clean unmatched forward peaks with z >= 8 (FOLLOWUP.md, steps 1 to 3). post.py FIELD CUBE_DIR"""
import json, os, subprocess, sys
from pathlib import Path
REPO = Path('/home/user/tess-moving-objects'); FU = '/home/user/fu'; n, d = sys.argv[1:3]
env = {**os.environ, 'SUPP': '/home/user/data/supp.json', 'ITF': '/home/user/data/mpc/itf.txt.gz', 'NUMBA_NUM_THREADS': '2'}
NORB = 0 if int(n[1:5]) > 39 else 3        # orbit clouds per range at most; none for second-epoch fields near quadrature
for m, s in (('fast', ''), ('slow', '_slow')):
    f = REPO/f'results/part-d/{n}{s}.json'
    r = subprocess.run([sys.executable, '-W', 'ignore', 'tools/d/field_check.py', '/home/user/data', str(f), d, '7.5'], cwd=REPO, env=env, capture_output=True, text=True); print(r.stdout[-6000:], r.stderr[-800:], flush=True)
    K = json.load(open(f.with_name(f.stem+'_known.json'))); R = json.load(open(f))
    for h in R['peaks']['fwd']:
        if not h['good'] or h['z'] < 8 or h.get('vet', {}).get('shape', 0) < .8: continue
        q = next((q for q in K['fwd'] if abs(q['x']-h['x'])+abs(q['y']-h['y']) < .02), None)
        if q is None or any(o['cls'] in ('MATCH', 'NEAR') or o['cls'] == 'REPORTED' and o['anomaly_known'] and o['off_px'] < 2 for o in q['objects']): continue
        no = globals().get('cnt', {}).get(m, 0)
        if no >= NORB: continue
        globals().setdefault('cnt', {})[m] = no+1
        out = f"/home/user/data/fu/{n}_{m}_{h['x']:.0f}_{h['y']:.0f}"; print('ORBIT', out, flush=True)
        subprocess.run(['timeout', '700', sys.executable, '-m', 'search.followup', d, m, str(h['x']), str(h['y']), out, 'orbit', 'sectors'], cwd=FU, env=env, stderr=subprocess.STDOUT)
