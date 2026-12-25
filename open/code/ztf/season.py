"""Next season of a signal in steps. python season.py SIG places LO HI OUT | list LO HI | test LO HI NAME. Orbits: <sig>_orbits.npz of c28_fit.py."""
import os, sys, json, math, numpy as np, cloud, zl, zsum, fetch
from search import orbit; from concurrent.futures import ThreadPoolExecutor
SIG, what, lo, hi = sys.argv[1], sys.argv[2], float(sys.argv[3]), float(sys.argv[4]); S = os.environ['S'] + '/ztf/'; C = cloud.Cloud(SIG, n=3000); z = np.load(S + f'{SIG.lower()}_orbits.npz'); C.p = z['p']; C.S = orbit.pack(C.fr, C.p, np.zeros(len(C.p))); C.S['Rsun'] = 1.; C.el = C.S['el']; C.span = 0; C.reach(max(abs(lo - C.mjd0), abs(hi - C.mjd0)) + 5); C.no = SIG + 'fit'; f = f'{S}lists/{SIG}_{int(lo)}.json'
if what == 'places':
    o = []
    for t in np.arange(lo, hi + 1, 5): ra, de, x, y = zl.mid(C, t); w = np.sqrt(np.linalg.eigvalsh(np.cov(x, y))); o.append(dict(mjd=float(t), ra=round(float(ra), 6), dec=round(float(de), 6), sigma=[round(float(w[1]), 2), round(float(w[0]), 2)]))
    json.dump(o, open(sys.argv[5], 'w'), indent=0); print(o[0], o[-1]); raise SystemExit
if what == 'list':
    n = max(1, round((hi - lo) / 20)); L = zl.list_(C, (hi - lo) / 2, t0=(hi + lo) / 2, step=(hi - lo) / n); json.dump([r for r in L if lo <= r['t'] < hi], open(f, 'w')); print(len(L)); raise SystemExit
name = sys.argv[5]; fetch.NMAX = 60; L = fetch.pick(json.load(open(f))); d = f'{S}cut/{name}'; os.makedirs(d, exist_ok=True); Q = [(r, *zl.mid(C, r['t'])) for r in L]
def g(q):
    try: return fetch.cut(q[0], d, q[1], q[2], int(min(420, np.percentile(np.abs(np.r_[q[3], q[4]]), 99.8))) + 185)
    except Exception as e: return str(e)[:40]
with ThreadPoolExecutor(3) as ex: st = list(ex.map(g, Q))
print({k: st.count(k) for k in set(st)}, flush=True); A, B, X, Y, use = [], [], [], [], []
for q in Q:
    fn = f"{d}/{q[0]['name']}.npz"
    if os.path.exists(fn):
        m = zsum.maps(fn, q[0], None, C.o['V'] - .2)
        if not isinstance(m, str): A.append(m[0]); B.append(m[1]); X.append(q[3]); Y.append(q[4]); use.append(q[0])
w0 = np.array([np.median(b[b > 0]) for b in B]); fr = np.ones(len(w0))
for _ in range(20): w = w0 * fr; fr = np.minimum(1, fr * np.minimum(1, .15 * w.sum() / w)) if len(w) > 7 else fr
a, off = zsum.lay([x * k for x, k in zip(A, fr)]); b, _ = zsum.lay([x * k for x, k in zip(B, fr)]); AB = np.stack([a, b], -1).astype('f4'); X = np.array(X).T.astype('f4').copy(); Y = np.array(Y).T.astype('f4').copy(); t = np.array([r['t'] for r in use])
def sn(i, j): o = np.nan_to_num(zsum.fast(AB, off, X + np.float32(i * 22), Y + np.float32(j * 22))); v = o[:, 0] / np.sqrt(np.maximum(o[:, 1], 1e-9)); k = int(v.argmax()); return float(v[k]), k, float(o[k, 0] / max(o[k, 1], 1e-9))
c = np.array([sn(i, j)[0] for i in range(-7, 8) for j in range(-7, 8) if (i, j) != (0, 0)]); on = sn(0, 0); k = on[1]; e = [round(float((lambda o: o[0] / math.sqrt(max(o[1], 1e-9)))(zsum.fast(AB, off[[i]], X[[k]][:, [i]], Y[[k]][:, [i]])[0])), 1) for i in range(len(t))]
out = dict(name=name, images=len(t), nights=len({int(x) for x in t}), sn=round(on[0], 2), copies=len(c), copies_max=round(float(c.max()), 2), copies_median=round(float(np.median(c)), 2), p=round((1 + int((c >= on[0]).sum())) / (1 + len(c)), 4), r_mag=round(25 - 2.5 * math.log10(on[2]), 2) if on[2] > 0 else None, expected_sn=round(10**(-.4 * (C.o['V'] - .2 - 25)) * math.sqrt((w0 * fr).sum()), 1), spread_1s=round(float(max(X.std(0).max(), Y.std(0).max())), 1), highest_single=sorted(e)[::-1][:4], halves=None)
json.dump(out, open(f'{S}res/{name}_halves.json', 'w')); print(json.dumps(out))
