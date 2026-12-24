"""T3: pair search in the two r exposures of 12 March 2018 (rule in review_e2_rules.txt)."""
import json, numpy as np, dec
from scipy.ndimage import maximum_filter
P = json.load(open('/root/work/rev2/pred9.json')); p1 = P['c4d_180312_060456 r']; p2 = P['c4d_180312_062843 r']; Ci = np.linalg.inv(np.array(p1['cov'])); c = np.cos(np.radians(p1['dec']))
SH = np.array([(p2['ra'] - p1['ra']) * c * 3600, (p2['dec'] - p1['dec']) * 3600]); print('predicted shift E N', SH.round(2), flush=True)
w, U = np.linalg.eigh(np.array(p1['cov'])); maj = U[:, 1] * np.sqrt(w[1])
pts = [(p1['ra'] + k * maj[0] / 3600 / c, p1['dec'] + k * maj[1] / 3600) for k in (-2.4, -1.2, 0, 1.2, 2.4)]; CC = {'c4d_180312_060456': set(), 'c4d_180312_062843': set()}
for ra, de in pts:
    L = dec.exposures(ra, de)
    for k in CC:
        if k in L: CC[k].add(L[k][:2])
print('CCDs', CC, flush=True)
def peaks(lay, cc, pc, thr=4.0):
    im = dec.Im(lay, cc); ny, nx = im.a.shape; x, y = im.xy(pc['ra'], pc['dec']); x = min(max(x, 750), nx - 750); y = min(max(y, 750), ny - 750); 
    try: im.tie(x, y)
    except Exception as e: print(cc, 'no Gaia tie:', str(e)[:60]); im.sig = float(np.median(im.stars(x, y)[:, 3]))
    off = getattr(im, 'off', (0, 0)); print(cc, 'exptime', im.exp, 'zero point', im.zp, im.ph.get('MAGZPT'), im.h.get('MAGZERO'), [k for k in list(im.ph.keys()) + list(im.h.keys()) if 'ZP' in k or 'ZERO' in k])
    M, x0, y0, bad, b, sd = im.sn(nx / 2, ny / 2, half=2100); pk = np.argwhere((M == maximum_filter(M, 7)) & (M >= thr)); ra, de = im.w.all_pix2world(pk[:, 1] + x0, pk[:, 0] + y0, 0); ra = ra - off[0] / 3600 / c; de = de - off[1] / 3600
    depth = im.zp - 2.5 * np.log10(5 * sd * 4 * np.pi * im.sig**2); print(cc, 'tie', np.round(off, 3), 'star sigma px %.2f' % im.sig, 'depth5 (header zero point) %.2f' % depth, 'peaks >= %.1f:' % thr, len(pk), 'mjd %.5f' % im.mjd, flush=True)
    def at(r, d, rad=3):
        px, py = im.w.all_world2pix(r + off[0] / 3600 / c, d + off[1] / 3600, 0); px = np.round(px - x0).astype(int); py = np.round(py - y0).astype(int); ok = (px >= rad) & (py >= rad) & (px < M.shape[1] - rad) & (py < M.shape[0] - rad); o = np.full(len(px), np.nan); g = np.full(len(px), True)
        for k in np.flatnonzero(ok): o[k] = M[py[k] - rad:py[k] + rad + 1, px[k] - rad:px[k] + rad + 1].max(); g[k] = bad[py[k] - rad:py[k] + rad + 1, px[k] - rad:px[k] + rad + 1].any()
        return o, g
    return dict(ra=ra, de=de, sn=M[pk[:, 0], pk[:, 1]], at=at, im=im)
A = [peaks(l, cc, p1) for l, cc in sorted(CC['c4d_180312_060456'])]; B = [peaks(l, cc, p2) for l, cc in sorted(CC['c4d_180312_062843'])]
def inreg(ra, de, pc): d = np.array([(ra - pc['ra']) * c * 3600, (de - pc['dec']) * 3600]); return np.einsum('in,ij,jn->n', d, Ci, d) <= 2.45**2
# coverage: grid over the ellipse, on unmasked pixels in both exposures
g = np.random.default_rng(3).multivariate_normal([0, 0], np.array(p1['cov']), 20000); g = g[np.einsum('ni,ij,nj->n', g, Ci, g) <= 2.45**2][:4000]; gra = p1['ra'] + g[:, 0] / 3600 / c; gde = p1['dec'] + g[:, 1] / 3600
okA = np.any([~q['at'](gra, gde, 1)[1] for q in A], 0); okB = np.any([~q['at'](gra + SH[0] / 3600 / c, gde + SH[1] / 3600, 1)[1] for q in B], 0); print('share of region usable: first %.2f second %.2f both %.2f' % (okA.mean(), okB.mean(), (okA & okB).mean()), flush=True)
def atany(Q, ra, de): return np.nanmax([q['at'](ra, de)[0] for q in Q], 0) if len(ra) else np.array([])
def search(sh, lab, thr=5.0, show=True):
    out = []
    for a in A:
        s = (a['sn'] >= thr) & inreg(a['ra'], a['de'], p1); ra, de, sn = a['ra'][s], a['de'][s], a['sn'][s]
        if not len(ra): continue
        s2 = atany(B, ra, de)   # same place, second exposure: a fixed source shows here
        for k in range(len(ra)):
            for b in B:
                dE = (b['ra'] - ra[k]) * c * 3600 - sh[0]; dN = (b['de'] - de[k]) * 3600 - sh[1]; j = np.flatnonzero((np.hypot(dE, dN) <= 0.9) & (b['sn'] >= thr))
                for i in j:
                    back = atany(A, np.array([b['ra'][i]]), np.array([b['de'][i]]))[0]   # place of the second, in the first exposure
                    out.append(dict(ra1=float(ra[k]), de1=float(de[k]), sn1=float(sn[k]), ra2=float(b['ra'][i]), de2=float(b['de'][i]), sn2=float(b['sn'][i]), miss=float(np.hypot(dE[i], dN[i])), first_place_in_second=float(s2[k]), second_place_in_first=float(back)))
    clean = [o for o in out if not (o['first_place_in_second'] >= 3.5) and not (o['second_place_in_first'] >= 3.5)]
    print(lab, 'threshold', thr, ': pairs', len(out), 'of them moving (nothing at the other place):', len(clean), flush=True)
    if show:
        for o in clean: print('   ', json.dumps({k: round(v, 5) for k, v in o.items()}))
    return clean
nA = sum(int(((a['sn'] >= 5) & inreg(a['ra'], a['de'], p1)).sum()) for a in A); print('peaks >= 5 inside the region, first exposure:', nA)
R = search(SH, 'PREDICTED shift'); search(-SH, 'control: reversed shift'); search(np.array([-SH[1], SH[0]]), 'control: shift turned +90'); search(np.array([SH[1], -SH[0]]), 'control: shift turned -90')
search(SH, 'for information, predicted shift', 4.0); search(-SH, 'for information, reversed', 4.0, False)
json.dump(R, open('/root/work/rev2/t3.json', 'w'))
