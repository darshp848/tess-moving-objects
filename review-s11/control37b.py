"""S37 control, simpler form: path fixed to the JPL geocentric path (quadratic) plus P x TESS parallax term; only P and a common shift (dx,dy within 2 px) free."""
import json, numpy as np, rev, control
from astropy.wcs import WCS; from astropy.io import fits
des = '2012 TM358'; tag = 's0037_1_2'; tr = (2306.5, 2334.0)
meta = json.load(open(rev.D + tag + '_meta.json')); w = WCS(fits.Header.fromstring(meta['hdr'], sep='\n'))
eg = control.horizons_tess(des, *tr, center="'500@399'"); xyg = w.all_world2pix(eg[:, 1:3], 0)
et = control.horizons_tess(des, *tr); xyt = w.all_world2pix(et[:, 1:3], 0)
inb = (xyt[:, 1] > meta['y0'] + 12) & (xyt[:, 1] < meta['y1'] - 12) & (xyt[:, 0] > 60)
tin = eg[inb, 0]; xlo = int(max(44, xyt[inb, 0].min() - 300)); xhi = int(min(2092, xyt[inb, 0].max() + 300))
r = rev.load_raw(tag, xlo, xhi); k = (r['t'] > tin.min()) & (r['t'] < tin.max())
for q in ('t', 'cube', 'stray'): r[q] = r[q][k]
r = rev.clean(r)
geo = np.load(rev.D + 'tess_geo_s37.npy'); dist = float(np.nanmean(et[inb, 5]))
gx = np.interp(r['t'], eg[:, 0], xyg[:, 0]); gy = np.interp(r['t'], eg[:, 0], xyg[:, 1])
tx = np.interp(r['t'], et[:, 0], xyt[:, 0]); ty = np.interp(r['t'], et[:, 0], xyt[:, 1])
par, radec, J = rev.par_term(r, float(np.median(gx)), float(np.median(gy)), dist, geo)
print('my parallax term vs JPL (TESS minus geocentric), px rms of difference', np.std(par[:, 0] - (tx - gx)), np.std(par[:, 1] - (ty - gy)), 'amplitude', np.std(tx - gx), np.std(ty - gy))
spread = rev.calib(r, tx, ty)[0]
res = []
for P in np.arange(-1, 3.01, 0.125):
    best = max(rev.raw_sn(r, gx + P * par[:, 0] + dx, gy + P * par[:, 1] + dy) for dx in np.arange(-2, 2.01, 0.5) for dy in np.arange(-2, 2.01, 0.5))
    res.append((float(P), float(best / spread)))
res = np.array(res); i = res[:, 1].argmax(); z2 = res[:, 1] ** 2
co = np.polyfit(res[i - 2:i + 3, 0], z2[i - 2:i + 3], 2)
S, Dn = rev.stack(r, tx, ty)
out = dict(name=des, V_jpl=float(np.nanmean(et[inb, 3])), dist_jpl=dist, bins=int(len(r['t'])), z_on_jpl_track=float(S / np.sqrt(Dn) / spread), flux=float(S / Dn), flux_err=float(spread / np.sqrt(Dn)), spread=float(spread),
           P_best=float(-co[1] / 2 / co[0]), P_err=float(1 / np.sqrt(-co[0])), scan=res.tolist())
print(json.dumps(out)); json.dump(out, open('control_s37_fixed.json', 'w'), indent=1)
