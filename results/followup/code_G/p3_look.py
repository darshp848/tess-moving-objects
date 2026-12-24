"""p3_look.py RA DEC IMAGE out.png : S/N at a place in every listed image, a large-panel picture, and a fixed-width and free-width fit in IMAGE."""
import p3_env, pix, sys, numpy as np
from scipy.optimize import least_squares
from scipy.ndimage import gaussian_filter
A = pix.A
def gfit(b, sig=None):
    n = b.shape[0] // 2; yy, xx = np.indices(b.shape) - n; no = 1.48 * np.median(abs(b - np.median(b)))
    f = lambda p: ((p[0] * np.exp(-((xx - p[1])**2 + (yy - p[2])**2) / 2 / (sig or p[4])**2) + p[3] - b) / no).ravel()
    r = least_squares(f, [b[n-1:n+2, n-1:n+2].max() - np.median(b), 0, 0, np.median(b)] + ([] if sig else [1.7]), bounds=([-np.inf, -3, -3, -np.inf] + ([] if sig else [.4]), [np.inf, 3, 3, np.inf] + ([] if sig else [6.])))
    C = np.linalg.inv(r.jac.T @ r.jac); return r.x, np.sqrt(np.diag(C)), no
ra, de, im = float(sys.argv[1]), float(sys.argv[2]), sys.argv[3]; L = pix.lst(ra, de); t = A.decam_sec(im); K = []
for i, (y, c, b) in sorted(L.items()):
    try: q = pix.cut(y, c, ra, de, 40)
    except Exception as e: print(i, 'error', str(e)[:50]); continue
    if q is None: continue
    s, x, yy, w, x0, y0, hd = q; a = pix.ccd(y, c)[0]; sg = pix.seeing(a); G, bad = pix.snmap(s, sg); iy, ix = np.indices(s.shape); d = np.hypot(ix - x, iy - yy) * .262; me = A.decam_sec(i)[0] == t[0] and abs(A.decam_sec(i)[1] - t[1]) < 5
    if not (d < .6).any() or bad[d < .6].any(): print(i, b, "off chip or masked"); continue
    v = G[d < .6].max(); print(i, b, 'S/N %.1f' % v, 'star fwhm %.2f"' % (sg * 2.355 * .262), '<== THIS' if me else '', flush=True); K.append((i, b, me, s, x, yy))
    if me:
        xi, yi = int(round(x)), int(round(yy)); bb = s[yi-7:yi+8, xi-7:xi+8]; p, e, no = gfit(bb, sg); p2, e2, _ = gfit(bb)
        R, D = w.all_pix2world(p[1] + xi + x0, p[2] + yi + y0, 0); flux = 2 * np.pi * p[0] * sg**2
        print('   fixed width: RA %.6f Dec %.6f +- %.2f" amp S/N %.1f flux %.1f ; free width fwhm %.2f +- %.2f" (stars %.2f) amp S/N %.1f; peak pixel / flux %.3f (star %.3f)' % (R, D, np.hypot(e[1], e[2]) * .262 / 1.414, p[0] / e[0], flux, p2[4] * 2.355 * .262, e2[4] * 2.355 * .262, sg * 2.355 * .262, p2[0] / e2[0], bb.max() - p[3] and (bb.max() - p[3]) / flux, 1 / (2 * np.pi * sg**2)))
if len(sys.argv) > 4:
    import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
    n = len(K); nc = min(n, 8); nr = (n + nc - 1) // nc; f, ax = plt.subplots(nr, nc, figsize=(2.4 * nc, 2.6 * nr), squeeze=False)
    for a in ax.ravel(): a.axis('off')
    for a, (i, b, me, s, x, yy) in zip(ax.ravel(), K):
        m = np.nanmedian(s); d = 1.48 * np.nanmedian(abs(s - m)); a.imshow(gaussian_filter(np.nan_to_num(s), .7), vmin=m - 2 * d, vmax=m + 6 * d, cmap='gray', origin='lower'); a.plot(x, yy, 'o', mfc='none', mec='r' if me else 'c', ms=18); a.set_title(i[4:] + ' ' + b, fontsize=8, color='r' if me else 'k'); a.set_xlim(x - 30, x + 30); a.set_ylim(yy - 30, yy + 30)
    f.tight_layout(); f.savefig(sys.argv[4], dpi=70)
