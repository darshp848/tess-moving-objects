"""Sum of the star-subtracted Mt Lemmon images along every orbit of the cloud: python gsum.py C16 [DAYS]  -> $S/g96/res/<no>_<days>.json
Uses the growing search of zsum.py (frozen copy of open/code/ztf/zsum.py) unchanged; here only the file places, the observer, the weights (no night above 40%, when there are three or more) and the number of moved clouds (224) differ. Limit: chance 1 in 100 on the moved clouds.
Planted stars: 40 at the brightness of TESS (G = V - 0.2) and 40 fainter by 0.7 mag, at orbits of a cloud with another random seed, each in one of the moved regions, in the subtracted images. Lost = at its own place (or as found within 3 arcsec of it) not stronger than the best track of the true cloud. Each entry of 'all': S/N found, distance from the planted path, S/N at the planted path."""
import sys, os, json, math, time, numpy as np, cloud; S0 = os.environ['S']; cloud.SITES['ztf'] = cloud.SITES['g96']; import zsum, glist
zsum.S = S0 + '/g96/'; zsum.COL['x'] = 0.; G = zsum.GRID; INNER = 176; NPL = int(os.environ.get('NPL', 40)); NSH = int(os.environ.get('NSH', 30000))
import inspect; from scipy.ndimage import shift, uniform_filter, map_coordinates; from scipy.signal import fftconvolve
exec(inspect.getsource(zsum.Run.prep).replace('    def prep(s)', 'def prep_(s)', 1).replace('g.sum() < 3', 'g.sum() < 1'), zsum.__dict__)          # windows may start with one night here
def unite(A, B):
    """One night: (images, y, x) numerators and denominators, already on one another. An image that is 4 sigma above the middle value of the night at a place does not count there (asteroid, satellite, cosmic ray)."""
    g = B > 0; F = np.where(g, A / np.where(g, B, 1), np.nan)
    if len(A) >= 3: m = np.nanmedian(F, 0); out = g & ((A - np.nan_to_num(m) * B) > 4 * np.sqrt(np.where(g, B, 1)))
    elif len(A) == 2: m = np.nanmin(F, 0); out = g & ((A - np.nan_to_num(m) * B) > 5 * np.sqrt(np.where(g, B, 1)))
    else: out = ~g
    k = g & ~out; return (A * k).sum(0), (B * k).sum(0)
