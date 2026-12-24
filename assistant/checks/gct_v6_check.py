"""OrbitSift version 6 (22 Dec 2026) against our objects: (1) its published positions near signal 3's orbit path and positions,
(2) every row of its tables with an orbit like one of ours. Known-answer test: its own first object must be found by the same code."""
import csv, io, json, re, subprocess, sys, tarfile
from datetime import datetime, timezone
import numpy as np
sys.stdout.reconfigure(encoding='utf-8')
T = tarfile.open('gct_v6/src.tgz'); M = [m for m in T.getmembers() if m.isfile()]
print(len(M), 'files; not psv:', [(m.name, m.size) for m in M if not m.name.endswith('.psv')][:14])
txt = {m.name: T.extractfile(m).read().decode('utf-8', 'replace') for m in M if re.search(r'\.(psv|csv|tex|json|txt|dat|md)$', m.name)}
pos = []
for n, t in txt.items():
    if not n.endswith('.psv'): continue
    head = None
    for l in t.splitlines():
        if l[:1] in '#!' or not l.strip(): continue
        v = [x.strip() for x in l.split('|')]
        if 'obsTime' in v: head = v; continue
        if head and len(v) >= len(head) - 1:
            d = dict(zip(head, v))
            try: pos.append((n, d.get('trkSub') or d.get('provID') or d.get('permID'), d['obsTime'], float(d['ra']), float(d['dec']), d.get('stn')))
            except (KeyError, ValueError): pass
print(len(pos), 'positions of', len({p[1] for p in pos}), 'objects, stations', sorted({p[5] for p in pos if p[5]}))
jd = lambda s: datetime.fromisoformat(s.replace('Z', '+00:00')).replace(tzinfo=timezone.utc).timestamp() / 86400 + 40587
P = np.array([(jd(p[2]), p[3], p[4]) for p in pos])


def near(name, rows, lim=0.02, days=0.6):
    out = []
    for t, a, d in rows:
        s = np.hypot((P[:, 1] - a) * np.cos(np.radians(d)), P[:, 2] - d); k = np.where((s < lim) & (abs(P[:, 0] - t) < days))[0]
        out += [(pos[i][1], pos[i][2], round(s[i] * 3600, 1)) for i in k]
    print(f'{name}: {len(rows)} places, published positions within {lim * 3600:.0f} arcsec on the same night: {len(out)}', out[:5])


own = [l.split('|') for l in open('signal3_mpc_draft.psv', encoding='utf-8') if l.startswith('|TMO')]
near('signal 3', [(jd(r[5]), float(r[6]), float(r[7])) for r in own])
near('test: first object of the list', [tuple(P[0] + [0, 0.001, 0])])
s = np.array([[np.hypot((P[:, 1] - float(r[6])) * np.cos(np.radians(float(r[7]))), P[:, 2] - float(r[7])).min()] for r in own]); print('nearest published position to signal 3 at ANY date, deg:', round(float(s.min()), 3))
# orbits: every table line or csv row with a, e and i like one of ours
C = list(csv.DictReader(io.StringIO(subprocess.run(['git', 'show', 'origin/lead:results/OBJECTS.csv'], cwd='tess-moving-objects', capture_output=True).stdout.decode('utf-8'))))
num = re.compile(r'(?<![\w.])[-+]?\d+\.\d+'); lines = [(n, l) for n, t in txt.items() if not n.endswith('.psv') for l in t.splitlines()]
print('text lines with numbers:', sum(len(num.findall(l)) >= 3 for _, l in lines))
for r in C:
    f = [num.findall(r[k] or '') for k in ('a_au', 'e', 'i_deg')]
    if not all(f): print('  ', r['no'], 'no full orbit:', r['a_au'][:30], '|', r['e'][:20], '|', r['i_deg'][:20]); continue
    a, e, i = (float(x[0]) for x in f); hit = []
    for n, l in lines:
        v = [float(q) for q in num.findall(l)[:40]]
        if any(abs(q - a) < max(.6, .015 * a) for q in v) and any(abs(q - e) < .03 for q in v) and any(abs(q - i) < .25 for q in v): hit.append((n[-28:], l.strip()[:150]))
    print('  ', r['no'], r['alias'][:22], f'a {a} e {e} i {i}: {len(hit)} like rows', hit[:3])
