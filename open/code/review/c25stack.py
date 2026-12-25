"""Reviewer, C25: own simple sum of the 48 Mt Lemmon cut-outs of 5 Jan 2022 (no code of the session). For each image the stamp at the moving place, minus the
median of the stamps at the same sky place in images more than 18 minutes away; stamps summed; aperture S/N against the same sum at moved places.
c25stack.py S_DIR RA DEC MJD rateE rateN (arcsec/hour) [OUT.png]"""
import sys, glob, warnings, numpy as np
from astropy.io import fits; from astropy.wcs import WCS
from scipy.ndimage import map_coordinates
warnings.filterwarnings('ignore'); S = sys.argv[1]; ra0, de0, m0, vE, vN = map(float, sys.argv[2:7]); I = []
for f in sorted(glob.glob(S + '/work/c25/i52/*.fits')):
    h = fits.open(f)[0]; a = h.data.astype(float); I.append((a - np.median(a), WCS(h.header), float(h.header['MJD']) + float(h.header.get('EXPTIME', 60)) / 172800 * 0))
T = np.array([i[2] for i in I]); print('images', len(I), 'span min %.1f' % ((T.max() - T.min()) * 1440), 'mid MJD %.5f' % T.mean()); H = 12; vv, uu = np.mgrid[-H:H + 1, -H:H + 1]; sc = np.sqrt(abs(np.linalg.det(I[0][1].pixel_scale_matrix))) * 3600
def stamp(k, ra, de):
    x, y = I[k][1].all_world2pix(ra, de, 0); return map_coordinates(I[k][0], [vv + y, uu + x], order=1, cval=np.nan)
def total(dra, dde, sign=1., sub=None):
    """Sum at the place moved by (dra, dde) degrees; sign -1 = reversed motion, 0 = no motion."""
    out = np.zeros((2 * H + 1, 2 * H + 1)); n = 0
    for k in (range(len(I)) if sub is None else sub):
        dt = (T[k] - m0) * 24 * sign; ra = ra0 + dra + vE * dt / 3600 / np.cos(np.radians(de0)); de = de0 + dde + vN * dt / 3600; s = stamp(k, ra, de); far = np.where(abs(T - T[k]) * 1440 > 18)[0]; ref = np.nanmedian([stamp(j, ra, de) for j in far[::3]], 0); d = s - ref
        if np.isfinite(d).all(): out += d - np.median(d); n += 1
    return out, n
ap = np.hypot(uu, vv) <= 2.5
def flux(a):
    j, i = np.unravel_index(np.argmax(np.where(np.hypot(uu, vv) <= 2.2, a, -1e9)), a.shape); return a[np.hypot(uu - (i - H), vv - (j - H)) <= 2.5].sum(), (i - H, j - H)
rng = np.random.default_rng(2); C = []
for _ in range(40):
    r = rng.uniform(40, 220) / 3600; t = rng.uniform(0, 6.283); a, n = total(r * np.cos(t) / np.cos(np.radians(de0)), r * np.sin(t))
    if n > 40: C.append(flux(a)[0])
C = np.array(C); med = np.median(C); sd = 1.4826 * np.median(abs(C - med)); print('moved places', len(C), 'scatter of the aperture sum %.1f, highest %.1f sigma' % (sd, (C.max() - med) / sd))
for name, kw in (('predicted motion', {}), ('reversed motion', dict(sign=-1.)), ('no motion', dict(sign=0.)), ('early half', dict(sub=range(0, len(I) // 2))), ('late half', dict(sub=range(len(I) // 2, len(I))))):
    a, n = total(0, 0, **kw); f, off = flux(a); s = sd * (np.sqrt(n / len(I)) if 'half' in name else 1); print('%-17s images %d  S/N %.1f  peak at %+d %+d px (pixel %.2f arcsec)' % (name, n, (f - med * n / len(I)) / s, *off, sc))
    if name == 'predicted motion' and len(sys.argv) > 7:
        import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt; b, _ = total(0, 0, sign=-1.); fig, ax = plt.subplots(1, 2, figsize=(6, 3.2)); q = 1.4826 * np.median(abs(a - np.median(a)))
        for x, im, t in zip(ax, (a, b), ('sum along the predicted motion', 'sum along the reversed motion')): x.imshow(im, origin='lower', cmap='gray', vmin=-2 * q, vmax=6 * q); x.set_title(t, fontsize=7); x.set_xticks([]); x.set_yticks([])
        fig.tight_layout(); fig.savefig(sys.argv[7], dpi=110)
