"""False-peak estimate: negative peaks of the same filter in whole SDSS frames, where no real source can make them."""
import sys, json; import measure3 as M; from measure3 import *
import os; B = os.path.dirname(os.path.abspath(__file__)); M.S = B; R = json.load(open(B + '/measured.json')); seen = set(); out = {}
for r in R:
    if r['name'] in seen or not r.get('star_fwhm_arcsec'): continue
    seen.add(r['name']); d, bad = M.load(r | dict(ra=r['place'][0], dec=r['place'][1]))[:2]; d = np.ascontiguousarray(d, dtype=np.float32); bk = sep.Background(d, mask=bad, bw=96, bh=96); im = np.where(bad, 0, d - bk.back()); sig = r['star_fwhm_arcsec'] / 2.3548 / r['pixel_scale_arcsec']
    mf = gaussian_filter(im, sig); ok = ~bad; med = np.median(mf[ok]); no = 1.4826 * np.median(abs(mf[ok] - med)); sn = -(mf - med) / no; ok[:30] = 0; ok[-30:] = 0; ok[:, :30] = 0; ok[:, -30:] = 0
    n = [int(((sn == maximum_filter(sn, 5)) & (sn >= t) & ok).sum()) for t in (3.5, 4.5, 5.0)]; fr = np.pi * 25 ** 2 / (ok.sum() * r['pixel_scale_arcsec'] ** 2); out[r['name']] = dict(negative_peaks_3p5_4p5_5=n, per_region_5=round(n[2] * fr, 3)); print(r['name'], out[r['name']])
json.dump(out, open(B + '/negative_peaks.json', 'w'), indent=1)
