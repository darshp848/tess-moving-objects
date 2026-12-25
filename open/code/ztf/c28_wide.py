"""C28: fresh ZTF images 32 to 75 days from mid-sector, 5 arcsec filter, orbits allowed by the light within 32 days. Rule in open/pred/C28.md, places in open/pred/C28_places.json (pushed before)."""
import os, json, math, numpy as np
import c28_pred as p, zsum, zl, fetch
from concurrent.futures import ThreadPoolExecutor
S = os.environ['S'] + '/ztf/'; L = [r for r in json.load(open(S + 'lists/%s_75.json' % p.SIG)) if abs(r['t'] - p.s.C.mjd0) > 32]; L = fetch.pick(L); d = S + 'cut/%sw' % p.SIG; os.makedirs(d, exist_ok=True); Q = []
for r in L: o, Z, (r0, d0, co) = p.place(r['t'], 'ztf'); Q.append((r, o, (Z[:, 0] - Z[:, 0].mean(), Z[:, 1] - Z[:, 1].mean())))
print('images', len(L), 'spread 99% arcsec', [int(np.percentile(np.hypot(*z), 99)) for _, _, z in Q][::6], flush=True)
def f(q):
    try: return fetch.cut(q[0], d, q[1]['ra'], q[1]['dec'], int(min(400, np.percentile(np.abs(q[2]), 99.8))) + 185)
    except Exception as e: return str(e)[:40]
with ThreadPoolExecutor(3) as ex: st = list(ex.map(f, Q))
print({k: st.count(k) for k in set(st)}, flush=True); A, B, X, Y, use = [], [], [], [], []
for q in Q:
    fn = f"{d}/{q[0]['name']}.npz"
    if not os.path.exists(fn): continue
    m = zsum.maps(fn, q[0], None, p.s.V - .2)
    if isinstance(m, str): print(q[0]['name'], m); continue
    A.append(m[0]); B.append(m[1]); X.append(q[2][0]); Y.append(q[2][1]); use.append(q[0])
W = np.array([np.median(b[b > 0]) for b in B]); fr = np.ones(len(W))
for _ in range(20): w = W * fr; fr = np.minimum(1, fr * np.minimum(1, .15 * w.sum() / w))
a, off = zsum.lay([x * f for x, f in zip(A, fr)]); b, _ = zsum.lay([x * f for x, f in zip(B, fr)]); AB = np.stack([a, b], -1).astype('f4'); X = np.array(X).T.astype('f4').copy(); Y = np.array(Y).T.astype('f4').copy(); t = np.array([r['t'] for r in use]) - p.s.C.mjd0
def sn(i, j, g=slice(None)): o = zsum.fast(AB, off[g], np.ascontiguousarray(X[:, g] + i * 22), np.ascontiguousarray(Y[:, g] + j * 22)); v = o[:, 0] / np.sqrt(np.maximum(o[:, 1], 1e-9)); k = int(v.argmax()); return float(v[k]), k, float(o[k, 0] / max(o[k, 1], 1e-9))
c = np.array([sn(i, j)[0] for i in range(-7, 8) for j in range(-7, 8) if (i, j) != (0, 0)]); on = sn(0, 0); k = on[1]; mid = [sn(0, 0, g)[0] for g in (t < 0, t > 0)]
flux = 10**(-.4 * ((20.8 if p.SIG == 'C28' else p.s.V - .2) - 25)); out = dict(images=len(use), nights=len({int(r['t']) for r in use}), sn=round(on[0], 2), controls=len(c), control_max=round(float(c.max()), 2), control_median=round(float(np.median(c)), 2), p=round((1 + int((c >= on[0]).sum())) / (1 + len(c)), 4), before_after=[round(v, 1) for v in mid], r_mag=round(25 - 2.5 * math.log10(on[2]), 2) if on[2] > 0 else None, expected_sn=round(float(flux * math.sqrt((W * fr).sum())), 1))
one = [zsum.fast(AB, off[[i]], np.ascontiguousarray(X[[k]][:, [i]]), np.ascontiguousarray(Y[[k]][:, [i]]))[0] for i in range(len(use))]; out['per_image'] = [[round(float(x), 2), r['f'], round(float(v[0] / math.sqrt(max(v[1], 1e-9))), 1)] for x, r, v in zip(t, use, one)]
json.dump(out, open(S + 'res/%s_wide_halves.json' % p.SIG, 'w')); print(json.dumps(out))
