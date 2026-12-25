"""Test of one image at a predicted place: passing sources in the region, planted copies, moved regions. Rules: three/RULES.md."""
import numpy as np, tie
from scipy.ndimage import maximum_filter
def passing(C, x, y, hl, hw, pa, m0, refs, band, box, snmin=5.):
    """Sources in an ellipse-like box (half length hl, half width hw arcsec, angle pa) around pixel x, y. box = accepted (width lo, hi, ratio hi)."""
    r = int(np.hypot(hl, hw) / C.px + 3); i, j = int(round(x)), int(round(y)); y0, x0 = max(j - r, 0), max(i - r, 0); Z = np.nan_to_num(C.sn[y0:j + r + 1, x0:i + r + 1], nan=-9); out = []
    if not Z.size: return out
    a0, d0 = C.sky(x, y)
    for b, a in np.argwhere((Z == maximum_filter(Z, 5)) & (Z >= snmin)):
        m = tie.measure(C, a + x0, b + y0, band)
        if not m or np.hypot(m['x'] - a - x0, m['y'] - b - y0) > 2.5: continue
        e, n = (m['ra'] - a0) * np.cos(np.radians(d0)) * 3600, (m['dec'] - d0) * 3600; p = np.radians(pa); l, w = e * np.sin(p) + n * np.cos(p), e * np.cos(p) - n * np.sin(p)
        if (l / hl)**2 + (w / hw)**2 > 1: continue
        rf = [v for v in (D.at(m['ra'], m['dec'], 1.) for D in refs) if v is not None]; m.update(dE=round(float(e), 2), dN=round(float(n), 2), other=[round(v, 1) for v in rf]); m['ok'] = bool(box[0] <= m['width'] <= box[1] and m['ratio'] <= box[2] and abs(m['mag'] - m0) <= 1 and len(rf) and all(v < 3.5 for v in rf)); out.append({k: (float(v) if isinstance(v, np.floating) else v) for k, v in m.items()})
    return out
def plant(C, mag, n=150, seed=0, places=None):
    """Copies of the chip's star at blank places; returns S/N, width, ratio, offsets of the ones found at S/N 5."""
    rng = np.random.default_rng(seed); ny, nx = C.a.shape; h = 14; fl = C.exp * 10**(.4 * (C.zp - mag)); g = C.gain or 4.; R = []; t = 0
    while len(R) < n and t < 20 * n:
        t += 1; x, y = (rng.uniform(40, nx - 40), rng.uniform(40, ny - 40)); i, j = int(round(x)), int(round(y)); s = (slice(j - h, j + h + 1), slice(i - h, i + h + 1))
        if np.isnan(C.sn[s]).any() or np.nanmax(C.sn[j - 5:j + 6, i - 5:i + 6]) > 3.5: continue
        k = C.a[s].copy(); yy, xx = np.mgrid[-h:h + 1, -h:h + 1]; m = fl * np.exp(-((xx + i - x)**2 + (yy + j - y)**2) / 2 / C.sig**2) / (2 * np.pi * C.sig**2); m = m + rng.normal(size=m.shape) * np.sqrt(np.maximum(m, 0) / g); C.a[s] = k + m; ks = C.sn[s].copy(); from scipy.ndimage import gaussian_filter; C.sn[s] = ks + gaussian_filter(m, C.sig) / C.sd; q = np.unravel_index(np.nanargmax(C.sn[j - 3:j + 4, i - 3:i + 4]), (7, 7)); f = C.fit(i + q[1] - 3, j + q[0] - 3); v = float(np.nanmax(C.sn[j - 3:j + 4, i - 3:i + 4])); C.a[s] = k; C.sn[s] = ks
        R.append((v, f['sig'] / C.sig if f else 9, f['ratio'] if f else 9, (f['x'] - x) * C.px if f else 9, (f['y'] - y) * C.px if f else 9))
    return np.array(R)
def test(C, q, hl, hw, m0, refs, band, pa=None, n=1000, seed=5):
    P = plant(C, m0); f = P[P[:, 0] >= 5]; box = (.70, 1.40, 1.6); lo = P[(P[:, 0] >= 4.5) & (P[:, 0] < 8)]; pa = q['pa'] if pa is None else pa
    wide = (min(.7, float(np.percentile(lo[:, 1], 2.5))), max(1.4, float(np.percentile(lo[:, 1], 97.5))), max(1.6, float(np.percentile(lo[:, 2], 97.5)))) if len(lo) > 20 else box
    x, y = C.pix(q['ra'], q['dec'])[0]; S = passing(C, x, y, hl, hw, pa, m0, refs, band, wide); rng = np.random.default_rng(seed); ny, nx = C.a.shape; hit = t = 0; r = np.hypot(hl, hw) / C.px + 12; tries = 0
    while t < n and tries < 20 * n:
        tries += 1; a, b = rng.uniform(r if r < nx / 2.2 else 15, nx - (r if r < nx / 2.2 else 15)), rng.uniform(15, ny - 15)
        if np.hypot((a - x), (b - y)) * C.px < 6: continue
        ra, de = C.sky(a, b)
        if not any(D.at(ra, de, 1.) is not None for D in refs): continue
        if np.isnan(C.sn[int(b), int(a)]): continue
        t += 1; hit += any(o['ok'] for o in passing(C, a, b, hl, hw, pa, m0, refs, band, wide))
    return dict(image=C.name, lim5=round(float(C.zp - 2.5 * np.log10(5 * C.sd / C.flux1 / C.exp)), 2), planted_mag=m0, planted_found=round(len(f) / max(len(P), 1), 2), planted_scatter=[round(float(1.4826 * np.median(abs(f[:, k] - np.median(f[:, k])))), 3) for k in (3, 4)] if len(f) > 5 else None, shape_limits=[round(v, 2) for v in wide], sources=S, moved=[hit, t])
