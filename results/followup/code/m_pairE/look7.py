"""look7.py KEY: spread-out sources in the wide regions, entry of 18:08. Background boxes of 200 pixels; artificial broad sources go into the image before the background is measured."""
import sys, os; os.environ.setdefault('REG', 'regions13.json'); from look6 import *
import look6; from scipy.ndimage import map_coordinates, maximum_filter, median_filter, zoom; from scipy.signal import fftconvolve
W4 = (0, 2.5, 4., 6., 10.); HE, HN = float(os.environ['HE']), float(os.environ['HN']); R4 = dict(z=(20., 22.5), r=(20.5, 22.6)); BRIGHT = 1.0; P = srch.P
def ker(f): k = int(np.ceil(f / P * 1.3)); y, x = np.mgrid[-k:k + 1, -k:k + 1]; s = f / P / 2.3548; K = np.exp(-(x**2 + y**2) / 2 / s**2); return (K / K.sum()).astype('f4')
def back(a, bad, n=200):
    """sky and noise in boxes of 53 arcsec"""
    b = np.where(bad, np.nan, a); ny, nx = max(1, round(b.shape[0] / n)), max(1, round(b.shape[1] / n)); ey, ex = np.linspace(0, b.shape[0], ny + 1).astype(int), np.linspace(0, b.shape[1], nx + 1).astype(int); m = np.full((ny, nx), np.nan); v = m.copy()
    for i in range(ny):
        for j in range(nx):
            t = b[ey[i]:ey[i + 1], ex[j]:ex[j + 1]][::2, ::2]; t = t[np.isfinite(t)]
            if t.size < 500: continue
            for _ in range(4): c = np.median(t); q = 1.4826 * np.median(abs(t - c)); t = t[abs(t - c) < 3 * q]
            m[i, j] = 2.5 * np.median(t) - 1.5 * t.mean(); v[i, j] = t.std()
    up = lambda z: zoom(np.where(np.isfinite(z), z, np.nanmedian(z)), (b.shape[0] / ny, b.shape[1] / nx), order=1, mode='nearest', grid_mode=True)[:b.shape[0], :b.shape[1]]; return up(m).astype('f4'), up(v).astype('f4')
def smap(d, sd, mask, fw):
    K = ker(fw); iv = np.where(mask, 0, 1 / sd**2).astype('f4'); N = fftconvolve(np.where(mask, 0, d) * iv, K, mode='same'); W = fftconvolve(iv, K**2, mode='same'); full = (K**2).sum() / np.median(sd)**2; ok = W > .4 * full; fl = np.where(ok, N / np.maximum(W, 1e-30), 0); sn = np.where(ok, N / np.sqrt(np.maximum(W, 1e-30)), np.nan); g = sn[np.isfinite(sn)][::7]; c = np.median(g); s = max(1., 1.4826 * np.median(abs(g - c))); return fl.astype('f4'), ((sn - c) / s).astype('f4'), np.where(ok, s / np.sqrt(np.maximum(W, 1e-30)), np.inf).astype('f4')
