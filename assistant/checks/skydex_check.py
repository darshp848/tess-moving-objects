"""Signal 3 against the public SkyDex repository as it is now: every small table or text there that gives a semi-major axis
near 45.7 au with an inclination near 27.9 deg. Elements are worked out for the Sun and for the barycentre, since lists differ."""
import json, re, sys, urllib.request
from concurrent.futures import ThreadPoolExecutor
import numpy as np
sys.stdout.reconfigure(encoding='utf-8'); H = {'User-Agent': 'python-urllib'}
get = lambda u, n=None: urllib.request.urlopen(urllib.request.Request(u, headers=H), timeout=40).read(n)

# elements from the published barycentric ICRF state
X = np.array([-36.983528, -12.236419, 16.188557]); V = np.array([.000703653, -.002369445, -.001203161]); o = np.radians(23.4392911)
R = np.array([[1, 0, 0], [0, np.cos(o), np.sin(o)], [0, -np.sin(o), np.cos(o)]]); X, V = R @ X, R @ V; mu = .01720209895**2 * 1.0013418
r = np.linalg.norm(X); a = 1 / (2 / r - V @ V / mu); h = np.cross(X, V); e = np.linalg.norm(np.cross(V, h) / mu - X / r); inc = np.degrees(np.arccos(h[2] / np.linalg.norm(h)))
print(f'barycentric: a {a:.3f} e {e:.4f} i {inc:.3f} q {a * (1 - e):.2f} r {r:.2f}   heliocentric (cloud run): a 45.688 e 0.1637 i 27.878 q 38.21')

rep = 'macrogrants/skydex'; info = json.loads(get(f'https://api.github.com/repos/{rep}')); br = info['default_branch']; print('repository last pushed', info['pushed_at'])
T = json.loads(get(f'https://api.github.com/repos/{rep}/git/trees/{br}?recursive=1')); F = [x for x in T['tree'] if x['type'] == 'blob' and re.search(r'\.(csv|json|md|txt|psv|ya?ml|tsv)$', x['path'], re.I) and x.get('size', 0) < 1_500_000]
print(len(T['tree']), 'files,', len(F), 'texts and tables; cut short:', T.get('truncated')); num = re.compile(r'(?<![\d.])(\d{1,3}\.\d+|\d{2,3})(?![\d.])')


def look(x):
    try: t = get(f'https://raw.githubusercontent.com/{rep}/{br}/' + urllib.request.quote(x['path'])).decode('utf-8', 'replace')
    except Exception as ex: return x['path'], [f'FAILED {type(ex).__name__}'], 0
    out = []; L = t.split('\n')
    for l in L:
        if len(l) > 6000: continue
        n = [float(q) for q in num.findall(l)]
        if any(44.7 <= q <= 46.7 for q in n) and any(27.4 <= q <= 28.4 for q in n) and any(.10 <= q <= .23 for q in n): out.append(l.strip()[:330])
    return x['path'], out, len(L)


with ThreadPoolExecutor(12) as ex: Z = list(ex.map(look, F))
bad = [p for p, m, _ in Z if m and m[0].startswith('FAILED')]; print('not read:', len(bad), bad[:5]); print('lines read:', sum(n for *_, n in Z))
g = [x for x in Z if 'gct' in x[0].lower()]; print('GCT files:', [(p, n) for p, _, n in g][:6])
for p, m, _ in Z:
    if m and p not in bad: print('\n', p, len(m)); [print('    ', q) for q in m[:4]]
