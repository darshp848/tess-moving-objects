"""Tracks for the tests: peaks of the survey that are objects of others (group B of OBJECTS.md), taken from the saved files, and moved copies of the 64.
controls.py TRACKS.json WORKTREES OUTDIR  -> real.json (known objects), moved.json (4 copies of each signal, 0.5 to 3 deg away)"""
import json, glob, sys, numpy as np
W = [('B10 2025 MT437', 's0011_1_3', 220.1, 582.0), ('B12 2026 EH139', 's0007_1_3', 1910.4, 1125.2), ('B14 2026 GZ20', 's0034_1_3', 1133.3, 641.7), ('B8 GCT0130', 's0001_1_4', 950.2, 1504.3), ('B5 GCT0088', 's0030_1_3', 793.7, 1341.5), ('B6 2026 XB1', 's0003_1_3', 373.7, 1776.3), ('B1 TNO-9', 's0013_1_3', 994.7, 1995.3), ('B13 2026 ES136', 's0034_1_3', 1602.1, 1601.4)]
def walk(o):
    if isinstance(o, dict):
        if isinstance(o.get('track'), dict) and 'btjd' in o['track'] and 'x' in o: yield o
        for v in o.values(): yield from walk(v)
    elif isinstance(o, list):
        for v in o: yield from walk(v)
out = []
for nm, n, x, y in W:
    b = None
    for f in sorted(glob.glob(sys.argv[2] + '/*/results/**/*%s*.json' % n, recursive=True)):
        if f.endswith('_sh1.json'): continue
        try: d = json.load(open(f))
        except Exception: continue
        for o in walk(d):
            if abs(o['x'] - x) < 3 and abs(o['y'] - y) < 3 and len(o['track']['btjd']) == 9: b = o; break
        if b: break
    print(nm, 'track found' if b else 'NO TRACK')
    if b: out.append(dict(no=nm.split()[0], name=nm, sector=int(n[1:5]), z=b['z'], delta=b.get('delta'), V=(b.get('vet') or {}).get('V'), track=b['track']))
json.dump(out, open(sys.argv[3] + '/real.json', 'w')); rng = np.random.default_rng(64); mv = []
for o in json.load(open(sys.argv[1])):
    for k in range(4):
        s, a = rng.uniform(.5, 3), rng.uniform(0, 2 * np.pi); t = o['track']; de = np.array(t['dec']) + s * np.sin(a); ra = np.array(t['ra']) + s * np.cos(a) / np.cos(np.radians(de))
        mv.append({**o, 'no': o['no'] + '_m%d' % (k + 1), 'track': dict(btjd=t['btjd'], ra=(ra % 360).tolist(), dec=de.tolist())})
json.dump(mv, open(sys.argv[3] + '/moved.json', 'w')); print(len(mv), 'moved')
