"""Orbits of our own signals (group A, and those of group C that have one) from the branches that made them -> survey-p/desk/our_orbits.json
Barycentric ICRF state, au and au/day, JD TDB. Continues identity2/code/ours.py (branch identity-2).   our_orbits.py   (run in the repository)"""
import json, subprocess, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
g = lambda b, f: json.loads(subprocess.check_output(['git', 'show', f'origin/{b}:{f}'], cwd=ROOT)); R = 'results/followup/'; o = {}
def pull(j, d=0):
    """First six-number state with an epoch next to it (or one level up); the last one wins in a list of fits."""
    if isinstance(j, list): return next((x for x in (pull(k, d + 1) for k in reversed(j)) if x), None) if d < 5 else None
    if not isinstance(j, dict) or d > 5: return None
    s = next((j[k] for k in j if isinstance(j[k], list) and len(j[k]) == 6 and all(isinstance(v, (int, float)) for v in j[k]) and ('state' in k or 'bary' in k)), None)
    e = next((float(j[k]) for k in ('epoch_jd_tdb', 'epoch', 'jd', 'epoch_mjd_tdb', 't0') if isinstance(j.get(k), (int, float))), None)
    if s and e: return s, e + 2400000.5 if e < 1e5 else e
    for k in ('orbit_G', 'all', 'orbit', 'fit', 'joint', *j):
        if k in j and (r := pull(j[k], d + 1)): return r
def add(n, b, f, key=None):
    try: r = pull(g(b, f) if key is None else g(b, f)[key])
    except (subprocess.CalledProcessError, KeyError): r = None
    if r is None: print('no state found', n, b, f); return
    o[n] = dict(state=r[0], epoch=r[1], src=f'{b}:{f}' + (f' {key}' if key else ''))
for k, v in g('identity-2', 'identity2/data/ground_orbits.json').items(): o[k] = v
add('A1', 'refloor', 'refloor/ground_orbits2.json', 'A1'); add('A21', 'refloor', 'refloor/ground_orbits2.json', 'A21'); add('A13', 'identity-2', 'identity2/results/A13_orbit_final.json'); add('A14', 'archive-hunt', 'results/archive/a14_orbit.json')
for n, k in (('A15', 'N4'), ('A16', 'N3'), ('A17', 'N2'), ('A18', 'N8'), ('A19', 'N9')): add(n, 'linker', 'results/part-linker/orbits.json', k)
add('A24', 'survey-m', R + 'm_pairA_orbit.json'); add('A26', 'fable-followup-2', R + 's0028_1_3_1480_1957_fit_G.json'); add('A27', 'survey-c', R + 's0003_1_1_2023_1984_orbit.json'); add('A28', 'survey-c', R + 's0021_1334_1213_orbit.json'); add('A29', 'survey-d', R + 's32_1_2_815_1533_orbit.json'); add('A23', 'survey-b', R + 'orbits-b/s0002_1_1_slow_583_792.sectors.json'); add('A20', 'survey-b', R + 'orbits-b/s0029_1_1_fast_875_-1.sectors.json')
add('A22=B32', 'survey-b', R + 'orbits-b/s0003_1_2_fast_1001_1442.json')
for n, b, f in (('C5', 'survey-c', 's0036_792_792_orbit.json'), ('C56', 'survey-c', 's0003_1_1_1311_1566_orbit.json'), ('C47', 'survey-c', 's0048_630_1665_orbit.json'), ('C2', 'survey-b', 'orbits-b/s0028_1_3_fast_194_1344.sectors.json')): add(n, b, R + f)
j = g('survey-d', R + 's32_1_2_815_1533_orbit.json'); o['A29'] = dict(state=j['best_bary'], epoch=j['best_jd'], src='survey-d:' + R + 's32_1_2_815_1533_orbit.json best_bary')
json.dump(o, open(Path(__file__).with_name('our_orbits.json'), 'w'), indent=1); print(len(o), sorted(o, key=lambda k: (k[0], int(''.join(c for c in k.split('=')[0][1:])))))
