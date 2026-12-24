import json, numpy as np, cfht, sys
from scipy.ndimage import gaussian_filter, maximum_filter
log = print
B = {}
for o in cfht.EXP:
    try:
        b = cfht.solve(o, log)
        if b is not None: B[o] = b
    except Exception as e: log(o, 'failed', repr(e)[:200])
PS = 0.2; g = np.arange(-15, 15.01, PS); E, N = np.meshgrid(g, g)
F = json.load(open('final_orbit.json')); 
def snmap(b, e, n):
    """smoothed image sampled at offsets; noise from the same map"""
    d = b['d'] - b['med']; s = gaussian_filter(d, 1.7); b['_s'] = s
    x = b['A'][0][0] * e + b['A'][0][1] * n + b['A'][0][2]; y = b['A'][1][0] * e + b['A'][1][1] * n + b['A'][1][2]
    from scipy.ndimage import map_coordinates
    v = map_coordinates(s, [y, x], order=1, cval=np.nan); ns = 1.4826 * np.nanmedian(np.abs(v - np.nanmedian(v))); return (v - np.nanmedian(v)) / ns
def phot(b, e, n):
    x = b['A'][0][0] * e + b['A'][0][1] * n + b['A'][0][2]; y = b['A'][1][0] * e + b['A'][1][1] * n + b['A'][1][2]; d = b['d']
    yy, xx = np.mgrid[int(y) - 25:int(y) + 26, int(x) - 25:int(x) + 26]
    if yy.min() < 0 or xx.min() < 0 or yy.max() >= d.shape[0] or xx.max() >= d.shape[1]: return None
    r = np.hypot(xx - x, yy - y); c = d[yy, xx]; sky = np.median(c[(r > 14) & (r < 24)]); ssig = 1.4826 * np.median(np.abs(c[(r > 14) & (r < 24)] - sky)); ap = r <= 6.0
    fl = (c[ap] - sky).sum(); err = ssig * np.sqrt(ap.sum()); mag = -2.5 * np.log10(max(fl, 1e-9) / b['expt']) + b['zp'] + b['k'] * (b['airmass'] - 1)
    return fl / err, mag
res = []
ks = list(B)
for o in ks:
    b = B[o]; sn = snmap(b, E, N); night = int(b['jd'] - 0.5)
    others = [B[p] for p in ks if int(B[p]['jd'] - 0.5) != night and B[p]['filt'] == b['filt'] and abs(B[p]['jd'] - b['jd']) < 5]
    pk = (sn == maximum_filter(sn, 7)) & (sn > 5); js = np.argwhere(pk); rows = []
    for j in js:
        e, n = E[tuple(j)], N[tuple(j)]; o_sn = []
        for ob in others:
            dE, dN = cfht.tan(b['ra'], b['de'], ob['ra'], ob['de']); x = ob['A'][0][0] * (e + dE) + ob['A'][0][1] * (n + dN) + ob['A'][0][2]; y = ob['A'][1][0] * (e + dE) + ob['A'][1][1] * (n + dN) + ob['A'][1][2]
            p = phot(ob, e + dE, n + dN); o_sn.append(round(float(p[0]), 1) if p else None)
        p = phot(b, e, n); rows.append(dict(E=round(float(e), 2), N=round(float(n), 2), sn_map=round(float(sn[tuple(j)]), 1), ap_sn=round(float(p[0]), 1) if p else None, mag=round(float(p[1]), 2) if p else None, other_night_sn=o_sn))
    rows.sort(key=lambda r: np.hypot(r['E'], r['N'])); c = len(g) // 2
    log(f"\n{o} {b['filt']} jd {b['jd']:.5f} ccd {b['ext']} astrometry rms {b['rms']:.2f}\" ({b['nmatch']} Gaia stars). S/N at the exact place {sn[c, c]:.1f}. Peaks over 5 within 15\" (E, N from the predicted place):")
    for r in rows[:8]: log('   ', r)
    res.append(dict(exp=o, filt=b['filt'], jd=b['jd'], ext=b['ext'], rms=b['rms'], nmatch=b['nmatch'], ra=b['ra'], dec=b['de'], x0=b['x0'], y0=b['y0'], peaks=rows))
    np.save(f'dl_cfht/sn_{o}.npy', sn.astype('f4'))
json.dump(res, open('cfht_result.json', 'w'), indent=1)
