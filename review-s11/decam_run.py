"""Step 5 run: 23 May 2018 frames in the object's frame, four shapes, static sky from other nights, control area, injections."""
import json, numpy as np, decam as dc, sys, pickle
from scipy.ndimage import maximum_filter, binary_dilation
TARGET = [(750142, 'N25'), (750143, 'N25'), (750144, 'N25'), (750148, 'N25'), (750149, 'N25'), (750150, 'N25'), (750151, 'N25'), (750152, 'N25'), (750153, 'N25')]
REF = [(e, 'N25') for e in (737034, 737035, 737037, 737083, 737084, 737086, 737285, 737286, 737288)] + [(e, 'N29') for e in (741226, 741227, 741229, 741746, 741747, 741749, 742219, 742220, 742222, 742751, 742752, 742754)]
EXPECT = dict(g=10 ** (-0.4 * (21.5 - 22.5)), r=10 ** (-0.4 * (20.9 - 22.5)), z=10 ** (-0.4 * (20.6 - 22.5)))  # nanomaggies
SHAPES = ['psf', 2.0, 5.0, 10.0]
u = dc.XI * dc.ax[0] + dc.ETA * dc.ax[1]; v = dc.XI * dc.axp[0] + dc.ETA * dc.axp[1]
region = (np.abs(u) <= 105) & (np.abs(v) <= 10)
def load(lst, moving, inject=None):
    fr = []
    for e, c in lst:
        img, wt, meta = dc.load_exposure(e, c, shift=(0, 0))
        if meta is None: print('missing', e, c); continue
        sh = tuple(dc.rate * (meta['mjd'] + meta['exptime'] / 2 / 86400 - (dc.MJD0 + 31.5 / 86400)) * 24) if moving else (0, 0)
        if moving: img, wt, meta = dc.load_exposure(e, c, shift=sh)
        f, var, good = dc.prep(img, wt, meta)
        if inject is not None: f = f + inject(meta)
        fr.append(dict(f=f, var=var, good=good, meta=meta, shift=sh))
    return fr
def stack(fr, shape, mask=None):
    num = 0; den = 0
    for q in fr:
        g = q['good'] if mask is None else (q['good'] & ~mask)
        s = q['meta']['fwhm'] / 2.355 if shape == 'psf' else shape
        n, d = dc.mf(q['f'], q['var'], g, s); num = num + n; den = den + d
    return num, den
def zmap(num, den): return np.where(den > 0, num / np.sqrt(np.maximum(den, 1e-30)), 0)
out = dict(pred=dict(ra=dc.RA0, dec=dc.DE0), frames=[])
tgt = load(TARGET, True); ref = load(REF, False); tgt_static = load(TARGET, False)
for q in tgt: out['frames'].append(dict(q['meta'], shift=[float(q['shift'][0]), float(q['shift'][1])], depth5_point=float(22.5 - 2.5 * np.log10(5 * np.sqrt(4 * np.pi * (q['meta']['fwhm'] / 2.355 / dc.PIX) ** 2 * np.nanmedian(q['var'][q['good']]))))))
print('target frames', [(q['meta']['expnum'], q['meta']['filter'], round(q['meta']['fwhm'], 2), round(out['frames'][i]['depth5_point'], 2)) for i, q in enumerate(tgt)])
cover = np.mean([q['good'] for q in tgt], axis=0); print('coverage of region by good pixels', float(cover[region].mean()), 'grid covered', float((cover > 0).mean()))
# static mask from other nights
zr_psf = zmap(*stack(ref, 'psf')); zr_2 = zmap(*stack(ref, 2.0))
mask = binary_dilation((zr_psf > 5) | (zr_2 > 5), iterations=int(round(2 / dc.PIX)))
print('masked share of region', float(mask[region].mean()), 'of all', float(mask.mean()))
res = {}
covered = cover > 0.6
for shape in SHAPES:
    nt, dt = stack(tgt, shape, mask); nr, dr = stack(ref, shape, mask); ns, ds = stack(tgt_static, shape, mask)
    ft = nt / np.maximum(dt, 1e-30); fr_ = nr / np.maximum(dr, 1e-30)
    if shape in (5.0, 10.0):
        z = np.where((dt > 0) & (dr > 0), (ft - fr_) / np.sqrt(1 / np.maximum(dt, 1e-30) + 1 / np.maximum(dr, 1e-30)), 0)
    else:
        z = zmap(nt, dt)
    # valid: enough unmasked weight (at least 30% of the median weight)
    valid = covered & (dt > 0.3 * np.median(dt[covered])) & ~mask
    z = np.where(valid, z, -99)
    # normalise by the robust spread over the control area
    ctrl = valid & ~((np.abs(u) <= 115) & (np.abs(v) <= 20))
    sp = 1.4826 * np.median(np.abs(z[ctrl] - np.median(z[ctrl]))); z = np.where(valid, (z - np.median(z[ctrl])) / sp, -99)
    k = int(max(5, round((1.0 if shape == 'psf' else shape) / dc.PIX * 2))) | 1
    pk = (z == maximum_filter(z, size=k)) & valid
    zt = z[region & valid].max(); iy, ix = np.where(region & valid & (z == zt)); iy, ix = iy[0], ix[0]
    n_ctrl = int((pk & ctrl & (z >= zt)).sum()); area_ratio = float(ctrl.sum() / (region & valid).sum())
    lam = n_ctrl / area_ratio; p = 1 - np.exp(-lam) if n_ctrl > 0 else None
    zs = zmap(ns, ds)
    # static frame: sky position of the peak at mid time is the same grid position (shift zero at MJD0)
    res[str(shape)] = dict(z_max=float(zt), xi=float(dc.XI[iy, ix]), eta=float(dc.ETA[iy, ix]), u=float(u[iy, ix]), v=float(v[iy, ix]), spread_raw=float(sp), n_ctrl_peaks_ge=n_ctrl, area_ratio=area_ratio, p=p, p_upper_if_none=float(1 / (area_ratio + 1)),
                           flux_nmgy=float(ft[iy, ix]), flux_err=float(1 / np.sqrt(dt[iy, ix])), mag=float(22.5 - 2.5 * np.log10(max(ft[iy, ix], 1e-9))), z_other_nights_same_place=float(nr[iy, ix] / np.sqrt(max(dr[iy, ix], 1e-30))), z_static_sum_same_place=float(zs[iy, ix]),
                           ctrl_peaks_top=[float(x) for x in np.sort(z[pk & ctrl])[-8:]], region_valid_share=float((region & valid).sum() / region.sum()))
    print(shape, json.dumps(res[str(shape)]), flush=True)
    np.save(dc.DD + f'zmap_{shape}.npy', z.astype('f4'))
