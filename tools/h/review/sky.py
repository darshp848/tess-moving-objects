import csv, sys, math, pathlib
SYN = dict(a=['a_au', 'a', 'a_AU', 'semimajor_au'], e=['e', 'ecc'], i=['i_deg', 'i', 'inc_deg', 'incl', 'inc', 'inclination', 'inclination_deg'], node=['node_deg', 'node', 'om', 'Omega_deg', 'Omega', 'lan_deg', 'pos_ascending_node', 'long_node', 'lan'])
NAME = ['id', 'label', 'object', 'name', 'candidate', 'desig', 'designation', 'code', 'target', 'catalogue_name', 'mpc_designation']
def pole(i, n): i, n = math.radians(i), math.radians(n); return (math.sin(i)*math.sin(n), -math.sin(i)*math.cos(n), math.cos(i))
T = {'pair2': pole(24.44, 327.95), 'pair1': pole(24.66, 268.92)}; nf = nr = 0; seen = set()
for f in sorted(pathlib.Path(sys.argv[1]).glob('findings/**/*.csv')):
    if f.stat().st_size > 2e7: print('skipped (size)', f); continue
    try: R = csv.DictReader(open(f, encoding='utf8', errors='replace')); h = R.fieldnames or []
    except Exception: continue
    if not all(any(c in h for c in SYN[k]) for k in ('i', 'node')): continue
    nf += 1
    for r in R:
        g = {}
        for k, names in SYN.items():
            for c in names:
                try: g[k] = float(r[c]); break
                except (KeyError, TypeError, ValueError): pass
        if 'i' not in g or 'node' not in g: continue
        nr += 1; p = pole(g['i'], g['node'])
        for lab, q in T.items():
            s = math.degrees(math.acos(max(-1, min(1, sum(x*y for x, y in zip(p, q))))))
            if s < 1.0 and g.get('a', 99) > 10:
                key = (lab, round(g['i'], 2), round(g['node'], 2), round(g.get('a', 0), 1))
                if key in seen: continue
                seen.add(key); print(lab, f'pole sep {s:.2f} deg', next((r[c] for c in NAME if r.get(c)), '?'), {k: round(v, 3) for k, v in g.items()}, str(f).split('findings/')[1][:90])
print(nf, 'csv files with i and node,', nr, 'rows')
