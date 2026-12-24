"""Positions of the ZTF nights that pass, with errors from copies of the star shape put into the same stack. python ztfpos.py s17|p4"""
import sys, json, numpy as np, ztf1night as Z
from scipy.ndimage import shift
nm = sys.argv[1]; R0 = '../../results/archive/'; Fx = {r['night']: r for r in json.load(open(R0 + nm + '_ztf_fixed.json')) if r['passes']}; N = {r['night']: r for r in json.load(open(R0 + nm + '_ztf_nights.json'))}; rng = np.random.default_rng(3); P = []
for k, r in Fx.items():
    q = N[k]; fw = q['fwhm_map']; sg = fw / 2.355; w = np.exp(-.5 * ((np.mgrid[-12:13, -12:13] * Z.G) ** 2).sum(0) / sg ** 2); e = []
    from scipy.ndimage import gaussian_filter
    for t in range(4000):                                   # white noise seen through the same matched map, source at the measured S/N at a random sub-pixel place
        if t % 400 == 0:
            n = gaussian_filter(rng.standard_normal((400, 400)), sg / 2 ** .5 / Z.G); n /= n.std()
        y0, x0 = rng.integers(12, 388, 2); fy, fx = rng.uniform(-.5, .5, 2); g = np.mgrid[-4:5, -4:5]; m = r['sn'] * np.exp(-.5 * (((g[0] - fy) ** 2 + (g[1] - fx) ** 2) * Z.G ** 2) / sg ** 2) + n[y0 - 4:y0 + 5, x0 - 4:x0 + 5]; j, l = np.unravel_index(m.argmax(), m.shape)
        if not (0 < j < 8 and 0 < l < 8): continue
        dx = .5 * (m[j, l - 1] - m[j, l + 1]) / (m[j, l - 1] - 2 * m[j, l] + m[j, l + 1]); dy = .5 * (m[j - 1, l] - m[j + 1, l]) / (m[j - 1, l] - 2 * m[j, l] + m[j + 1, l]); e.append(((l - 4 + dx - fx) * Z.G, (j - 4 + dy - fy) * Z.G))
    s = np.std(e, 0); s = np.hypot(s, .06); P.append(dict(image='ztf-night-%s-%s' % (k, q['filt']), images=q['images'], key='one-night stack of %d ZTF difference images' % q['n'], jd_mid=q['jd_mid'], utc=q['utc'], site='I41', ra=r['ra'], dec=r['dec'], sig=[float(v) for v in s], snr=r['sn'], width=r['width'], filt=q['filt'], per_image=q['per_image'], use=True)); print(P[-1]['image'], q['utc'][:19], f"{r['ra']:.6f} {r['dec']:+.6f} +- {s[0]:.3f} {s[1]:.3f} S/N {r['sn']:.1f}")
A = [p for p in json.load(open(R0 + nm + '_positions.json')) if not p['image'].startswith('ztf-')] + P; A.sort(key=lambda p: p['jd_mid']); json.dump(A, open(R0 + nm + '_positions.json', 'w'), indent=0)
