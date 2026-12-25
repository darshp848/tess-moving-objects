"""Speed of the free sources of c39stack.py: S/N summed over the four exposures as a function of the shift per step. A belt asteroid moves some tenths of an arcsec a minute, C39 0.13."""
import os, sys, json, io, contextlib, numpy as np; sys.path.insert(0, os.environ['R'] + '/code')
with contextlib.redirect_stdout(io.StringIO()): import c39cfht as q
from scipy.ndimage import map_coordinates
g = np.arange(-1.6, 1.61, .1)
for n, a, d in (('A', 112.22770, 17.66862), ('B', 112.19462, 17.67081), ('C', 112.20255, 17.67552), ('D', 112.19330, 17.67647), ('E', 112.22019, 17.67743), ('F', 112.21086, 17.68343), ('G', 112.17940, 17.69743), ('H', 112.18879, 17.68483), ('K', 112.19931, 17.68451)):
    # quick version: pixel scale and orientation are the same in all four
    P = [C.w.all_world2pix([[a + (q.I[0].off[0] - C.off[0]) / 3600 / q.c, d + (q.I[0].off[1] - C.off[1]) / 3600]], 0)[0] for C in q.I]; cd = q.I[0].w.pixel_scale_matrix; M = np.linalg.inv(cd) / 3600; W = [10**(.4 * (C.zp - 27.)) / C.sd for C in q.I]; W2 = np.sqrt(sum(w * w for w in W)); s = np.arange(-1.2, 1.21, .15); RX, RY, DX, DY = np.meshgrid(g, g, s, s, indexing='ij'); T = 0
    for k, C in enumerate(q.I):
        E = DX + RX * (k - 1.5); N = DY + RY * (k - 1.5); px = P[k][0] + M[0, 0] * E + M[0, 1] * N; py = P[k][1] + M[1, 0] * E + M[1, 1] * N; T = T + map_coordinates(np.nan_to_num(C.sn), [py, px], order=1) * W[k]
    T = T / W2; Z = T.max((2, 3)); i = np.unravel_index(Z.argmax(), Z.shape); z0 = Z[np.argmin(abs(g - q.rate[0])), np.argmin(abs(g - q.rate[1]))]; ok = Z > Z.max() - .5 * 2.3 / max(Z.max(), 1) * 2; one = [float(np.nanmax(C.sn[int(p[1]) - 6:int(p[1]) + 7, int(p[0]) - 6:int(p[0]) + 7])) for C, p in zip(q.I, P)]
    print(n, a, d, 'best S/N %.1f at %.1f E %.1f N arcsec per step; with the motion of C39 %.1f; range of speeds within 1 sigma E %.1f..%.1f N %.1f..%.1f; single exposures' % (Z.max(), g[i[0]], g[i[1]], z0, g[np.where(ok)[0].min()], g[np.where(ok)[0].max()], g[np.where(ok)[1].min()], g[np.where(ok)[1].max()]), np.round(one, 1), flush=True)