k = KEYS[0]; e = Exp(k); assert e.C, 'no pixels'
c = max(e.C, key=lambda c: (lambda x, y: min(x, y, c.a.shape[1] - x, c.a.shape[0] - y))(*map(float, c.pix(e.ra, e.dec)))); x, y = [int(round(float(v))) for v in c.pix(e.ra, e.dec)]; a_, b_ = c.sky([x, x + 400, x], [y, y, y + 400]); ewx = abs(a_[1] - a_[0]) * e.cd > abs(b_[1] - b_[0]); hx, hy = (HE, HN) if ewx else (HN, HE); hx, hy = int(hx / P), int(hy / P)
i0, i1, j0, j1 = max(0, y - hy), min(c.a.shape[0], y + hy), max(0, x - hx), min(c.a.shape[1], x + hx); yy, xx = np.mgrid[i0:i1, j0:j1]; R, D = c.sky(xx, yy); R = R - c.off[0] / 3600 / e.cd; D = D - c.off[1] / 3600; EE = ((R - e.ra) * e.cd * 3600).astype('f4'); NN = ((D - e.dec) * 3600).astype('f4'); del xx, yy; gc.collect(); raw = c.a[i0:i1, j0:j1].copy(); bad = c.bad[i0:i1, j0:j1].copy(); fw = c.fw * P; zp = c.zp; bg, sd = back(raw, bad); d = np.where(bad, 0, raw - bg); e.C = []; del c; gc.collect(); O = {}
for x_ in OT:
    o = load(x_, False)
    if o is None or not np.isfinite(o.zp): continue
    b2, s2 = back(o.a, o.bad); dd = np.where(o.bad, 0, o.a - b2); u, v = o.pix(R + o.off[0] / 3600 / e.cd, D + o.off[1] / 3600); g = map_coordinates(o.bad.astype('f4'), [v, u], order=1, cval=1.) < .01
    if g.mean() > .03: sc = 10**(-.4 * (o.zp - zp + srch.REL[e.f] - srch.REL[x_['filt']])); O.setdefault(x_['key'], []).append((np.where(g, map_coordinates(dd, [v, u], order=1, cval=0.) * sc, 0).astype('f4'), g, float(np.median(s2)) * sc, x_['filt']))
    del o, u, v, dd, b2, s2; gc.collect()
Q = [(key, sum(q[0] for q in L), np.any([q[1] for q in L], 0), L[0][2], L[0][3]) for key, L in O.items()]; del O; T = np.zeros(d.shape, 'f4'); W = np.zeros(d.shape, 'f4')
for _, t, g, s, _ in Q: T += t / s**2; W += g / s**2
Ks = ker(fw); num = fftconvolve(T, Ks, mode='same'); den = np.sqrt(np.maximum(fftconvolve(W, Ks**2, mode='same'), 1e-30)); s_ = np.where(W > 0, num / den, 0); q_ = s_[W > 0][::5]; s_ = s_ / max(1., 1.4826 * np.median(abs(q_ - np.median(q_)))); fix = maximum_filter(s_ > 3.5, 7); M = bad | fix | (W == 0); del T, W, num, den, s_, fix; gc.collect(); reg = e.chi(EE, NN) < LIM
print('%s %s width of stars %.2f", other nights %d, region masked %.0f%%, whole cut %.0f%%, cut E %.0f to %.0f N %.0f to %.0f' % (k, e.f, fw, len(Q), 100 * M[reg].mean(), 100 * M.mean(), EE.min(), EE.max(), NN.min(), NN.max()), flush=True); cand = []; dep = {}
WW = [w or fw for w in W4 if not w or w > fw]
for w in WW:
    fl, sn, fe = smap(d, sd, M, w); dep[w] = zp - 2.5 * np.log10(5 * np.median(fe[np.isfinite(fe)])); m = np.nan_to_num(sn, nan=-9); pk = (m == maximum_filter(m, int(2 * w / P) | 1)) & (m >= 5); C = []
    for i, j in zip(*np.where(pk)):
        mag = float(zp - 2.5 * np.log10(max(fl[i, j], 1e-9))); C.append((dict(w=float(w), e=float(EE[i, j]), n=float(NN[i, j]), sn=float(m[i, j]), mag=mag, ra=float(R[i, j]), dec=float(D[i, j]), v=[], why=[] if R4[e.f][0] <= mag <= R4[e.f][1] else ['mag']), i, j, float(fl[i, j])))
    if any(not q['why'] for q, *_ in C):
        for key, t, g, s, f in Q:
            _, a, b = smap(t, np.full(t.shape, s, 'f4'), M | ~g, w)
            for q, i, j, F in C:
                if np.isfinite(a[i, j]) and F >= 5 * b[i, j]: q['v'].append((round(float(a[i, j]), 1), key[4:], f))
    for q, *_ in C:
        q['v'].sort(reverse=True)
        if q['why']: continue
        if len(q['v']) < 2: q['why'].append('few images')
        elif q['v'][0][0] >= 3.5: q['why'].append('there on other nights')
    cand += [q for q, *_ in C]
