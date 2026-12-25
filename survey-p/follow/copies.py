"""Round 3 of P4 on shifted copies. Plan: P4r3/copies_rule.md.    python survey-p/follow/copies.py"""
import sys, pickle
from pathlib import Path
sys.path[:0] = [str(Path(__file__).resolve().parents[1])]
from follow import *
import follow
from matplotlib.path import Path as Poly
from round3 import cloud, GMAG
J = json.load(open(out('P4r3') / 'places.json')); PL = {v['ccd']: v for v in J['places']}; G0 = J['ground']; P, C = cloud(G0); T = tess_set(P); IM = ['decam 660462-N26-r', 'decam 661964-N27-r', 'decam 669945-S28-r']; H2 = 285.; follow.HALF = H2; (fi.W / 'copies').mkdir(exist_ok=True)
U = json.load(open(fi.W / 'p4ccds.json')); xy = lambda v, n: np.c_[wrap(np.array(U[n]['poly'])[:, 0] - v['ra']) * np.cos(np.radians(v['dec'])) * 3600, (np.array(U[n]['poly'])[:, 1] - v['dec']) * 3600]
PA = np.radians(34.); u, w = np.array([np.sin(PA), np.cos(PA)]), np.array([np.cos(PA), -np.sin(PA)])
def lattice(polys):
    L = []
    for i in range(-45, 46):
        for j in range(-260, 261):
            o = i * 84 * u + j * 12.6 * w
            if np.hypot(*o) > 90 and all(p.contains_points(o + np.linspace(-40, 40, 7)[:, None] * u).mean() >= .55 for p in polys): L.append((round(float(o[0]), 2), round(float(o[1]), 2)))
    return L
S1 = lattice([Poly(xy(PL[c], c)) for c in IM])
# second set: the chip of each exposure under a common base shift; the base with the most offsets
best = ([], None); V = {c: {n: Poly(xy(PL[c], n)) for n in U if n.startswith(c.rsplit('-', 2)[0] + '-')} for c in IM}
for n0, p0 in V[IM[0]].items():
    if n0 == IM[0]: continue
    b = p0.vertices[:4].mean(0)
    for db in ((0, 0), (0, 120), (0, -120), (250, 0), (-250, 0)):
        t = [next((n for n in V[c] if n != c and V[c][n].contains_point(b + db)), None) for c in IM]
        if None in t: continue
        l = lattice([V[c][n] for c, n in zip(IM, t)])
        if len(l) > len(best[0]): best = (l, t)
S2, CH2 = best; log('offsets by outline: own chips', len(S1), ', second chips', len(S2), CH2)


def tile(c, n, k):
    """Spots and usable cells of one half (k = 0, 1) of chip n of the exposure of image c."""
    f = fi.W / 'copies' / f"{n.replace(' ', '_')}_{k}.pkl"
    if f.exists(): return pickle.load(open(f, 'rb'))
    q = V[c][n].vertices; mid = (q.min(0) + q.max(0)) / 2; sh = (mid[0] + (-265 if k == 0 else 265), mid[1]); v = dict(PL[c], ccd=n, image=n, layer=U[n]['layer']); m = measure_night([v], C, H2, shift=sh); r = m if isinstance(m, str) else dict(shift=sh, step=m['step'], x0=float(m['X'][0, 0]), ok=np.isfinite(m['z']), cands=m['cands'], depth5=m['depth5'], others=m['others'], jd=m['jd'], ra=m['ra'], dec=m['dec'], archive='DECAM'); pickle.dump(r, open(f, 'wb')); log(n, k, r if isinstance(r, str) else dict(depth5=r['depth5'], usable=round(float(r['ok'].mean()), 2), spots=len(r['cands']), others=r['others'])); return r


