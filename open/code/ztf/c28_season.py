"""C28 in other ZTF seasons. python c28_season.py list|test P|N . Rule in open/pred/C28.md."""
import os, sys, json, math, copy, numpy as np, cloud, zl, zsum, fetch
from search import orbit; from concurrent.futures import ThreadPoolExecutor
S = os.environ['S'] + '/ztf/'; W = dict(P=(58794, 59015), N=(59525, 59745)); what, se = sys.argv[1:3]; lo, hi = W[se]; zsum.STARS = False; zsum.WIDE = 5.
C = cloud.Cloud('C28', n=3000); z = np.load(S + 'c28_orbits.npz'); C.p = z['p']; C.S = orbit.pack(C.fr, C.p, np.zeros(len(C.p))); C.S['Rsun'] = 17.9; C.el = C.S['el']; C.span = 0; C.reach(490); C.no = 'C28fit'
f = f'{S}lists/C28_{se}.json'
if what == 'list':
    L = zl.list_(C, (hi - lo) / 2, t0=(hi + lo) / 2, step=20.); json.dump(L, open(f, 'w')); print(len(L)); raise SystemExit
L = fetch.pick(json.load(open(f))); d = f'{S}cut/C28{se}'; os.makedirs(d, exist_ok=True); Q = []
for r in L: ra, de, x, y = zl.mid(C, r['t']); Q.append((r, ra, de, x, y))
print('images', len(L), 'spread 99% arcsec', [int(np.percentile(np.hypot(q[3], q[4]), 99)) for q in Q][::12], flush=True)
def g(q):
    try: return fetch.cut(q[0], d, q[1], q[2], int(min(400, np.percentile(np.abs(np.r_[q[3], q[4]]), 99.8))) + 185)
    except Exception as e: return str(e)[:40]
with ThreadPoolExecutor(3) as ex: st = list(ex.map(g, Q))
print({k: st.count(k) for k in set(st)}, flush=True); A, B, X, Y, use = [], [], [], [], []
for q in Q:
    fn = f"{d}/{q[0]['name']}.npz"
    if os.path.exists(fn):
        m = zsum.maps(fn, q[0], None, 20.5)
        if isinstance(m, str): print(q[0]['name'], m); continue
        A.append(m[0]); B.append(m[1]); X.append(q[3]); Y.append(q[4]); use.append(q[0])
w0 = np.array([np.median(b[b > 0]) for b in B]); fr = np.ones(len(w0))
for _ in range(20): w = w0 * fr; fr = np.minimum(1, fr * np.minimum(1, .15 * w.sum() / w))
a, off = zsum.lay([x * k for x, k in zip(A, fr)]); b, _ = zsum.lay([x * k for x, k in zip(B, fr)]); AB = np.stack([a, b], -1).astype('f4'); X = np.array(X).T.astype('f4').copy(); Y = np.array(Y).T.astype('f4').copy(); t = np.array([r['t'] for r in use])
def sn(i, j, g=slice(None)): o = np.nan_to_num(zsum.fast(AB, off[g], np.ascontiguousarray(X[:, g] + i * 22), np.ascontiguousarray(Y[:, g] + j * 22))); v = o[:, 0] / np.sqrt(np.maximum(o[:, 1], 1e-9)); k = int(v.argmax()); return float(v[k]), k, float(o[k, 0] / max(o[k, 1], 1e-9))
c = np.array([sn(i, j)[0] for i in range(-7, 8) for j in range(-7, 8) if (i, j) != (0, 0)]); on = sn(0, 0); k = on[1]; med = np.median(t)
out = dict(season=se, images=len(use), nights=len({int(r['t']) for r in use}), sn=round(on[0], 2), controls=len(c), control_max=round(float(c.max()), 2), control_median=round(float(np.median(c)), 2), p=round((1 + int((c >= on[0]).sum())) / (1 + len(c)), 4), same_orbit_halves=[round(float((lambda o: o[0] / math.sqrt(max(o[1], 1e-9)))(zsum.fast(AB, off[g_], np.ascontiguousarray(X[[k]][:, g_]), np.ascontiguousarray(Y[[k]][:, g_]))[0])), 1) for g_ in (t < med, t >= med)], from_middle_arcsec=[round(float(X[k].mean()), 1), round(float(Y[k].mean()), 1)], r_mag=round(25 - 2.5 * math.log10(on[2]), 2) if on[2] > 0 else None, expected_sn_at_r20_75=round(10**(-.4 * (20.75 - 25)) * math.sqrt((w0 * fr).sum()), 1), best_orbit={a: round(float(C.el[a][k]), 4) for a in ('q', 'e', 'i', 'node', 'peri')})
json.dump(out, open(f'{S}res/C28_season{se}_halves.json', 'w')); print(json.dumps(out))
