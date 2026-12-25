"""WFI raw frame has no sky coordinates: find chip, orientation and a first solution by voting with Gaia stars; writes img/WFI...fits (one chip with a TAN header). wfi.py WORKDIR"""
import sys, os, numpy as np, sep; sys.path.insert(0, 'second/code'); from mpc1_code1 import tan, cKDTree, fits, WCS, least_squares; import csv
W = sys.argv[1] + '/'; G = np.genfromtxt(W + 'cat/gaia_WFI.2011-11-02T02:15:09.971.csv', delimiter=',', names=True); dt = 2011.84 - 2016; ra = G['ra'] + np.nan_to_num(G['pmra']) * dt / 3.6e6 / np.cos(np.radians(G['dec'])); de = G['dec'] + np.nan_to_num(G['pmdec']) * dt / 3.6e6; g = G['phot_g_mean_mag']
h = fits.open(W + 'img/wfi.fits'); H = h[0].header; r0, d0 = H['RA'], H['DEC']; X, Y = tan(ra, de, r0, d0); best = None
for x in h[1:]:
    d = x.data.astype(np.float32); ov = np.median(d[:, :40]); d = (d - ov)[:, 50:2046].copy(order='C'); bad = d > 55000; bk = sep.Background(d, mask=bad, bw=64, bh=64); s = d - bk.back(); ob = sep.extract(s, 8., err=bk.rms(), mask=bad, minarea=8); ob = ob[ob['a'] < 6]; b = np.argsort(-ob['flux'])[:120]
    mx = ob['x'][b] + 50 - x.header['CRPIX1'] - 4060; my = ob['y'][b] - x.header['CRPIX2'] - 4110; br = g < 18.5
    for sx in (1, -1):
        for sy in (1, -1):
            for rot in np.radians(np.arange(-1.2, 1.21, .3)):
                u, v = sx * mx * .238, sy * my * .238; U, V = u * np.cos(rot) - v * np.sin(rot), u * np.sin(rot) + v * np.cos(rot); dX = (X[br][None] - U[:, None]).ravel(); dY = (Y[br][None] - V[:, None]).ravel(); k = (abs(dX) < 90) & (abs(dY) < 90)
                if k.sum() < 5: continue
                T = cKDTree(np.c_[dX[k], dY[k]]); n = np.array([len(a) for a in T.query_ball_point(T.data, 1.5)]); j = n.argmax()
                if best is None or n[j] > best[0]: best = (n[j], x.name, sx, sy, np.degrees(rot), T.data[j], s, ob, x, bk)
    print(x.name, len(ob), best[:6], flush=True)
n, name, sx, sy, rot, sh, s, ob, x, bk = best; rot = np.radians(rot); u, v = sx * (ob['x'] + 50 - x.header['CRPIX1'] - 4060) * .238, sy * (ob['y'] - x.header['CRPIX2'] - 4110) * .238; U, V = u * np.cos(rot) - v * np.sin(rot) + sh[0], u * np.sin(rot) + v * np.cos(rot) + sh[1]; T = cKDTree(np.c_[X, Y]); c = [None, None]
for tol in (3, 2, 1, .7):
    q, j = T.query(np.c_[U, V]); m = (q < tol) & (g[j] < 20.5); A = np.c_[np.ones(len(ob)), ob['x'] / 1000, ob['y'] / 1000]; c = [least_squares(lambda p, z=z: A[m] @ p - z[j[m]], np.linalg.lstsq(A[m], z[j[m]], rcond=None)[0], loss='soft_l1', f_scale=.2).x for z in (X, Y)]; U, V = A @ c[0], A @ c[1]
print('matched', m.sum(), 'scatter', np.std(U[m] - X[j[m]]), np.std(V[m] - Y[j[m]]), c)
w = WCS(naxis=2); w.wcs.ctype = ['RA---TAN', 'DEC--TAN']; w.wcs.crval = [r0, d0]; w.wcs.cd = np.array([[c[0][1], c[0][2]], [c[1][1], c[1][2]]]) / 1000 / 3600; w.wcs.crpix = np.linalg.solve(np.array([[c[0][1], c[0][2]], [c[1][1], c[1][2]]]) / 1000, -np.array([c[0][0], c[1][0]])) + 1
hd = w.to_header(); hd['GAIN'] = x.header.get('HIERARCH ESO DET OUT1 CONAD', 2.0); hd['EXTNAME'] = name; fits.writeto(W + 'img/WFI.2011-11-02T02:15:09.971.fits', (s + bk.back()).astype(np.float32), hd, overwrite=True); print(hd['GAIN'], w.all_world2pix(19.616950, 26.919171, 0), s.shape)
