"""Test 3 for every season: three time blocks of equal weight, centroid of the stack peak against the orbit (their final orbit)."""
import numpy as np, json, lib, sys
from scipy.optimize import least_squares
name = sys.argv[1] if len(sys.argv) > 1 else 'ex_final_all'
Z = np.load(lib.W + name + '.npz'); M = Z['map']; t = Z['t']; n = len(t); g = np.arange(-10, 10.01, .25); GE, GN = np.meshgrid(g, g); R = np.hypot(GE, GN); phi0 = M[:, 1, 40, 40]
seas = np.floor((t - 2451545 - 182) / 365.25).astype(int) + 2000; out = []
for s in np.unique(seas):
    idx = np.where(seas == s)[0]
    if phi0[idx].sum() < .04 * phi0.sum(): continue
    cw = np.cumsum(phi0[idx]) / phi0[idx].sum()
    for b in range(3):
        ii = idx[(cw > b / 3) & (cw <= (b + 1) / 3 + 1e-12)]; a, bb = M[ii, 0].sum(0), M[ii, 1].sum(0); S = a / np.sqrt(np.maximum(bb, 1e-9)); k = R <= 4; j = np.unravel_index(np.where(k, S, -9).argmax(), S.shape)
        q = least_squares(lambda q: q[0] * np.exp(-((GE[k] - q[1]) ** 2 + (GN[k] - q[2]) ** 2) / 2 / q[3] ** 2) + q[4] - S[k], [S[j], GE[j], GN[j], 1.3, 0.], bounds=([0, -4, -4, .5, -3], [200, 4, 4, 4, 3])).x
        ue, un = Z['ue'][ii].mean(), Z['un'][ii].mean(); nr = np.hypot(ue, un); ue, un = ue / nr, un / nr; err = q[3] / max(q[0], 1e-3)
        out.append(dict(season=int(s), block=b + 1, images=int(len(ii)), mjd=float(np.average(t[ii], weights=phi0[ii]) - 2400000.5), mjd_from=float(t[ii].min() - 2400000.5), mjd_to=float(t[ii].max() - 2400000.5), sn_exact=float(S[40, 40]), peak=float(q[0]), E=float(q[1]), N=float(q[2]), err=float(err), along=float(q[1] * ue + q[2] * un), across=float(-q[1] * un + q[2] * ue), width=float(q[3]), rate=float(Z['rate'][ii].mean())))
        o = out[-1]; print('%d-%d  n %3d  MJD %.0f-%.0f  S/N %5.2f  E %+.2f N %+.2f +-%.2f  along %+.2f across %+.2f  width %.2f  motion %3.0f"/d' % (s, b + 1, o['images'], o['mjd_from'], o['mjd_to'], o['sn_exact'], o['E'], o['N'], o['err'], o['along'], o['across'], o['width'], o['rate']))
A = np.array([[o['E'], o['N'], o['err'], o['along'], o['across'], o['sn_exact']] for o in out]); m = A[:, 5] >= 5
print('blocks', len(out), 'with S/N >= 5:', m.sum(), '| rms offset E %.2f N %.2f | chi2 per number with my errors %.2f | largest offset in sigma %.1f | mean along %+.2f across %+.2f' % (A[m, 0].std(), A[m, 1].std(), np.mean((A[m, :2] / A[m, 2:3]) ** 2), np.abs(A[m, :2] / A[m, 2:3]).max(), A[m, 3].mean(), A[m, 4].mean()))
json.dump(out, open(f't3_blocks_{name}.json', 'w'), indent=1)
