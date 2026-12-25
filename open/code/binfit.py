"""Two stars of the chip's own width at a place: separation, fluxes, gain in chi2 over one star; light centre and total brightness.
two(C, ra, de) with C = decam.Chip. Prints for each image given as chip,ra,dec,zp."""
import sys, numpy as np, decam
from scipy.optimize import least_squares
def two(C, ra, de, n=10):
    x, y = C.pix([ra], [de])[0]; i, j = int(round(x)), int(round(y)); b = C.a[j - n:j + n + 1, i - n:i + n + 1]; ok = ~C.bad[j - n:j + n + 1, i - n:i + n + 1]; yy, xx = np.mgrid[-n:n + 1, -n:n + 1]; s = C.sig; near = np.hypot(xx - (x - i), yy - (y - j)) < 9; ok = ok & near; g = lambda a, b_: np.exp(-((xx - a)**2 + (yy - b_)**2) / 2 / s**2) / (2 * np.pi * s**2)
    f1 = lambda p: ((p[0] * g(p[1], p[2]) + p[3] - b) / C.rms)[ok]; f2 = lambda p: ((p[0] * g(p[1], p[2]) + p[3] * g(p[4], p[5]) + p[6] - b) / C.rms)[ok]; F = max(b[ok].sum(), 50.)
    r1 = min((least_squares(f1, [F, dx, dy, 0]) for dx in (-2, 2) for dy in (-2, 2)), key=lambda r: r.cost); a = r1.x; best = min((least_squares(f2, [F / 2, a[1] + 3 * np.cos(t), a[2] + 3 * np.sin(t), F / 2, a[1] - 3 * np.cos(t), a[2] - 3 * np.sin(t), 0], bounds=([0, -9, -9, 0, -9, -9, -np.inf], [np.inf, 9, 9, np.inf, 9, 9, np.inf])) for t in np.linspace(0, np.pi, 6, endpoint=False)), key=lambda r: r.cost)
    p = best.x; cov = np.linalg.pinv(best.jac.T @ best.jac); s1, s2 = C.sky(i + p[1], j + p[2]), C.sky(i + p[4], j + p[5]); f = (p[0], p[3])
    if s1[1] < s2[1]: s1, s2, f = s2, s1, f[::-1]                       # the northern one is named first
    c = np.cos(np.radians(de)); ap = ok & (np.hypot(xx - (p[1] + p[4]) / 2, yy - (p[2] + p[5]) / 2) < 8); tot = sum(f); w = [v / tot for v in f]; ctr = (s1[0] * w[0] + s2[0] * w[1], s1[1] * w[0] + s2[1] * w[1])
    return dict(gain=round(2 * (r1.cost - best.cost), 1), sep_EN=[round((s2[0] - s1[0]) * c * 3600, 2), round((s2[1] - s1[1]) * 3600, 2)], flux=[round(float(v), 0) for v in f], sn=[round(float(v / np.sqrt(q)), 1) for v, q in zip((p[0], p[3]), (cov[0, 0], cov[3, 3]))], mag_total=round(float(C.zp - 2.5 * np.log10(tot / C.exp)), 2), centre=[round(ctr[0], 6), round(ctr[1], 6)], mid=[round((s1[0] + s2[0]) / 2, 6), round((s1[1] + s2[1]) / 2, 6)], north=[round(v, 6) for v in s1], south=[round(v, 6) for v in s2], fwhm=round(C.fwhm, 2), mjd=round(C.mjd, 6))
if __name__ == '__main__':
    for a in sys.argv[1:]:
        n, ra, de, b = a.split(','); C = decam.Chip(n, 25.); C.zp = decam.zeropoint(C, b); print(n, b, two(C, float(ra), float(de)), flush=True)
