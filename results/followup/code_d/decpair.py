"""Rule 3 with the star-like test. Saves the difference image and the sources."""
import sys; sys.argv = ['x']
from decdiff import *
from scipy.optimize import least_squares


def shape(sn_, D, x, y, sign):
    X, Y = int(round(x)), int(round(y)); s = sign * D[Y - 9:Y + 10, X - 9:X + 10]
    if s.shape != (19, 19): return np.nan, np.nan
    yy, xx = np.mgrid[-9:10, -9:10]; ok = np.isfinite(s)
    def m(p): c, q = np.cos(p[5]), np.sin(p[5]); u, v = (xx - p[1]) * c + (yy - p[2]) * q, -(xx - p[1]) * q + (yy - p[2]) * c; return p[0] * np.exp(-u**2 / 2 / p[3]**2 - v**2 / 2 / p[4]**2) + p[6]
    r = least_squares(lambda p: (m(p) - s)[ok], [np.nanmax(s), 0, 0, 2.2, 2.2, .1, 0], bounds=([0, -3, -3, .3, .3, -4, -np.inf], [np.inf, 3, 3, 12, 12, 4, np.inf]), loss='soft_l1', f_scale=60); return tuple(sorted(np.abs(r.x[3:5]) * 2.355))


def main():
    import decdiff
    h, S = pickle.load(open(D0 / 'orbit.pkl', 'rb')); cc = np.cos(np.radians(11.6)); a, ba, wa, *_ = load(0); b, bb, *_ = load(1); sn, G, w, zp, T, bf = difference(); np.savez_compressed(D0 / 'dec' / 'diff2.npz', sn=sn.astype('f4'), G=G.astype('f4'), b=bf.astype('f4'))
    C = orbits(S, 60000, 5, .05); c = []; E = []; N = []
    for t in T: ra, de, _, _ = C.middle(t, 'decam'); e, n = f.offsets(C.at(t, 'decam'), ra, de); c.append((ra, de)); E.append(e); N.append(n)
    E, N = np.array(E), np.array(N); U = []
    for q, (I, bad, ww) in enumerate(((a, ba, wa), (b, bb, w))):            # shape in the single image of that night, sky removed
        u = find(sn, G, w, zp, 1 - 2 * q); F = np.where(bad, np.nan, flat(I, bad)); X, Y = ww.all_world2pix(u['ra'], u['de'], 0); fw = np.array([shape(None, F, x, y, 1) for x, y in zip(X, Y)]); g = np.all((fw > .65 * SEE[q]) & (fw < 1.35 * np.hypot(SEE[q], 2.5 if True else 0)), 1); u['fw'] = fw; print('night', q + 1, 'sources', len(g), 'star-like', g.sum(), flush=True); U.append({k: v[g] for k, v in u.items()})
    pickle.dump((U, c, E, N, T), open(D0 / 'dec' / 'pair.pkl', 'wb')); H, W = sn.shape; rng = np.random.default_rng(1); ct = []; who = []
    while len(ct) < 400:
        of = rng.uniform(-900, 900), rng.uniform(-300, 400)
        if np.hypot(*of) < 90: continue
        if all(5 < v < m - 5 for q in (0, 1) for se in (-1, 1) for z in (-1, 1) for v, m in zip(w.all_world2pix(c[q][0] + (of[0] + se * 45) / 3600 / cc, c[q][1] + (of[1] + z * 32) / 3600, 0), (W, H))): p = pairs(*U, E, N, c, of)[0]; ct.append(len(p)); who += [(int(i), int(j)) for i, j, _ in p]
    print('shifted places with a pair', sum(k > 0 for k in ct), 'of 400; different pairs', {k: [round(float(U[q][z][k[q]]), 2) for q in (0, 1) for z in ('mag', 'sn')] for k in set(who)}); p, cnt = pairs(*U, E, N, c); print('target: star-like one-night sources in the boxes', cnt, 'pairs', len(p))
    for i, j, r in p: print('  PAIR', round(r, 2), [(round(float(u['ra'][k]), 6), round(float(u['de'][k]), 6), round(float(u['sn'][k]), 1), round(float(u['mag'][k]), 2), u['fw'][k].round(2).tolist()) for u, k in zip(U, (i, j))])


if __name__ == '__main__': main()
