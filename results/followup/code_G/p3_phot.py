"""p3_phot.py LAYER CCD BAND RA DEC : magnitude of a source from viewer pixels, tied to NSC DR2 mean magnitudes of stars on the same chip.
PSF-weighted (Gaussian, star width) flux for the source and the stars; zero point = median over stars; 5 sigma depth from the source's own S/N."""
import p3_env, pix, sys, json, numpy as np
from nsc import q
def gflux(a, x, y, sg, n=7):
    xi, yi = int(round(x)), int(round(y)); b = np.array(a[yi - n:yi + n + 1, xi - n:xi + n + 1], float)
    if b.shape != (2 * n + 1, 2 * n + 1) or not np.isfinite(b).all() or (b == 0).any(): return None
    yy, xx = np.indices(b.shape); g = np.exp(-((xx - n - (x - xi))**2 + (yy - n - (y - yi))**2) / 2 / sg**2); ring = np.r_[b[0], b[-1], b[:, 0], b[:, -1]]; bk = np.median(ring); no = 1.48 * np.median(abs(ring - bk))
    return float(((b - bk) * g).sum() / (g * g).sum() * 2 * np.pi * sg**2), float(no / np.sqrt((g * g).sum()) * 2 * np.pi * sg**2)
def phot(layer, ccd, band, ra, de, cat=None):
    a, w, hd = pix.ccd(layer, ccd); sg = pix.seeing(a); x, y = map(float, w.all_world2pix(ra, de, 0)); f = gflux(a, x, y, sg)
    if cat is None: cat = q(f"SELECT ra,dec,{band}mag,{band}err,class_star,ndet{band} FROM nsc_dr2.object WHERE 't'=Q3C_RADIAL_QUERY(ra,dec,{ra},{de},0.06) AND {band}mag BETWEEN 17.5 AND 20.5 AND class_star>0.8 AND ndet{band}>=1", tries=6)
    Z = []
    for c in cat:
        X, Y = map(float, w.all_world2pix(float(c['ra']), float(c['dec']), 0))
        if not (20 < X < a.shape[1] - 20 and 20 < Y < a.shape[0] - 20): continue
        s = gflux(a, X, Y, sg)
        if s and s[0] > 20 * s[1]: Z.append(float(c[band + 'mag']) + 2.5 * np.log10(s[0]))
    Z = np.array(Z); zp = float(np.median(Z)) if len(Z) else np.nan; sc = float(1.48 * np.median(abs(Z - zp))) if len(Z) else np.nan
    m = zp - 2.5 * np.log10(f[0]) if f and f[0] > 0 else np.nan; sn = f[0] / f[1] if f else np.nan
    return dict(band=band, mag=round(float(m), 2), sn=round(float(sn), 1), err=round(1.0857 / sn, 2) if sn > 0 else None, depth5=round(float(zp - 2.5 * np.log10(5 * f[1])), 2) if f else None, zp=round(zp, 3), zp_scatter=round(sc, 3), stars=len(Z), star_fwhm=round(sg * 2.355 * .262, 2))
if __name__ == '__main__': print(json.dumps(phot(sys.argv[1], sys.argv[2], sys.argv[3], float(sys.argv[4]), float(sys.argv[5]))))
