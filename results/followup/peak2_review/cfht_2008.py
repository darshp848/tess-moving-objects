import numpy as np, json, cfht
from scipy.ndimage import map_coordinates
B = {}
for o in ['1038341', '1038342', '1038343']:
    try:
        b = cfht.solve(o, print)
        if b is not None: B[o] = b
    except Exception as e: print(o, 'failed', repr(e)[:300])
PS = 0.2; g = np.arange(-6, 6.01, PS); E, N = np.meshgrid(g, g)
def samp(b, e, n):
    x = b['A'][0][0] * e + b['A'][0][1] * n + b['A'][0][2]; y = b['A'][1][0] * e + b['A'][1][1] * n + b['A'][1][2]; return map_coordinates(b['d'] - b['med'], [y, x], order=3, cval=np.nan)
def ap(b, e, n, rad=0.75):
    x = b['A'][0][0] * e + b['A'][0][1] * n + b['A'][0][2]; y = b['A'][1][0] * e + b['A'][1][1] * n + b['A'][1][2]; d = b['d']
    yy, xx = np.mgrid[int(y) - 30:int(y) + 31, int(x) - 30:int(x) + 31]; ok = (yy >= 0) & (xx >= 0) & (yy < d.shape[0]) & (xx < d.shape[1]); r = np.hypot(xx - x, yy - y) * 0.187
    c = np.where(ok, d[np.clip(yy, 0, d.shape[0] - 1), np.clip(xx, 0, d.shape[1] - 1)], np.nan); ann = (r > 3) & (r < 5.5) & ok; sky = np.nanmedian(c[ann]); sg = 1.4826 * np.nanmedian(np.abs(c[ann] - sky)); m = (r <= rad) & ok
    fl = np.nansum(c[m] - sky); zp = b['zp'] + b['k'] * (b['airmass'] - 1); return fl / (sg * np.sqrt(m.sum())), (-2.5 * np.log10(fl / b['expt']) + zp if fl > 0 else None)
res = []
for o, b in B.items():
    a = samp(b, E, N); s, m = ap(b, 0., 0.); r = np.hypot(E, N); w = np.clip(np.nan_to_num(a - np.nanmedian(a)), 0, None) * (r <= 0.8); cE, cN = (w * E).sum() / w.sum(), (w * N).sum() / w.sum()
    # controls: same aperture at 200 places 4 to 30 arcsec away
    rng = np.random.default_rng(3); ctl = []
    for _ in range(300):
        th = rng.uniform(0, 2 * np.pi); rr = rng.uniform(4, 30); q = ap(b, rr * np.cos(th), rr * np.sin(th))
        if np.isfinite(q[0]): ctl.append(q[0])
    ctl = np.array(ctl); print(f"{o} {b['filt']} jd {b['jd']:.5f} rms {b['rms']:.2f}\" ({b['nmatch']} stars): at the predicted place S/N {s:.1f}, mag {m}, centroid offset E {cE:+.2f} N {cN:+.2f}; controls {len(ctl)}: median {np.median(ctl):.1f}, share above {np.mean(ctl >= s):.3f}")
    c = len(g) // 2; print('    +-1.6" cut, 0.4" steps, north up east left:'); 
    for jj in range(c + 8, c - 9, -2): print('     ' + ' '.join(f'{a[jj, ii]:6.0f}' for ii in range(c + 8, c - 9, -2)))
    res.append(dict(exp=o, filt=b['filt'], jd=b['jd'], sn=float(s), mag=m, cE=float(cE), cN=float(cN), control_share_above=float(np.mean(ctl >= s)), ra=b['ra'], dec=b['de'], rms=b['rms'], nstars=b['nmatch']))
json.dump(res, open('cfht_2008.json', 'w'), indent=1)
