"""Worker N: does the reported orbit GCT0028 (G. Cerati, SkyDex: a 39.463, e .2595, i 22.528, node 137.946, peri 301.791, no place along the orbit given) carry the S5 1-1 slow peak (697, 1203) to the S32 1-1 slow peak (696, 1275)?
The place along the orbit is fitted to the Sector 5 position alone (one free number, two coordinates), then the orbit is moved to Sector 32 by two-body motion.  Control: the same with node, tilt or perihelion changed.
usage: cd /home/user/revp; python /path/tools/n/gct28.py      (needs session P's worktree)"""
import sys, numpy as np; sys.path[:0] = ['/home/user/revp', '/home/user/revp/tools/p']
import link_all as A
from lite import link; from search import known
from scipy.optimize import minimize_scalar
k = .01720209895; T = (2458450.994, 2459187.251); S = ((59.8223, -2.9527), (64.5996, -1.5515)); PM = ((97.8, 263.5), (98.9, 265.8))
eph = lambda jd: known.tess(5 if jd < 2458500 else 32)
def obs(jd):
    import ephem; return np.asarray(ephem.tess(np.array([jd]))).reshape(-1, 3)[0]
def pos(el, M, tilt=np.radians(23.4392911)):
    a, e, i, O, w = el[0], el[1], *np.radians(el[2:]); E = M
    for _ in range(80): E = E - (E - e * np.sin(E) - M) / (1 - e * np.cos(E))
    x = a * (np.cos(E) - e); y = a * np.sqrt(1 - e * e) * np.sin(E); cO, sO, cw, sw, ci, si = np.cos(O), np.sin(O), np.cos(w), np.sin(w), np.cos(i), np.sin(i)
    v = np.array([(cO * cw - sO * sw * ci) * x + (-cO * sw - sO * cw * ci) * y, (sO * cw + cO * sw * ci) * x + (-sO * sw + cO * cw * ci) * y, sw * si * x + cw * si * y])
    return np.array([v[0], v[1] * np.cos(tilt) - v[2] * np.sin(tilt), v[1] * np.sin(tilt) + v[2] * np.cos(tilt)])
def sky(el, M0, jd, frame):
    n = k / el[0] ** 1.5; o = obs(jd) - frame(jd); t = jd
    for _ in range(3): p = pos(el, M0 + n * (t - T[0])) - o; d = np.linalg.norm(p); t = jd - d / 173.1446
    return np.degrees(np.arctan2(p[1], p[0])) % 360, np.degrees(np.arcsin(p[2] / d)), d
def sep(a, b): return np.hypot((a[0] - b[0]) * np.cos(np.radians(b[1])), a[1] - b[1]) * 3600
sun = lambda jd: np.asarray(known.sun_state(jd)[0]).ravel()[:3]; zero = lambda jd: np.zeros(3)
def test(el, frame):
    g = np.radians(np.arange(0, 360, .5)); c = [sep(sky(el, m, T[0], frame), S[0]) for m in g]; m = g[int(np.argmin(c))]
    m = minimize_scalar(lambda m: sep(sky(el, m, T[0], frame), S[0]), bounds=(m - .01, m + .01), method='bounded', options=dict(xatol=1e-9)).x
    a = sky(el, m, T[0], frame); b = sky(el, m, T[1], frame); return sep(a, S[0]), sep(b, S[1]), a[2], b[2], np.degrees(m)
if __name__ == '__main__':
    G = [39.463, .2595, 22.528, 137.946, 301.791]
    for nm, fr in (('Sun', sun), ('center of mass', zero)): print(f'{nm}: off in S5 %.0f", off in S32 %.0f", distances %.1f and %.1f au, mean anomaly %.2f' % test(G, fr))
    for j, dv, nm in ((2, .3, 'tilt'), (3, 1, 'node'), (4, 10, 'perihelion'), (0, 2, 'a')):
        for s in (1, -1): H = list(G); H[j] += s * dv; print(f'  control {nm} {s * dv:+}: off in S5 %.0f", off in S32 %.0f", distances %.1f and %.1f au' % test(H, sun)[:4])
