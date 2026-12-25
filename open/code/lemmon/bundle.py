"""Joint sum of Mt Lemmon nights, one sum per member of a bundle of orbits whose places are given: python bundle.py C39 prep | sum. Same steps as c25sum.py; the places come from $S/work/c39/draw_places.npz (rule: last section of open/pred/C39.md)."""
import sys, os, json, math, time, numpy as np, glist, gprep, gsum, zsum, cloud
S = os.environ['S']; no, step = sys.argv[1:3]; low = no.lower(); d = f'{glist.P}cut/{no}b'; os.makedirs(d, exist_ok=True); GP = float(os.environ.get('GPLANT', 22.0)); MG = float(os.environ.get('MAXERR', 80)); LIST = []
DR = os.environ.get('DRAWS'); SKIP = os.environ.get('SKIP', '').split(','); TAG = os.environ.get('TAG', 'b')          # DRAWS: orbits from predict.py instead of given places; SKIP: nights left out of the sum
if DR:
    P_ = np.load(DR)['p']; C = glist.make(no, n=4000); C.p = P_; C.S = cloud.orbit.pack(C.fr, P_, np.zeros(len(P_))); C.span = 0; C.reach(125); B = lambda: C
    for v in json.load(open(DR.replace('.npz', '.json'))): LIST.append(dict(v, f='x'))
else:
    z0 = np.load(f'{S}/work/{low}/draw_places.npz', allow_pickle=True)
    for i, (p, t) in enumerate(zip(z0['product'], z0['mjd'])):
        n = str(p).split(':')[-1]
        if n.startswith('g96') and z0['ra'][i].std() * 3600 < MG: LIST.append(dict(name=n, t=float(glist.fix(t, n)), listed=float(t), i=i, cut='https://uxzqjwo0ye.execute-api.us-west-1.amazonaws.com/api/images/' + (str(p) if 'urn' in str(p) else 'urn:nasa:pds:gbo.ast.catalina.survey:data_calibrated:' + n), f='x'))
    assert all(abs(v['t'] - v['listed']) < .5 for v in LIST), 'a date is one day off'
    class B:
        """Places of the members, linear in time between the images of the same night."""
        mjd0 = float(os.environ.get('MJD0', 59565)); o = dict(V=GP + .2)
        def places(s, t, site=None):
            k = sorted([v for v in LIST if abs(v['t'] - t) < .4], key=lambda v: v['t']); T = np.array([v['t'] for v in k]); j = int(np.clip(np.searchsorted(T, t), 1, len(T) - 1)); f = (t - T[j - 1]) / (T[j] - T[j - 1]); q = lambda a: a[k[j - 1]['i']] * (1 - f) + a[k[j]['i']] * f; return q(z0['ra']), q(z0['dec'])
C = B()
if step == 'prep':
    f = d + '/nights.json'; N = json.load(open(f)) if os.path.exists(f) else {}; gprep.MARG = 270; J = {}          # bundle and copies moved by up to 4 arcmin
    for v in LIST: J.setdefault('_'.join(q for q in v['name'].split('.')[-2].split('_')[(0 if 'i52' in v['name'] else 1):4] if q not in ('2b', '1c')), []).append(v)
    ONLY = os.environ.get('ONLY', '').split(',')
    for key in J:
        if ONLY != [''] and not any(o in key for o in ONLY): continue
        if (key in N and N[key].get('images')) or len(J[key]) < 2: continue
        o, i = gprep.night(no, J[key], C, d, print); N[key] = dict(i, images=o); json.dump(N, open(f, 'w')); print(time.strftime('%H:%M:%S', time.gmtime()), key, i, [(float(q['m5']), q['fwhm'], q['masked'], q['left'], q['nref'], q['clock']) for q in o], flush=True)
    sys.exit()
