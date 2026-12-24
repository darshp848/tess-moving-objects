"""look4.py KEY [KEY ...]: search for a spread-out source, entry of 17:5x in m_pairE_rules.txt."""
import sys; from look3 import *
from scipy.ndimage import map_coordinates, maximum_filter; from scipy.signal import fftconvolve
W4 = (0, 2.5, 4., 6.); HB = 105.; R4 = dict(i=(20., 22.5), z=(20., 22.5), r=(20.5, 22.6), g=(21.2, 23.4)); P = srch.P
def ker(f): k = int(np.ceil(f / P * 1.3)); y, x = np.mgrid[-k:k + 1, -k:k + 1]; s = f / P / 2.3548; K = np.exp(-(x**2 + y**2) / 2 / s**2); return (K / K.sum()).astype('f4')
def smap(d, sd, mask, fw):
    """matched-filter flux and scaled S/N for a Gaussian of FWHM fw; a pixel counts only if at least 40% of the kernel weight is unmasked"""
    K = ker(fw); iv = np.where(mask, 0, 1 / sd**2).astype('f4'); N = fftconvolve(np.where(mask, 0, d) * iv, K, mode='same'); W = fftconvolve(iv, K**2, mode='same'); full = (K**2).sum() / np.median(sd)**2; ok = W > .4 * full; fl = np.where(ok, N / np.maximum(W, 1e-30), 0); sn = np.where(ok, N / np.sqrt(np.maximum(W, 1e-30)), np.nan); g = sn[np.isfinite(sn)][::7]; c = np.median(g); s = max(1., 1.4826 * np.median(abs(g - c))); return fl, (sn - c) / s, np.where(ok, s / np.sqrt(np.maximum(W, 1e-30)), np.inf)
