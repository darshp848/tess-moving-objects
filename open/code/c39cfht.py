"""C39 in four CFHT exposures of 4 February 2022 at the place of open/pred/C39.md. Fixed sources: Pan-STARRS DR2 stack detections (MAST)."""
import sys, os, json, csv, io, warnings, numpy as np; warnings.filterwarnings('ignore')
sys.path.insert(0, os.environ['R'] + '/code'); import decam, sep; from astropy.io import fits; from astropy.wcs import WCS; from scipy.ndimage import gaussian_filter, maximum_filter
class Img(decam.Chip):
    def __init__(s, f, ccd):
        h = fits.open(f); x = h[ccd]; d = x.data.astype(np.float32).copy(order='C'); s.name = f; s.h = h[0].header; s.h1 = x.header; s.w = WCS(x.header); s.bad = ~np.isfinite(d) | (d <= 1) | (d > 6e4); b = sep.Background(d, mask=s.bad, bw=64, bh=64); s.a = d - b.back(); s.a[s.bad] = 0; s.rms = b.globalrms; s.exp = 40.15; s.sc = abs(np.linalg.det(s.w.pixel_scale_matrix))**.5 * 3600
        o = sep.extract(s.a, 8., err=s.rms, mask=s.bad); k = (o['flag'] == 0) & (o['peak'] > 15 * s.rms) & (o['peak'] < 4e4) & (o['a'] / o['b'] < 1.25); r = np.sqrt(o['a'] * o['b'])[k]; m = np.percentile(r[r > 1], 30); st = o[k][abs(r / m - 1) < .25][:80]; F = [s.fit(q['x'], q['y']) for q in st]; s.sig = float(np.median([q['sig'] for q in F if q])); s.fwhm = s.sig * 2.355 * s.sc
        s.G = gaussian_filter(s.a, s.sig); g = s.G[~s.bad][::37]; s.sd = 1.4826 * np.median(abs(g - np.median(g))); s.sn = (s.G - np.median(g)) / s.sd; s.sn[s.bad] = np.nan; s.flux1 = 1 / (4 * np.pi * s.sig**2)
RA, DE = 112.19911, 17.68175
def ps1():
    f = 'ps1.csv'
    if not os.path.exists(f):
        r = decam.requests.get('https://catalogs.mast.stsci.edu/api/v0.1/panstarrs/dr2/stack.csv', params={'ra': RA, 'dec': DE, 'radius': .12, 'pagesize': 50000, 'columns': '[raStack,decStack,gPSFMag,rPSFMag,iPSFMag,nDetections]'}, headers=decam.UA, timeout=100); open(f, 'w').write(r.text)
    R = list(csv.DictReader(open(f))); print('PS1 stack rows', len(R)); return np.array([[float(r['raStack']), float(r['decStack']), *(float(r[k] or -999) for k in ('gPSFMag', 'rPSFMag', 'iPSFMag'))] for r in R if r.get('raStack')])
P = ps1(); I = [Img(f'{k}.fits', 'ccd39') for k in ('2701570p', '2701571p', '2701572p', '2701573p')]; from scipy.spatial import cKDTree; c = np.cos(np.radians(DE)); xyP = np.c_[(P[:, 0] - RA) * c, P[:, 1] - DE] * 3600; T = cKDTree(xyP); L = []
for C in I:
    # tie to PS1 stars and zero point (r)
    pk = np.argwhere((np.nan_to_num(C.sn, nan=-9) == maximum_filter(np.nan_to_num(C.sn, nan=-9), 5)) & (np.nan_to_num(C.sn, nan=-9) >= 4.5)); r = C.w.all_pix2world(pk[:, ::-1], 0); xy = np.c_[(r[:, 0] - RA) * c, r[:, 1] - DE] * 3600; sn = C.sn[pk[:, 0], pk[:, 1]]; b = sn > 40; d, j = T.query(xy[b], distance_upper_bound=2.5); g = np.isfinite(d); off = np.median(xyP[j[g]] - xy[b][g], 0); xy += off; d, j = T.query(xy, distance_upper_bound=1.); ok = np.isfinite(d) & (sn > 30) & (sn < 400); m = P[np.minimum(j, len(P) - 1), 3]; ok &= (m > 15) & (m < 22); C.zp = np.median(m[ok] + 2.5 * np.log10(sn[ok] * C.sd / C.flux1 / C.exp)); mag = C.zp - 2.5 * np.log10(sn * C.sd / C.flux1 / C.exp); C.off = off
    w = [C.fit(x, y) for y, x in pk] if False else None; L.append((xy, sn, mag, np.isfinite(d), pk)); print(C.name, 'fwhm %.2f' % C.fwhm, 'zp %.2f' % C.zp, 'lim5 %.2f' % (C.zp - 2.5 * np.log10(5 * C.sd / C.flux1 / C.exp)), 'offset', off.round(2), 'sources', len(xy), 'without PS1 match', (~np.isfinite(d)).sum())
np.savez('cat.npz', **{f'{n}{i}': v for i, l in enumerate(L) for n, v in zip(('xy', 'sn', 'mag', 'fix', 'pk'), l)})
# the orbit asks for this motion, arcsec per exposure step
rate = np.array(json.load(open('rate.json'))); print('motion between exposures', rate); B = L[0][0]; n = 0
Ts = [cKDTree(l[0]) for l in L]; V = np.array([[70**2, 0], [0, 12**2]])
for i in np.where(~L[0][3])[0]:
    f = [Ts[k].query(B[i] + rate * k)[0] for k in (1, 2, 3)]; j = [Ts[k].query(B[i] + rate * k)[1] for k in (1, 2, 3)]; hit = [a < .5 for a in f]
    if sum(hit) < 2: continue
    q = B[i]; e = np.array(json.load(open('ell.json'))); chi = q @ np.linalg.solve(e, q)
    if chi > 14: continue
    s = [I[0].fit(L[0][4][i][1], L[0][4][i][0])]; st = [float(np.hypot(*(L[k][0][Ts[k].query(B[i])[1]] - B[i]))) for k in (1, 2, 3)]; track = [(L[k + 1][0][j[k]] - B[i]).round(2).tolist() if hit[k] else None for k in range(3)]; print('  at E %.1f N %.1f chi2 %.1f' % (*q, chi), 'S/N', L[0][1][i].round(1), [L[k + 1][1][j[k]].round(1) if hit[k] else None for k in range(3)], 'mag %.2f' % L[0][2][i], 'moves', track, 'width', s[0] and round(s[0]['sig'] / I[0].sig, 2)); n += 1
print(n, 'sources in the region without a Pan-STARRS source within 1 arcsec, seen in 3 or more exposures')
