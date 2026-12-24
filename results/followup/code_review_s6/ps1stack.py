import sys, json, os, numpy as np, warnings; warnings.filterwarnings('ignore')
from astropy.io import fits; from astropy.wcs import WCS
from scipy.ndimage import gaussian_filter, map_coordinates, maximum_filter
L = json.load(open('/home/user/data/fu/review_s6/misc/ps1list.json')); D = '/home/user/data/fu/review_s6/ps1/'; FILT = os.environ.get('FILT', 'griz')
LAM = np.arange(0.448 - 0.25, 0.448 + 0.2501, 0.001); PERP = np.arange(-40, 40.01, .5); num = np.zeros((len(LAM), len(PERP))); den = np.zeros_like(num); per = []
for r in L:
    f = D + r['file'].split('/')[-1].replace('.fits', '.cut.fits')
    if not os.path.exists(f) or r['filt'] not in FILT: continue
    h = fits.open(f)[0]; d = h.data.astype(float); hd = h.header; w = WCS(hd)
    if 'BSOFTEN' in hd: a_ = 2.5 / np.log(10); d = hd['BOFFSET'] + hd['BSOFTEN'] * 2 * np.sinh(d / a_)
    ok = np.isfinite(d)
    if ok.mean() < .3: continue
    fw = hd.get('CHIP.SEEING', 4.8); fw = fw if 2.5 < fw < 10 else 4.8; sig = fw / 2.355; med = np.nanmedian(d); a = np.where(ok, d - med, 0.)
    wt = gaussian_filter(ok.astype(float), sig); F = gaussian_filter(a, sig) * 4 * np.pi * sig**2; F[wt < .9] = np.nan
    n = 1.4826 * np.nanmedian(np.abs(F - np.nanmedian(F))); sn = F / n; bad = maximum_filter(np.nan_to_num(np.abs(sn), nan=99) > 6, 7); F[bad] = np.nan
    zp = hd['FPA.ZP'] + 2.5 * np.log10(hd['EXPTIME']); sc = 10**(-.4 * (zp - 25.)); F = F * sc; n = n * sc
    lam = np.array(r['lam']); ra = np.interp(LAM, lam, r['ra']); de = np.interp(LAM, lam, r['dec']); cd = np.cos(np.radians(de.mean())); tE = (r['ra'][-1] - r['ra'][0]) * cd; tN = r['dec'][-1] - r['dec'][0]; nr = np.hypot(tE, tN); pE, pN = -tN / nr, tE / nr
    RA = ra[:, None] + PERP[None, :] * pE / 3600 / cd; DE = de[:, None] + PERP[None, :] * pN / 3600; px, py = w.all_world2pix(RA.ravel(), DE.ravel(), 0)
    v = map_coordinates(np.nan_to_num(F, nan=1e30), [py, px], order=1, mode='constant', cval=1e30).reshape(RA.shape); g = np.abs(v) < 1e20
    num += np.where(g, v, 0) / n**2; den += g / n**2; per.append((r['mjd'], r['filt'], n, 25 - 2.5 * np.log10(5 * n), float(g[len(LAM) // 2, len(PERP) // 2])))
SN = num / np.sqrt(np.maximum(den, 1e-30)); SN[den <= 0] = 0; np.savez(f'/home/user/data/fu/review_s6/misc/ps1stack_{FILT}.npz', SN=SN, num=num, den=den, lam=LAM, perp=PERP)
import collections; print('warps used', len(per), collections.Counter(p[1] for p in per), 'covering the central place', int(sum(p[4] for p in per)), 'median single 5-sigma depth by filter', {f: round(float(np.median([p[3] for p in per if p[1] == f])), 2) for f in set(p[1] for p in per)}, 'nights', len(set(int(p[0]) for p in per)))
wts = np.array([1 / p[2]**2 for p in per]); print('largest weight of one image', round(wts.max() / wts.sum(), 3), 'map rms', round(float(SN.std()), 3))
wl, wp = 0.056, 6.0; res = []
for i in range(-4, 5):
    for j in range(-6, 7):
        a = (np.abs(LAM - 0.448 - i * wl) <= wl / 2)[:, None] & (np.abs(PERP - j * wp) <= wp / 2)[None, :]; s = np.where(a, SN, -99); k = np.unravel_index(s.argmax(), s.shape); res.append((i, j, float(s.max()), float(LAM[k[0]]), float(PERP[k[1]]), float(num[k] / den[k]) if den[k] > 0 else 0))
t = [x for x in res if x[0] == 0 and x[1] == 0][0]; c = np.array([x[2] for x in res if abs(x[0]) > 1 or abs(x[1]) > 1]); nb = [round(x[2], 2) for x in res if max(abs(x[0]), abs(x[1])) == 1]
print('TARGET window: S/N', round(t[2], 2), 'at family value', round(t[3], 3), 'cross', t[4], 'mag (mixed filters)', round(25 - 2.5 * np.log10(max(t[5], 1e-9)), 2)); print('controls', len(c), 'median', round(float(np.median(c)), 2), 'max', round(float(c.max()), 2), 'number >= target', int((c >= t[2]).sum()), ' the 8 neighbours', nb)
