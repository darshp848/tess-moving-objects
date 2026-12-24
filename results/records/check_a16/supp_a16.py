"""Outside reviewer: A16 elements (a 22.2096, e 0.33095, i 30.1295, node 7.9099, peri 16.70, q 14.859) against the repo's list of
recently reported orbits (supp.json: SkyDex, GCT, Giorgi, others). supp_a24.py SUPP.json"""
import json, sys, collections
L = json.load(open(sys.argv[1])); print('orbits', len(L), collections.Counter(o['src'] for o in L).most_common(12))
f = lambda v: float(v) if v is not None else float('nan'); dn = lambda a, b: abs((a - b + 180) % 360 - 180)
A = [o for o in L if abs(f(o['i']) - 45.96) < 2 and dn(f(o['node']), 339.40) < 8]
B = [o for o in L if 15 < f(o["a"]) < 26 and 0.2 < f(o['e']) < 0.46 and 41 < f(o["i"]) < 51]
C = [o for o in L if abs(f(o['a']) * (1 - f(o['e'])) - 13.44) < 1.5 and abs(f(o['i']) - 45.96) < 5]
for nm, X in (('same plane: i within 2 deg, node within 8 deg', A), ('a 17-28, e 0.20-0.46, i 25-35', B), ('q within 1.5 au of 13.44 and i within 5 deg', C)):
    print(nm + ':', len(X))
    for o in X[:25]: print('    ', {k: o[k] for k in o if k in ('name', 'a', 'e', 'i', 'node', 'peri', 'src', 'M', 'epoch')})
T = [o for o in L if abs(f(o['i']) - 45.96) < 0.5 and dn(f(o['node']), 339.40) < 2]; print('i within 0.5 and node within 2 deg:', [(o['name'], round(f(o['a']), 2), round(f(o['e']), 3), round(f(o['i']), 2), round(f(o['node']), 2), o['src']) for o in T])
