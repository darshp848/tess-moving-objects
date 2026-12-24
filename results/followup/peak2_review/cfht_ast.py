import numpy as np, json
exec(open('cfht_diff.py').read().split("res = {}")[0].replace("for o, b in B.items(): b['fw'] = fwhm(b); log(o, b['filt'], 'second-moment FWHM arcsec', round(b['fw'], 2))", ""))
from scipy.optimize import least_squares
out = []
def gfit(img, e0, n0):
    m = np.hypot(E - e0, N - n0) <= 1.0
    r = lambda p: (p[0] * np.exp(-((E[m] - p[1])**2 + (N[m] - p[2])**2) / 2 / p[3]**2) + p[4] - img[m])
    q = least_squares(r, [np.nanmax(img[m]), e0, n0, 0.45, 0.], bounds=([0, e0 - 0.8, n0 - 0.8, 0.25, -5], [1e4, e0 + 0.8, n0 + 0.8, 0.9, 5])); return q.x
for o in ['1118978', '1118979', '1119092', '1119093', '1119094', '1119102', '1119104']:
    b = B[o]; a = samp(b, E, N); night1 = o.startswith('11189')
    if night1: a = a - np.nanmean([samp(B[p], E, N, ref=b) for p in ['1119092', '1119093', '1119094']], axis=0)   # remove the star 1.5" away with the other night
    p = gfit(np.nan_to_num(a), 1.8, 0.8); cd = np.cos(np.radians(b['de']))
    out.append(dict(exp=o, filt=b['filt'][0], jd=b['jd'], ra=float(b['ra'] + p[1] / 3600 / cd), dec=float(b['de'] + p[2] / 3600), dE=float(p[1]), dN=float(p[2]), fwhm=float(2.3548 * p[3]), peak=float(p[0]), rms_stars=b['rms'], nstars=b['nmatch'], differenced=night1))
    print(o, b['filt'][0], f"jd {b['jd']:.5f} E {p[1]:+.3f} N {p[2]:+.3f} fwhm {2.3548*p[3]:.2f} peak {p[0]:.1f} -> {out[-1]['ra']:.6f} {out[-1]['dec']:+.6f}")
json.dump(out, open('cfht_astrometry.json', 'w'), indent=1)
