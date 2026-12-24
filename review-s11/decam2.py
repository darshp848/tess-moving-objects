"""Step 5, amendment 2: per-band difference (23 May minus other nights), no source mask; and a direct look at the strongest first-pass peak."""
import json, numpy as np, decam as dc
from scipy.ndimage import maximum_filter
TARGET = [(750142, 'N25'), (750143, 'N25'), (750144, 'N25'), (750148, 'N25'), (750149, 'N25'), (750150, 'N25'), (750151, 'N25'), (750152, 'N25'), (750153, 'N25')]
REF = [(e, 'N25') for e in (737034, 737035, 737037, 737083, 737084, 737086, 737285, 737286, 737288)] + [(e, 'N29') for e in (741226, 741227, 741229, 741746, 741747, 741749, 742219, 742220, 742222, 742751, 742752, 742754)]
EXPECT = dict(g=10 ** (-0.4 * (21.5 - 22.5)), r=10 ** (-0.4 * (20.9 - 22.5)), z=10 ** (-0.4 * (20.6 - 22.5)))
u = dc.XI * dc.ax[0] + dc.ETA * dc.ax[1]; v = dc.XI * dc.axp[0] + dc.ETA * dc.axp[1]
region = (np.abs(u) <= 109) & (np.abs(v) <= 14)
def load(lst):
    fr = []
    for e, c in lst:
        img, wt, meta = dc.load_exposure(e, c, shift=(0, 0))
        if meta is None: continue
        f, var, good = dc.prep(img, wt, meta); fr.append(dict(f=f, var=var, good=good, meta=meta))
    return fr
tgt = load(TARGET); ref = load(REF)
def stack(fr, band, sig=None):
    num = 0; den = 0
    for q in fr:
        if q['meta']['filter'] != band: continue
        s = q['meta']['fwhm'] / 2.355 if sig is None else sig
        n, d = dc.mf(q['f'], q['var'], q['good'], s); num = num + n; den = den + d
    return num, den
out = dict(bands={})
maps = {}
for band in 'zrg':
    nt, dt = stack(tgt, band); nr, dr = stack(ref, band)
    ok = (dt > 0.5 * np.median(dt[dt > 0])) & (dr > 0.3 * np.median(dr[dr > 0]))
    ft = nt / np.maximum(dt, 1e-30); fr_ = nr / np.maximum(dr, 1e-30)
    diff = ft - fr_; err = np.sqrt(1 / np.maximum(dt, 1e-30) + 1 / np.maximum(dr, 1e-30)); z = np.where(ok, diff / err, -99)
    maps[band] = dict(ft=ft, fr=fr_, z=z, err=err, ok=ok, et=1 / np.sqrt(np.maximum(dt, 1e-30)))
    pk = (z == maximum_filter(z, size=9)) & ok & (z > 8) & (diff > 0.3 * EXPECT[band]) & (fr_ < 0.3 * ft)
    ctrl = ok & ~((np.abs(u) <= 120) & (np.abs(v) <= 25))
    inreg = pk & region; inctl = pk & ctrl
    blind = float(((fr_ > 0.5 * EXPECT[band]) & region).sum() / region.sum()); notok = float((~ok & region).sum() / region.sum())
    lst = [dict(xi=float(dc.XI[y, x]), eta=float(dc.ETA[y, x]), u=float(u[y, x]), v=float(v[y, x]), z=float(z[y, x]), flux=float(ft[y, x]), mag=float(22.5 - 2.5 * np.log10(ft[y, x])), ref_flux=float(fr_[y, x])) for y, x in zip(*np.where(inreg))]
    out['bands'][band] = dict(expected_flux=EXPECT[band], sigma_point_target=float(np.median(maps[band]['et'][region & ok])), n_region=int(inreg.sum()), n_control=int(inctl.sum()), area_ratio=float(ctrl.sum() / (region & ok).sum()), blind_share=blind, no_data_share=notok, region_list=lst,
                             control_fluxes=[float(x) for x in np.sort(ft[inctl])[-10:]])
    print(band, json.dumps(out['bands'][band])[:900], flush=True)
# direct look at the first-pass peak: xi -49.256, eta -8.122 at the middle frame (object frame); position per frame in static sky = that + shift(t)
p0 = np.array([-49.256, -8.122]); look = []
for q in tgt:
    m = q['meta']; sh = dc.rate * (m['mjd'] + m['exptime'] / 2 / 86400 - (dc.MJD0 + 31.5 / 86400)) * 24; c = p0 + sh
    n, d = dc.mf(q['f'], q['var'], q['good'], m['fwhm'] / 2.355)
    ix = int(round(dc.N // 2 - c[0] / dc.PIX)); iy = int(round(dc.N // 2 + c[1] / dc.PIX))
    # centroid of the PSF-matched flux map within +-1.5 arcsec
    h = 6; sub = (n / np.maximum(d, 1e-30))[iy - h:iy + h + 1, ix - h:ix + h + 1]; sy, sx = np.unravel_index(np.argmax(sub), sub.shape)
    look.append(dict(expnum=m['expnum'], band=m['filter'], flux=float(n[iy, ix] / d[iy, ix]), err=float(1 / np.sqrt(d[iy, ix])), peak_offset_arcsec=[float(-(sx - h) * dc.PIX), float((sy - h) * dc.PIX)], peak_flux=float(sub.max())))
    print(look[-1], flush=True)
out['look_frames'] = look
ixm = int(round(dc.N // 2 - p0[0] / dc.PIX)); iym = int(round(dc.N // 2 + p0[1] / dc.PIX))
for band in 'zrg':
    m = maps[band]; print('look', band, 'target-night flux', m['ft'][iym, ixm], '+-', m['et'][iym, ixm], 'other nights', m['fr'][iym, ixm], 'diff z', m['z'][iym, ixm])
    out.setdefault('look_bands', {})[band] = dict(target=float(m['ft'][iym, ixm]), err=float(m['et'][iym, ixm]), other=float(m['fr'][iym, ixm]), z=float(m['z'][iym, ixm]))
# static-sky neighbourhood: brightest other-night source within 15 arcsec (r band)
m = maps['r']; yy, xx = np.mgrid[0:dc.N, 0:dc.N]; near = np.hypot(xx - ixm, yy - iym) * dc.PIX < 15
k = np.argmax(np.where(near, m['fr'], -1)); ky, kx = np.unravel_index(k, m['fr'].shape)
out['look_neighbour_r'] = dict(flux=float(m['fr'][ky, kx]), mag=float(22.5 - 2.5 * np.log10(max(m['fr'][ky, kx], 1e-9))), dist_arcsec=float(np.hypot(kx - ixm, ky - iym) * dc.PIX))
print('brightest other-night r source within 15 arcsec of the look place:', out['look_neighbour_r'])
np.save(dc.DD + 'look_cut_r_target.npy', maps['r']['ft'][iym - 120:iym + 121, ixm - 120:ixm + 121]); np.save(dc.DD + 'look_cut_r_other.npy', maps['r']['fr'][iym - 120:iym + 121, ixm - 120:ixm + 121])
json.dump(out, open('step5_decam2.json', 'w'), indent=1)
