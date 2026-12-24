"""Reviewer: N1 elements (a 26.83, e 0.446, i 24.885, node 25.60, peri 75.40, q 14.87) against the repo's list of
recently reported orbits (worker D supp.json: SkyDex + GCT, Giorgi, others). supp_check.py SUPP.json"""
import json, sys, collections
L = json.load(open(sys.argv[1])); print('orbits', len(L), collections.Counter(o['src'] for o in L).most_common(12))
f = lambda v: float(v) if v is not None else float('nan')
dn = lambda a, b: abs((a - b + 180) % 360 - 180)
A = [o for o in L if abs(f(o['i']) - 24.885) < 2 and dn(f(o['node']), 25.60) < 8]
B = [o for o in L if 20 < f(o['a']) < 34 and 0.30 < f(o['e']) < 0.60 and 19 < f(o['i']) < 31]
C = [o for o in L if abs(f(o['a']) * (1 - f(o['e'])) - 14.87) < 1.5 and abs(f(o['i']) - 24.885) < 5]
for nm, X in (('same plane: i within 2 deg, node within 8 deg', A), ('a 20-34, e 0.30-0.60, i 19-31', B), ('q within 1.5 au of 14.87 and i within 5 deg', C)):
    print(nm + ':', len(X))
    for o in X[:25]: print('    ', o)
print('same-plane set: a values sorted', sorted(round(f(o['a']), 1) for o in A))
print('a 20-34 set: nearest node to 25.6:', sorted((round(dn(f(o['node']), 25.6), 1), o['name'], round(f(o['a']), 2), round(f(o['i']), 2)) for o in B)[:4])
T = [o for o in L if abs(f(o['i']) - 24.885) < 0.5 and dn(f(o['node']), 25.60) < 2]; print('i within 0.5 and node within 2 deg:', [(o['name'], round(f(o['a']), 2), round(f(o['e']), 3), round(f(o['i']), 2), round(f(o['node']), 2), o['src']) for o in T])
