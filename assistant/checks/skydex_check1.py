"""Step 1: barycentric elements of signal 3, and which SkyDex files hold orbits (names and sizes only)."""
import collections, json, re, sys, urllib.request
import numpy as np
sys.stdout.reconfigure(encoding='utf-8', line_buffering=True); H = {'User-Agent': 'python-urllib'}
get = lambda u: urllib.request.urlopen(urllib.request.Request(u, headers=H), timeout=25).read()
X = np.array([-36.983528, -12.236419, 16.188557]); V = np.array([.000703653, -.002369445, -.001203161]); o = np.radians(23.4392911)
R = np.array([[1, 0, 0], [0, np.cos(o), np.sin(o)], [0, -np.sin(o), np.cos(o)]]); X, V = R @ X, R @ V; mu = .01720209895**2 * 1.0013418
r = np.linalg.norm(X); a = 1 / (2 / r - V @ V / mu); h = np.cross(X, V); e = np.linalg.norm(np.cross(V, h) / mu - X / r); inc = np.degrees(np.arccos(h[2] / np.linalg.norm(h)))
print(f'barycentric: a {a:.3f} e {e:.4f} i {inc:.3f} q {a * (1 - e):.2f} r {r:.2f}   heliocentric: a 45.688 e 0.1637 i 27.878 q 38.21')
rep = 'macrogrants/skydex'; info = json.loads(get(f'https://api.github.com/repos/{rep}')); br = info['default_branch']; print('last pushed', info['pushed_at'], 'branch', br)
T = json.loads(get(f'https://api.github.com/repos/{rep}/git/trees/{br}?recursive=1')); json.dump(T, open('skydex_tree.json', 'w'))
F = [x for x in T['tree'] if x['type'] == 'blob']; print(len(F), 'files; cut short', T.get('truncated')); print(collections.Counter(x['path'].rsplit('.', 1)[-1].lower() for x in F).most_common(8)); print(collections.Counter('/'.join(x['path'].split('/')[:2]) for x in F).most_common(8))
K = re.compile(r'tno|centaur|kbo|trans-?nept|distant|gct|dtn|pbt|outer|sednoid|plutino|orbit|catalog', re.I)
c = [x for x in F if K.search(x['path']) and re.search(r'\.(csv|json|md|psv|tsv|txt)$', x['path'], re.I)]; print(len(c), 'files that may hold orbits,', sum(x['size'] for x in c) // 1000, 'kB'); [print('  ', x['size'], x['path'][:150]) for x in sorted(c, key=lambda x: -x['size'])[:25]]
