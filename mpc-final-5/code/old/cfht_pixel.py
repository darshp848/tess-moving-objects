"""Same detector pixel in other exposures of the night, cross-talk and bright stars. cfht_pixel.py DLDIR OUT.json"""
import sys, json, glob, numpy as np, sep, warnings; warnings.filterwarnings('ignore')
from astropy.io import fits; from astropy.wcs import WCS; from scipy.ndimage import gaussian_filter
X = {'602494': (1409.83, 1386.76), '602495': (1411.01, 1384.43)}; out = {}
for f in sorted(glob.glob(sys.argv[1] + '/60249*p.fits.fz')):
    n = f.split('/')[-1][:6]; h = fits.open(f); p = h[0].header; a = h['chip03'].data.astype(np.float32); hd = h['chip03'].header; s = 1.5; b = sep.Background(a[4:4100, 5:2049].copy(order='C'), bw=96, bh=96); im = np.zeros_like(a); im[4:4100, 5:2049] = a[4:4100, 5:2049] - b.back(); g = gaussian_filter(im, s); r = g[1200:1580, 1220:1600]; sd = 1.4826 * np.median(abs(r - np.median(r))); d = dict(filter=str(p.get('FILTER') or hd.get('FILTER')), exptime=float(p.get('EXPTIME') or hd.get('EXPTIME')), object=str(p.get('OBJECT') or hd.get('OBJECT')))
    for k, (x, y) in X.items(): i, j = int(round(x)), int(round(y)); d['sn_at_pixel_of_' + k] = [round(float(g[j, i] / sd), 1), round(float(g[j - 4:j + 5, i - 4:i + 5].max() / sd), 1), round(float(a[j - 1:j + 2, i - 1:i + 2].mean() / np.median(a[j - 40:j + 41, i - 40:i + 41])), 4)]
    if n in X:                                      # saturated light at the same or mirrored place on the other chips
        x, y = X[n]; ct = []
        for e in h[1:]:
            q = e.data
            if q is None or q.shape != a.shape: continue
            for nm, xx in (('same', x), ('mirror', 2053 - x)):
                for ny, yy in (('same', y), ('mirror', 4103 - y)): i, j = int(round(xx)), int(round(yy)); v = float(np.nanmax(q[j - 4:j + 5, i - 4:i + 5])); med = float(np.nanmedian(q[j - 60:j + 61, i - 60:i + 61])); v > 3 * med + 3000 and ct.append((e.header.get('EXTNAME'), nm, ny, round(v), round(med)))
        d['bright_light_at_same_or_mirrored_pixel_other_chips'] = ct
        w = WCS(hd); d['wcs_center_other'] = [float(v) for v in w.all_pix2world(1024, 2048, 0)]
        sat = np.argwhere(gaussian_filter((a > 55000).astype(float), 3) > .3); d['saturated_nearest_px'] = float(np.hypot(sat[:, 0] - y, sat[:, 1] - x).min()) if len(sat) else None
        d['column_row_check'] = dict(column_median_minus_sky=round(float(np.median(im[1200:1580, int(round(x))])), 2), row=round(float(np.median(im[int(round(y)), 1220:1600])), 2), sd_pix=round(float(1.4826 * np.median(abs(im[1200:1580, 1220:1600]))), 2))
    out[n] = d; print(n, json.dumps(d), flush=True)
json.dump(out, open(sys.argv[2], 'w'), indent=1)