class Run(zsum.Run):
    """As in zsum.py, but the images of one night are first laid on one another along the mean motion of the cloud and joined with unite()."""
    def load(s, plants):
        super().load(None); s.imgs, s.iA, s.iB = s.L, [a / f for a, f in zip(s.A, s.fr)], [b / f for b, f in zip(s.B, s.fr)]; n = np.array([[int(r['t'] - .2)] + [round(float(np.load(s.p(r))[q]) * 1e5) for q in ('ra', 'de', 'half')] for r in s.L]); u = sorted(set(map(tuple, n))); s.L, s.A, s.B, s.mem, s.cor, s.cap = [], [], [], [], [], []; s.iaux = s.aux
        for k in u:
            m = [i for i in range(len(n)) if tuple(n[i]) == k]; w = np.array([s.iB[i].mean() for i in m]); t = np.array([s.imgs[i]['t'] for i in m]); tm = float((w * t).sum() / w.sum()); p0 = s.C.places(tm, 'g96'); mv = []
            for i, q in zip(m, t): p = s.C.places(q, 'g96'); mv.append((float(np.median(p[0] - p0[0]) * np.cos(np.radians(np.median(p0[1]))) * 3600), float(np.median(p[1] - p0[1]) * 3600)))
            a, b = unite(np.array([shift(s.iA[i], (-y, -x), order=1) for i, (x, y) in zip(m, mv)]), np.array([shift(s.iB[i], (-y, -x), order=1) for i, (x, y) in zip(m, mv)])); g = b > 0; b[b < .15 * np.median(b[g])] = 0; g = b > 0; v = np.where(g, a / np.sqrt(np.where(g, b, 1)), 0); z = max(1., 1.4826 * float(np.median(np.abs(v[g])))); c = np.sqrt(np.maximum(uniform_filter(np.clip(v, -4 * z, 4 * z) ** 2, 61), 0) / np.maximum(uniform_filter(g.astype(float), 61), .05)); c = np.maximum(c, z)
            a, b = np.where(g, a / c ** 2, 0).astype('f4'), np.where(g, b / c ** 2, 0).astype('f4'); cap = np.maximum(3.5, 1.3 * zsum.exp_sn(s.V - .2, b) + 2); a = np.clip(a, -cap * np.sqrt(b), cap * np.sqrt(b)).astype('f4'); s.L.append(dict(s.imgs[m[0]], t=tm)); s.A.append(a); s.B.append(b); s.mem.append(list(zip(m, mv))); s.cor.append(c); s.cap.append(float(cap)); s.noise = getattr(s, 'noise', []) + [round(z, 2)]
        W = np.array([b[b.shape[0] // 2 - 100:b.shape[0] // 2 + 101:7, ::7].mean() for b in s.B]); f = np.ones(len(W)); s.night = np.array([int(r['t'] - .2) for r in s.L])
        if len(W) > 2:
            for _ in range(80): w = W * f; f = f * np.minimum(1, .4 * w.sum() / w)
        s.fr = f; s.W = W * f; s.A = [a * q for a, q in zip(s.A, f)]; s.B = [b * q for b, q in zip(s.B, f)]
    def prep(s):
        if s.pc.shape[1] < 5: s.pc = np.c_[s.pc, np.zeros((len(s.pc), 5 - s.pc.shape[1]))]
        zsum.prep_(s)
    def patch(s, px, py, mag):
        """One star in every single image; the night is joined again around it."""
        s.old = []
        for f in range(len(s.L)):
            H = s.half[f]; x0, y0 = int(round(px[f])) + H, int(round(py[f])) + H; K = 22
            if not (K < x0 < 2 * H - K and K < y0 < 2 * H - K): continue
            w0 = np.s_[y0 - K:y0 + K + 1, x0 - K:x0 + K + 1]; As, Bs = [], []
            for i, (mx, my) in s.mem[f]:
                u = s.iaux[i]; ex, ey = px[f] + mx, py[f] + my; a, b = s.iA[i][w0].copy(), s.iB[i][w0]; P = u['psf'].shape[0] // 2; X = u['cx'] @ [1, ex, ey]; Y = u['cy'] @ [1, ex, ey]; ix, iy = int(round(X)), int(round(Y)); m = P + 12; hh, ww = u['w'].shape
                if m < ix < ww - m - 1 and m < iy < hh - m - 1:
                    st = np.zeros((2 * m + 1, 2 * m + 1)); st[12:-12, 12:-12] = 10 ** (-.4 * (mag + u['col'] - u['zp'])) * shift(u['psf'], (Y - iy, X - ix), order=3); q = u['g'] * fftconvolve(st * u['w'][iy - m:iy + m + 1, ix - m:ix + m + 1], u['k'], 'same'); n_ = np.arange(-K, K + 1.); E, N = np.meshgrid(n_ + x0 - H, n_ + y0 - H); Xg = u['cx'][0] + u['cx'][1] * E + u['cx'][2] * N - ix + m; Yg = u['cy'][0] + u['cy'][1] * E + u['cy'][2] * N - iy + m; q = np.where(b > 0, map_coordinates(q, [Yg, Xg], order=1) / u['nq'][w0] ** 2, 0); top = u['lim'] * np.sqrt(np.maximum(b, 0)); top = top[w0] if np.shape(top) != a.shape else top; a = np.clip(a + q, -np.maximum(top, np.abs(a)), np.maximum(top, a))
                As.append(shift(a, (-my, -mx), order=1)); Bs.append(shift(b, (-my, -mx), order=1))
            a, b = unite(np.array(As), np.array(Bs)); c = s.cor[f][w0]; w = np.s_[y0 - 12:y0 + 13, x0 - 12:x0 + 13]; e = np.s_[K - 12:K + 13, K - 12:K + 13]; g = s.B[f][w] > 0; bn = (b / c ** 2)[e]; an = (a / c ** 2)[e]; an = np.clip(an, -s.cap[f] * np.sqrt(np.maximum(bn, 0)), s.cap[f] * np.sqrt(np.maximum(bn, 0))); s.old.append((f, w, s.A[f][w].copy(), s.B[f][w].copy())); s.A[f][w] = np.where(g, an * s.fr[f], 0); s.B[f][w] = np.where(g, bn * s.fr[f], 0)
    def unpatch(s):
        for f, w, a, b in s.old: s.A[f][w] = a; s.B[f][w] = b
def truth(no, t):
    sys.path.insert(0, S0 + '/wt/lead/tools/b'); import archives; o = {q['no']: q for q in json.load(open(S0 + '/workk/tracks.json'))}[no]['name'].split(' ', 3)[3]; nm = o[1:o.index(')')] if o[0] == '(' else o; q = archives.jpl_radec(nm, t, center='G96@399'); return q[:, 0], q[:, 1]
def main(no, days=45, plant=True, look=None):
    t0 = time.time(); s = Run(no, days, lambda seed, n: glist.make(no, n=n, seed=seed)); r = s.V - .2
    if not len(s.L) or len(set(s.night)) < 1: return dict(no=no, n=0, skipped=s.skip)
    W = s.W.sum(); nw = {int(k): round(float(s.W[s.night == k].sum() / W), 2) for k in np.unique(s.night)}; sc = float(np.sqrt((s.W ** 2 / s.W * s.fr).sum()) ) if 0 else None
    esn = lambda m: round(10 ** (-.4 * (m - 25)) * math.sqrt(sum((s.W / s.fr))) , 1); inner = int(max(INNER, s.R0 + 156)); F = s.search(NSH, inner=inner); on = F.pop((0, 0)); c = np.sort([v[0] for v in F.values()])[::-1]; thr = c[max(0, math.ceil(.01 * (len(c) + 1)) - 2)]
    out = dict(no=no, name=s.C.o['name'], sector=s.C.o['sector'], days=days, n=len(s.imgs), nights=len(nw), night_noise=s.noise, night_weight=nw, skipped=s.skip, R=round(s.R0, 1), V=round(s.V, 2), expected_sn=esn(r), expected_sn_07=esn(r + .7), good_pixels=round(float(np.mean([(b > 0).mean() for b in s.B])), 2), shapes=s.nshape, windows=[int(w.sum()) for w in s.win], lost_orbits=round(float(s.lost), 3), sn=round(on[0], 2), limit=round(float(thr), 2), n_moved=len(c), moved_top=[round(float(v), 2) for v in c[:5]], moved_median=round(float(np.median(c)), 2), p=round(float((1 + (c >= on[0]).sum()) / (1 + len(c))), 4))
    q = s.single(on); a, b = q.T; X, Y = s.track(on); T = np.array([x['t'] for x in s.L]); out['G_best'] = round(25 - 2.5 * math.log10(a.sum() / b.sum()), 2) if a.sum() > 0 else None; out['night_sn'] = {int(k): round(float(a[s.night == k].sum() / math.sqrt(max((b[s.night == k] / s.fr[s.night == k]).sum(), 1e-9)) / np.mean(s.fr[s.night == k])), 1) for k in np.unique(s.night)}; out['image_sn'] = np.round(a / np.sqrt(np.maximum(b * s.fr, 1e-9)), 1).tolist()
    out['best_orbit'] = zsum.orb(s, int(np.argmin(((s.pc[:s.nreal] - on[1][2:]) ** 2).sum(1) + 1e9 * ~s.keep))); out['track'] = [[round(float(t), 5), round(float(m[0] + x / 3600 / math.cos(math.radians(m[1]))), 5), round(float(m[1] + y / 3600), 5)] for t, m, x, y in zip(T, s.mid, X, Y)]
    g = np.random.default_rng(int(no[1:]) + 1000); ks = list(F); e = ks[g.integers(len(ks))]; o = np.array([v[0] for k, v in F.items() if k != e]); out['empty'] = dict(region=list(map(int, e)), sn=round(float(F[e][0]), 2), p=round(float((1 + (o >= F[e][0]).sum()) / (1 + len(o))), 3))          # one moved region drawn beforehand by a fixed seed, treated as if it were the cloud
    if no[0] == 'K':
        R, D = truth(no, T); ex = ((R - s.mid[:, 0] + 180) % 360 - 180) * np.cos(np.radians(s.mid[:, 1])) * 3600; ey = (D - s.mid[:, 1]) * 3600; out['miss_arcsec'] = round(float(np.median(np.hypot(X - ex, Y - ey))), 2); f = [zsum.fine(s.A[i].ravel(), s.B[i].ravel(), np.array([[0, s.half[i]]]), np.array([[ex[i]]], float), np.array([[ey[i]]], float))[0] for i in range(len(T))]; f = np.array(f); out['at_true_place'] = round(float(f[:, 0].sum() / math.sqrt(f[:, 1].sum())), 2); out['G_true_place'] = round(25 - 2.5 * math.log10(max(f[:, 0].sum(), 1e-9) / f[:, 1].sum()), 2); out['true_from_middle'] = [np.round(ex, 1).tolist(), np.round(ey, 1).tolist()]
    if out['p'] <= .1:          # a real object also lights up the moved clouds near it. Second count: the best track is taken out (4 arcsec around it) and the moved clouds are searched again
        A0, B0 = s.A, s.B; s.A, s.B = [a.copy() for a in s.A], [b.copy() for b in s.B]
        for f in range(len(s.L)): H = s.half[f]; yy, xx = np.ogrid[-H:H + 1, -H:H + 1]; w = (xx - X[f]) ** 2 + (yy - Y[f]) ** 2 < 16; s.A[f][w] = 0; s.B[f][w] = 0
        F2 = s.search(NSH, inner=inner); s.A, s.B = A0, B0; F2.pop((0, 0)); c2 = np.sort([v[0] for v in F2.values()])[::-1]; thr = c2[max(0, math.ceil(.01 * (len(c2) + 1)) - 2)]; out['without_best_track'] = dict(moved_top=[round(float(v), 2) for v in c2[:5]], moved_median=round(float(np.median(c2)), 2), limit=round(float(thr), 2), p=round(float((1 + (c2 >= on[0]).sum()) / (1 + len(c2))), 4))
        o = np.array([v[0] for k, v in F2.items() if k != e]); out['empty'] = dict(region=list(map(int, e)), sn=round(float(F2[e][0]), 2), p=round(float((1 + (o >= F2[e][0]).sum()) / (1 + len(o))), 3))
    print(json.dumps({k: v for k, v in out.items() if k not in ('track', 'true_from_middle')}), 'load+search %.0fs' % (time.time() - t0), flush=True)
    if plant:
        rg = np.random.default_rng(7); m = max(abs(k[0]) for k in F); pos = [k for k in F if max(abs(k[0]), abs(k[1])) > 1]; pos = [pos[i] for i in rg.permutation(len(pos))[:2 * NPL]]; orbs = rg.choice(len(s.Xo), len(pos), replace=False); out['planted'] = {}; res = {0.: [], .7: []}
        for j, (o, k) in enumerate(zip(orbs, pos)):
            d = .7 if j % 2 else 0.; px, py = s.Xo[o, 0] + k[0] * G, s.Xo[o, 1] + k[1] * G; s.patch(px, py, r + d); tp = np.array([zsum.fine(s.A[i].ravel(), s.B[i].ravel(), np.array([[0, s.half[i]]]), np.array([[px[i]]], float), np.array([[py[i]]], float))[0] for i in range(len(px))]).sum(0); tp = float(tp[0] / math.sqrt(max(tp[1], 1e-9))); f = s.search(NSH, inner=inner, only={k}); X, Y = s.track(f[k]); e = np.hypot(X - px, Y - py); z = np.argsort(e); e = float(e[z][np.searchsorted(np.cumsum(s.W[z]), s.W.sum() / 2)]); res[d].append((round(f[k][0], 1), round(e, 1), round(tp, 1))); s.unpatch()
        for lab, d in (('V', 0.), ('V+0.7', .7)): q = res[d]; out['planted'][lab] = dict(G=round(r + d, 2), of=len(q), found=int(sum(v[0] > thr and v[1] < 3 for v in q)), lost=int(sum(max(v[2], v[0] if v[1] < 3 else 0) <= on[0] for v in q)), sn_median=round(float(np.median([v[0] for v in q])), 1), all=sorted(q)); print(no, lab, out['planted'][lab], flush=True)
    out['sec'] = round(time.time() - t0); os.makedirs(zsum.S + 'res', exist_ok=True); json.dump(out, open(f'{zsum.S}res/{no}_{int(days)}.json', 'w')); return out
if __name__ == '__main__': main(sys.argv[1], float(sys.argv[2]) if len(sys.argv) > 2 else 45, not os.environ.get('NOPLANT'))
