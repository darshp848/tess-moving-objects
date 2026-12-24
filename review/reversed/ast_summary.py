"""Summary of asteroids.py output: counts per field and matches with peaks that the survey did not mark as known.
  python review/reversed/ast_summary.py   (writes asteroid_counts.csv and asteroid_matches.csv)"""
import json, glob, csv
from pathlib import Path
HERE = Path(__file__).resolve().parent; rows = []; M = []
for f in sorted(glob.glob('/home/user/work-r/reversed/ast/*.json')):
    d = json.load(open(f)); r = dict(field=d['field'])
    for k, v in d['count'].items():
        k = k.replace(' ', '_'); r[k + '_all'] = v['n']; r[k + '_V<21.5'] = v['V215']; r[k + '_V<22.5'] = v['V225']; r[k + '_classes_V<21.5'] = ' '.join(f'{a}:{b}' for a, b in v['by_class'].items() if b)
    rows.append(r); M += d['match']
w = csv.DictWriter(open(HERE / 'asteroid_counts.csv', 'w', newline=''), list(rows[0])); w.writeheader(); w.writerows(rows)
for m in M:
    for k, v in m.items():
        if isinstance(v, float): m[k] = round(v, 2)
M.sort(key=lambda m: (m['shift'], m['kind'], m['field'], m['mode'], -m['z']))
w = csv.DictWriter(open(HERE / 'asteroid_matches.csv', 'w', newline=''), list(M[0])); w.writeheader(); w.writerows(M)
for r in rows: print(r['field'], '| slow', r['slow_1-6_V<21.5'], r['slow_1-6_V<22.5'], r['slow_1-6_classes_V<21.5'], '| fast', r['fast_6-18_V<21.5'], r['fast_6-18_V<22.5'], r['fast_6-18_classes_V<21.5'], '| 18-22', r['edge_18-22_V<21.5'], r['edge_18-22_V<22.5'], r['edge_18-22_classes_V<21.5'], '| 22-32', r['22-32_V<21.5'], r['22-32_V<22.5'], r['22-32_classes_V<21.5'])
import collections
c = collections.Counter((m['shift'], m['kind'], m['dir'], m['mode'], 'good' if m['good'] else 'cut', 'known' if m['is_known'] else 'not-known', 'z>=7.5' if m['z'] >= 7.5 else 'z<7.5') for m in M)
for k, v in sorted(c.items()): print(k, v)
print('--- peaks passing the cuts, not marked known by the survey, with an object on or along the track (shift 0):')
for m in M:
    if m['shift'] == 0 and m['good'] and not m['is_known']: print(m)
