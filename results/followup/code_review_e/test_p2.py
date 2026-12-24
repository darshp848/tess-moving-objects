"""Claim 2 unused image: c4d_190808_005533 i, next to a saturated star. Rule in review_e_rules.txt."""
import sys, json, numpy as np; sys.path.insert(0, '/root/work/rev'); import dec
from scipy.ndimage import gaussian_filter, map_coordinates
p = {q['im']: q for q in json.load(open('/root/work/rev/pred13_p2.json'))['p2']}['c4d_190808_005533']; im = dec.Im('ls-dr10', 'decam-883910-N24'); ra, de = p['ra'], p['dec']; x, y = im.xy(ra, de); ny, nx = im.a.shape
print('place pixel x %.1f y %.1f of %d x %d, mjd %.5f band %s' % (x, y, nx, ny, im.mjd, im.band)); t = im.tie(x, y); off = im.off; c = np.cos(np.radians(de)); x, y = im.xy(ra + off[0] / 3600 / c, de + off[1] / 3600); print('tie', t, 'place in image frame x %.1f y %.1f' % (x, y))
h = 100; x0, y0 = int(x) - h, int(y) - h; b = im.a[y0:y0 + 2 * h + 1, x0:x0 + 2 * h + 1].copy(); sat = im.h.get('SATURATE', 5e4); bad = ~np.isfinite(b) | (b == 0); print('saturation level %.0f; pixels above 0.8 saturation in box: %d; zero or nan pixels: %d' % (sat, (b > 0.8 * sat).sum(), bad.sum()))
iy, ix = np.indices(b.shape); d = np.hypot(ix + x0 - x, iy + y0 - y); print('within 1.5 px of the place: values', np.round(b[d < 1.5], 0).tolist(), 'bad', bad[d < 1.5].sum()); print('max within 20 px %.0f; background median %.0f' % (np.nanmax(b[d < 20]), np.nanmedian(b)))
# star centre: centroid of the wings (pixels between 5% and 50% of saturation above background), iterated symmetric centre
med = np.nanmedian(b); g = np.where(bad, np.nan, b - med); m = (d < 40) & (g > 0.02 * sat); cx = np.nansum(ix[m] * 1.) / m.sum(); cy = np.nansum(iy[m] * 1.) / m.sum()
def resid(cx, cy):
    rx = 2 * cx - ix; ry = 2 * cy - iy; rot = map_coordinates(np.nan_to_num(g, nan=0.), [ry, rx], order=1, cval=0.); rb = map_coordinates(np.isnan(g).astype(float), [ry, rx], order=1, cval=1.) > 0.01; return np.where(np.isnan(g) | rb | (g > 0.5 * sat) | (rot > 0.5 * sat), np.nan, g - rot)
best = None
for dx in np.arange(-3, 3.01, 0.25):
    for dy in np.arange(-3, 3.01, 0.25):
        r = resid(cx + dx, cy + dy); ds = np.hypot(ix - cx - dx, iy - cy - dy); s = np.nanmedian(abs(r[(ds > 6) & (ds < 30)]))
        if best is None or s < best[0]: best = (s, cx + dx, cy + dy)
s, cx, cy = best; r = resid(cx, cy); ds = np.hypot(ix - cx, iy - cy); px, py = x - x0, y - y0; dist = np.hypot(px - cx, py - cy); print('star centre in box %.2f %.2f; the place is %.2f arcsec from it, direction (dx %.1f, dy %.1f px)' % (cx, cy, dist * 0.2626, px - cx, py - cy))
sig = im.sig; R = np.nan_to_num(r, nan=0.); G = gaussian_filter(R, sig) * 4 * np.pi * sig**2; W = gaussian_filter((~np.isnan(r)).astype(float), sig)
def val(u, v, rad=1.9):
    q = np.hypot(ix - u, iy - v) <= rad; k = np.argmax(np.where(q, G, -1e9)); return G.ravel()[k], W.ravel()[k], ix.ravel()[k], iy.ravel()[k]
f0, w0, ux, uy = val(px, py); th0 = np.arctan2(py - cy, px - cx); ring = []
for k in range(1, 36):
    th = th0 + 2 * np.pi * k / 36
    if abs(k - 18) <= 1: continue    # mirror place
    u, v = cx + dist * np.cos(th), cy + dist * np.sin(th); f, w, *_ = val(u, v)
    if w > 0.9: ring.append(f)
ring = np.array(ring); mu = np.median(ring); sd = 1.48 * np.median(abs(ring - mu)); fm, wm, *_ = val(2 * cx - px, 2 * cy - py)
print('flux at the place (best within 0.5 arcsec) %.0f, good-pixel share %.2f; ring places used %d: median %.0f, robust scatter %.0f; mirror place %.0f' % (f0, w0, len(ring), mu, sd, fm))
if len(ring) >= 8 and sd > 0:
    print('S/N on ring noise %.1f; magnitude %.2f; 5-sigma ring depth %.2f (header zero point %.3f); offset of the peak from the place %.2f arcsec' % ((f0 - mu) / sd, im.zp - 2.5 * np.log10(max(f0 - mu, 1e-9)), im.zp - 2.5 * np.log10(5 * sd), im.zp, np.hypot(ux - px, uy - py) * 0.2626))
np.save('/root/work/rev/p2_resid.npy', r)