out['shapes'] = res; out['mask_share_region'] = float(mask[region].mean())
pb = [r['p'] if r['p'] is not None else r['p_upper_if_none'] for r in res.values()]; out['best_p'] = float(min(pb)); out['chance_after_4'] = float(1 - (1 - min(pb)) ** 4)
# sensitivity: inject expected sources at 12 control positions
rng = np.random.default_rng(4); pos = []
while len(pos) < 12:
    uu = rng.uniform(-100, 100); vv = rng.choice([-1, 1]) * rng.uniform(35, 150); xi = uu * dc.ax[0] + vv * dc.axp[0]; eta = uu * dc.ax[1] + vv * dc.axp[1]
    ix = int(round(dc.N // 2 - xi / dc.PIX)); iy = int(round(dc.N // 2 + eta / dc.PIX))
    if 150 < ix < dc.N - 150 and 150 < iy < dc.N - 150 and covered[iy, ix] and not mask[iy - 8:iy + 9, ix - 8:ix + 9].any() and all(np.hypot(ix - a, iy - b) > 80 / dc.PIX * 0.5 for a, b in pos): pos.append((ix, iy))
sens = {}
yy, xx = np.mgrid[0:dc.N, 0:dc.N]
for shape in SHAPES:
    def inj(meta, shape=shape):
        s = (meta['fwhm'] / 2.355 if shape == 'psf' else np.hypot(shape, meta['fwhm'] / 2.355)) / dc.PIX; a = np.zeros((dc.N, dc.N), 'f4'); F = EXPECT[meta['filter']]; h = int(5 * s) + 2
        for ix, iy in pos:
            sl = (slice(iy - h, iy + h + 1), slice(ix - h, ix + h + 1)); a[sl] += F * np.exp(-((xx[sl] - ix) ** 2 + (yy[sl] - iy) ** 2) / 2 / s ** 2) / (2 * np.pi * s ** 2)
        return a
    ti = load(TARGET, True, inject=inj); nt, dt = stack(ti, shape, mask); nr, dr = stack(ref, shape, mask)
    if shape in (5.0, 10.0): z = (nt / np.maximum(dt, 1e-30) - nr / np.maximum(dr, 1e-30)) / np.sqrt(1 / np.maximum(dt, 1e-30) + 1 / np.maximum(dr, 1e-30))
    else: z = zmap(nt, dt)
    z0 = np.load(dc.DD + f'zmap_{shape}.npy'); sp = res[str(shape)]['spread_raw']
    zi = [float(z[iy, ix] / sp) for ix, iy in pos]; zb = [float(z0[iy, ix]) for ix, iy in pos]
    sens[str(shape)] = dict(z_injected=zi, z_before=zb, mean_gain=float(np.mean(np.array(zi) - np.array(zb))))
    print('sensitivity', shape, 'mean z gain for a source of the expected brightness', sens[str(shape)]['mean_gain'], 'min', min(np.array(zi) - np.array(zb)), flush=True)
out['sensitivity'] = sens; out['expected_mag'] = dict(g=21.5, r=20.9, z=20.6)
json.dump(out, open('step5_decam.json', 'w'), indent=1)
