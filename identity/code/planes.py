"""Orbit planes and sizes: our objects against every list of orbits, without any date. planes.py OURS.json FILE.csv...  (columns i, node or om, a, e, q). Near: planes within 1.5 deg and q within 20%; without a node: i within 0.5 deg, q within 10%."""
import sys, csv, json, numpy as np
O = json.load(open(sys.argv[1])); f = lambda v: float(v) if v not in (None, '', 'None') else np.nan
pole = lambda i, N: np.stack([np.sin(i) * np.sin(N), -np.sin(i) * np.cos(N), np.cos(i)], -1)
def num(v):
    try: return f(v)
    except ValueError: return np.nan
for g in sys.argv[2:]:
    R = list(csv.DictReader(open(g, encoding='utf8'))); V = np.array([[num(r.get('i')), num(r.get('node') or r.get('om')), num(r.get('a')), num(r.get('e')), num(r.get('q'))] for r in R]); q = np.where(np.isfinite(V[:, 4]), V[:, 4], V[:, 2] * (1 - V[:, 3])); print('==', g.split('/')[-1], len(R), 'with plane', int(np.isfinite(V[:, :2]).all(1).sum()), 'without node', int((np.isfinite(V[:, 0]) & ~np.isfinite(V[:, 1])).sum()))
    for k, o in O.items():
        e = o['el']; d = np.degrees(np.arccos(np.clip(pole(*np.radians(V[:, :2]).T) @ pole(*np.radians([e['i'], e['node']])), -1, 1))); m = (d < 1.5) & ~(abs(q / e['q'] - 1) > .2) | np.isnan(V[:, 1]) & (abs(V[:, 0] - e['i']) < .5) & ~(abs(q / e['q'] - 1) > .1)
        for j in np.flatnonzero(m): print(k, {x: round(e[x], 2) for x in ('a', 'e', 'i', 'node', 'q')}, '|', (R[j].get('name') or R[j].get('full_name')), 'plane %.2f' % d[j], [R[j].get(x) for x in ('a', 'e', 'i', 'node', 'om', 'q', 'epoch', 'file')])
