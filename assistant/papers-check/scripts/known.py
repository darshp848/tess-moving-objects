import subprocess, json, sys, numpy as np
from pathlib import Path
from scipy.optimize import minimize
R = sys.argv[1]
G = lambda *a: subprocess.run(['git', *a], capture_output=True, text=True, cwd=R, encoding='utf8').stdout
parts = {'part-' + x for x in ('a', 'b', 'c', 'd', 'e', 'h', 'j', 'm', 'n')}
want = []; seenf = set()
for b in ['origin/lead'] + G('for-each-ref', '--format=%(refname:short)', 'refs/remotes/origin/survey-*').split():
    for f in G('ls-tree', '-r', '--name-only', b, 'results').split('\n'):
        p = Path(f)
        if p.parent.name in parts and p.name[:2] == 's0' and p.suffix == '.json' and 'known' not in p.name and f not in seenf:
            seenf.add(f); want.append((b, f))
pr = subprocess.Popen(['git', 'cat-file', '--batch'], stdin=subprocess.PIPE, stdout=subprocess.PIPE, cwd=R)
out, _ = pr.communicate(('\n'.join(f'{b}:{f}' for b, f in want) + '\n').encode())
i = 0; seen = set(); rows = []; nf = {}
for b, f in want:
    j = out.index(b'\n', i); n = int(out[i:j].split()[-1]); r = json.loads(out[j + 1:j + 1 + n]); i = j + 2 + n
    if 'count' not in r: continue
    k = (r['sector'], r['cam'], r['ccd'], r['mode'])
    if k in seen: continue
    seen.add(k); nf[r['mode']] = nf.get(r['mode'], 0) + 1
    for o in r['known_in_range']:
        if o['on_chip'][1] - o['on_chip'][0] < 20 or o['r'] < 4.5: continue
        rows.append((r['mode'], o['V'], o['z'] or 0, o['rate'], o['r'], o['name']))
json.dump(rows, open(sys.argv[2], 'w')); print(nf, len(rows))


def fit(v, h):
    def L(p):
        c = 1 / (1 + np.exp(-p[2])); q = np.clip(c / (1 + np.exp((v - p[0]) / np.exp(p[1]))), 1e-9, 1 - 1e-9)
        return -(h * np.log(q) + (1 - h) * np.log(1 - q)).sum()
    b = min((minimize(L, [a, -1.2, 2.5], method='Nelder-Mead', options=dict(maxiter=4000)) for a in (21.5, 22, 22.5)), key=lambda r: r.fun)
    c = 1 / (1 + np.exp(-b.x[2]))
    return b.x[0] + np.exp(b.x[1]) * np.log(max(2 * c - 1, 1e-9)), np.exp(b.x[1]), c


rng = np.random.default_rng(1)


def rep(n, s):
    for t in (6.5, 7.5, 7.95):
        v = np.array([x[1] for x in s]); h = np.array([x[2] >= t for x in s], float); f = fit(v, h); B = []
        for _ in range(40):
            q = rng.integers(0, len(v), len(v)); B.append(fit(v[q], h[q])[0])
        print(n, 'z>=', t, 'n', len(v), 'found', int(h.sum()), 'V50(of all) %.2f +- %.2f width %.2f ceiling %.2f' % (f[0], np.nanstd(B), f[1], f[2]))


for m in ('fast', 'slow'): rep(m, [x for x in rows if x[0] == m])
rep('slow, r 22-150', [x for x in rows if x[0] == 'slow' and x[4] >= 22])
rep('slow <2.7 px/d', [x for x in rows if x[0] == 'slow' and x[3] < 2.7])
rep('slow >=2.7 px/d', [x for x in rows if x[0] == 'slow' and x[3] >= 2.7])
