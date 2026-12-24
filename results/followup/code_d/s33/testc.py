"""Rule 2: prediction test on ZTF images that were not used in the orbit.  testc.py ORBIT NAME d0 d1 [--blind]
S/N on the allowed orbits, moved by at most 1.5", against 300 shifted places. The shifts are kept clear of the line on which the orbits lie."""
import run, sys, json, pickle, numpy as np
from zs import D0, f
import steps
a = [x for x in sys.argv[1:] if x[:2] != '--']; blind = '--blind' in sys.argv; d0, d1 = float(a[2]), float(a[3]); RM = 22.15; HALF = int(a[4]) if len(a) > 4 else 100
h, S = pickle.load(open(D0 / a[0], 'rb')); fn = D0 / f'list_{a[1]}.json'
if not fn.exists(): L = [r for r in json.load(open(D0 / 'list_season.json')) if d0 <= r['day'] <= d1]; json.dump(L, open(fn, 'w'))
L = json.load(open(fn)); C = f.Cloud(S, 1500, d0 - 30, d1 + 30); f.ztf_cutouts(C, L, D0 / f'cut_{a[1]}.npz', half=HALF, minlim=19.4); s = steps.Set_([a[1]]); rng = np.random.default_rng(5)
if '--stars' in sys.argv: import stars; p = .08; print('pixels masked near stars', round(float(stars.mask(s, stars.gaia(s.ra.min() - p, s.ra.max() + p, s.de.min() - p, s.de.max() + p))), 3), flush=True)
if '--clip' in sys.argv:
    raw = s.psi / np.sqrt(np.maximum(s.phi, 1e-12)); sc = np.array([1.48 * np.median(np.abs(r[p > 0])) if (p > 0).any() else 1 for r, p in zip(raw, s.phi)]); q = np.abs(raw) > 4.5 * sc[:, None, None]; s.psi, s.phi = np.where(q, 0, s.psi), np.where(q, 0, s.phi); ni = np.round(s.t).astype(int); w0 = np.array([np.median(p[p > 0]) if (p > 0).any() else 0 for p in s.phi]); tot = w0.sum(); fac = np.array([min(1, .2 * tot / max(w0[ni == n].sum(), 1e-9)) for n in ni])[:, None, None]; s.psi, s.phi = s.psi * fac, s.phi * fac; print('masked over 4.5 sigma', round(float(q.mean()), 4), 'nights', len(set(ni)), flush=True)
ch = np.unique(S['chain'], axis=0); ch = ch[rng.permutation(len(ch))]; Ei, Ni = s.tracks(S, ch[:400]); ch = ch[400:14400]; E, N = s.tracks(S, ch); c = np.c_[E.T, N.T]; k = np.unique(np.rint(c / 1.), axis=0, return_index=True)[1]; E, N = E[:, k], N[:, k]
R = np.percentile(np.abs(np.r_[E, N]), 99.5); o3 = [(x * .75, y * .75) for x in range(-2, 3) for y in range(-2, 3) if x * x + y * y <= 4]
m = np.median(E, 1), np.median(N, 1); ax = np.linalg.svd(np.c_[(E - m[0][:, None]).ravel(), (N - m[1][:, None]).ravel()][::7], full_matrices=False)[2][0]; w = np.percentile(np.abs((E - m[0][:, None]) * -ax[1] + (N - m[1][:, None]) * ax[0]), 99.5); lim = s.H - R - 4
print('images', len(s.k), 'of', len(L), 'depth5', round(float(25 - 2.5 * np.log10(5 / np.sqrt(s.w.sum()))), 2), 'orbits', E.shape[1], 'spread "', round(float(R), 1), 'half width across', round(float(w), 1), 'shifts to', round(float(lim), 1), flush=True); assert lim > 25
def best(o, E=E, N=N): return max((float((z := s.sn(E, N, (o[0] + p, o[1] + q))).max()), int(z.argmax()), (p, q)) for p, q in o3)
sh = []
while len(sh) < 300:
    o = rng.uniform(-lim, lim, 2)
    if abs(-o[0] * ax[1] + o[1] * ax[0]) > w + 6 or (R < 15 and np.hypot(*o) > 12 + R): sh.append(o)
ct = np.array([best(o)[0] for o in sh]); pv = lambda v: float((1 + (ct >= v).sum()) / (1 + len(ct))); print('shifted places: median', np.median(ct).round(2), '99%', np.percentile(ct, 99).round(2), 'highest', ct.max().round(2), flush=True)
g = np.arange(-s.H, s.H + 1); yy, xx = np.meshgrid(g, g, indexing='ij')
for mag in (() if '--noinj' in sys.argv else (21.9, RM, 22.4)):
    r = []; keep = s.psi
    for q in range(40):
        o = sh[rng.integers(len(sh))]; j = rng.integers(Ei.shape[1]); s.psi = keep.copy()
        for i in range(len(s.k)): s.psi[i] += 10**(.4 * (25 - mag)) * s.phi[i] * np.exp(-((xx - Ei[i, j] - o[0])**2 + (yy - Ni[i, j] - o[1])**2) / 2.9)
        r.append(best(o)[0])
    s.psi = keep; print('injected r', mag, 'median S/N', np.median(r).round(1), 'found', np.mean([pv(v) < .01 for v in r]).round(2), flush=True)
if not blind:
    v, j, off = best((0, 0)); p, q = [x[:, 0] for x in s.sums(E[:, [j]], N[:, [j]], off)]; fl = np.array([x.split('_')[3] for x in s.k]); z = dict(zg=.5, zr=0., zi=-.2)
    out = dict(images=len(s.k), sn=round(v, 2), p=round(pv(v), 4), shifted_median=round(float(np.median(ct)), 2), shifted_max=round(float(ct.max()), 2), offset=off, r=round(float(25 - 2.5 * np.log10(max(p.sum() / q.sum(), 1e-6))), 2), positive=round(float((p[q > 0] > 0).mean()), 2), largest_weight=round(float(q.max() / q.sum()), 3), best_single=round(float((p / np.sqrt(np.maximum(q, 1e-9))).max()), 1), bands={x: [int((fl == x).sum()), round(float(25 + z[x] - 2.5 * np.log10(max(p[fl == x].sum() / q[fl == x].sum(), 1e-6))), 2), round(float(p[fl == x].sum() / np.sqrt(q[fl == x].sum())), 1)] for x in sorted(set(fl))}); print('TARGET', json.dumps(out)); (D0 / f"testc_{a[1]}{''.join('_' + x[2:] for x in sys.argv if x in ('--stars', '--clip'))}.json").write_text(json.dumps(out, indent=1))