ok = [q for q in cand if not q['why']]; ins = [q for q in cand if e.chi(q['e'], q['n']) < LIM]; rng = np.random.default_rng(3); N = hit = 0; ph = rng.uniform(0, 2 * np.pi, 80); U = (e.L @ (np.sqrt(LIM * rng.random(80)) * np.array([np.cos(ph), np.sin(ph)]))).T; e0, e1, n0_, n1_ = EE.min(), EE.max(), NN.min(), NN.max()
for _ in range(200000):
    o = (rng.uniform(e0, e1), rng.uniform(n0_, n1_)); p = U + o
    if e.chi(*o) < 24 or ((p[:, 0] > e0) & (p[:, 0] < e1) & (p[:, 1] > n0_) & (p[:, 1] < n1_)).mean() < .9: continue
    N += 1; hit += any(e.chi(q['e'], q['n'], o) < LIM for q in ok)
    if N == 200: break
print('   limits', {round(a, 1): round(float(b), 2) for a, b in dep.items()}, 'peaks', len(cand), 'passing on the cut', len(ok), 'in the region', len(ins), 'passing', sum(not q['why'] for q in ins), '| shifted regions passing %d of %d' % (hit, N), flush=True)
for q in ins:
    if not q['why'] or q['why'][0] != 'mag' or q['mag'] > 18.5: print('   FWHM %.1f E %.1f N %.1f S/N %.1f mag %.2f %s' % (q['w'], q['e'], q['n'], q['sn'], q['mag'], 'PASS' if not q['why'] else q['why']), 'RA %.6f Dec %.6f' % (q['ra'], q['dec']), q['v'][:4])
rec = {}; PER = int(os.environ.get('PER7', 3)); ROUNDS = int(os.environ.get('R7', 6))
for f0 in (4., 10.):
    for m0 in (19.8, 20.3, 20.8, 21.3):
        mm = m0 + srch.REL[e.f] - srch.REL['i']; k_ = n_ = 0
        for rd in range(ROUNDS):
            Z = []; tries = 0; t = np.zeros(raw.shape, 'f4')
            while len(Z) < PER and tries < 500:
                tries += 1; z = e.L @ rng.normal(size=2)
                if e.chi(*z) < LIM and all(np.hypot(*(z - v)) > 25 for v in Z): Z.append(z)
            for z in Z: t += 10**(-.4 * (mm - zp)) * P**2 * np.exp(-((EE - z[0])**2 + (NN - z[1])**2) / 2 / (f0 / 2.3548)**2) / (2 * np.pi * (f0 / 2.3548)**2)
            bg1, sd1 = back(raw + t, bad); d1 = np.where(bad, 0, raw + t - bg1); got = np.zeros(len(Z), bool)
            for w in WW[1:]:
                fl, sn, fe = smap(d1, sd1, M, w); good = (np.nan_to_num(sn, nan=-9) >= 5) & (fl <= 10**(-.4 * (R4[e.f][0] - BRIGHT * (m0 < 20.4) - zp))) & (fl >= 10**(-.4 * (R4[e.f][1] - zp)))
                for u, z in enumerate(Z): got[u] |= bool((good & (np.hypot(EE - z[0], NN - z[1]) < max(2., f0 / 2))).any())
                if got.all(): break
            k_ += got.sum(); n_ += len(Z)
        rec['FWHM %.0f %s %.1f' % (f0, e.f, mm)] = '%d of %d' % (k_, n_)
    print('   artificial broad sources found', rec, flush=True)
json.dump(dict(inside=ins, passing=ok, shifted=[hit, N], limits={str(a): float(b) for a, b in dep.items()}, masked=float(M[reg].mean()), injected=rec), open(f'/home/user/pairE_data/res7_{k}.json', 'w'), indent=1, default=float); print('peak GB %.2f' % (resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1e6))
