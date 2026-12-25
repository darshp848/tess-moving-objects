"""Exposures of all years (Legacy Surveys DR11 DECam table) that hold the places of a fitted orbit. No image is opened.
years.py OBS.json NO OUT.json [maxsigma arcsec] ; OBS = [[mjd, ra, dec, err, site], ...]"""
import sys, os, json, numpy as np, cloud, orbfit
from astropy.io import fits
CAT = os.environ['OPEN_CAT']
def table():
    f = CAT + '/lite.npz'
    if not os.path.exists(f):
        d = fits.open(CAT + '/decam-dr11.fits', memmap=True)[1].data; np.savez(f, mjd=np.asarray(d['mjd_obs']), ra=np.asarray(d['ra']), dec=np.asarray(d['dec']))
    return np.load(f)
def tan(D, i, ra, de):
    r0, d0 = np.radians(D['crval1'][i]), np.radians(D['crval2'][i]); r, d = np.radians(ra), np.radians(de); c = np.sin(d0) * np.sin(d) + np.cos(d0) * np.cos(d) * np.cos(r - r0)
    x = np.degrees(np.cos(d) * np.sin(r - r0) / c); y = np.degrees((np.cos(d0) * np.sin(d) - np.sin(d0) * np.cos(d) * np.cos(r - r0)) / c); M = np.linalg.inv([[D['cd1_1'][i], D['cd1_2'][i]], [D['cd2_1'][i], D['cd2_2'][i]]]); return M[0, 0] * x + M[0, 1] * y + D['crpix1'][i], M[1, 0] * x + M[1, 1] * y + D['crpix2'][i]
def ell(P):
    ra, de = P[4], P[5]; c = np.cos(np.radians(de[0])); return np.c_[((ra - ra[0] + 180) % 360 - 180) * c, de - de[0]] * 3600
def find(f, lo=56200., hi=60600., step=4., smax=4000., log=print):
    T = table(); m, r, d = T['mjd'], T['ra'], T['dec']; g = np.arange(lo, hi + step, step); P = orbfit.where(f, list(g), [None] * len(g), n=60); a = np.unwrap([p[0] for p in P], period=360); b = np.array([p[1] for p in P]); s = np.array([p[2] for p in P])
    ok = (m > lo) & (m < hi); q = np.where(ok)[0]; ra = np.interp(m[q], g, a); de = np.interp(m[q], g, b); sg = np.interp(m[q], g, s); w = np.minimum(3 * sg / 3600, 1.5) + .18; k = q[(np.hypot(((r[q] - ra + 180) % 360 - 180) * np.cos(np.radians(de)), d[q] - de) < w) & (sg < smax)]
    if not len(k): return []
    D = fits.open(CAT + '/decam-dr11.fits', memmap=True)[1].data; R = D[np.sort(k)]; out = {}; u = sorted({round(float(x), 6) for x in R['mjd_obs']})
    W = dict(zip(u, orbfit.where(f, [x + .0005 for x in u], ['decam'] * len(u), n=600)))
    N = {n: np.asarray(R[n]).astype(float) for n in ('crval1', 'crval2', 'crpix1', 'crpix2', 'cd1_1', 'cd1_2', 'cd2_1', 'cd2_2', 'width', 'height', 'exptime', 'sig1', 'fwhm', 'ccdzpt')}
    for i in range(len(R)):
        t = round(float(R['mjd_obs'][i]), 6); p = W[t]; x, y = tan(N, i, p[4], p[5]); on = (x > 8) & (x < N['width'][i] - 8) & (y > 8) & (y < N['height'][i] - 8)
        if on.mean() < .02: continue
        e = out.setdefault(t, dict(mjd=t, exptime=float(N['exptime'][i]), filt=str(R['filter'][i]), image=str(R['image_filename'][i]).split('/')[-1], ra=round(p[0], 6), dec=round(p[1], 6), sig=[round(p[2], 1), round(p[3], 2)], depth5=round(float(22.5 - 2.5 * np.log10(5 * N['sig1'][i] * np.sqrt(4 * np.pi) * N['fwhm'][i] / 2.355)), 2) if N['sig1'][i] > 0 else None, chips=[], share=0.)); e['chips'].append([str(R['ccdname'][i]), int(R['expnum'][i]), round(float(N['ccdzpt'][i]), 3), round(float(on.mean()), 3)]); e['share'] = round(e['share'] + float(on.mean()), 3)
    return [out[t] for t in sorted(out)]
if __name__ == '__main__':
    obs = [tuple([*o[:4], np.array(o[4]) if isinstance(o[4], list) else o[4]]) for o in json.load(open(sys.argv[1]))]; C = cloud.Cloud(sys.argv[2], n=4000, span=80); f = orbfit.fit(C, obs); print('chi2 %.1f p %.3f' % (f['chi'], f['prob']), f['el'], 'residuals', f['res']); X = np.percentile([list(orbfit.orbit.elements(*C.m.state(orbfit.draws(f, 500)))[k]) for k in ('a', 'e', 'i', 'r', 'q')], [2.5, 50, 97.5], axis=1); print('a e i r q', X.round(2).tolist())
    L = find(f, smax=float(sys.argv[4]) if len(sys.argv) > 4 else 4000.); json.dump(L, open(sys.argv[3], 'w'), indent=0)
    for e in L: print(e['mjd'], e['filt'], e['exptime'], 'lim', e['depth5'], 'place', e['ra'], e['dec'], 'sigma', e['sig'], 'share', e['share'], e['image'][:20], [c[0] for c in e['chips']])
