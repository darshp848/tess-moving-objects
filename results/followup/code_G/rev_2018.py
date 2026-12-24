"""Reviewer: p1 on 2018-07-13: the r image measured, and every other-night image at that sky place (worker E reports S/N 3.9 to 4.0 there on other nights; session G reports 1.9 at most)."""
import sys, json, numpy as np; sys.path.insert(0, __file__.rsplit('/', 1)[0]); import rev_pix as X
L = json.load(open('/root/work/g_rev/out/list.json')); out = '/root/work/g_rev/stamps'
for key, im, ra, de in (('p1 c4d_180713_035806 g', 'c4d_180713_035806', 290.010837, -38.829492), ('p1 c4d_180713_041303 r', 'c4d_180713_041303', 290.010501, -38.829518)):
    E = L[key]; me = E[im]; d = X.stamp(me['layer'], me['ccd'], ra, de, 'p1_' + im + '_self', out); sig = float(d['sig']); M = d['M']; sc = abs(np.linalg.det(M))**.5
    S, q, bad = X.snmap(d['s'], sig); iy, ix = np.indices(S.shape); r = np.hypot(ix - float(d['x']), iy - float(d['y'])) * sc; j = np.argmax(np.where(r < 2, S, -9)); py, px = np.unravel_index(j, S.shape); p = X.gfit(q, px, py, sig=sig)
    off = M @ np.array([p[1] - float(d['x']), p[2] - float(d['y'])]); print(key, 'S/N %.1f, offset from the listed place E %+.2f N %+.2f, width %.2f of the stars (%.2f px), chip x %s' % (S[py, px], off[0], off[1], (abs(p[3] * p[4]))**.5 / sig, sig, me['xy']), flush=True)
    for rad in (0.6, 1.0, 1.5):
        o = []
        for e, v in sorted(E.items()):
            if e[4:10] == im[4:10]: continue
            d2 = X.stamp(v['layer'], v['ccd'], ra, de, 'p1_' + im + '_oth_' + e, out)
            if d2 is None: continue
            s2 = float(d2['sig']) if np.isfinite(d2['sig']) else sig; S2, q2, b2 = X.snmap(d2['s'], s2); sc2 = abs(np.linalg.det(d2['M']))**.5; jy, jx = np.indices(S2.shape); m2 = np.hypot(jx - float(d2['x']), jy - float(d2['y'])) * sc2 < rad
            if m2.any(): o.append((e[4:10] + v['band'], round(float(S2[m2].max()), 1)))
        print('   other nights, highest S/N within %.1f arcsec:' % rad, ' '.join('%s %.1f' % x for x in o), '| max %.1f in %d images' % (max(x[1] for x in o), len(o)), flush=True)
