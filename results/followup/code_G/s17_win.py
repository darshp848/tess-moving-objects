"""Session G: positions of the S17 1-4 source from ZTF stacks in time windows. s17_win.py MAPS.npz [MAPS2.npz ...] -- LO,HI LO,HI ...  (days from mid-sector)
Maps are on a 1 arcsec grid centred on the place of worker B's orbit at each image time (s17_ztf.py). For each window the images are summed at every rigid offset;
the peak of the S/N map is fitted with a 2-D Gaussian (7 x 7 arcsec). Output: offset, S/N, r magnitude, and the sky place at the weight-mean time (B's orbit place + offset)."""
import sys, json, math, numpy as np
sys.path.insert(0, '/root/work/g_s17/b'); import arc
from scipy.optimize import least_squares
from s17_ztf import P, p, W
k = sys.argv.index('--'); M = [np.load(f) for f in sys.argv[1:k]]; H = int(min(m['H'] for m in M)); cut = lambda a, h: a[:, h - H:h + H + 1, h - H:h + H + 1]
psi = np.concatenate([cut(m['psi'], int(m['H'])) for m in M]); phi = np.concatenate([cut(m['phi'], int(m['H'])) for m in M]); t = np.concatenate([m['t'] for m in M]); filt = np.concatenate([m['filt'] for m in M]); day = t - P.t0; out = []
print(len(t), 'images, days %.1f to %.1f' % (day.min(), day.max()), {f: int((filt == f).sum()) for f in set(filt)})
def zmap(sel): a = psi[sel].sum(0); b = phi[sel].sum(0); return np.where(b > 0, a / np.sqrt(np.maximum(b, 1e-9)), 0), a, b
for w in sys.argv[k + 1:]:
    lo, hi = map(float, w.split(',')); sel = (day >= lo) & (day < hi); n = int(sel.sum())
    if n < 3: print(w, 'images', n); continue
    Z, a, b = zmap(sel); yy, xx = np.indices(Z.shape) - H; R = np.hypot(xx, yy); z0 = Z[H, H]; near = np.where(R <= 5, Z, -9); j = np.unravel_index(near.argmax(), Z.shape); far = np.where(R <= 45, Z, -9); jf = np.unravel_index(far.argmax(), Z.shape)
    ctrl = Z[(R > 12) & (R <= 45)]; sd = 1.4826 * np.median(abs(ctrl - np.median(ctrl))); q = Z[j[0] - 3:j[0] + 4, j[1] - 3:j[1] + 4]; gy, gx = np.indices(q.shape) - 3
    f = lambda v: (v[0] * np.exp(-((gx - v[1]) ** 2 + (gy - v[2]) ** 2) / 2 / v[3] ** 2) - q).ravel(); r = least_squares(f, [Z[j], 0, 0, 1.2], bounds=([0, -2.5, -2.5, .5], [1e3, 2.5, 2.5, 4])); dx, dy = j[1] - H + r.x[1], j[0] - H + r.x[2]
    wt = b[H, H] and phi[sel][:, H, H]; tw = float((t[sel] * wt).sum() / wt.sum()); U = P.sky(p, np.array([tw]), arc.observer(np.array([tw])))[0, 0]; ra0 = math.degrees(math.atan2(U[1], U[0])) % 360; de0 = math.degrees(math.asin(U[2])); ra = ra0 + dx / 3600 / math.cos(math.radians(de0)); de = de0 + dy / 3600
    mag = arc.Z.ZP0 - 2.5 * math.log10(max(a[j] / b[j], 1e-9)); lim5 = arc.Z.ZP0 - 2.5 * math.log10(5 / math.sqrt(b[H, H])); err = max(.3, 1.0 / max(Z[j], 1))
    o = dict(window=[lo, hi], images=n, mjd=tw, day=tw - P.t0, sn_at_orbit=float(z0), sn_peak=float(Z[j]), off_E=float(dx), off_N=float(dy), width=float(r.x[3]), rmag=float(mag), lim5=float(lim5), ra=ra, dec=de, err=err, ctrl_sd=float(sd), ctrl_max=float(ctrl.max()), best45=float(Z[jf]), best45_off=[int(jf[1] - H), int(jf[0] - H)], n_above_peak45=int((ctrl >= Z[j]).sum()), n_ctrl=int(ctrl.size))
    out.append(o); print('days %+.0f to %+.0f: %3d images, mean day %+.1f | S/N at B orbit %.1f, peak %.1f at E %+.2f N %+.2f (width %.1f"), r %.2f, 5-sigma depth %.2f | elsewhere within 45": sd %.2f max %.1f at %s' % (lo, hi, n, o['day'], z0, Z[j], dx, dy, r.x[3], mag, lim5, sd, ctrl.max(), o['best45_off']), flush=True)
json.dump(json.loads(json.dumps(out, default=float)), open(W + "windows.json", "w"), indent=1)
