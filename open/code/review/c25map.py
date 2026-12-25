"""Reviewer, C25: every peak of S/N 5 or more in the Mt Lemmon sum (map saved by the session), its two half-night values, its size, the nearest Gaia star.
c25map.py S_DIR"""
import sys, glob, json, numpy as np, requests
from astropy.io import fits; from astropy.wcs import WCS
from scipy.ndimage import maximum_filter, label
S = sys.argv[1]; Z = np.load(S + '/work/c25/i52.npz'); z, z1, z2 = [np.nan_to_num(Z[k], nan=-9) for k in ('Z', 'Z1', 'Z2')]; F = sorted(glob.glob(S + '/work/c25/i52/*.fits')); h = fits.open(F[len(F) // 2])[0].header; w = WCS(h); SC = np.sqrt(abs(np.linalg.det(w.pixel_scale_matrix))) * 3600; n = z.shape[0]
print('map', z.shape, 'pixel %.3f arcsec' % SC, 'field %.1f arcmin' % (n * SC / 60), 'images', len(F), 'middle image', F[len(F) // 2].split('/')[-1], 'MJD', h.get('MJD'), 'exptime', h.get('EXPTIME'), 'fwhm px', h.get('FWHM_MED'))
g = z[40:-40, 40:-40]; g = g[g > -8]; print('map values: sd %.2f, share over 5: %.5f, over -5: %.5f' % (1.4826 * np.median(abs(g - np.median(g))), (g > 5).mean(), (g < -5).mean()))
r0, d0 = w.all_pix2world(n / 2, n / 2, 0); G = []
try:
    t = requests.get('https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=I/355/gaiadr3&-c=%.5f%+.5f&-c.rm=11&-out=RA_ICRS,DE_ICRS,Gmag&-out.max=90000' % (r0, d0), headers={'User-Agent': 'astro-research-client/1.0'}, timeout=40).text
    for l in t.splitlines():
        try: G.append([float(v) for v in l.split('\t')])
        except ValueError: pass
except Exception as e: print('Gaia failed', repr(e)[:80])
G = np.array([q for q in G if len(q) == 3]); sx, sy = w.all_world2pix(G[:, 0], G[:, 1], 0) if len(G) else (np.array([]), np.array([])); print('Gaia stars', len(G))
pk = np.argwhere((z == maximum_filter(z, 7)) & (z >= 5)); pk = pk[(pk[:, 0] > 45) & (pk[:, 0] < n - 45) & (pk[:, 1] > 45) & (pk[:, 1] < n - 45)]; lab, _ = label(z > 3); out = []
for j, i in pk:
    v1 = z1[j - 1:j + 2, i - 1:i + 2].max(); v2 = z2[j - 1:j + 2, i - 1:i + 2].max(); ys, xs = np.where(lab == lab[j, i]); ext = (np.ptp(xs) + 1, np.ptp(ys) + 1); k = np.argmin(np.hypot(sx - i, sy - j)) if len(G) else -1; ra, de = w.all_pix2world(i, j, 0)
    out.append(dict(sn=round(float(z[j, i]), 1), x=int(i), y=int(j), ra=round(float(ra), 5), dec=round(float(de), 5), halves=[round(float(v1), 1), round(float(v2), 1)], blob_px=[int(ext[0]), int(ext[1])], star_arcsec=round(float(np.hypot(sx[k] - i, sy[k] - j) * SC), 1) if k >= 0 else None, star_G=float(G[k, 2]) if k >= 0 else None, from_centre_arcsec=round(float(np.hypot(i - 302.0, j - 301.6) * SC), 1)))
out.sort(key=lambda o: -o['sn']); print('peaks of 5 or more:', len(out), '; with both halves 3 or more:', sum(min(o['halves']) >= 3 for o in out))
for o in out: print(('PASS ' if min(o['halves']) >= 3 else '     '), o)
json.dump(out, open('c25_peaks.json', 'w'))
