import json, numpy as np, cfht
from scipy.ndimage import gaussian_filter, map_coordinates
log = print
B = {o: cfht.solve(o, lambda *a: None) for o in ['1118978', '1118979', '1119092', '1119093', '1119094', '1119102', '1119104']}
PS = 0.2; g = np.arange(-8, 8.01, PS); E, N = np.meshgrid(g, g)
def samp(b, e, n, ref=None):
    """image of exposure b (counts/s scaled to zero point 30) at offsets e,n from the predicted place of exposure ref (default: its own)"""
    if ref is not None:
        dE, dN = cfht.tan(ref['ra'], ref['de'], b['ra'], b['de']); e = e + dE; n = n + dN
    x = b['A'][0][0] * e + b['A'][0][1] * n + b['A'][0][2]; y = b['A'][1][0] * e + b['A'][1][1] * n + b['A'][1][2]
    v = map_coordinates(b['d'] - b['med'], [y, x], order=3, cval=np.nan); zp = b['zp'] + b['k'] * (b['airmass'] - 1)
    return v / b['expt'] * 10**(-0.4 * (zp - 30))
def fwhm(b):
    S = b['stars']; d = b['d'] - b['med']; out = []
    for x, y, f in S[np.argsort(-S[:, 2])][5:60]:
        xi, yi = int(round(x)), int(round(y))
        if xi < 10 or yi < 10 or xi > d.shape[1] - 11 or yi > d.shape[0] - 11: continue
        c = d[yi - 8:yi + 9, xi - 8:xi + 9]
        if c.max() > 30000 or c.max() < 300: continue
        yy, xx = np.mgrid[-8:9, -8:9]; w = np.clip(c, 0, None); m2 = (w * ((xx - (x - xi))**2 + (yy - (y - yi))**2)).sum() / w.sum() / 2; out.append(2.3548 * np.sqrt(m2) * 0.187)
    return float(np.median(out))
for o, b in B.items(): b['fw'] = fwhm(b); log(o, b['filt'], 'second-moment FWHM arcsec', round(b['fw'], 2))
def show(m, title, step=2):
    log(title); c = len(g) // 2; k = int(4 / PS)
    for row in m[c + k:c - k - 1:-step]: log('   ' + ' '.join(f'{v:5.1f}' for v in row[c - k:c + k + 1:step][::-1]))   # north up, east left
def smooth_sn(img):
    s = gaussian_filter(np.nan_to_num(img), 1.5 / PS / 2.3548 * 2.0); ns = 1.4826 * np.nanmedian(np.abs(s - np.nanmedian(s))); return (s - np.nanmedian(s)) / ns, ns
res = {}
for night, exps, tmpl in (('2009-09-20 g', ['1118978', '1118979'], ['1119092', '1119093', '1119094']), ('2009-09-21 g', ['1119092', '1119093', '1119094'], ['1118978', '1118979'])):
    acc = []
    for o in exps:
        b = B[o]; a = samp(b, E, N); t = np.nanmean([samp(B[p], E, N, ref=b) for p in tmpl], axis=0); acc.append(a - t)
    dm = np.nanmean(acc, axis=0); sn, ns = smooth_sn(dm); j = np.unravel_index(np.nanargmax(np.where(np.hypot(E, N) < 6, sn, -9)), sn.shape)
    log(f'\n{night}: mean of {len(exps)} exposures minus the other night at the same sky place. Highest S/N within 6": {sn[j]:.1f} at E {E[j]:+.1f} N {N[j]:+.1f}; lowest {np.nanmin(np.where(np.hypot(E, N) < 6, sn, 9)):.1f}')
    show(sn, f'   difference S/N, +-4" at 0.4" steps, north up, east left, centre = predicted place')
    # flux in 1.2" radius aperture on the difference at the peak
    r = np.hypot(E - E[j], N - N[j]); ap = r <= 1.2; sky = np.nanmedian(dm[(r > 3) & (r < 5)]); fl = np.nansum(dm[ap] - sky) * (PS / 0.187)**2 * 1.0; res[night] = dict(sn=float(sn[j]), E=float(E[j]), N=float(N[j]))
    # centroid on the difference
    w = np.clip(np.nan_to_num(dm - sky), 0, None) * (r <= 1.0); res[night]['cE'] = float((w * E).sum() / w.sum()); res[night]['cN'] = float((w * N).sum() / w.sum())
    mag = 30 - 2.5 * np.log10(max(fl, 1e-9)); res[night]['mag_ap1.2'] = float(mag); log('   centroid E, N:', round(res[night]['cE'], 2), round(res[night]['cN'], 2), ' aperture mag (r 1.2", no aperture correction):', round(mag, 2))
