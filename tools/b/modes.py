#!/usr/bin/env python3
"""Look for separate orbit solutions of one ZTF object.  modes.py START.json ARCDIR DAYS [N]   (uses the image lists arc.py saved)
Draws N orbits from the starting errors, keeps the best, improves each on its own, and lists the different solutions with their S/N in all windows."""
import sys, os, json, pickle, glob, numpy as np, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import arc, math
o = json.load(open(sys.argv[1])); D = sys.argv[2]; days = float(sys.argv[3]); N = int(sys.argv[4]) if len(sys.argv) > 4 else 300000; P = arc.Path(o); rng = np.random.default_rng(7); T = time.time(); GM = arc.GM
rows = [r for f in glob.glob(D + '/list_*.pkl') for r in pickle.load(open(f, 'rb'))]; rows = sorted({r['image']: r for r in rows if abs(r['mjd'] - P.t0) <= days}.values(), key=lambda r: r['mjd'])
def draw(n):
    d = np.exp(rng.uniform(math.log(o.get('dmin', 1.5)), math.log(o.get('dmax', 20)), n)); s = np.c_[rng.normal(0, o['epos'], (n, 2)) + o.get('p0', [0, 0]), rng.normal(0, 1, (n, 2)) * o['evel'] + [o['mura'], o['mudec']], np.log(d), np.zeros(n)]
    X = np.linalg.norm(P.state(s)[0], axis=1); s[:, 5] = rng.uniform(-1, 1, n) * np.sqrt(2 * GM / X) / d; X, V, _ = P.state(s); return s[(V * V).sum(1) < 1.96 * GM / np.linalg.norm(X, axis=1)]
s = draw(N); c = f'{D}/maps_{days:.0f}.pkl'
if os.path.exists(c): I = pickle.load(open(c, 'rb'))
else: I = arc.Images(rows, P, s[:400], extra=40); pickle.dump(I, open(c, 'wb'))
print(f'{time.time()-T:.0f}s {len(s)} orbits, {len(I.t)} images, maps {I.H} arcsec, spread {I.spread:.0f}', flush=True)
z = np.concatenate([I.z(P, s[i:i + 2000])[0] for i in range(0, len(s), 2000)]); k = np.argsort(-z)[:1500]; x, zx = s[k], z[k]; print(f'{time.time()-T:.0f}s best of the draw {zx[:5].round(1)}', flush=True)
def ok(p): X, V, d = P.state(p); r = np.linalg.norm(X, axis=1); return ((V * V).sum(1) < 1.98 * GM / r) & (r > 1.2)
w = np.array([1.5, 1.5, .5, .5, .05, 1e-4])
for i in range(500):
    q = 10 ** rng.uniform(-2.2, 0, (len(x), 1)); n = x + rng.normal(size=x.shape) * w * q * (rng.random(x.shape) < .6); nz = np.where(ok(n), I.z(P, n)[0], -9); u = nz > zx; x[u], zx[u] = n[u], nz[u]
    if i in (120, 250): j = np.argsort(-zx)[:len(x) // 2]; x, zx = x[j], zx[j]
    if i % 100 == 0: print(f'{time.time()-T:.0f}s step {i} best {zx.max():.1f} median {np.median(zx):.1f}', flush=True)
E, F = I.xy(P, x); done = []; res = []
for j in np.argsort(-zx):
    if any(np.median(np.hypot(E[j] - E[m], F[j] - F[m])) < 1.5 and np.percentile(np.hypot(E[j] - E[m], F[j] - F[m]), 90) < 3 for m in done): continue
    done.append(j); a, b = [v[0] for v in I.sums(P, x[[j]])]; dt = abs(I.t - P.t0); X, V, d = P.state(x[[j]])
    try: e = arc.A.state_to_elements(X[0], V[0], P.t0 - d[0] / arc.C)
    except ValueError: e = {}
    seg = {f'{lo}-{hi}': round(float(a[m].sum() / math.sqrt(max(b[m].sum(), 1e-9))), 1) for lo, hi in ((0, 5), (5, 13), (13, 25), (25, 45), (45, 75)) if (m := (dt >= lo) & (dt < hi)).any()}
    res.append(dict(z=round(float(zx[j]), 2), r=round(float(np.linalg.norm(X)), 3), delta=round(float(d[0]), 3), **{k: round(float(v), 3) for k, v in e.items() if k != 'epoch'}, windows=seg, p=x[j].tolist()))
    if len(res) >= 12: break
for r in res: print({k: v for k, v in r.items() if k != 'p'})
json.dump(res, open(f'{D}/modes_{days:.0f}.json', 'w'))
