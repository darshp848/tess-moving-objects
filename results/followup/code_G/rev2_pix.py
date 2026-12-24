"""Reviewer 2: own pixel measurement. pix.py is used only to list exposures and download CCD images (pix.lst, pix.ccd).
For each test exposure: place predicted by MY orbit (rev2_orbit.json, all-eight fit and the fit that leaves this night out),
brightest matched-filter peak within R arcsec of it, free elliptical Gaussian fit (place, widths, angle), the same fit on stars of the CCD,
S/N = PSF-weighted flux / its noise from the local pixel scatter. Then the same sky place in every other-night image.
Usage: rev2_pix.py EXPOSURE [R]   -> prints, saves /root/work/g_rev2/pix_<exposure>.json and .npz (cutouts)"""
import sys, os, json, glob, warnings, numpy as np
sys.path.insert(0, '/root/work/fu13/b/tools/b'); sys.path.insert(0, '/home/user/tess-moving-objects/results/followup/code_e'); sys.path.insert(0, '/home/user/tess-moving-objects/results/followup/code_G')
import pix, rev2_orbit as O
from scipy.optimize import least_squares
from scipy.ndimage import gaussian_filter, maximum_filter
warnings.filterwarnings('ignore')
W = '/root/work/g_rev2/'; pix.D = W + 'img/'
def link(y, c):
    f = pix.D + f'{y}_{c}.fits'
    if not os.path.exists(f):
        for d in ('g_b28', 'g_p3', 'g_p2', 'g_p1', 'g_b'):
            g = f'/root/work/{d}/img/{y}_{c}.fits'
            if os.path.exists(g): os.symlink(g, f); return 'cache'
        return 'download'
    return 'have'
def gfit(q):
    """free elliptical Gaussian on a stamp; returns amp, x, y, sx, sy, theta, bg."""
    n = q.shape[0] // 2; yy, xx = np.indices(q.shape) - n
    def f(p):
        c, s = np.cos(p[5]), np.sin(p[5]); u = (xx - p[1]) * c + (yy - p[2]) * s; v = -(xx - p[1]) * s + (yy - p[2]) * c
        return (p[0] * np.exp(-u**2 / 2 / p[3]**2 - v**2 / 2 / p[4]**2) + p[6] - q).ravel()
    r = least_squares(f, [q[n - 1:n + 2, n - 1:n + 2].max() - np.median(q), 0, 0, 1.8, 1.8, 0, np.median(q)], max_nfev=200); p = r.x; p[3], p[4] = abs(p[3]), abs(p[4]); return p
def stars(a):
    """median and scatter of geometric-mean sigma and of axis ratio of isolated bright stars."""
    b = np.array(a[300:3700, 200:1800], float); b = np.nan_to_num(b - np.nanmedian(b)); G = gaussian_filter(b, 1.5); sd = 1.48 * np.median(abs(G)); pk = np.argwhere((G == maximum_filter(G, 31)) & (G > 30 * sd) & (G < 400 * sd)); S = []
    for y, x in pk[:300]:
        if 12 < y < b.shape[0] - 12 and 12 < x < b.shape[1] - 12:
            p = gfit(b[y - 9:y + 10, x - 9:x + 10])
            if abs(p[1]) < 2 and abs(p[2]) < 2 and 0.5 < p[3] < 6 and 0.5 < p[4] < 6: S.append((np.sqrt(p[3] * p[4]), max(p[3], p[4]) / min(p[3], p[4])))
    S = np.array(S); return float(np.median(S[:, 0])), float(1.48 * np.median(abs(S[:, 0] - np.median(S[:, 0])))), float(np.median(S[:, 1])), len(S)
def psfsn(s, x, y, sig):
    """PSF-weighted flux over its noise at (x, y), local background and scatter from a ring 4 to 10 sigma out."""
    iy, ix = np.indices(s.shape); d = np.hypot(ix - x, iy - y); ring = (d > 4 * sig) & (d < 10 * sig) & np.isfinite(s) & (s != 0)
    if ring.sum() < 50: return np.nan
    bg = np.median(s[ring]); no = 1.48 * np.median(abs(s[ring] - bg)); m = d < 3 * sig; P = np.exp(-d[m]**2 / 2 / sig**2)
    v = s[m]
    if (~np.isfinite(v) | (v == 0)).mean() > 0.2: return np.nan
    v = np.nan_to_num(v - bg); return float((P * v).sum() / (no * np.sqrt((P**2).sum())))
