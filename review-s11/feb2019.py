"""Reproduction check, not a test of mine: the lead reports a faint peak on 15 Feb 2019 (g, 823604) at RA 217.13133, Dec -30.47911 (S/N 6.5, 0.22 of the TESS light, p 0.017).
Static sky from the DR10 deep coadd (masked), cosmic rays by sharpness. Flux with a PSF and with a 3 arcsec FWHM profile at that place and at control places."""
import json, glob, numpy as np, decam as dc, regcheck_lib as rl
from scipy.ndimage import gaussian_filter, binary_dilation
ps = {h['expnum']: h for h in json.load(open('othernights_pred.json'))}; h = ps[823604]; ra0, de0 = h['two']['ra'], h['two']['dec']
dirs = glob.glob(dc.DD + 'n_night_823604/*/')
img, wt, meta = dc.load_exposure(823604, h['ccd'], ra0=ra0, de0=de0, dirs=dirs); f, var, good = dc.prep(img, wt, meta)
c0 = dc.N // 2; H = 250; sl = (slice(c0 - H, c0 + H), slice(c0 - H, c0 + H))
f = f[sl]; var = var[sl]; good = good[sl]; XI = dc.XI[sl]; ETA = dc.ETA[sl]
co = rl.coadd_on_grid(ra0, de0, 'g', half=H)
# mask: static sources of the coadd (smoothed coadd above 4 of its robust sigma), grown by 2 arcsec; cosmic rays: pixels far above the PSF-smoothed frame
cs = gaussian_filter(co, 2.0); sg = 1.4826 * np.median(np.abs(cs - np.median(cs))); stat = binary_dilation(cs > np.median(cs) + 4 * sg, iterations=8)
sig = np.sqrt(np.median(var[good])); sm = gaussian_filter(np.where(good, f, 0), meta['fwhm'] / 2.355 / dc.PIX)
cr = binary_dilation((f - sm) > 6 * sig, iterations=2)
g = good & ~stat & ~cr
print('seeing', round(meta['fwhm'], 2), 'masked: static', round(float(stat.mean()), 3), 'cosmic rays', round(float(cr.mean()), 4))
def fl(sig_arcsec):
    n, d = dc.mf(f, var, g, sig_arcsec); return np.where(d > 0, n / np.maximum(d, 1e-30), 0), np.where(d > 0, 1 / np.sqrt(np.maximum(d, 1e-30)), np.inf), d
out = {}
for name, s_as in (('psf', meta['fwhm'] / 2.355), ('fwhm3', np.hypot(3 / 2.355, meta['fwhm'] / 2.355))):
    F, E, D = fl(s_as); ok = D > 0.5 * np.median(D[D > 0]); Z = np.where(ok, F / E, np.nan)
    sp = 1.4826 * np.nanmedian(np.abs(Z - np.nanmedian(Z))); Zn = (Z - np.nanmedian(Z)) / sp
    def at(ra, de):
        xi = (ra - ra0) * np.cos(np.radians(de0)) * 3600; eta = (de - de0) * 3600; ix = int(round(H - xi / dc.PIX)); iy = int(round(H + eta / dc.PIX)); return iy, ix
    iy, ix = at(217.13133, -30.47911)
    box = Zn[iy - 4:iy + 5, ix - 4:ix + 5]; k = np.unravel_index(np.nanargmax(box), box.shape); py, px = iy - 4 + k[0], ix - 4 + k[1]
    rng = np.random.default_rng(3); nul = []
    while len(nul) < 2000:
        y, x = rng.integers(10, 2 * H - 10, 2)
        b = Zn[y - 4:y + 5, x - 4:x + 5]
        if np.isfinite(b).mean() < 0.8 or np.hypot(y - iy, x - ix) < 40: continue
        nul.append(np.nanmax(b))
    nul = np.array(nul)
    out[name] = dict(z_at_place=float(Zn[iy, ix]), z_best_within_1arcsec=float(box[k]), flux=float(F[py, px]), err=float(E[py, px]), mag=float(22.5 - 2.5 * np.log10(max(F[py, px], 1e-9))), offset_arcsec=[float(-(px - ix) * dc.PIX), float((py - iy) * dc.PIX)], p_same_search=float((nul >= box[k]).mean()), null_p99=float(np.percentile(nul, 99)), spread=float(sp), masked_at_place=bool(not g[iy, ix]))
    print(name, json.dumps(out[name]))
