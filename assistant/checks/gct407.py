"""SkyDex's catalogue of 407 archive TNOs against our objects, by orbit (plane, a, e) with wide limits. Also when the file was added."""
import csv, io, json, math, sys, urllib.request
import numpy as np
sys.stdout.reconfigure(encoding='utf-8'); H = {'User-Agent': 'python-urllib'}; R = 'macrogrants/skydex'; get = lambda u: urllib.request.urlopen(urllib.request.Request(u, headers=H), timeout=20).read().decode('utf-8', 'replace')
F = 'findings/code/gct-archive-407-tnos/catalog.csv'; t = get(f'https://raw.githubusercontent.com/{R}/main/{F}'); T = json.load(open('skydex_tree_new.json'))['tree']; old = {x['path'] for x in json.load(open('skydex_tree.json'))['tree']}
print('was the file there at the last check:', F in old); [print('  ', x['size'], x['path'], '' if x['path'] in old else '(new)') for x in T if 'gct-archive-407' in x['path']][:12]
for c in json.loads(get(f'https://api.github.com/repos/{R}/commits?path={F}&per_page=4')): print('  commit', c['commit']['committer']['date'], c['commit']['message'].split('\n')[0][:110])
D = list(csv.DictReader(io.StringIO(t))); print(len(D), 'rows; columns:', list(D[0])); print('first row:', list(D[0].values()))
low = {k.lower(): k for k in D[0]}; pick = lambda *n: next(low[q] for q in n if q in low); A, E, I, N = pick('a', 'a_au'), pick('e', 'ecc'), pick('i', 'inc', 'i_deg'), pick('node', 'om', 'node_deg', 'omega', 'lan')
fl = lambda x: float(x) if x not in ('', None) else math.nan; a, e, i, n = (np.array([fl(r[c]) for r in D]) for c in (A, E, I, N)); W = next((low[q] for q in ('peri', 'argp', 'w', 'argperi', 'arg_peri', 'peri_deg') if q in low), None)
pole = lambda i, o: np.array([np.sin(i) * np.sin(o), -np.sin(i) * np.cos(o), np.cos(i)])
for name, (a0, e0, i0, n0, w0) in {'signal 3': (45.67, .162, 27.876, 98.56, 159.5), 'signal 4': (39.19, .1034, 16.80, 335.62, 122.95), 'Sector 17': (33.3, .367, 38.77, 218.52, 104.6)}.items():
    d = np.degrees(np.arccos(np.clip(pole(math.radians(i0), math.radians(n0)) @ pole(np.radians(i), np.radians(n)), -1, 1))); print(f'{name}: a {a0} e {e0} i {i0} node {n0} peri {w0}. Nearest planes:')
    for k in np.argsort(np.where(np.isnan(d), 999, d))[:4]: print(f'    {list(D[k].values())[0]}  {d[k]:.2f} deg  a {a[k]} e {e[k]} i {i[k]} node {n[k]}', 'peri ' + D[k][W] if W else '')