if __name__ == '__main__':
    im = sys.argv[1]; R = float(sys.argv[2]) if len(sys.argv) > 2 else 3.
    obs = json.load(open('/home/user/tess-moving-objects/results/followup/s0028_1_3_1480_1957_obs_G.json')); FO = json.load(open('/home/user/tess-moving-objects/results/followup/s0028_rev2_orbit.json')); t0 = 59073.89820168214
    row = [o for o in obs if o[4].startswith(im)][0]; one = [[row[0], 0, 0, 1, im]]
    pa = O.predict(np.array(FO['all']['state']), t0, O.prep(one))[0]
    ra0, de0 = pa; print(im, 'place from my all-eight orbit %.6f %.6f' % (ra0, de0), flush=True)
    L = pix.lst(ra0, de0); me = [k for k in L if k == im or (pix.A.decam_sec(k)[0] == pix.A.decam_sec(im)[0] and abs(pix.A.decam_sec(k)[1] - pix.A.decam_sec(im)[1]) < 5)]
    print(' exposures at the place:', len(L), ' this one listed as', me, flush=True)
    y, c, b = L[me[0]]; print('  ', link(y, c)); a, w, hd = pix.ccd(y, c); sig, dsig, ell, ns = stars(a); print(' stars: sigma %.2f +- %.2f px (FWHM %.2f arcsec), axis ratio %.2f, n %d' % (sig, dsig, sig * 2.355 * .2626, ell, ns), flush=True)
    x, z = map(float, w.all_world2pix(ra0, de0, 0)); h = 60; xi, zi = int(round(x)), int(round(z)); s = np.array(a[zi - h:zi + h + 1, xi - h:xi + h + 1], float); cx, cy = x - xi + h, z - zi + h
    G = gaussian_filter(np.nan_to_num(s - np.nanmedian(s)), sig); iy, ix = np.indices(s.shape); d = np.hypot(ix - cx, iy - cy) * .2626; G2 = np.where(d < R, G, -1e9); py, px = np.unravel_index(G2.argmax(), G.shape)
    p = gfit(s[py - 9:py + 10, px - 9:px + 10]); fx, fy = px + p[1], py + p[2]; ra, de = map(float, w.all_pix2world(fx + xi - h, fy + zi - h, 0)); sn = psfsn(s, fx, fy, sig)
    dE = (ra - ra0) * np.cos(np.radians(de0)) * 3600; dN = (de - de0) * 3600; fE = (ra - row[1]) * np.cos(np.radians(de0)) * 3600; fN = (de - row[2]) * 3600
    gm = np.sqrt(p[3] * p[4]); ar = max(p[3], p[4]) / min(p[3], p[4])
    print(' MY SOURCE: RA %.6f Dec %.6f  S/N %.1f  from my orbit place dE %.2f dN %.2f arcsec; from the file row dE %.2f dN %.2f' % (ra, de, sn, dE, dN, fE, fN))
    print('  width (geometric mean sigma) %.2f px = %.2f of the stars (star scatter %.2f); axis ratio %.2f (stars %.2f); angle %.0f deg' % (gm, gm / sig, dsig / sig, ar, ell, np.degrees(p[5]) % 180), flush=True)
    # number of peaks of S/N >= 5 within R (how many candidates the place had)
    sdG = 1.48 * np.median(abs(G - np.median(G))); pk = (G == maximum_filter(G, 7)) & (G > 5 * sdG) & (d < R); print('  matched-filter peaks >= 5 within %.0f arcsec: %d' % (R, pk.sum()))
    out = dict(im=im, band=b, ra=ra, dec=de, sn=sn, d_orbit=[dE, dN], d_file=[fE, fN], width_ratio=gm / sig, axis_ratio=ar, star_sigma=sig, star_ell=ell, others=[]); cuts = {'this': s[int(fy) - 30:int(fy) + 31, int(fx) - 30:int(fx) + 31]}
    for k, (y2, c2, b2) in sorted(L.items()):
        if k in me: continue
        t = pix.A.decam_sec(k)
        try:
            st = link(y2, c2); a2, w2, _ = pix.ccd(y2, c2); x2, z2 = map(float, w2.all_world2pix(ra, de, 0)); xi2, zi2 = int(round(x2)), int(round(z2))
            if not (45 < xi2 < a2.shape[1] - 45 and 45 < zi2 < a2.shape[0] - 45): print('   ', k, b2, 'place at the CCD edge'); continue
            s2 = np.array(a2[zi2 - 40:zi2 + 41, xi2 - 40:xi2 + 41], float); sg2 = pix.seeing(a2); best = max([psfsn(s2, x2 - xi2 + 40 + i * .5, z2 - zi2 + 40 + j * .5, sg2) for i in range(-2, 3) for j in range(-2, 3)])
            at = psfsn(s2, x2 - xi2 + 40, z2 - zi2 + 40, sg2); same = t[0] == pix.A.decam_sec(im)[0]
            print('    %s %s  S/N at the place %.1f, largest within 0.37 arcsec %.1f  (star sigma %.2f px) %s %s' % (k, b2, at, best, sg2, '[same night]' if same else '', st), flush=True); out['others'].append([k, b2, at, best, sg2, bool(same)]); cuts[k + ' ' + b2] = s2[10:71, 10:71]
        except Exception as e: print('   ', k, b2, 'error', str(e)[:80], flush=True)
    json.dump(out, open(W + 'pix_%s.json' % im, 'w'), indent=1); np.savez_compressed(W + 'pix_%s.npz' % im, **cuts)
