"""Sum of the star-subtracted Mt Lemmon images along every orbit of the cloud: python gsum.py C16 [DAYS]  -> $S/g96/res/<no>_<days>.json
Uses the growing search of open/code/ztf/zsum.py unchanged; here only the file places, the observer, the weights (no night above 40%, when there are three or more) and the number of moved clouds (224) differ. Limit: chance 1 in 100 on the moved clouds.
Planted stars: 40 at the brightness of TESS (G = V - 0.2) and 40 fainter by 0.7 mag, at orbits of a cloud with another random seed, each in one of the moved regions, in the subtracted images."""
import sys, os, json, math, time, numpy as np, cloud; S0 = os.environ['S']; sys.path.insert(1, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'ztf')); cloud.SITES['ztf'] = cloud.SITES['g96']; import zsum, glist
zsum.S = S0 + '/g96/'; zsum.COL['x'] = 0.; G = zsum.GRID; INNER = 176; NPL = int(os.environ.get('NPL', 40)); NSH = int(os.environ.get('NSH', 30000))
class Run(zsum.Run):
    def load(s, plants):
        super().load(plants); n = np.array([int(r['t'] - .2) for r in s.L]); W0 = s.W / s.fr; f = s.fr.copy(); u = np.unique(n)
        if len(u) > 2:
            for _ in range(60):
                w = W0 * f
                for k in u: g = n == k; f[g] *= min(1, .4 * w.sum() / w[g].sum())
        s.A = [a / o * q for a, o, q in zip(s.A, s.fr, f)]; s.B = [b / o * q for b, o, q in zip(s.B, s.fr, f)]; s.fr = f; s.W = W0 * f; s.night = n
def truth(no, t):
    sys.path.insert(0, S0 + '/wt/lead/tools/b'); import archives; o = {q['no']: q for q in json.load(open(S0 + '/workk/tracks.json'))}[no]['name'].split(' ', 3)[3]; nm = o[1:o.index(')')] if o[0] == '(' else o; q = archives.jpl_radec(nm, t, center='G96@399'); return q[:, 0], q[:, 1]
