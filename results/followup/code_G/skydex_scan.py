"""Session G: scan every CSV/TSV/JSON table of a SkyDex clone (read as data only) for orbits like a target orbit.
skydex_scan.py CLONE A E I NODE [PERI] : prints rows whose orbit pole is within 2 deg of the target and a within 25%, and counts what was read.
Column names tried as in tools/d/supplement.py."""
import csv, sys, os, math, json
csv.field_size_limit(10**8)
root = sys.argv[1]; A, E, I, N = map(float, sys.argv[2:6]); P = float(sys.argv[6]) if len(sys.argv) > 6 else None
SYN = dict(a=['a_au', 'a', 'semimajor_axis_au', 'a (au)'], e=['e', 'ecc', 'eccentricity'], i=['i_deg', 'i', 'inc_deg', 'inc', 'incl', 'i (deg)'], node=['node_deg', 'node', 'Omega_deg', 'om', 'long_node_deg', 'Node'], peri=['peri_deg', 'peri', 'argp_deg', 'arg_per', 'w', 'omega_deg'])
NAME = ['id', 'label', 'object', 'name', 'candidate', 'desig', 'designation', 'code', 'target', 'catalogue_name', 'mpc_designation', 'provisional']
files = rows = orb = 0; hits = []
def val(r, names):
    low = {k.lower().strip(): v for k, v in r.items() if k}
    for c in names:
        if c.lower() in low:
            try: return float(low[c.lower()])
            except (TypeError, ValueError): pass
    return None
for d, _, fs in os.walk(root):
    if '.git' in d: continue
    for f in fs:
        if not f.lower().endswith(('.csv', '.tsv')): continue
        p = os.path.join(d, f); files += 1
        try:
            with open(p, encoding='utf8', errors='replace', newline='') as h:
                for r in csv.DictReader(h, delimiter='\t' if f.endswith('.tsv') else ','):
                    rows += 1; g = {k: val(r, v) for k, v in SYN.items()}
                    if None in (g['a'], g['e'], g['i'], g['node']): continue
                    orb += 1; pole = math.hypot(g['i'] - I, ((g['node'] - N + 180) % 360 - 180) * math.sin(math.radians(I)))
                    if pole < 2 and abs(g['a'] / A - 1) < .25:
                        nm = next((r[c] for c in r if c and c.lower() in NAME and r[c]), '?'); hits.append((pole, nm, g, os.path.relpath(p, root)))
        except Exception as x: print('unreadable', p, str(x)[:60])
print('tables read: %d, rows %d, rows with an orbit %d' % (files, rows, orb)); print('target a %.2f e %.3f i %.2f node %.2f peri %s' % (A, E, I, N, P))
seen = set()
for pole, nm, g, p in sorted(hits, key=lambda h: h[0]):
    k = (nm, round(g['a'], 2), p)
    if k in seen: continue
    seen.add(k); print('  pole %.2f deg  %s  a %.2f e %.3f i %.2f node %.2f peri %s  [%s]' % (pole, str(nm)[:40], g['a'], g['e'], g['i'], g['node'], g['peri'], p[:110]))
