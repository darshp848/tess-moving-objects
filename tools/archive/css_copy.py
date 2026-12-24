"""Do the December files of Mt Lemmon hold the pixels of another night? Compares the noise of the four images with all other images of the same field near one sky place.
python css_copy.py RA DEC YYYYMMDD"""
import sys, io, time, numpy as np, requests; from astropy.io import fits; from scipy.ndimage import median_filter
ra, de, day = float(sys.argv[1]), float(sys.argv[2]), sys.argv[3]; s = requests.Session()
for q in range(4):
    try: L = s.get('https://catch-api.astro.umd.edu/fixed', params=dict(ra=ra, dec=de, sources='catalina_lemmon', radius=2), timeout=90).json()['data']; break
    except Exception as e: print(repr(e)[:80]); time.sleep(3)
L = [v for v in L if v['edge_arcsec'] > 200] if L and 'edge_arcsec' in L[0] else L; me = [v for v in L if f'_{day}_' in v['product_id']]; fd = me[0]['product_id'].split('_')[-3]; L = [v for v in L if v['product_id'].split('_')[-3] == fd]; print('field', fd, 'images', len(L), 'of the night', len(me)); D = []
for v in L:
    try:
        h = fits.open(io.BytesIO(s.get(v['cutout_url'], params=dict(ra=ra, dec=de, size='5.00arcmin', format='fits'), timeout=60).content)); a = [x for x in h if x.data is not None][0]; d = np.asarray(a.data, float); hd = a.header; d = d - median_filter(d, 9); m = 1.4826 * np.median(abs(d)); d = np.clip(d, -4 * m, 4 * m) / m; D.append((v['product_id'].split(':')[-1], d, hd.get('DATE-MID') or hd.get('DATE-OBS'), hd.get('MJD')))
    except Exception as e: print(v['product_id'][-30:], repr(e)[:80])
print('loaded', len(D), D[0][1].shape)
for n, d, t, mj in D:
    if f'_{day}_' not in n: continue
    r = []
    for n2, e, t2, _ in D:
        if n2 == n: continue
        b = -1
        for dx in range(-2, 3):
            for dy in range(-2, 3):
                x = d[5:180, 5:180]; y = e[5 + dy:180 + dy, 5 + dx:180 + dx]
                if x.shape == y.shape and x.size > 1000: b = max(b, float((x * y).mean() / np.sqrt((x * x).mean() * (y * y).mean())))
        r.append((round(b, 3), n2, t2))
    r.sort(reverse=True); print(n, t, mj, r[:5], 'median', np.median([q[0] for q in r]))
