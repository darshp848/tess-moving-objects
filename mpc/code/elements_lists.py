"""Rows with an orbit plane like ours in every table (csv, tsv, md) of SkyDex and OrbitSift. elements_lists.py <skydex> <gct.tgz>"""
import sys, os, re, tarfile, numpy as np, json
O = dict(A19=(108.226, 350.132, 20.09), A27=(22.679, 62.208, 35.18), A32=(24.655, 268.99, 19.76)); OK = ('i', 'inc', 'incl', 'i_deg', 'inc_deg', 'incl_deg', 'inclination', 'inclination_deg'); ON = ('node', 'om', 'node_deg', 'omega_node', 'ω', 'lan', 'om_deg', 'raan', 'longnode', 'node_', 'big_omega', 'omega_deg', 'capom', 'ascnode', 'asc_node', 'bigomega', 'long_node', 'om_big')
h_ = lambda i, n: np.array([np.sin(i) * np.sin(n), -np.sin(i) * np.cos(n), np.cos(i)])
def num(s):
    m = re.match(r'[^\d\-+.]*([-+]?\d*\.?\d+)', s); return float(m[1]) if m else None
rows = 0; tables = 0; best = {k: [] for k in O}
def scan(t, name):
    global rows, tables
    d = '|' if name.endswith(('md', 'psv')) else '\t' if name.endswith('tsv') else ','; h = None
    for l in t.split('\n'):
        if l.count(d) < 3: h = None if name.endswith('md') else h; continue
        v = [x.strip().strip('"*`').strip() for x in l.split(d)]; lo = [re.sub(r'\s*\(.*?\)|\s*\[.*?\]|°', '', x.lower()).strip() for x in v]; a = next((k for k, x in enumerate(lo) if x in OK), None); b = next((k for k, x in enumerate(lo) if x in ON or x.startswith('node')), None)
        if a is not None and b is not None: h = (a, b); tables += 1; continue
        if h is None or len(v) <= max(h): continue
        i, n = num(v[h[0]]), num(v[h[1]])
        if i is None or n is None: continue
        rows += 1
        for k, (I, N, q) in O.items():
            s = np.degrees(np.arccos(np.clip(h_(*np.radians((I, N))) @ h_(*np.radians((i, n))), -1, 1)))
            if s < 3: best[k].append((round(float(s), 2), name[-70:], ' '.join(v)[:150]))
for r, _, fs in os.walk(sys.argv[1]):
    if '/.git' in r: continue
    for f in fs:
        p = os.path.join(r, f)
        if f.endswith(('.csv', '.tsv', '.md', '.psv')) and os.path.getsize(p) < 3e7: scan(open(p, errors='replace').read(), p)
for z in [tarfile.open(sys.argv[2])]:
    for m in z.getmembers():
        if m.isfile() and m.name.endswith(('.csv', '.txt', '.json')): scan(z.extractfile(m).read().decode('utf-8', 'replace'), m.name)
print('tables', tables, 'rows', rows)
for k in best: best[k].sort(); print(k, len(best[k])); [print('  ', x) for x in best[k][:6]]
json.dump(dict(tables=tables, rows=rows, best={k: v[:12] for k, v in best.items()}), open('elements_lists.json', 'w'), indent=1)
