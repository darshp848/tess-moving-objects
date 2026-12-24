"""Strong peaks of the real search that sit on one chip only (outside the crossing list): known object? in the survey's own list?"""
import json, glob, subprocess, numpy as np
from . import mosaic as M
from .run import OUT
br = [b.strip() for b in subprocess.run(['git', 'branch', '-r'], capture_output=True, text=True).stdout.split('\n') if 'origin/' in b and '->' not in b]; out = []
for f in sorted(OUT.glob('*_real.json')):
    s = int(f.name[1:5]); o = M.ROOT / f.name[:10]; meta = json.load(open(o / 'meta.json')); mb = json.load(open(M.ROOT / f's{s:04}_1_4' / 'meta.json')); g = M.v2b(meta, mb); t = np.array(json.load(open(o / 't_fast.json'))); tr = (t[0] + t[-1]) / 2
    for h in json.load(open(f))['peaks']:
        if not (h['good'] and h['z'] >= 7.5 and not h['cross']): continue
        c = 3 if h['chip'][0] > h['chip'][1] else 4; x, y = (h['x'] + M.OX, h['y']) if c == 3 else map(float, g(h['x'], h['y'])); kn = []
        for z in json.load(open(f'known/s{s:04}_c1_ccd{c}.json')):
            if len(z.get('track', [])) < 2: continue
            A = np.array(z['track']); d = np.hypot(np.interp(tr, A[:, 0], A[:, 1]) - x, np.interp(tr, A[:, 0], A[:, 2]) - y)
            if d < 8 and np.hypot(z['vx'] - h['vx'], z['vy'] - h['vy']) < 1: kn.append((z['name'], z['V'], round(float(d), 1)))
        sv = []
        for b in br:
            for p in [q for q in subprocess.run(['git', 'ls-tree', '-r', '--name-only', b], capture_output=True, text=True).stdout.split() if q.startswith('results/') and q.endswith(f's{s:04}_1_{c}.json') and 'part-' in q]:
                J = json.loads(subprocess.run(['git', 'show', f'{b}:{p}'], capture_output=True, text=True).stdout)
                for q in (J.get('peaks', {}).get('fwd', []) if isinstance(J, dict) else []):
                    if np.hypot(q['x'] - x, q['y'] - y) < 8: sv.append(round(q['z'], 1))
        r = dict(sector=s, chip=c, x=round(x, 1), y=round(y, 1), vx=h['vx'], vy=h['vy'], z=round(h['z'], 1), sn=h['chip'], known=kn, survey_z=sorted(set(sv))); out.append(r); print(r)
json.dump(out, open(OUT / 'one_chip_peaks.json', 'w'), indent=1)
