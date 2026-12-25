"""Clock of the VST frame of 20 November 2018, 02:01 UTC: a known asteroid on any chip of the field, against JPL Horizons."""
import os, glob, json, numpy as np, warnings; warnings.filterwarnings('ignore')
import clocklib as K, vst, tie; from astropy.io import fits; from astropy.wcs import WCS
from scipy.optimize import least_squares; from scipy.special import erf
S = os.environ['S']; FS = sorted(glob.glob(S + '/eso/*.fz'))[:4]; out = []; L = None
def trail(C, x0, y0, L_, th):
    """centre of a trail of known length L_ (pixels) and angle th: Gaussian star width, box blur"""
    n = int(L_ / 2 + 14); i, j = int(round(x0)), int(round(y0)); b = C.a[j - n:j + n + 1, i - n:i + n + 1]; ok = ~C.bad[j - n:j + n + 1, i - n:i + n + 1]; yy, xx = np.mgrid[-n:n + 1, -n:n + 1]; s = C.sig * 2**.5
    def m(p): u = (xx - p[0]) * np.cos(th) + (yy - p[1]) * np.sin(th); v = -(xx - p[0]) * np.sin(th) + (yy - p[1]) * np.cos(th); return (np.exp(-v**2 / s**2) * (erf((u + L_ / 2) / s) - erf((u - L_ / 2) / s)))[ok]
    def lin(p): A = np.c_[m(p), np.ones(ok.sum())]; c = np.linalg.lstsq(A, b[ok], rcond=None)[0]; return c, b[ok] - A @ c
    best = min((least_squares(lambda p: lin(p)[1] / C.rms, [a * np.cos(th), a * np.sin(th)]) for a in (-8, -4, 0, 4, 8)), key=lambda r: r.cost); V = np.linalg.inv(best.jac.T @ best.jac); d = np.array([np.cos(th), np.sin(th)]); return i + best.x[0], j + best.x[1], float(np.sqrt(d @ V @ d)), float(lin(best.x)[0][0])
for f in FS:
    H = fits.open(f); mjd = float(H[0].header['MJD-OBS']) + 120 / 86400; jd = mjd + 2400000.5
    if L is None:
        for k in range(4):
            try:
                L = K.bot(332.9, -28.7, jd, '309', .55)
                if L: break
                __import__('time').sleep(4)
            except Exception as e: print(repr(e)[:60]); __import__('time').sleep(4)
        print("rows", L and len(L), L and L[:2])
        L = sorted([r for r in L if r[5].replace('.', '').isdigit() and float(r[5]) < 21.5], key=lambda r: float(r[5]))[:3]
    for r in L:
        try: q = K.hor(r[0], r[1], '309', jd)
        except Exception as e: print(repr(e)[:50]); continue
        if not q or len(q) < 5: continue
        for x in H[1:]:
            X, Y = map(float, WCS(x.header).all_world2pix(q[0], q[1], 0))
            if not (120 < X < 2020 and 120 < Y < 4020): continue
            try: d, b, w = vst.raw(H, x.name); C = tie.make(x.name, d, b, w, 240., mjd, 23.65, .2134, 2.17, 1, 60, None, 2); p0 = C.pix(q[0], q[1])[0]; p1 = C.pix(q[0] + q[2] / 3600 / 3600 * 120 / np.cos(np.radians(q[1])), q[1] + q[3] / 3600 / 3600 * 120)[0]; v = p1 - p0; ln = 2 * np.hypot(*v); th = np.arctan2(v[1], v[0]); a, c, er, fl = trail(C, *p0, ln, th); al = (a - p0[0]) * np.cos(th) + (c - p0[1]) * np.sin(th); ac = -(a - p0[0]) * np.sin(th) + (c - p0[1]) * np.cos(th); rt = np.hypot(q[2], q[3]); o = dict(image=os.path.basename(f)[:-3], chip=x.name, asteroid=r[1], V=q[4], rate=round(float(rt), 1), clock_s=round(float(al / ln * 240), 1), error_s=round(float(er / ln * 240), 1), across_arcsec=round(float(ac * C.px), 2), jpl_3sigma=q[5:7]); out.append(o); print(o, flush=True)
            except Exception as e: print(r[1], x.name, repr(e)[:70])
            break
json.dump(out, open('../results/clock_vst.json', 'w'), indent=0)