for k in KEYS:
    e = Exp(k); best = None
    for c in e.C:
        x, y = map(float, c.pix(e.ra, e.dec))
        if -20 < x < c.a.shape[1] + 20 and -20 < y < c.a.shape[0] + 20: best = c
    c = best
    if c is None: print(k, 'place not on a CCD'); continue
    H = int(HB / P); x, y = [int(round(float(v))) for v in c.pix(e.ra, e.dec)]; i0, i1, j0, j1 = max(0, y - H), min(c.a.shape[0], y + H), max(0, x - H), min(c.a.shape[1], x + H); yy, xx = np.mgrid[i0:i1, j0:j1]; R, D = c.sky(xx, yy); R = R - c.off[0] / 3600 / e.cd; D = D - c.off[1] / 3600; EE = ((R - e.ra) * e.cd * 3600).astype('f4'); NN = ((D - e.dec) * 3600).astype('f4'); d = c.d[i0:i1, j0:j1]; sd = c.sd[i0:i1, j0:j1]; bad = c.bad[i0:i1, j0:j1]; O = {}; e.C = [c]
    for x_ in OT:                                                       # other nights on this grid, scaled to this exposure's zero point and band
        o = load(x_, False)
        if o is None or not np.isfinite(o.zp): continue
        u, v = o.pix(R + o.off[0] / 3600 / e.cd, D + o.off[1] / 3600); g = map_coordinates(o.bad.astype('f4'), [v, u], order=1, cval=1.) < .01
        if g.mean() > .03: sc = 10**(-.4 * (o.zp - c.zp + srch.REL[e.f] - srch.REL[x_['filt']])); t = np.where(g, map_coordinates(o.d, [v, u], order=1, cval=0.), 0) * sc; O.setdefault(x_['key'], []).append((t.astype('f4'), g, float(np.median(o.sd)) * sc, x_['filt']))
        del o, u, v; gc.collect()
    Q = []
    for key, L in O.items(): t = sum(q[0] for q in L); g = np.any([q[1] for q in L], 0); Q.append((key, t, g, L[0][2], L[0][3]))
    T = np.zeros(d.shape, 'f4'); W = np.zeros(d.shape, 'f4')
    for _, t, g, s, _ in Q: T += t / s**2; W += g / s**2
    fw = c.fw * P; Ks = ker(fw); num = fftconvolve(T, Ks, mode='same'); den = np.sqrt(np.maximum(fftconvolve(W, Ks**2, mode='same'), 1e-30)); s_ = np.where(W > 0, num / den, 0); q_ = s_[W > 0][::5]; s_ = s_ / max(1., 1.4826 * np.median(abs(q_ - np.median(q_)))); fix = maximum_filter(s_ > 3.5, 7); M = bad | fix | (W == 0); del T, W, num, den; reg = e.chi(EE, NN) < LIM
    print('%s %s width of stars %.2f", other nights %d, region masked (fixed light, bad pixels) %.0f%%, whole cut %.0f%%' % (k, e.f, fw, len(Q), 100 * M[reg].mean(), 100 * M.mean()), flush=True); cand = []; dep = {}; OM = {}
    def oth(w):
        if w not in OM: OM[w] = [(key, f, *[z.astype('f4') for z in smap(t, np.full(t.shape, s, 'f4'), M | ~g, w)[1:]]) for key, t, g, s, f in Q]
        return OM[w]
    for w0 in W4:
        w = w0 or fw
        if w0 and w0 < fw: continue
        fl, sn, fe = smap(d, sd, M, w); dep[w] = c.zp - 2.5 * np.log10(5 * np.median(fe[np.isfinite(fe)])); m = np.nan_to_num(sn, nan=-9); pk = (m == maximum_filter(m, int(2 * w / P) | 1)) & (m >= 5)
        for i, j in zip(*np.where(pk)):
            mag = float(c.zp - 2.5 * np.log10(max(fl[i, j], 1e-9))); q = dict(w=float(w), e=float(EE[i, j]), n=float(NN[i, j]), sn=float(m[i, j]), mag=mag, ra=float(R[i, j]), dec=float(D[i, j]), why=[]); q['why'] += [] if R4[e.f][0] <= mag <= R4[e.f][1] else ['mag']
            if not q['why']:
                v = [(round(float(a[i, j]), 1), key, f) for key, f, a, b in oth(w) if np.isfinite(a[i, j]) and fl[i, j] >= 5 * b[i, j]]; q['v'] = sorted(v, reverse=True)
                if len(v) < 2: q['why'].append('few images')
                elif v[0][0] >= 3.5: q['why'].append('there on other nights')
            cand.append(q)
    ok = [q for q in cand if not q['why']]; ins = [q for q in cand if e.chi(q['e'], q['n']) < LIM]; rng = np.random.default_rng(3); N = hit = 0
    for _ in range(20000):
        o = rng.uniform(-HB * .85, HB * .85, 2)
        if e.chi(*o) < 24: continue
        N += 1; hit += any(e.chi(q['e'], q['n'], o) < LIM for q in ok)
        if N == 200: break
    print('   limits', {round(a, 1): round(float(b), 2) for a, b in dep.items()}, 'peaks', len(cand), 'passing on the cut', len(ok), 'in the region', len(ins), 'passing', sum(not q['why'] for q in ins), '| shifted regions passing %d of %d' % (hit, N))
    for q in ins: print('   FWHM %.1f E %.1f N %.1f S/N %.1f mag %.2f %s' % (q['w'], q['e'], q['n'], q['sn'], q['mag'], 'PASS' if not q['why'] else q['why']), 'RA %.6f Dec %.6f' % (q['ra'], q['dec']), q.get('v', [])[:4])
    rec = {}; g0 = 4. / P / 2.3548; ok_ = oth(4.) if False else 0
    for m0 in (20.8, 21.3):
        mm = m0 + srch.REL[e.f] - srch.REL['i']; k_ = n_ = 0
        for rd in range(12):
            z = e.L @ rng.normal(size=2)
            while e.chi(*z) >= LIM: z = e.L @ rng.normal(size=2)
            t = 10**(-.4 * (mm - c.zp)) * P**2 * np.exp(-((EE - z[0])**2 + (NN - z[1])**2) / 2 / (4. / 2.3548)**2) / (2 * np.pi * (4. / 2.3548)**2); n_ += 1; got = False
            for w in (2.5, 4., 6.):
                if w < fw: continue
                fl, sn, fe = smap(d + t, sd, M, w); b = (np.hypot(EE - z[0], NN - z[1]) < 2.) & (np.nan_to_num(sn, nan=-9) >= 5) & (c.zp - 2.5 * np.log10(np.maximum(fl, 1e-9)) <= R4[e.f][1])
                if b.any(): got = True; break
            k_ += got
        rec['%.1f' % mm] = '%d of %d' % (k_, n_)
    print('   artificial spread-out sources (FWHM 4") found', rec, flush=True); json.dump(dict(inside=ins, passing=ok, shifted=[hit, N], limits={str(a): float(b) for a, b in dep.items()}, masked=float(M[reg].mean()), injected=rec), open(f'/home/user/pairE_data/res4_{k}.json', 'w'), indent=1, default=float); del Q, OM; gc.collect()
print('peak GB %.2f' % (resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1e6))
