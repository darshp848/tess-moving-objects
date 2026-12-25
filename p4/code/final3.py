"""Final measuring (first program) of one DECam chip of the Legacy Surveys viewer at a place: Gaussian of the chip's star width (fixed), tie to Gaia by a plane, error from planted copies of the same brightness.
final3.py OBJ ORBITS.json chip:zp:band ...  -> S/q/f3_OBJ.json"""
import os, sys, json, numpy as np, warnings; warnings.filterwarnings('ignore')
import imgs, tie, ours, path; from three_test import plant; from scipy.optimize import least_squares; from scipy.ndimage import gaussian_filter
S = os.environ['S']
def fixfit(C, x, y, data=None, n=8):
    """x, y, flux with fixed width"""
    A = C.a if data is None else data; i, j = int(round(x)), int(round(y)); b = A[j - n:j + n + 1, i - n:i + n + 1]; ok = ~C.bad[j - n:j + n + 1, i - n:i + n + 1]; yy, xx = np.mgrid[-n:n + 1, -n:n + 1]
    if b.shape != ok.shape or b.shape != xx.shape: return None
    ok = ok & (np.hypot(xx, yy) <= max(3.2 * C.sig, 5)); m = lambda p: np.exp(-((xx - p[0])**2 + (yy - p[1])**2) / 2 / C.sig**2)[ok]
    def lin(p): g = m(p); M = np.c_[g, np.ones(len(g))]; c = np.linalg.lstsq(M, b[ok], rcond=None)[0]; return c, b[ok] - M @ c
    r = least_squares(lambda p: lin(p)[1] / C.rms, [x - i, y - j], bounds=([-3.5] * 2, [3.5] * 2)); c, _ = lin(r.x); return i + r.x[0], j + r.x[1], c[0] * 2 * np.pi * C.sig**2
def planted_error(C, mag, n=160, seed=1):
    rng = np.random.default_rng(seed); ny, nx = C.a.shape; h = 14; fl = C.exp * 10**(.4 * (C.zp - mag)); g = C.gain or 4.; E = []; t = 0
    while len(E) < n and t < 20 * n:
        t += 1; x, y = rng.uniform(40, nx - 40), rng.uniform(40, ny - 40); i, j = int(round(x)), int(round(y)); s = (slice(j - h, j + h + 1), slice(i - h, i + h + 1))
        if np.isnan(C.sn[s]).any() or np.nanmax(C.sn[j - 6:j + 7, i - 6:i + 7]) > 3.5: continue
        k = C.a[s].copy(); yy, xx = np.mgrid[-h:h + 1, -h:h + 1]; m = fl * np.exp(-((xx + i - x)**2 + (yy + j - y)**2) / 2 / C.sig**2) / (2 * np.pi * C.sig**2); C.a[s] = k + m + rng.normal(size=m.shape) * np.sqrt(np.maximum(m, 0) / g); q = fixfit(C, x + rng.uniform(-.5, .5), y + rng.uniform(-.5, .5)); C.a[s] = k
        if q: E.append((q[0] - x, q[1] - y))
    E = np.array(E) * C.px; return float(np.sqrt(np.mean([1.4826 * np.median(abs(E[:, k] - np.median(E[:, k])))**1 for k in (0, 1)])**2)) if len(E) > 20 else None
def final(C, ra, de, band, look=1.0):
    x, y = C.pix(ra, de)[0]; r = int(look / C.px + 2); i, j = int(round(x)), int(round(y)); Z = np.nan_to_num(C.sn[j - r:j + r + 1, i - r:i + r + 1], nan=-9); q = np.unravel_index(Z.argmax(), Z.shape); m = tie.measure(C, i + q[1] - r, j + q[0] - r, band); f = fixfit(C, i + q[1] - r, j + q[0] - r)
    if not m or not f: return None
    a, d = C.sky(f[0], f[1]); ny, nx = C.a.shape; h = tie.base(f[0], f[1], nx, ny, C.deg)[0]; t = C.s * np.sqrt(h @ C.Hi @ h); e = planted_error(C, m['mag']); fl = .04 if band in ('g', 'u', 'V') else .02; fr = m['rms'][0]
    return dict(ra=float(a), dec=float(d), rms=[round(float(np.sqrt((e or fr)**2 + v**2 + fl**2)), 3) for v in t], planted_error=e and round(e, 3), sn=m['sn'], mag=m['mag'], width=m['width'], ratio=m['ratio'], free_fit=[m['ra'], m['dec']], x=round(f[0], 1), y=round(f[1], 1), n_gaia=C.nt, fwhm=round(C.fwhm, 2), mjd=C.mjd, exp=C.exp, band=band)
if __name__ == '__main__':
    K = sys.argv[1]; O = json.load(open(sys.argv[2])); fn = f'{S}/q/f3_{K}.json'
    from multiprocessing import Pool
    def one(a):
        n, zp, b = a.split(':')
        try: C = imgs.Chip(n, float(zp) - .13); C.zp = float(zp) - .13; tie.prepare(C, None, 60); q = path.geom(O[K], [C.mjd + 2400000.5], 'W84')[0]; r = final(C, q['ra'], q['dec'], b); r and r.update(dE=round((r['ra'] - q['ra']) * np.cos(np.radians(q['dec'])) * 3600, 3), dN=round((r['dec'] - q['dec']) * 3600, 3), at=C.at(q['ra'], q['dec'], .4), chip=n, edge=round(min(r['x'], C.a.shape[1] - r['x'], r['y'], C.a.shape[0] - r['y']))); return n, r
        except Exception as x: return n, repr(x)[:100]
    old = json.load(open(fn)) if os.path.exists(fn) else {}
    with Pool(3) as p:
        for n, r in p.imap(one, sys.argv[3:]): print(n, json.dumps(r) if isinstance(r, dict) else r, flush=True); old[n] = r
    json.dump(old, open(fn, 'w'), indent=0)
