"""Where do crosstalk copies of a bright planet really lie? usage: cross.py TAG SECTOR CAM CCD HORIZONS_ID"""
from common import *; import rev
from findpl import H
from scipy.ndimage import gaussian_filter, median_filter
tag, sec, cam, own, cmd = sys.argv[1], *map(int, sys.argv[2:5]), sys.argv[5]
w = load.get_wcs(dict(wcs=json.loads((D / f'hdr_{sec}_{cam}_{own}.json').read_text())['hdr'])); HX, HY = 40, 20; out = []; e = None
for ccd in (own, *[c for c in (1, 2, 3, 4) if c != own]):
    z = np.load(D / f'{tag}_{ccd}.npz'); c = rev.sky_sub2(z['cube'][:, :, 44:2092]); t = z['t']; y0 = int(z['y0'])
    if e is None: e = H(cmd, 2457000 + t.min() - .5, 2457000 + t.max() + .5); xy = w.all_world2pix(e[:, 1:3], 0)
    x, y = [np.interp(t, e[:, 0], xy[:, i]) for i in (0, 1)]; c -= np.median(c, 0); sp = 1.4826 * np.median(np.abs(c), 0) + .05; st = 1.4826 * np.median(np.abs(c / sp), (1, 2)); wt = np.where(sp < np.percentile(sp, 95), 1 / sp**2, 0)
    if ccd == own:
        b = np.arange(len(t)); xi, yi = np.rint(x).astype(int), np.rint(y).astype(int) - y0; F = float(np.median([c[k, max(0, yi[k] - 20):yi[k] + 21, xi[k] - 5:xi[k] + 6].sum() for k in b])); print(tag, 'planet flux', round(F), 'x', x.min().round(), x.max().round(), 'y', y.min().round(), y.max().round(), flush=True)
    for o2 in range(4):
        for ori in ('copied', 'mirrored'):
            if ccd == own and ori == 'copied' and o2 == ridx(np.median(x))[0]: continue
            xm = mapped(x, o2, ori); sg = 1 if ridx(xm[0] + 1e-3)[1] > ridx(xm[0])[1] else -1
            N = np.zeros((2 * HY + 1, 2 * HX + 1)); Q = N.copy()
            for b in range(len(t)):
                if not st[b] > 0: continue
                X = int(np.rint(xm[b])) + sg * np.arange(-HX, HX + 1); Y = int(np.rint(y[b])) - y0 + np.arange(-HY, HY + 1); ok = (X >= 512 * o2) & (X < 512 * (o2 + 1)); Yk = (Y >= 0) & (Y < c.shape[1])
                if not ok.any() or not Yk.any(): continue
                ix = np.ix_(Y[Yk], X[ok]); v = c[b][ix]; g = wt[ix] / st[b]**2 * (np.abs(v) < 8 * sp[ix] * st[b]); jx = np.ix_(np.where(Yk)[0], np.where(ok)[0]); N[jx] += v * g; Q[jx] += g
            s = 1.; M = gaussian_filter(N, s); V = gaussian_filter(Q, s / 2**.5) / (4 * np.pi * s**2); z_ = np.where(V > V.max() * .1, M / np.sqrt(np.maximum(V, 1e-30)), 0); good = V > V.max() * .1; fl = np.where(good, M / np.maximum(V, 1e-30), 0); fl -= median_filter(fl, 15)      # smooth glow of the planet removed (added after the first look)
            z_ = np.where(good, fl * np.sqrt(np.maximum(V, 0)), 0); q = z_[good]; z_ = (z_ - np.median(q)) / (1.4826 * np.median(np.abs(q - np.median(q))))
            i, j = np.unravel_index(np.abs(z_).argmax(), z_.shape); C = np.s_[HY - 2:HY + 3, HX - 2:HX + 3]; a, d = np.unravel_index(np.abs(z_[C]).argmax(), (5, 5)); a += HY - 2; d += HX - 2
            out.append(dict(ccd=ccd, output='ABCD'[o2], orient=ori, z_at_0=round(float(z_[a, d]), 1), coef_at_0=float('%.2g' % (fl[a, d] / F)), z_max=round(float(z_[i, j]), 1), offset_index=int(j - HX), offset_row=int(i - HY), coef_max=float('%.2g' % (fl[i, j] / F)), n_over_6=int((np.abs(z_) > 6).sum()))); print(json.dumps(out[-1]), flush=True)
            np.save(D / f'map_{tag}_{ccd}{o2}{ori[0]}.npy', z_.astype('f4'))
    del c, z
(HERE / f'cross_{tag}.json').write_text(json.dumps(dict(tag=tag, sector=sec, cam=cam, ccd=own, flux=F, tracks=out), indent=1))
