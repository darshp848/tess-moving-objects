"""Worker N: place, speed and path of the S9 1-1 + S35 2-3 object in Sectors 62 and 89 from the joint orbit (session P's code in a worktree of `linker` at /home/user/revp)."""
import sys, numpy as np; sys.path[:0] = ['/home/user/revp/tools/p']; sys.argv = ['x', 's0009_1_1', 'fast', '313.4', '692.8', 's0035_2_3', 'fast', '1375.1', '540.1']
import third, ahead, lite
from lite import link, known, ephem
a = sys.argv; t = [third.track(a[i], a[i + 1], float(a[i + 2]), float(a[i + 3])) for i in (1, 5)]; q, D, P = third.cloud(t)
for s, c, k in ((62, 2, 4), (89, 2, 1)):
    ahead.headers([s]); h = ahead.H[s, 1, 1]; T = (h['t0'] + h['t1']) / 2 + 2457000; ts = np.array([T - 10, T - .5, T, T + .5, T + 10]); o = ephem.tess(ts); z = ahead.cen(s, c, k)
    R = np.array([link.model(p, D.F, D.o0, D.t0, ts, o, link.PT[0], link.PP, link.MASS) for p in P]); XY = []
    for j in range(5):
        u = R[:, j] / np.linalg.norm(R[:, j], axis=1)[:, None]; XY.append(np.array(known.sky2pix(z[0], *known.unit2sky(u.T))))
    XY = np.array(XY); v = XY[3] - XY[1]; pc = lambda q: np.round(np.nanpercentile(q, [2.5, 50, 97.5]), 2).tolist()
    print(f'S{s} {c}-{k} t0 {h["t0"]:.1f} t1 {h["t1"]:.1f}', 'x', pc(XY[2, 0]), 'y', pc(XY[2, 1]), 'vx', pc(v[0]), 'vy', pc(v[1]), 'dist?', pc(np.linalg.norm(R[:, 2], axis=1)), 'path', [np.round(np.nanmedian(XY[j], axis=1)).tolist() for j in (0, 2, 4)])
