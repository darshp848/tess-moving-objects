"""C25: ZTF sum along the orbit from S47, S46 and Mt Lemmon of 5 January 2022. python c25_sum.py list | rule | run. Rule and places: open/pred/C25_ztf.md (pushed before the pixels)."""
import os, sys, json, math, numpy as np, cloud, zl, zsum, fetch
from search import orbit; from concurrent.futures import ThreadPoolExecutor; from astropy.time import Time
S = os.environ['S'] + '/ztf/'; what = sys.argv[1]; C = cloud.Cloud('C25', n=3000); C.p = np.load(S + 'c25_draws1.npy'); C.S = orbit.pack(C.fr, C.p, np.zeros(len(C.p))); C.el = C.S['el']; C.span = 0; C.reach(85); C.no = 'C25fit'; f = S + 'lists/C25_orbit.json'; LO, HI = 59519., 59631.; REF = 21.9
if what == 'list':
    L = zl.list_(C, (HI - LO) / 2, t0=(HI + LO) / 2, step=14.); json.dump(L, open(f, 'w')); print(len(L)); raise SystemExit
L = json.load(open(f)); Q = []
for r in L:
    ra, de, x, y = zl.mid(C, r['t']); s = math.sqrt(np.linalg.eigvalsh(np.cov(x, y))[1]); Q.append((r, ra, de, x, y, s))
Q = [q for q in Q if q[5] < 80]; K = {r['name'] for r in fetch.pick([q[0] for q in Q])}; Q = [q for q in Q if q[0]['name'] in K]
if what == 'rule':
    json.dump([dict(image=q[0]['name'], mjd=round(q[0]['t'], 5), ra=round(q[1], 6), dec=round(q[2], 6), sigma=round(q[5], 1), limit=q[0]['mlim']) for q in Q], open(os.environ['R'] + '/pred/C25_ztf_images.json', 'w'), indent=0); n = {}
    for q in Q: n.setdefault(int(q[0]['t']), []).append(q)
    print(len(L), 'listed', len(Q), 'kept', {b: sum(q[0]['f'] == b for q in Q) for b in ('zg', 'zr', 'zi')})
    for v in n.values(): q = v[0]; print('| %s | %d (%s) | %.5f %+.5f | %.1f |' % (Time(q[0]['t'], format='mjd').iso[:16], len(v), ''.join(x[0]['f'][1] for x in v), q[1], q[2], q[5]))
    raise SystemExit
d = S + 'cut/C25o'; os.makedirs(d, exist_ok=True)
def g(q):
    try: return fetch.cut(q[0], d, q[1], q[2], int(min(420, np.percentile(np.abs(np.r_[q[3], q[4]]), 99.8))) + 185)
    except Exception as e: return str(e)[:40]
with ThreadPoolExecutor(4) as ex: st = list(ex.map(g, Q))
print({k: st.count(k) for k in set(st)}, flush=True); A, B, X, Y, use, aux = [], [], [], [], [], []
for q in Q:
    fn = f"{d}/{q[0]['name']}.npz"
    if os.path.exists(fn):
        k = {}; m = zsum.maps(fn, q[0], None, REF, keep=k)
        if isinstance(m, str): print(q[0]['name'], m); continue
        A.append(m[0]); B.append(m[1]); X.append(q[3]); Y.append(q[4]); use.append(q[0]); aux.append(k)
