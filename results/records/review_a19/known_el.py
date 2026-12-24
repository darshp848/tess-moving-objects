"""Outside reviewer A19: MPCORB of today by elements (plane i ~108, node ~350; all backward orbits with q > 8), and the repo list supp.json. known_el.py MPCORB.gz [SUPP.json]"""
import sys, gzip, numpy as np, json, collections
rows = []; names = []
for l in gzip.open(sys.argv[1], 'rt', encoding='latin1'):
    if len(l) < 160 or not l[26:35].strip(): continue
    try: rows.append((float(l[26:35]), float(l[37:46]), float(l[48:57]), float(l[59:68]), float(l[70:79]), float(l[92:103]))); names.append(l[0:7].strip() + ' | ' + l[166:194].strip() + ' | obs ' + l[117:122].strip() + ' opp ' + l[123:126].strip() + ' arc ' + l[127:136].strip() + ' | last ' + l[194:202])
    except ValueError: pass
M0, peri, node, inc, ecc, a = np.array(rows).T; q = a * (1 - ecc); print('MPCORB orbits read', len(a), 'newest last-observation date', max(n[-8:] for n in names))
dn = lambda x, y: np.abs((x - y + 180) % 360 - 180)
for nm, m in (('i within 6 deg of 108.2 and node within 12 deg of 350', (np.abs(inc - 108.2) < 6) & (dn(node, 350) < 12)), ('backward (i > 90) with q > 8 au', (inc > 90) & (q > 8)), ('i 100 to 116, q > 5', (inc > 100) & (inc < 116) & (q > 5))):
    print(nm + ':', int(m.sum()))
    for i in np.where(m)[0][:40]: print('    a %.2f e %.4f q %.2f i %.2f node %.2f peri %.2f M %.2f  %s' % (a[i], ecc[i], q[i], inc[i], node[i], peri[i], M0[i], names[i]))
if len(sys.argv) > 2:
    L = json.load(open(sys.argv[2])); print('supp.json orbits', len(L), collections.Counter(o['src'] for o in L).most_common(12)); f = lambda v: float(v) if v is not None else float('nan')
    for nm, X in (('i within 6 deg of 108.2 and node within 12 deg of 350', [o for o in L if abs(f(o['i']) - 108.2) < 6 and dn(f(o['node']), 350) < 12]), ('i > 90', [o for o in L if f(o['i']) > 90])):
        print(nm + ':', len(X))
        for o in X[:40]: print('    ', {k: o[k] for k in o if k in ('name', 'a', 'e', 'i', 'node', 'peri', 'src', 'M', 'epoch', 'q')})
