"""A34, September 2018: sources of all chips. Saves S/q/s34/CHIP.npz (sources) and keeps the S/N maps for the test on other nights. link34a.py K N"""
import os, sys, json, numpy as np, imgs, tie; from scipy.ndimage import maximum_filter; from concurrent.futures import ThreadPoolExecutor
S = os.environ['S']; os.makedirs(S + '/q/s34', exist_ok=True); L = json.load(open(S + '/q/c34.json')); L.sort(key=lambda o: ('grz'.index(o['band']) != 1, -o['share'])); k, n = int(sys.argv[1]), int(sys.argv[2]); L = L[k::n]; pool = ThreadPoolExecutor(2)
def dl(o):
    for a in ('image', 'dq'):
        try: imgs.chipfile(a, f"decam-{o['ex']}-{o['ccd']}")
        except Exception as e: return repr(e)[:80]
F = {id(o): pool.submit(dl, o) for o in L}
for o in L:
    nm = f"decam-{o['ex']}-{o['ccd']}"; f = f'{S}/q/s34/{nm}.npz'
    if os.path.exists(f): continue
    e = F[id(o)].result()
    try:
        if e: raise RuntimeError(e)
        C = imgs.Chip(nm, o['zp'] - .13); tie.prepare(C, None, 60); Z = np.nan_to_num(C.sn, nan=-9); p = np.argwhere((Z == maximum_filter(Z, 5)) & (Z >= 5) & (Z < 60)); p = p[(p[:, 0] > 12) & (p[:, 0] < Z.shape[0] - 12) & (p[:, 1] > 12) & (p[:, 1] < Z.shape[1] - 12)]; R = []
        for y, x in p:
            m = tie.measure(C, x, y, o['band'])
            if m and np.hypot(m['x'] - x, m['y'] - y) < 2.5: R.append([m['ra'], m['dec'], m['sn'], m['mag'], m['width'], m['ratio'], max(m['rms']), m['x'], m['y']])
        lim = C.zp - 2.5 * np.log10(5 * C.sd / C.flux1 / C.exp); M = maximum_filter(Z, footprint=np.hypot(*np.mgrid[-4:5, -4:5]) <= 3.9)      # highest S/N within 1.0 arcsec
        c = np.array([C.sky(x, y) for x, y in ((0, 0), (Z.shape[1], 0), (Z.shape[1], Z.shape[0]), (0, Z.shape[0]))]); np.savez(f, R=np.array(R), M=np.where(np.isnan(C.sn), -9, M).astype('f2'), wcs=C.w.to_header_string(), B=C.B, d0=C.d0, shape=Z.shape, mjd=C.mjd, lim=lim, band=o['band'], corners=c); print(nm, o['band'], 'sources', len(R), 'lim5 %.2f fwhm %.2f gaia %d' % (lim, C.fwhm, C.nt), flush=True)
        for a in ('image', 'dq'): os.remove(f'{imgs.IMG}{nm}.{a}.fits')
    except Exception as x: print(nm, 'FAILED', repr(x)[:120], flush=True)
print('done')
