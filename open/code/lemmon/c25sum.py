"""C25: joint sum of six Mt Lemmon nights, one sum per member of the orbit bundle (Prediction 4 of open/pred/C25.md with the dates of open/pred/C25_g96.md). python c25sum.py prep | sum"""
import sys, os, json, math, time, numpy as np, glist, gprep, gsum, zsum, cloud
S = os.environ['S']; LIST = json.load(open(S + '/g96/c25_list.json')); d = f'{glist.P}cut/C25b'; os.makedirs(d, exist_ok=True); P = np.load(S + '/work/c25/draws1.npy')
def orb(p): C = cloud.Cloud('C25', n=4000, span=80); C.p = p; C.S = cloud.orbit.pack(C.fr, p, np.zeros(len(p))); C.span = 0; C.reach(100); return C
if sys.argv[1] == 'prep':
    C = orb(P); f = d + '/nights.json'; N = json.load(open(f)) if os.path.exists(f) else {}; gprep.MARG = 270          # bundle and copies moved by up to 4 arcmin
    for day in ('20211208', '20211217', '20220114', '20220122', '20220130', '20211118'):
        if day in N: continue
        o, i = gprep.night('C25', [v for v in LIST if f'_{day}_' in v['name']], C, d, print); N[day] = dict(i, images=o); json.dump(N, open(f, 'w')); print(time.strftime('%H:%M:%S', time.gmtime()), day, i, [(float(q['m5']), q['fwhm'], q['masked'], q['left'], q['nref'], q['clock']) for q in o], flush=True)
    sys.exit()
N = json.load(open(d + '/nights.json')); C = orb(P)
class R(gsum.Run):
    def __init__(s): s.no = 'C25b'; s.C = C; s.skip = {}; s.V = 22.2; s.L = sorted([q for v in N.values() for q in v['images']], key=lambda q: q['t']); s.load(None); s.half = [a.shape[0] // 2 for a in s.A]
s = R(); T = [r['t'] for r in s.L]; mid = [(float(z['ra']), float(z['de'])) for z in (np.load(s.p(r)) for r in s.L)]
def xy(C): return np.array([[(ra - m[0]) * np.cos(np.radians(m[1])) * 3600, (de - m[1]) * 3600] for (ra, de), m in zip([C.places(t, 'g96') for t in T], mid)])          # night, axis, member
X = xy(C)
def total(dx=0., dy=0.):
    a = b = 0.
    for f in range(len(T)): o = zsum.fine(s.A[f].ravel(), s.B[f].ravel(), np.array([[0, s.half[f]]]), (X[f, 0] + dx)[:, None].copy(), (X[f, 1] + dy)[:, None].copy()); a = a + o[:, 0]; b = b + o[:, 1]
    return a / np.sqrt(np.maximum(b, 1e-9))
z = total(); k = int(z.argmax()); W = s.W / s.W.sum(); g = np.random.default_rng(25); r = np.sqrt(g.uniform(30 ** 2, 240 ** 2, 500)); th = g.uniform(0, 2 * np.pi, 500); mv = np.c_[r * np.cos(th), r * np.sin(th)]; c = np.array([total(*q).max() for q in mv]); el = C.S['el']
near = np.flatnonzero(z > z[k] - .5); out = dict(sn=round(float(z[k]), 2), member=k, moved=len(c), as_high=int((c >= z[k]).sum()), chance=round(float((1 + (c >= z[k]).sum()) / (1 + len(c))), 4), moved_top=np.sort(c)[::-1][:6].round(2).tolist(), moved_median=round(float(np.median(c)), 2), moved_over_6=int((c >= 6).sum()), middle_member_sn=round(float(z[-1]), 2), elements={q: round(float(el[q][k]), 4) for q in ('a', 'e', 'i', 'r')}, night_noise=s.noise, nights=[])
A = B = 0.
for f in range(len(T)):
    o = zsum.fine(s.A[f].ravel(), s.B[f].ravel(), np.array([[0, s.half[f]]]), X[f, 0][k:k + 1][:, None].copy(), X[f, 1][k:k + 1][:, None].copy())[0] / s.fr[f]; A += o[0]; B += o[1]; H = s.half[f]; x, y = X[f, :, k]; v = np.where(s.B[f] > 0, s.A[f] / np.sqrt(np.maximum(s.B[f] * s.fr[f], 1e-12)), 0); i, j = int(round(x)) + H, int(round(y)) + H; w = v[j - 3:j + 4, i - 3:i + 4]; q = np.unravel_index(w.argmax(), w.shape); wt = w[q]; m = mid[f]; e = np.clip(w - .5 * wt, 0, None); yy, xx = np.mgrid[-3:4, -3:4]; near_ = np.hypot(yy - q[0] + 3, xx - q[1] + 3) < 2.3; e = e * near_; cx, cy = (e * xx).sum() / e.sum() + i - H, (e * yy).sum() / e.sum() + j - H
    single = [round(float(gsum.map_coordinates(s.iA[n], [[y + my + H], [x + mx + H]], order=1)[0] / math.sqrt(max(gsum.map_coordinates(s.iB[n], [[y + my + H], [x + mx + H]], order=1)[0], 1e-9))), 1) for n, (mx, my) in s.mem[f]]
    out['nights'].append(dict(mjd=round(T[f], 5), sn=round(float(o[0] / math.sqrt(max(o[1], 1e-9))), 2), G=round(25 - 2.5 * math.log10(o[0] / o[1]), 2) if o[0] > 0 else None, expected_G22=round(float(10 ** 1.2 * math.sqrt(max(o[1], 1e-9))), 1), weight=round(float(W[f]), 2), images=single, member_place=[round(m[0] + x / 3600 / math.cos(math.radians(m[1])), 6), round(m[1] + y / 3600, 6)], member_spread_arcsec=[round(float(X[f, a, near].std()), 1) for a in (0, 1)], from_bundle_middle=[round(float(x - np.median(X[f, 0])), 1), round(float(y - np.median(X[f, 1])), 1)], peak_sn=round(float(wt), 2), peak_minus_member=[round(float(cx - x), 2), round(float(cy - y), 2)], peak_place=[round(m[0] + cx / 3600 / math.cos(math.radians(m[1])), 6), round(m[1] + cy / 3600, 6)], peak_error=round(max(.2, 2.3 / 2.355 * 1.41 / max(float(wt), 1)), 2)))
out['G_sum'] = round(25 - 2.5 * math.log10(A / B), 2) if A > 0 else None; print(json.dumps(out, indent=0), flush=True)
nP = 40; m = P.mean(0); a, b = g.integers(len(P), size=(2, nP)); Q = xy(orb(m + .8 * (P[a] - m) + .6 * (P[b] - m))); pl = []
for n in range(nP):
    q = mv[np.flatnonzero(c < 6)[n]]; s.patch(Q[:, 0, n] + q[0], Q[:, 1, n] + q[1], 22.0); y = total(*q); j = int(y.argmax()); e = np.hypot(X[:, 0, j] - Q[:, 0, n], X[:, 1, j] - Q[:, 1, n]); pl.append((round(float(y[j]), 1), round(float((e * W).sum()), 1))); s.unpatch()
out['planted_G22'] = dict(n=nP, sn6_within3=int(sum(v[0] >= 6 and v[1] < 3 for v in pl)), median_sn=float(np.median([v[0] for v in pl])), all=sorted(pl)); print(json.dumps(out['planted_G22'])); json.dump(out, open(f'{glist.P}res/C25b.json', 'w'))
