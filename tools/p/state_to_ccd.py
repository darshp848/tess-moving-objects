"""Pixel of a barycentric ICRF state (au, au/day at JD TDB) at the middle of a CCD-sector. python tools/p/state_to_ccd.py JD x y z vx vy vz S-C-K ..."""
import sys, numpy as np, lite, ahead
from lite import link, ephem, known
def place(jd, st, s, c, k):
    x, v = np.array(st[:3], float), np.array(st[3:], float); t0 = float(np.round(jd - link.PT[0]) + link.PT[0]); i = int(round(t0 - link.PT[0])); d = t0 - jd; a = sum(link.GM * m * (link.PP[i, j] - x) / np.linalg.norm(link.PP[i, j] - x)**3 for j, m in enumerate(link.MASS)); x = x + v * d + a * d * d / 2; v = v + a * d
    ahead.headers([s], (c,), (k,)); h = ahead.H[s, c, k]; w = ahead.cen(s, c, k)[0]; o = []
    for t in ((h['t0'] + h['t1']) / 2 + 2457000 + np.array([-.5, 0, .5])):
        ob = ephem.tess([t])[0]; lt = 0
        for _ in range(4): D = link.propagate(x, v, t0, np.array([t - lt]), link.PT[0], link.PP, link.MASS)[0, :3] - ob; lt = np.linalg.norm(D) / link.C
        o.append(np.array(known.sky2pix(w, *known.unit2sky((D / np.linalg.norm(D))[:, None])))[:, 0])
    return o[1], np.hypot(*(o[2] - o[0])), lt * link.C
if __name__ == '__main__':
    for f in sys.argv[8:]: p, v, d = place(float(sys.argv[1]), list(map(float, sys.argv[2:8])), *map(int, f.split('-'))); print(f, p.round(1), f'{v:.2f} px/day, {d:.2f} au from TESS')
