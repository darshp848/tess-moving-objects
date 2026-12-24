"""Conditional check, after unblinding: flux at the place predicted by the orbit TESS + 23 May 2018 + 15 Feb 2019 in the frames of 2 March 2021 (i, 970419) and 25 July 2021 (g, 1019889)."""
import json, glob, numpy as np, decam as dc, regcheck_lib as rl, orb
from scipy.optimize import least_squares
from scipy.ndimage import gaussian_filter, binary_dilation
exec(open('fit4.py').read().split("xs = [1e-3")[0])   # data, res()
xs = [1e-3, 1e-3, 1e-4, 1e-4, 1.0, 1e-3]
o = least_squares(lambda u: res(u, (True, True)), f2['par'], x_scale=xs, method='trf', xtol=1e-14, ftol=1e-14); cov = np.linalg.inv(o.jac.T @ o.jac)
rng = np.random.default_rng(6); X = np.vstack([o.x, o.x + rng.standard_normal((2000, 6)) @ np.linalg.cholesky(cov).T])
ps = {h['expnum']: h for h in json.load(open('othernights_pred.json'))}; REG = {k.split()[1]: v for k, v in json.load(open('regcheck.json')).items() if k.startswith('night')}
out = {}
for e, cb, fexp in ((970419, 'r', 0.49), (1019889, 'g', 0.30)):
    h = ps[e]; tt = np.array([h['mjd'] + h['exptime'] / 2 / 86400]) + 2400000.5 - 2457000 + 69.184 / 86400
    Pp = orb.Prop(t0, t0 - 5, tt[0] + 5, h=4.0).run(orb.state_from(X, t0, obs0)); ra, dec, dist, rh = Pp.observe(tt, orb.earth(tt))
    c = np.cos(np.radians(dec[0, 0])); sra = np.std((ra[0, 1:] - ra[0, 0]) * c * 3600); sde = np.std((dec[0, 1:] - dec[0, 0]) * 3600)
    ra0, de0 = h['two']['ra'], h['two']['dec']; dirs = glob.glob(dc.DD + f'n_night_{e}/*/')
    img, wt, meta = dc.load_exposure(e, h['ccd'], ra0=ra0, de0=de0, dirs=dirs); f, var, good = dc.prep(img, wt, meta)
    c0 = dc.N // 2; H = 250; sl = (slice(c0 - H, c0 + H), slice(c0 - H, c0 + H)); f = f[sl]; var = var[sl]; good = good[sl]
    rg = REG.get(str(e), [0, 0, 0])
    co = rl.coadd_on_grid(ra0, de0, cb, half=H); cs = gaussian_filter(co, 2.0); sg = 1.4826 * np.median(np.abs(cs - np.median(cs)))
    stat = binary_dilation(cs > np.median(cs) + 4 * sg, iterations=8)
    # the frame is displaced by rg against the true sky: move the coadd mask on to the frame
    sy = int(round(rg[1] / dc.PIX)); sx = int(round(rg[0] / dc.PIX)); stat = np.roll(np.roll(stat, sy, axis=0), sx, axis=1)
    sig = np.sqrt(np.median(var[good])); sm = gaussian_filter(np.where(good, f, 0), meta['fwhm'] / 2.355 / dc.PIX); cr = binary_dilation((f - sm) > 6 * sig, iterations=2)
    g = good & ~stat & ~cr; n, d = dc.mf(f, var, g, meta['fwhm'] / 2.355); F = np.where(d > 0, n / np.maximum(d, 1e-30), 0); E = np.where(d > 0, 1 / np.sqrt(np.maximum(d, 1e-30)), np.inf)
    ok = d > 0.5 * np.median(d[d > 0]); Z = np.where(ok, F / E, np.nan); sp = 1.4826 * np.nanmedian(np.abs(Z - np.nanmedian(Z))); Zn = (Z - np.nanmedian(Z)) / sp
    xi = (ra[0, 0] - ra0) * np.cos(np.radians(de0)) * 3600 - rg[0]; eta = (dec[0, 0] - de0) * 3600 + rg[1]
    ix = int(round(H - xi / dc.PIX)); iy = int(round(H + eta / dc.PIX)); hw = int(np.ceil(max(2.0, 3 * max(sra, sde)) / dc.PIX))
    box = Zn[iy - hw:iy + hw + 1, ix - hw:ix + hw + 1]; k = np.unravel_index(np.nanargmax(box), box.shape); py, px = iy - hw + k[0], ix - hw + k[1]
    nul = []
    while len(nul) < 2000:
        y, x = rng.integers(hw + 2, 2 * H - hw - 2, 2); b = Zn[y - hw:y + hw + 1, x - hw:x + hw + 1]
        if np.isfinite(b).mean() < 0.8 or np.hypot(y - iy, x - ix) < 3 * hw: continue
        nul.append(np.nanmax(b))
    nul = np.array(nul); scale = (17.12 * 16.17 / (rh[0, 0] * dist[0, 0])) ** 2
    out[str(e)] = dict(pred_ra=float(ra[0, 0]), pred_dec=float(dec[0, 0]), sigma_arcsec=[float(sra), float(sde)], search_half_arcsec=float(hw * dc.PIX), masked_at_place=bool(not g[iy, ix]), z_at_place=float(Zn[iy, ix]), z_best=float(box[k]), flux=float(F[py, px]), err=float(E[py, px]),
                       offset_arcsec=[float(-(px - ix) * dc.PIX), float((py - iy) * dc.PIX)], expected_flux=float(fexp * scale), expected_sn=float(fexp * scale / np.nanmedian(E[ok])), p=float((nul >= box[k]).mean()), null_p99=float(np.percentile(nul, 99)))
    print(e, json.dumps(out[str(e)]), flush=True)
json.dump(out, open('step5_2021_conditional.json', 'w'), indent=1)
