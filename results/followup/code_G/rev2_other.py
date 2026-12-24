"""Reviewer 2: other-night images at the 2019-06-26 source place: largest PSF-weighted S/N within 0.6 arcsec (the session's radius), on a 0.13 arcsec grid."""
import sys, numpy as np
sys.argv = sys.argv[:1]; sys.path.insert(0, '/home/user/tess-moving-objects/results/followup/code_G'); import rev2_pix as P
pix = P.pix; ra, de = 325.077726, -24.828393; im = 'c4d_190626_080747'; L = pix.lst(ra, de)
for k, (y, c, b) in sorted(L.items()):
    if k == im: continue
    P.link(y, c); a, w, _ = pix.ccd(y, c); x, z = map(float, w.all_world2pix(ra, de, 0)); xi, zi = int(round(x)), int(round(z))
    if not (45 < xi < a.shape[1] - 45 and 45 < zi < a.shape[0] - 45): continue
    s = np.array(a[zi - 40:zi + 41, xi - 40:xi + 41], float); sg = pix.seeing(a); g = [(P.psfsn(s, x - xi + 40 + i * .5, z - zi + 40 + j * .5, sg), i, j) for i in range(-5, 6) for j in range(-5, 6) if np.hypot(i, j) * .5 * .2626 <= .6]
    m = max(g); print('%s %s  largest within 0.6 arcsec %.1f at %.2f arcsec from the place; at the place %.1f' % (k, b, m[0], np.hypot(m[1], m[2]) * .5 * .2626, P.psfsn(s, x - xi + 40, z - zi + 40, sg)), flush=True)