w0 = np.array([np.median(b[b > 0]) for b in B]); fr = np.ones(len(w0))
for _ in range(20): w = w0 * fr; fr = np.minimum(1, fr * np.minimum(1, .15 * w.sum() / w))
s = zsum.Run.__new__(zsum.Run); s.A = [a * k for a, k in zip(A, fr)]; s.B = [b * k for b, k in zip(B, fr)]; s.half = [a.shape[0] // 2 for a in A]; s.L = use; s.aux = aux; s.fr = fr; X = np.array(X).T; Y = np.array(Y).T; X4, Y4 = X.astype('f4').copy(), Y.astype('f4').copy(); t = np.array([r['t'] for r in use]); fl = np.array([r['f'] for r in use]); al = np.ones(len(t), bool)
def AB(): a, off = zsum.lay(s.A); b, _ = zsum.lay(s.B); return np.stack([a, b], -1).astype('f4'), off
Z, off = AB()
def sn(i, j, g=al, Z=Z, m=slice(None)): o = np.nan_to_num(zsum.fast(Z, off[g], np.ascontiguousarray(X4[m][:, g] + i * 22), np.ascontiguousarray(Y4[m][:, g] + j * 22))); v = o[:, 0] / np.sqrt(np.maximum(o[:, 1], 1e-9)); k = int(v.argmax()); return float(v[k]), k, float(o[k, 0] / max(o[k, 1], 1e-9)), v
pos = [(i, j) for i in range(-7, 8) for j in range(-7, 8) if (i, j) != (0, 0)]; c = np.array([sn(*p)[0] for p in pos]); on = sn(0, 0); k = on[1]; order = np.argsort(t); mid = np.median(t); wt = (w0 * fr); lim = max(6., float(np.sort(c)[::-1][max(0, int(.01 * (len(c) + 1)) - 1)]))
out = dict(images=len(use), nights=len({int(r['t']) for r in use}), bands={b: int((fl == b).sum()) for b in ('zg', 'zr', 'zi')}, sn=round(on[0], 2), controls=len(c), control_max=round(float(c.max()), 2), control_median=round(float(np.median(c)), 2), as_high=int((c >= on[0]).sum()), p=round((1 + int((c >= on[0]).sum())) / (1 + len(c)), 4), r_mag=round(25 - 2.5 * math.log10(on[2]), 2) if on[2] > 0 else None, sn_mean_orbit=round(sn(0, 0, m=slice(0, 1))[0], 2), expected_sn_r21_9=round(10**(-.4 * (REF - 25)) * math.sqrt(wt.sum()), 1), heaviest=round(float(wt.max() / wt.sum()), 3))
one = lambda g: round(sn(0, 0, g=g, m=slice(k, k + 1))[0], 1) if g.sum() else None; out['same_member'] = dict(before_4_Jan=one(t < 59583), after=one(t >= 59583), odd_nights=one(np.isin(t.astype(int), np.unique(t.astype(int))[::2])), even_nights=one(~np.isin(t.astype(int), np.unique(t.astype(int))[::2])), g=one(fl == 'zg'), r=one(fl == 'zr'), i=one(fl == 'zi')); e = np.array([one(t == x) for x in t]); out['highest_single'] = sorted(e.tolist())[::-1][:6]
sm = np.exp(np.minimum(on[3], 99)**2 / 2 - on[0]**2 / 2); sm /= sm.sum(); out['shift_from_middle_arcsec_day_4_Jan'] = [round(float(np.interp(59583.3, t[order], X[k][order])), 2), round(float(np.interp(59583.3, t[order], Y[k][order])), 2)]; print(json.dumps(out), flush=True)
rg = np.random.default_rng(5); far = [p for p in pos if max(abs(p[0]), abs(p[1])) > 1]; rg.shuffle(far); res = []
for o, p in zip(rg.choice(len(X), 60, replace=False), far[:60]):
    s.patch(X[o] + p[0] * 22, Y[o] + p[1] * 22, REF); Z2, _ = AB(); m = np.arange(len(X)) != o; r = sn(*p, Z=Z2, m=m); s.unpatch(); res.append(round(r[0], 2))
out['planted_r21_9'] = dict(of=60, pass_limit=int(sum(v >= lim for v in res)), limit=round(lim, 2), sn=sorted(res)); json.dump(out, open(S + 'res/C25_orbit_halves.json', 'w')); np.save(S + 'c25_weights.npy', on[3]); print(json.dumps(out['planted_r21_9']))
