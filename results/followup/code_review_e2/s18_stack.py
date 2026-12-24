"""Reviewer's ZTF stack along a predicted path. ztf_stack.py MJD0 MJD1 [tag] ; rule in review_e_rules.txt"""
import sys, json, glob, os, numpy as np, warnings; warnings.filterwarnings('ignore')
from astropy.io import fits; from astropy.wcs import WCS; from scipy.ndimage import gaussian_filter, map_coordinates
QC = True
H = 60; GR = np.arange(-H, H + 1)   # comoving grid, arcsec, 1 arcsec steps; +x = East, +y = North
def load(a, b):
    M = []
    for f in glob.glob('/root/work/rev2/s18_meta_*.json'): M += json.load(open(f))
    seen = set(); out = []
    for r in M:
        key = r['filefracday'] + r['ccdid'] + r['qid']
        if key in seen or not (a < r['mjd'] <= b): continue
        seen.add(key); out.append(r)
    return out
def select(R):
    ok = [r for r in R if float(r['maglimit'] or 0) >= 19.5 and float(r['seeing'] or 9) <= 4.0]; by = {}
    for r in ok: by.setdefault((int(r['mjd'] - 0.5 + 0.0), r['filtercode']), []).append(r)
    out = []
    for k, v in by.items(): out += sorted(v, key=lambda r: -float(r['maglimit']))[:8]
    return sorted(out, key=lambda r: r['mjd'])
def one(r, inject=None):
    """S/N-weightable flux map and variance on the comoving grid for one image, or None"""
    f = r['filefracday']; n = f"/root/work/rev2/s18/ztf_{f}_{int(r['field']):06d}_{r['filtercode']}_c{int(r['ccdid']):02d}_{r['imgtypecode']}_q{r['qid']}_scimrefdiffimg.fits.fz"
    if not os.path.exists(n): return None
    try:
        h = fits.open(n); hd = h[-1]; a = np.array(hd.data, float); w = WCS(hd.header)
    except Exception: return None
    bad = ~np.isfinite(a) | (a == 0)
    if bad.mean() > 0.3 or min(a.shape) < 100: return None
    a = np.where(bad, 0, a - np.median(a[~bad])); sig = float(r['seeing']) / 2.355 / 1.012; zp = float(hd.header['MAGZP']); sc = 10**(-0.4 * (zp - 25.)) * {'zg': 10**0.28, 'zi': 10**-0.2}.get(r['filtercode'], 1.)
    if inject is not None:   # list of (dx, dy arcsec, flux in zp-25 units of r)
        yy, xx = np.indices(a.shape)
        for dx, dy, fl in inject:
            c = np.cos(np.radians(r['pde'])); px, py = w.all_world2pix(r['pra'] + dx / 3600 / c, r['pde'] + dy / 3600, 0); a += fl / sc / (2 * np.pi * sig**2) * np.exp(-((xx - px)**2 + (yy - py)**2) / 2 / sig**2)
    G = gaussian_filter(a, sig) * 4 * np.pi * sig**2   # PSF-fit flux estimate at each pixel (counts)
    m = np.median(G[~bad]); sd = 1.48 * np.median(abs(G[~bad] - m)); G = G - m
    if not np.isfinite(sd) or sd <= 0: return None
    if QC and abs(zp - 2.5 * np.log10(5 * sd) - float(r['maglimit'])) > 1.0: return None   # added after the first run: measured depth must agree with the listed limit to 1 mag
    wt = np.where(bad | (np.abs(G) > 5 * sd), 0., 1.)   # set aside single-image pixels above 5 sigma and bad pixels
    c = np.cos(np.radians(r['pde'])); gx, gy = np.meshgrid(GR, GR); px, py = w.all_world2pix(r['pra'] + gx / 3600 / c, r['pde'] + gy / 3600, 0)
    F = map_coordinates(G, [py, px], order=1, cval=0.); W = map_coordinates(wt, [py, px], order=1, cval=0.); W = (W > 0.99).astype(float)
    return F * sc, (sd * sc)**2, W, r['filtercode']
def stack(R, inject=None, cap=None):
    num = np.zeros((2 * H + 1, 2 * H + 1)); den = np.zeros_like(num); n = 0; per = []
    for r in R:
        o = one(r, inject)
        if o is None: continue
        F, v, W, fc = o; num += W * F / v; den += W / v; n += 1; per.append((r['mjd'], fc, float(F[H, H] / np.sqrt(v)), float(np.sqrt(v))))
    with np.errstate(all='ignore'): flux = num / den; sn = num / np.sqrt(den)
    return np.nan_to_num(sn), np.nan_to_num(flux), n, per
def T(sn, cx=0, cy=0, rad=1.5):
    gx, gy = np.meshgrid(GR, GR); s = np.hypot(gx - cx, gy - cy) <= rad; k = np.argmax(np.where(s, sn, -99)); return float(sn.ravel()[k]), int(gx.ravel()[k]), int(gy.ravel()[k])
def controls(sn, rad=1.5): return [T(sn, x, y, rad)[0] for x in range(-56, 57, 8) for y in range(-56, 57, 8) if (x, y) != (0, 0)]
if __name__ == '__main__':
    a, b = float(sys.argv[1]), float(sys.argv[2]); tag = sys.argv[3] if len(sys.argv) > 3 else f'{int(a)}_{int(b)}'; rad = float(sys.argv[4]) if len(sys.argv) > 4 else 1.5
    R = load(a, b); S = select(R); sn, fl, n, per = stack(S); t, tx, ty = T(sn, rad=rad); C = controls(sn, rad); mag = 25 - 2.5 * np.log10(fl[H + ty, H + tx]) if fl[H + ty, H + tx] > 0 else None
    k = np.argmax(sn); py, px = np.unravel_index(k, sn.shape); nb = {f: sum(1 for p in per if p[1] == f) for f in ('zg', 'zr', 'zi')}
    print(f'{tag}: listed {len(R)}, selected {len(S)}, usable {n} {nb}; T = {t:.2f} at E {tx} N {ty} arcsec; S/N exactly on path {sn[H, H]:.2f}; r mag {mag}; controls: max {max(C):.2f}, median {np.median(C):.2f}, n {len(C)}, above T: {sum(c >= t for c in C)}; highest of whole map {sn.max():.2f} at E {GR[px]} N {GR[py]}; map rms {1.48 * np.median(abs(sn - np.median(sn))):.2f}; share of images positive on path {np.mean([p[2] > 0 for p in per]):.2f}', flush=True)
    np.save(f'/root/work/rev2/s18_sn_{tag}.npy', sn); json.dump(dict(tag=tag, listed=len(R), selected=len(S), usable=n, T=t, at=[tx, ty], on_path=float(sn[H, H]), mag=mag, ctl_max=max(C), ctl_median=float(np.median(C)), per=per), open(f'/root/work/rev2/s18_res_{tag}.json', 'w'))
