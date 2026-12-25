"""C39: sum of the four CFHT exposures along the motion the orbit asks (0.19 arcsec per step), then sources without a Pan-STARRS partner in the predicted region; planted stars; moved places."""
import os, sys, json, numpy as np; sys.path.insert(0, os.environ['R'] + '/code')
import io, contextlib
with contextlib.redirect_stdout(io.StringIO()): import c39cfht as q
from scipy.ndimage import map_coordinates, gaussian_filter, maximum_filter
A = q.I[0]; ny, nx = A.a.shape; X0, Y0 = A.w.all_world2pix([[q.RA, q.DE]], 0)[0]; H = 900; yy, xx = np.mgrid[int(Y0) - H:int(Y0) + H, max(0, int(X0) - H):min(nx, int(X0) + H)]; g = 60; yg, xg = np.mgrid[yy[0, 0]:yy[-1, 0] + g + 1:g, xx[0, 0]:xx[0, -1] + g + 1:g]; sky = A.w.all_pix2world(np.c_[xg.ravel(), yg.ravel()], 0); f = np.stack([(yy - yy[0, 0]) / g, (xx - xx[0, 0]) / g]); S = 0; N = 0
for k, C in enumerate(q.I):
    s = sky.copy(); d = q.rate * k + A.off - C.off; s[:, 0] += d[0] / 3600 / q.c; s[:, 1] += d[1] / 3600; p = C.w.all_world2pix(s, 0); px, py = [map_coordinates(p[:, i].reshape(xg.shape), f, order=1) for i in (0, 1)]; im = map_coordinates(C.a, [py, px], order=1); bd = map_coordinates(C.bad.astype('f4'), [py, px], order=1, cval=1) > .01; w = 10**(.4 * (C.zp - A.zp)); v = (C.sd / w)**-2; ok = ~bd; S = S + np.where(ok, im / w * v, 0); N = N + ok * v
S = S / np.maximum(N, 1e-9); sig = np.median([C.sig for C in q.I]); G = gaussian_filter(S, sig); z = G[N > 0][::37]; sd = 1.4826 * np.median(abs(z - np.median(z))); sn = np.where(N > .5 * N.max(), (G - np.median(z)) / sd, -9); zp = lambda s: A.zp - 2.5 * np.log10(np.maximum(s, .1) * sd * 4 * np.pi * sig**2 / A.exp); print('sum: 5 sigma at r %.2f' % zp(5))
pk = np.argwhere((sn == maximum_filter(sn, 7)) & (sn >= 4.5)); r = A.w.all_pix2world(np.c_[pk[:, 1] + xx[0, 0], pk[:, 0] + yy[0, 0]], 0); xy = np.c_[(r[:, 0] - q.RA) * q.c, r[:, 1] - q.DE] * 3600 + A.off; d, _ = q.T.query(xy); E = np.linalg.inv(np.array(json.load(open('ell.json'))) + np.eye(2)); s = sn[pk[:, 0], pk[:, 1]]; free = d > 1.5; chi = np.einsum('ni,ij,nj->n', xy, E, xy); m = zp(s)
print('sources', len(s), 'free', free.sum(), 'free with r 21.3 to 23.3', (free & (m > 21.3) & (m < 23.3) & (s >= 5)).sum())
for i in np.where((chi < 14) & (d > 1.))[0]: print('   E %.1f N %.1f chi2 %.1f S/N %.1f r %.2f nearest PS1 %.1f"' % (*xy[i], chi[i], s[i], m[i], d[i]), 'RA %.5f Dec %.5f' % (q.RA + xy[i, 0] / 3600 / q.c, q.DE + xy[i, 1] / 3600))
F = xy[free & (m > 21.3) & (m < 23.3) & (s >= 5)]; rng = np.random.default_rng(0); h = []
for _ in range(1000): o = rng.uniform(-120, 120, 2); h.append((np.einsum('ni,ij,nj->n', F - o, E, F - o) < 11.8).any())
print('moved regions that hold a free source: %.2f' % np.mean(h)); np.savez('stack.npz', sn=sn)
smp = rng.multivariate_normal([0, 0], np.linalg.inv(E), 300); px = A.w.all_world2pix(np.c_[q.RA + (smp[:, 0] - A.off[0]) / 3600 / q.c, q.DE + (smp[:, 1] - A.off[1]) / 3600], 0) - [xx[0, 0], yy[0, 0]]; ix = np.rint(px).astype(int); dd, _ = q.T.query(smp)
for V in (22.2, 22.9, 23.3): add = 10**(.4 * (A.zp - V)) * A.exp / (4 * np.pi * sig**2) / sd; v = sn[ix[:, 1], ix[:, 0]]; print('planted r %.1f: S/N %.1f, found and free %.2f' % (V, add, np.mean((v + add >= 5) & (dd > 1.5) & (v > -5))))
