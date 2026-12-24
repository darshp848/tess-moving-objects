#!/usr/bin/env python3
"""Picture and radial profile of the ZTF stack centred on a TESS peak.
ztf_picture.py SECTOR CAM CCD X Y VX VY BTJD DIST OUT.png [DAYS]    centre = TESS place at the given distance, zero radial speed"""
import sys, os, io, re, json, numpy as np, concurrent.futures as cf, math
H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H, os.environ.get('LEAD_DIR', os.path.dirname(os.path.dirname(H)))]
import peak_check; from archives import ephem, exposures, get
from ztf_stack import NZ; from astropy.io import fits; from astropy.wcs import WCS; from scipy.ndimage import map_coordinates, gaussian_filter
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
a = sys.argv; sec, cam, ccd = map(int, a[1:4]); x, y, vx, vy, t0, dist = map(float, a[4:10]); days = float(a[11]) if len(a) > 11 else 13; HALF = 90
O, _ = peak_check.orbits(sec, cam, ccd, x, y, vx, vy, t0, dist * .98, dist * 1.02, 3)
el = min(O, key=lambda o: (abs(o[0] - dist), abs(o[1]['M'])))[1]; m = t0 + 56999.5; q = [o for o in O if abs(o[0] - dist) < .01]; el = q[len(q) // 2][1]
R = [r for r in exposures(el, m - days, m + days) if r['archive'] == 'ztf']; ra, dec, _ = ephem(el, [r['mjd'] for r in R], 'ztf')
g = np.arange(-HALF, HALF + 1.); E, N = np.meshgrid(g, g)
def one(i):
    r = R[i]; M = re.match(r'(ztf_(\d{4})(\d{4})(\d{6})_.*)_sciimg', r['image']); b = 'https://irsa.ipac.caltech.edu/ibe/data/ztf/products/sci/%s/%s/%s/%s' % (M[2], M[3], M[4], M[1])
    try:
        h = next(q for q in fits.open(io.BytesIO(get(b + '_scimrefdiffimg.fits.fz', dict(center=f'{ra[i]:.6f},{dec[i]:.6f}', size='220arcsec', gzip='false'), timeout=9, tries=6).content)) if q.data is not None and q.data.ndim == 2)
        d = h.data.astype(float); s = 10 ** (-.4 * (h.header['MAGZP'] - 25 - 0)) * 10 ** (.4 * NZ.get(r['filt'], 0)); d = (d - np.nanmedian(d)) * s
        X, Y = WCS(h.header).world_to_pixel_values(ra[i] + E / 3600 / math.cos(math.radians(dec[i])), dec[i] + N / 3600); v = map_coordinates(np.nan_to_num(d, nan=1e9), [Y, X], order=1, cval=1e9) / 1.012 ** 2
        v[abs(v) > 1e6] = np.nan; sd = 1.4826 * np.nanmedian(abs(v)); return (v, sd) if np.isfinite(v).mean() > .5 and sd > 0 else None
    except Exception as e: return None
with cf.ThreadPoolExecutor(6) as ex: Z = [z for z in ex.map(one, range(len(R))) if z]
V = np.array([z[0] for z in Z]); s = np.array([z[1] for z in Z]); k = s < 3 * np.median(s); V, s = V[k], s[k]
W = 1 / s ** 2; V[abs(V) > 5 * s[:, None, None]] = np.nan; w = np.where(np.isfinite(V), W[:, None, None], 0); S = np.nansum(np.nan_to_num(V) * w, 0) / w.sum(0)
if len(a) > 12: np.save(a[12], S)
fig, ax = plt.subplots(1, 4, figsize=(15, 4)); print(len(V), 'images')
for A, f in zip(ax, (1.2, 3, 6, 10)):
    G = gaussian_filter(S, f); n = 1.4826 * np.median(abs(G - np.median(G))); G = (G - np.median(G)) / n; A.imshow(G, origin='lower', extent=[-HALF, HALF, -HALF, HALF], vmin=-4, vmax=6, cmap='gray'); A.plot(0, 0, 'r+'); c = HALF
    j = np.unravel_index(G[c - 30:c + 31, c - 30:c + 31].argmax(), (61, 61)); A.set_title(f'smoothed {f * 2.355:.0f}" FWHM, peak {G[c-30:c+31, c-30:c+31].max():.1f}'); A.set_xlabel('arcsec east (from TESS place)'); print(f'smooth {2.355 * f:.0f}": S/N at TESS place {G[c, c]:.1f}, best within 30" {G[c-30:c+31, c-30:c+31].max():.1f} at E {j[1] - 30} N {j[0] - 30}; largest elsewhere {np.where(np.hypot(E, N) > 40, G, -9).max():.1f}')
ax[0].set_ylabel('arcsec north'); plt.tight_layout(); plt.savefig(a[10], dpi=90)
for c0, nm in (((0, 0), 'TESS place'), ((11, 6), 'ZTF source')):
    r = np.hypot(E - c0[0], N - c0[1]); bg = np.median(S[(r > 45) & (r < 80)]); P = []
    for rad in (2, 4, 8, 12, 20, 30):
        f = (S[r < rad] - bg).sum(); nn = np.array([(S[np.hypot(E - X, N - Y) < rad] - bg).sum() for X in range(-60, 61, 20) for Y in range(-60, 61, 20) if math.hypot(X - c0[0], Y - c0[1]) > 30]); P.append(f'{rad}": {25 - 2.5 * math.log10(f):.2f} (S/N {f / (1.4826 * np.median(abs(nn - np.median(nn)))):.1f})' if f > 0 else f'{rad}": none')
    print(nm, 'r mag in aperture radius', '; '.join(P))