json.dump(res, open('cfht_diff.json', 'w'), indent=1)
# shift between the nights: observed centroid offsets from the predicted places should agree
a, b = res['2009-09-20 g'], res['2009-09-21 g']; log('\nshift test: offset from prediction night 1', (round(a['cE'], 2), round(a['cN'], 2)), 'night 2', (round(b['cE'], 2), round(b['cN'], 2)), 'difference', round(float(np.hypot(a['cE'] - b['cE'], a['cN'] - b['cN'])), 2), 'arcsec')
log('\n--- variant: night 2 with template 1118979 only (1118978 is defective at that sky place) ---')
acc = []
for o in ['1119092', '1119093', '1119094']:
    b = B[o]; a = samp(b, E, N); t = samp(B['1118979'], E, N, ref=b); acc.append(a - t)
    t8 = samp(B['1118978'], E, N, ref=b); log(o, 'template 1118978 at this place: min', float(np.nanmin(t8)), 'nan share', float(np.isnan(t8).mean()), ' template 1118979: nan share', float(np.isnan(t).mean()))
dm = np.nanmean(acc, axis=0); sn, ns = smooth_sn(dm); j = np.unravel_index(np.nanargmax(np.where(np.hypot(E, N) < 6, sn, -9)), sn.shape)
log(f'night 2 minus 1118979: highest S/N within 6": {sn[j]:.1f} at E {E[j]:+.1f} N {N[j]:+.1f}; lowest {np.nanmin(np.where(np.hypot(E, N) < 6, sn, 9)):.1f}')
r = np.hypot(E - E[j], N - N[j]); sky = np.nanmedian(dm[(r > 3) & (r < 5)]); w = np.clip(np.nan_to_num(dm - sky), 0, None) * (r <= 1.0); cE, cN = float((w * E).sum() / w.sum()), float((w * N).sum() / w.sum())
fl = np.nansum(dm[r <= 1.2] - sky) * (PS / 0.187)**2; log('centroid', round(cE, 2), round(cN, 2), 'mag', round(30 - 2.5 * np.log10(fl), 2))
res['2009-09-21 g, template 1118979'] = dict(sn=float(sn[j]), cE=cE, cN=cN, mag=float(30 - 2.5 * np.log10(fl)))
# direct-image centroids per exposure at the peak nearest (1.8, 0.8), for astrometry
out = []
for o, b in B.items():
    a = samp(b, E, N); r0 = np.hypot(E - 1.8, N - 0.8); m = r0 < 1.2; jj = np.nanargmax(np.where(m, gaussian_filter(np.nan_to_num(a), 2), -9)); e0, n0 = E.flat[jj], N.flat[jj]; r = np.hypot(E - e0, N - n0); sky = np.nanmedian(a[(r > 3) & (r < 5)]); w = np.clip(np.nan_to_num(a - sky), 0, None) * (r <= 0.8)
    cE, cN = float((w * E).sum() / w.sum()), float((w * N).sum() / w.sum()); cd = np.cos(np.radians(b['de'])); out.append(dict(exp=o, filt=b['filt'], jd_utc_mid=b['jd'], ra=b['ra'] + cE / 3600 / cd, dec=b['de'] + cN / 3600, dE=cE, dN=cN, rms=b['rms'], nstars=b['nmatch']))
    log(o, b['filt'], f"jd {b['jd']:.5f} source at E {cE:+.2f} N {cN:+.2f} from prediction -> RA {out[-1]['ra']:.6f} Dec {out[-1]['dec']:+.6f}")
json.dump(out, open('cfht_astrometry.json', 'w'), indent=1); json.dump(res, open('cfht_diff.json', 'w'), indent=1)