def region(c, o, tl):
    """Usable share of the region of image c moved by o, and the spots in it (offsets from the written place, not moved back)."""
    a, b, pa = PL[c]['ellipse95_used']; t = np.radians(pa); g = np.arange(-a - 1, a + 1.1, .75); X, Y = np.meshgrid(g, g); ins = lambda x, y: ((x * np.sin(t) + y * np.cos(t)) / (a + .5)) ** 2 + ((x * np.cos(t) - y * np.sin(t)) / (b + .5)) ** 2 <= 1; m = ins(X, Y); x, y = X[m] + o[0], Y[m] + o[1]; ok = np.zeros(len(x), bool); H = []
    for q in tl:
        if isinstance(q, str): continue
        i, j = [np.rint((v - s - q['x0']) / q['step']).astype(int) for v, s in ((x, q['shift'][0]), (y, q['shift'][1]))]; n = len(q['ok']); s = (i >= 0) & (i < n) & (j >= 0) & (j < n); ok[s] |= q['ok'][j[s], i[s]]
        for h in q['cands']:
            e, d = h['E'] + q['shift'][0], h['N'] + q['shift'][1]
            if ins(e - o[0], d - o[1]) and abs(h['G'] - GMAG) < 1 and not any(np.hypot(e - z['E'], d - z['N']) < 2 for z in H): H.append(dict(h, E=e, N=d))
    return ok.mean(), H, next((q for q in tl if not isinstance(q, str)), None)


def copy(o, TL):
    from itertools import product
    R = [region(c, o, TL[c]) for c in IM]
    if min(r[0] for r in R) < .5: return None
    best = (0, [], None); n1 = sum(bool(r[1]) for r in R)
    for S in product(*[[None] + r[1] for r in R]):
        k = [i for i, s in enumerate(S) if s]
        if len(k) < 2 or len(k) < best[0]: continue
        f = one_orbit(P, T, G0 + [place_of(R[i][2], S[i], o) for i in k])
        if f and f['p'] >= .01 and (len(k) > best[0] or f['p'] > best[2]): best = (len(k), [(IM[i], round(S[i]['sn'], 1), round(S[i]['E'] - o[0], 2), round(S[i]['N'] - o[1], 2)) for i in k], f['p'])
    return dict(offset=o, usable=[round(float(r[0]), 2) for r in R], spots=[len(r[1]) for r in R], nights_with_spot=n1, linked=best[0], set=best[1], p=best[2])


res = dict(started=time.strftime('%Y-%m-%d %H:%M UTC', time.gmtime()), offsets_by_outline=[len(S1), len(S2)], second_chips=CH2); A = []; done = []
for nm, L, ch in (('own chips', S1, IM), ('second chips', S2, CH2)):
    TL = {c: [tile(c, n, k) for k in (0, 1)] for c, n in zip(IM, ch)}
    if nm == 'own chips': res['real_place'] = copy((0., 0.), TL); log('real place', res['real_place'])
    Q = [q for q in (copy(o, TL) for o in L) if q]; A += [dict(q, chips=nm) for q in Q]; res[nm] = len(Q); log(nm, 'usable copies', len(Q), 'with a spot', sum(q['nights_with_spot'] > 0 for q in Q), 'two linked', sum(q['linked'] >= 2 for q in Q), 'three linked', sum(q['linked'] >= 3 for q in Q))
    n = len(A); k2, k3 = [sum(q['linked'] >= k for q in A) for k in (2, 3)]; res.update(copies=n, with_1_or_more_spots=sum(q['nights_with_spot'] >= 1 for q in A), with_spots_on_2_or_more_nights=sum(q['nights_with_spot'] >= 2 for q in A), with_spots_on_3_nights=sum(q['nights_with_spot'] >= 3 for q in A), linked_2_or_more=k2, linked_3=k3, chance_2=(1 + k2) / (1 + n), chance_3=(1 + k3) / (1 + n), linked_copies=[q for q in A if q['linked'] >= 2], spots_per_region=[round(float(np.mean([q['spots'][i] for q in A])), 3) for i in range(3)] if A else None, finished=time.strftime('%Y-%m-%d %H:%M UTC', time.gmtime())); dump(out('P4r3') / 'copies.json', res)
print(json.dumps({k: v for k, v in res.items() if k != 'linked_copies'}, default=float)); print(res['linked_copies'])