N = json.load(open(d + '/nights.json'))
class R(gsum.Run):
    def __init__(s): s.no = no + 'b'; s.C = C; s.skip = {}; s.V = GP + .2; s.L = sorted([q for k, v in N.items() for q in v['images'] if not any(o and o in k for o in SKIP)], key=lambda q: q['t']); s.load(None); s.half = [a.shape[0] // 2 for a in s.A]
s = R(); T = [r['t'] for r in s.L]; mid = [(float(z['ra']), float(z['de'])) for z in (np.load(s.p(r)) for r in s.L)]
def xy(C): return np.array([[(ra - m[0]) * np.cos(np.radians(m[1])) * 3600, (de - m[1]) * 3600] for (ra, de), m in zip([C.places(t, 'g96') for t in T], mid)])          # night, axis, member
X = xy(C)
def total(dx=0., dy=0.):
    a = b = 0.
    for f in range(len(T)): o = zsum.fine(s.A[f].ravel(), s.B[f].ravel(), np.array([[0, s.half[f]]]), (X[f, 0] + dx)[:, None].copy(), (X[f, 1] + dy)[:, None].copy()); a = a + o[:, 0]; b = b + o[:, 1]
    return a / np.sqrt(np.maximum(b, 1e-9))
z = total(); k = int(z.argmax()); W = s.W / s.W.sum(); g = np.random.default_rng(int(no[1:])); r = np.sqrt(g.uniform(30 ** 2, 240 ** 2, 500)); th = g.uniform(0, 2 * np.pi, 500); mv = np.c_[r * np.cos(th), r * np.sin(th)]; c = np.array([total(*q).max() for q in mv])
near = np.flatnonzero(z > z[k] - .5); out = dict(sn=round(float(z[k]), 2), member=k, moved=len(c), as_high=int((c >= z[k]).sum()), chance=round(float((1 + (c >= z[k]).sum()) / (1 + len(c))), 4), moved_top=np.sort(c)[::-1][:6].round(2).tolist(), moved_median=round(float(np.median(c)), 2), moved_over_6=int((c >= 6).sum()),  night_noise=s.noise, nights=[])
A = B = 0.
for f in range(len(T)):
    o = zsum.fine(s.A[f].ravel(), s.B[f].ravel(), np.array([[0, s.half[f]]]), X[f, 0][k:k + 1][:, None].copy(), X[f, 1][k:k + 1][:, None].copy())[0] / s.fr[f]; A += o[0]; B += o[1]; H = s.half[f]; x, y = X[f, :, k]; v = np.where(s.B[f] > 0, s.A[f] / np.sqrt(np.maximum(s.B[f] * s.fr[f], 1e-12)), 0); i, j = int(round(x)) + H, int(round(y)) + H; w = v[j - 3:j + 4, i - 3:i + 4]; q = np.unravel_index(w.argmax(), w.shape); wt = w[q]; m = mid[f]; e = np.clip(w - .5 * wt, 0, None); yy, xx = np.mgrid[-3:4, -3:4]; near_ = np.hypot(yy - q[0] + 3, xx - q[1] + 3) < 2.3; e = e * near_; cx, cy = (e * xx).sum() / e.sum() + i - H, (e * yy).sum() / e.sum() + j - H
    single = [round(float(gsum.map_coordinates(s.iA[n], [[y + my + H], [x + mx + H]], order=1)[0] / math.sqrt(max(gsum.map_coordinates(s.iB[n], [[y + my + H], [x + mx + H]], order=1)[0], 1e-9))), 1) for n, (mx, my) in s.mem[f]]
    out['nights'].append(dict(mjd=round(T[f], 5), sn=round(float(o[0] / math.sqrt(max(o[1], 1e-9))), 2), G=round(25 - 2.5 * math.log10(o[0] / o[1]), 2) if o[0] > 0 else None, expected=round(float(10 ** (-.4 * (GP - 25)) * math.sqrt(max(o[1], 1e-9))), 1), weight=round(float(W[f]), 2), images=single, member_place=[round(m[0] + x / 3600 / math.cos(math.radians(m[1])), 6), round(m[1] + y / 3600, 6)], member_spread_arcsec=[round(float(X[f, a, near].std()), 1) for a in (0, 1)], from_bundle_middle=[round(float(x - np.median(X[f, 0])), 1), round(float(y - np.median(X[f, 1])), 1)], peak_sn=round(float(wt), 2), peak_minus_member=[round(float(cx - x), 2), round(float(cy - y), 2)], peak_place=[round(m[0] + cx / 3600 / math.cos(math.radians(m[1])), 6), round(m[1] + cy / 3600, 6)], peak_error=round(max(.2, 2.3 / 2.355 * 1.41 / max(float(wt), 1)), 2)))
out['G_sum'] = round(25 - 2.5 * math.log10(A / B), 2) if A > 0 else None; print(json.dumps(out, indent=0), flush=True)
nP = 40; m = X.mean(2, keepdims=True); a, b = g.integers(X.shape[2], size=(2, nP)); Q = m + .8 * (X[:, :, a] - m) + .6 * (X[:, :, b] - m); out['planted'] = {}; free = mv[c < 6]
for mag in (GP, GP + .5):
    pl = []
    for n in range(nP): q = free[n]; s.patch(Q[:, 0, n] + q[0], Q[:, 1, n] + q[1], mag); y = total(*q); j = int(y.argmax()); e = np.hypot(X[:, 0, j] - Q[:, 0, n], X[:, 1, j] - Q[:, 1, n]); pl.append((round(float(y[j]), 1), round(float((e * W).sum()), 1))); s.unpatch()
    out['planted'][f'G{mag:.1f}'] = dict(n=nP, sn6_within3=int(sum(v[0] >= 6 and v[1] < 3 for v in pl)), median_sn=float(np.median([v[0] for v in pl])), all=sorted(pl))
print(json.dumps(out['planted'])); json.dump(out, open(f'{glist.P}res/{no}{TAG}.json', 'w'))