# the TESS brightness in g on that date (g 21.5 at 23 May 2018 scaled): fraction A
scale = (17.12 * 16.17 / (h['two']['r'] * h['two']['delta'])) ** 2; Fexp = 10 ** (-0.4 * (21.5 - 22.5)) * scale
for name in out: out[name]['A_of_tess'] = out[name]['flux'] / Fexp
print('A (share of the TESS light, g 21.5 assumed):', {n: round(o['A_of_tess'], 3) for n, o in out.items()})
json.dump(out, open('step5_feb2019_check.json', 'w'), indent=1)
# --- region test with the three-epoch orbit (TESS + 23 May 2018; no February data): amendment 5 (B), with the coadd mask in place of reference frames (after unblinding)
C = np.array(h['three']['cov']) + 2.0 ** 2 * np.eye(2); Ci = np.linalg.inv(C)
dx = XI - (h['three']['ra'] - ra0) * np.cos(np.radians(de0)) * 3600; dy = ETA - (h['three']['dec'] - de0) * 3600
d2 = Ci[0, 0] * dx * dx + 2 * Ci[0, 1] * dx * dy + Ci[1, 1] * dy * dy; reg = d2 <= 11.8
F, E, D = fl(meta['fwhm'] / 2.355); ok = D > 0.5 * np.median(D[D > 0]); Z = np.where(ok, F / E, np.nan); sp = 1.4826 * np.nanmedian(np.abs(Z - np.nanmedian(Z))); Zn = (Z - np.nanmedian(Z)) / sp
zt = np.nanmax(np.where(reg, Zn, np.nan)); py, px = np.unravel_index(np.nanargmax(np.where(reg, Zn, -99)), Zn.shape)
ys, xs = np.where(reg); oy = ys - int(ys.mean()); ox = xs - int(xs.mean()); rng = np.random.default_rng(12); nul = []
tries = 0
while len(nul) < 1000 and tries < 200000:
    tries += 1; y = rng.integers(0, 2 * H); x = rng.integers(0, 2 * H); yy = y + oy; xx = x + ox
    if yy.min() < 0 or xx.min() < 0 or yy.max() >= 2 * H or xx.max() >= 2 * H: continue
    if np.hypot(y - ys.mean(), x - xs.mean()) * dc.PIX < 12: continue
    if (np.hypot(yy - py, xx - px) < 8).any(): continue   # a null region must not hold the target peak itself
    v = Zn[yy, xx]
    if np.isfinite(v).mean() < 0.6: continue
    nul.append(np.nanmax(v))
nul = np.array(nul)
sig_d = float(np.sqrt(d2[py, px]))
res = dict(region_px=int(reg.sum()), region_unmasked=float(np.isfinite(Zn[reg]).mean()), z_max=float(zt), ra=float(ra0 + XI[py, px] / 3600 / np.cos(np.radians(de0))), dec=float(de0 + ETA[py, px] / 3600), flux=float(F[py, px]), err=float(E[py, px]),
           offset_from_three_epoch_arcsec=[float(dx[py, px]), float(dy[py, px])], mahalanobis_sigma=sig_d, n_null=int(len(nul)), p=float((nul >= zt).mean()), null_p99=float(np.percentile(nul, 99)), null_max=float(nul.max()))
print('REGION TEST 15 Feb 2019:', json.dumps(res))
out['region_three_epoch'] = res; json.dump(out, open('step5_feb2019_check.json', 'w'), indent=1)