def main(no, days=45, plant=True, look=None):
    t0 = time.time(); s = Run(no, days, lambda seed, n: glist.make(no, n=n, seed=seed)); r = s.V - .2
    if not len(s.L) or len(set(s.night)) < 1: return dict(no=no, n=0, skipped=s.skip)
    W = s.W.sum(); nw = {int(k): round(float(s.W[s.night == k].sum() / W), 2) for k in np.unique(s.night)}; sc = float(np.sqrt((s.W ** 2 / s.W * s.fr).sum()) ) if 0 else None
    esn = lambda m: round(10 ** (-.4 * (m - 25)) * math.sqrt(sum((s.W / s.fr))) , 1); F = s.search(NSH, inner=INNER); on = F.pop((0, 0)); c = np.sort([v[0] for v in F.values()])[::-1]; thr = c[max(0, math.ceil(.01 * (len(c) + 1)) - 2)]
    out = dict(no=no, name=s.C.o['name'], sector=s.C.o['sector'], days=days, n=len(s.L), nights=len(nw), night_weight=nw, skipped=s.skip, R=round(s.R0, 1), V=round(s.V, 2), expected_sn=esn(r), expected_sn_07=esn(r + .7), good_pixels=round(float(np.mean([(b > 0).mean() for b in s.B])), 2), shapes=s.nshape, windows=[int(w.sum()) for w in s.win], lost_orbits=round(float(s.lost), 3), sn=round(on[0], 2), limit=round(float(thr), 2), n_moved=len(c), moved_top=[round(float(v), 2) for v in c[:5]], moved_median=round(float(np.median(c)), 2), p=round(float((1 + (c >= on[0]).sum()) / (1 + len(c))), 4))
    q = s.single(on); a, b = q.T; X, Y = s.track(on); T = np.array([x['t'] for x in s.L]); out['G_best'] = round(25 - 2.5 * math.log10(a.sum() / b.sum()), 2) if a.sum() > 0 else None; out['night_sn'] = {int(k): round(float(a[s.night == k].sum() / math.sqrt(max((b[s.night == k] / s.fr[s.night == k]).sum(), 1e-9)) / np.mean(s.fr[s.night == k])), 1) for k in np.unique(s.night)}; out['image_sn'] = np.round(a / np.sqrt(np.maximum(b * s.fr, 1e-9)), 1).tolist()
    out['best_orbit'] = zsum.orb(s, int(np.argmin(((s.pc[:s.nreal] - on[1][2:]) ** 2).sum(1) + 1e9 * ~s.keep))); out['track'] = [[round(float(t), 5), round(float(m[0] + x / 3600 / math.cos(math.radians(m[1]))), 5), round(float(m[1] + y / 3600), 5)] for t, m, x, y in zip(T, s.mid, X, Y)]
    g = np.random.default_rng(int(no[1:]) + 1000); ks = list(F); e = ks[g.integers(len(ks))]; o = np.array([v[0] for k, v in F.items() if k != e]); out['empty'] = dict(region=list(map(int, e)), sn=round(float(F[e][0]), 2), p=round(float((1 + (o >= F[e][0]).sum()) / (1 + len(o))), 3))          # one moved region drawn beforehand by a fixed seed, treated as if it were the cloud
    if no[0] == 'K':
        R, D = truth(no, T); ex = ((R - s.mid[:, 0] + 180) % 360 - 180) * np.cos(np.radians(s.mid[:, 1])) * 3600; ey = (D - s.mid[:, 1]) * 3600; out['miss_arcsec'] = round(float(np.median(np.hypot(X - ex, Y - ey))), 2); f = [zsum.fine(s.A[i].ravel(), s.B[i].ravel(), np.array([[0, s.half[i]]]), np.array([[ex[i]]], float), np.array([[ey[i]]], float))[0] for i in range(len(T))]; f = np.array(f); out['at_true_place'] = round(float(f[:, 0].sum() / math.sqrt(f[:, 1].sum())), 2); out['G_true_place'] = round(25 - 2.5 * math.log10(max(f[:, 0].sum(), 1e-9) / f[:, 1].sum()), 2); out['true_from_middle'] = [np.round(ex, 1).tolist(), np.round(ey, 1).tolist()]
    if out['p'] <= .1:          # a real object also lights up the moved clouds near it. Second count: the best track is taken out (4 arcsec around it) and the moved clouds are searched again
        A0, B0 = s.A, s.B; s.A, s.B = [a.copy() for a in s.A], [b.copy() for b in s.B]
        for f in range(len(s.L)): H = s.half[f]; yy, xx = np.ogrid[-H:H + 1, -H:H + 1]; w = (xx - X[f]) ** 2 + (yy - Y[f]) ** 2 < 16; s.A[f][w] = 0; s.B[f][w] = 0
        F2 = s.search(NSH, inner=INNER); s.A, s.B = A0, B0; F2.pop((0, 0)); c2 = np.sort([v[0] for v in F2.values()])[::-1]; thr = c2[max(0, math.ceil(.01 * (len(c2) + 1)) - 2)]; out['without_best_track'] = dict(moved_top=[round(float(v), 2) for v in c2[:5]], moved_median=round(float(np.median(c2)), 2), limit=round(float(thr), 2), p=round(float((1 + (c2 >= on[0]).sum()) / (1 + len(c2))), 4))
        o = np.array([v[0] for k, v in F2.items() if k != e]); out['empty'] = dict(region=list(map(int, e)), sn=round(float(F2[e][0]), 2), p=round(float((1 + (o >= F2[e][0]).sum()) / (1 + len(o))), 3))
    print(json.dumps({k: v for k, v in out.items() if k not in ('track', 'true_from_middle')}), 'load+search %.0fs' % (time.time() - t0), flush=True)
    if plant:
        rg = np.random.default_rng(7); m = max(abs(k[0]) for k in F); pos = [k for k in F if max(abs(k[0]), abs(k[1])) > 1]; pos = [pos[i] for i in rg.permutation(len(pos))[:2 * NPL]]; orbs = rg.choice(len(s.Xo), len(pos), replace=False); out['planted'] = {}; res = {0.: [], .7: []}
        for j, (o, k) in enumerate(zip(orbs, pos)):
            d = .7 if j % 2 else 0.; px, py = s.Xo[o, 0] + k[0] * G, s.Xo[o, 1] + k[1] * G; s.patch(px, py, r + d); f = s.search(NSH, inner=INNER, only={k}); X, Y = s.track(f[k]); e = np.hypot(X - px, Y - py); z = np.argsort(e); e = float(e[z][np.searchsorted(np.cumsum(s.W[z]), s.W.sum() / 2)]); res[d].append((round(f[k][0], 1), round(e, 1))); s.unpatch()
        for lab, d in (('V', 0.), ('V+0.7', .7)): q = res[d]; out['planted'][lab] = dict(G=round(r + d, 2), of=len(q), found=int(sum(v[0] > thr and v[1] < 3 for v in q)), above_cloud=int(sum(v[0] > on[0] for v in q)), sn_median=round(float(np.median([v[0] for v in q])), 1), all=sorted(q)); print(no, lab, out['planted'][lab], flush=True)
    out['sec'] = round(time.time() - t0); os.makedirs(zsum.S + 'res', exist_ok=True); json.dump(out, open(f'{zsum.S}res/{no}_{int(days)}.json', 'w')); return out
if __name__ == '__main__': main(sys.argv[1], float(sys.argv[2]) if len(sys.argv) > 2 else 45, not os.environ.get('NOPLANT'))
