"""C28 on 1 February 2020 g: search in the long, thin region (the same rule), and the same region moved."""
import numpy as np, os, json, decam, orbfit, cloud
from c28 import C, s8, dec
from comet_wide import wide
from scipy.ndimage import maximum_filter
f0 = orbfit.fit(C, s8 + dec); e = [q for q in json.load(open(os.environ['OPEN_WORK'] + '/C28_years2.json')) if '200201' in q['image']][0]; m = e['mjd'] + e['exptime'] / 172800; c = max(e['chips'], key=lambda c: c[3]); I = decam.Chip(f'decam-{c[1]}-{c[0]}', c[2] - .13); W, k, sw = wide(I); w = orbfit.where(f0, [m], ['decam'], n=4000)[0]; R = []
for q in decam.refs_for(w[0], w[1], e['mjd'], 'g', 3)[0]: D = decam.Chip(q[0]); R.append((D, wide(D)[0]))
cd = np.cos(np.radians(w[1])); X = np.c_[(w[4] - w[0]) * cd, w[5] - w[1]] * 3600; E = np.linalg.inv(np.cov(X.T) + np.eye(2) * .1); print('place %.5f %.5f sigma %.1f x %.1f' % w[:4])
B = orbfit.where(orbfit.fit(C, s8 + dec + [(58528.141291 + 45 / 86400, 132.077921, -20.520941, .3, 'decam')], f0['p']), [m, 58538.219965 + 15 / 86400], ['decam'] * 2, n=1500); print('with the wide source of 14 Feb 2019: 1 Feb 2020 at %.5f %.5f (%.1f x %.1f); 24 Feb 2019 at %.5f %.5f (%.1f x %.1f)' % (*B[0][:4], *B[1][:4])); L = []
for nm, M, ref in (('star', I.sn, 0), ('wide', W, 1)):
    S = np.nan_to_num(M, nan=-9); pk = np.argwhere((S == maximum_filter(S, 5 if not ref else 11)) & (S >= 4.5)); r = I.w.all_pix2world(pk[:, ::-1], 0); d = np.c_[(r[:, 0] - w[0]) * cd, r[:, 1] - w[1]] * 3600
    for (j, i), (a, b), (x, y) in zip(pk, r, d):
        if abs(x) > 420 or abs(y) > 420: continue
        o = []
        for D, WD in R:
            u, v = D.pix([a], [b])[0]; my, mx = D.a.shape
            if 12 < u < mx - 12 and 12 < v < my - 12: t = (WD if ref else D.sn)[int(v) - 3:int(v) + 4, int(u) - 3:int(u) + 4]; o.append(float(np.nanmax(t)) if np.isfinite(t).any() else 99)
        if o and max(o) < 3.5: g = I.fit(i, j); L.append((nm, float(S[j, i]), a, b, x, y, g['sig'] / I.sig if g else None, np.round(o, 1).tolist(), I.zp - 2.5 * np.log10(S[j, i] * (sw * 4 * np.pi * k * k if ref else I.sd / I.flux1) / I.exp)))
for l in L:
    q = np.array(l[4:6]); chi = q @ E @ q
    if chi < 14: print('  ', l[0], 'S/N %.1f mag %.2f RA %.5f Dec %.5f off %.1f %.1f chi2 %.1f' % (l[1], l[8], *l[2:6], chi), 'width', l[6] and round(l[6], 2), 'others', l[7])
G = np.array([l[4:6] for l in L if l[1] >= 5 and (l[6] is None or l[6] > .7)]); rng = np.random.default_rng(1); print('free sources on the part searched', len(G), '; moved regions with one: %.3f' % np.mean([(np.einsum('ni,ij,nj->n', G - o, E, G - o) < 11.8).any() for o in rng.uniform(-300, 300, (1000, 2))]))
x, y = I.pix([B[0][0]], [B[0][1]])[0]; print('S/N at the sharper place, star and wide filter, within 1.5 arcsec:', [round(float(np.nanmax(M[int(y) - 6:int(y) + 7, int(x) - 6:int(x) + 7])), 1) for M in (I.sn, W)])
