"""Predicted places of a comet: S/N in a star-width filter and in a wide one, compared with other nights and with moved places. comet.py NO IMAGES.json KEY ..."""
import sys, os, json, numpy as np, decam
from scipy.ndimage import gaussian_filter, maximum_filter
L = json.load(open(sys.argv[2]))
def wide(C, s=1.5): k = s / .262; w = (~C.bad).astype('f4'); G = gaussian_filter(np.where(C.bad, 0, C.a), k) / np.maximum(gaussian_filter(w, k), .3); g = G[~C.bad][::53]; md = np.median(g); return (G - md) / (1.4826 * np.median(abs(g - md))), k, 1.4826 * np.median(abs(g - md))
for key in sys.argv[3:]:
    e = [e for e in L if key in e['image']][0]; cn, ex, zp, _ = max(e['chips'], key=lambda c: c[3]); C = decam.Chip(f'decam-{ex}-{cn}', zp - .13); W, k, sw = wide(C); P, n = decam.refs_for(e['ra'], e['dec'], e['mjd'], e['filt'], 3); R = []
    for q in P:
        try: D = decam.Chip(q[0]); R.append((D, wide(D)[0], q))
        except Exception as x: print('ref failed', q[0])
    c = np.cos(np.radians(e['dec'])); s1, s2 = e['sig']; r3 = 3 * np.hypot(s1, .5) if s1 < 12 else None; print('==', e['image'][:22], e['filt'], cn, 'fwhm %.2f' % C.fwhm, 'lim5 %.2f' % (C.zp - 2.5 * np.log10(5 * C.sd / C.flux1 / C.exp)), 'wide lim5 %.2f' % (C.zp - 2.5 * np.log10(5 * sw * 4 * np.pi * k * k / C.exp)), 'others', [(q[0], q[1]) for _, _, q in R])
    def look(ra, de, rad, show=False):
        x, y = C.pix([ra], [de])[0]; h = int(rad / .262) + 2; ny, nx = C.a.shape
        if not (h + 9 < x < nx - h - 9 and h + 9 < y < ny - h - 9): return None
        j0, i0 = int(y) - h, int(x) - h; best = []
        for nm, M, ref in (('star', C.sn, 0), ('wide', W, 1)):
            m = np.nan_to_num(M[j0:j0 + 2 * h + 1, i0:i0 + 2 * h + 1], nan=-9); yy, xx = np.indices(m.shape); d = np.hypot(xx + i0 - x, yy + j0 - y) * .262; pk = np.argwhere((m == maximum_filter(m, 5 if not ref else 11)) & (m >= 5) & (d <= rad))
            for j, i in pk:
                a, b = C.sky(i + i0, j + j0); o = []
                for D, WD, q in R:
                    X, Y = D.pix([a], [b])[0]; my, mx = D.a.shape
                    if 12 < X < mx - 12 and 12 < Y < my - 12: v = (WD if ref else D.sn)[int(Y) - 3:int(Y) + 4, int(X) - 3:int(X) + 4]; o.append(round(float(np.nanmax(v)), 1) if np.isfinite(v).any() else None)
                f = C.fit(i + i0, j + j0); ok = bool([v for v in o if v is not None]) and all(v < 3.5 for v in o if v is not None) and (f is None or f['sig'] / C.sig > .7); mg = C.zp - 2.5 * np.log10(m[j, i] * (sw * 4 * np.pi * k * k if ref else C.sd / C.flux1) / C.exp)
                if show: print('   ', 'PASS' if ok else 'no  ', nm, 'S/N %.1f' % m[j, i], 'mag %.2f' % mg, 'RA %.6f Dec %.6f' % ((C.sky(f['x'], f['y']) if f and np.hypot(f['x'] - i - i0, f['y'] - j - j0) < 3 else (a, b))), 'off E %.1f N %.1f' % ((a - ra) * c * 3600, (b - de) * 3600), 'width', f and round(f['sig'] / C.sig, 2), 'other nights', o)
                best.append(ok)
        return any(best)
    x, y = C.pix([e['ra']], [e['dec']])[0]; print('    masked share within 2 arcsec %.2f' % C.bad[int(y) - 7:int(y) + 8, int(x) - 7:int(x) + 8].mean()); rad = r3 or 3 * 1.7; look(e['ra'], e['dec'], rad, True); rng = np.random.default_rng(3); h = [look(e['ra'] + d * np.cos(a) / c, e['dec'] + d * np.sin(a), rad) for d, a in zip(rng.uniform(.4, 5, 260) / 60, rng.uniform(0, 6.283, 260))]; h = [v for v in h if v is not None][:100]; print('    moved places that pass %d of %d (radius %.1f arcsec)' % (sum(h), len(h), rad), flush=True)
