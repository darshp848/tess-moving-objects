"""Magnitude of a source, or the 5 sigma depth at a place, from stars of NSC DR2 (AB) in the same CCD. phot(ccdlayer, ccd, band, ra, dec)"""
import sys, numpy as np, pix
from nsc import q
from scipy.optimize import least_squares
_c = {}
def stars(ra, de, b, r=.045):
    k = (round(ra, 3), round(de, 3), b)
    if k not in _c: _c[k] = [(float(x['ra']), float(x['dec']), float(x[b + 'mag'])) for x in q(f"SELECT ra,dec,{b}mag FROM nsc_dr2.object WHERE 't'=Q3C_RADIAL_QUERY(ra,dec,{ra},{de},{r}) AND {b}mag BETWEEN 17 AND 20.5 AND class_star>0.8 AND ndet>2")]
    return _c[k]
def flux(a, x, y, sig, n=6, free=False, no=None):
    xi, yi = int(round(x)), int(round(y)); b = np.array(a[yi - n:yi + n + 1, xi - n:xi + n + 1], float)
    if min(xi, yi) < n or b.shape != (2 * n + 1,) * 2 or not np.isfinite(b).all() or (b == 0).any(): return None
    yy, xx = np.indices(b.shape) - n; dx, dy = x - xi, y - yi
    if free: r = least_squares(lambda p: (p[0] * np.exp(-((xx - p[1])**2 + (yy - p[2])**2) / 2 / sig**2) + p[3] - b).ravel(), [b.max() - np.median(b), dx, dy, np.median(b)]); dx, dy = r.x[1:3]
    P = np.exp(-((xx - dx)**2 + (yy - dy)**2) / 2 / sig**2) / (2 * np.pi * sig**2); A = np.c_[P.ravel(), np.ones(P.size), xx.ravel(), yy.ravel()]; C = np.linalg.inv(A.T @ A); s = C @ A.T @ b.ravel(); return s[0], (np.sqrt(C[0, 0]) * no if no else np.nan)
def phot(l, c, b, ra, de, free=True):
    a, w, _ = pix.ccd(l, c); sig = pix.seeing(a); x, y = map(float, w.all_world2pix(ra, de, 0)); q0 = np.array(a[max(0, int(y) - 120):int(y) + 120, max(0, int(x) - 120):int(x) + 120], float); q0 = q0[q0 != 0]; no = 1.48 * np.median(abs(q0 - np.median(q0))); Z = []
    for r, d, m in stars(ra, de, b):
        u, v = map(float, w.all_world2pix(r, d, 0))
        if 10 < u < a.shape[1] - 10 and 10 < v < a.shape[0] - 10:
            f = flux(a, u, v, sig, free=True)
            if f and f[0] > 0: Z.append(m + 2.5 * np.log10(f[0]))
    zp = np.median(Z); f = flux(a, x, y, sig, free=free, no=no)
    if f is None: return dict(note='place off the CCD or on masked pixels', x=round(x), y=round(y), zp=round(float(zp), 3))
    e = f[1]; return dict(zp=round(float(zp), 3), nstar=len(Z), scatter=round(float(1.48 * np.median(abs(np.array(Z) - zp))), 3), flux=round(float(f[0]), 1), err=round(float(e), 1), sn=round(float(f[0] / e), 1), mag=round(float(zp - 2.5 * np.log10(f[0])), 2) if f[0] > 0 else None, depth5=round(float(zp - 2.5 * np.log10(5 * e)), 2))
if __name__ == '__main__':
    for t in sys.stdin:
        t = t.split()
        if t: 
            try: print(t[0], t[3], phot(t[1], t[2], t[3], float(t[4]), float(t[5]), len(t) < 7), flush=True)
            except Exception as e: print(t[0], 'failed', type(e).__name__, str(e)[:80], flush=True)
